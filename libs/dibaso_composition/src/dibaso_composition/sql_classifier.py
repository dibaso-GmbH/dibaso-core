"""SQL classification via a real parser (sqlglot) — plan 160 E2b.

Replaces the token-grep classifier with AST-based analysis so extension
migrations can be reliably classified (ADDITIVE_SAFE / BACKFILL /
DESTRUCTIVE / UNKNOWN), the objects they own and reference can be extracted,
and references to framework-owned tables can be rejected.
"""

from __future__ import annotations

from typing import Literal

import sqlglot
from sqlglot import exp

from .framework_objects import RESERVED_FRAMEWORK_SCHEMAS, schema_of

Classification = Literal["ADDITIVE_SAFE", "BACKFILL", "DESTRUCTIVE", "UNKNOWN"]


class SqlClassifier:
    """Parser-based SQL classifier for extension migration safety gates."""

    def __init__(self, dialect: str = "postgres") -> None:
        self._dialect = dialect

    def _parse(self, sql: str) -> list[exp.Expression]:
        try:
            return [s for s in sqlglot.parse(sql, read=self._dialect) if s is not None]
        except Exception:
            return []

    def classify(self, sql: str) -> Classification:
        statements = self._parse(sql)
        if not statements:
            return "UNKNOWN"

        seen_backfill = False
        for stmt in statements:
            if isinstance(stmt, (exp.Drop, exp.TruncateTable, exp.Delete)):
                return "DESTRUCTIVE"
            if isinstance(stmt, exp.Alter):
                for action in stmt.args.get("actions") or []:
                    if isinstance(
                        action, (exp.Drop, exp.AlterColumn, exp.RenameColumn, exp.AlterRename)
                    ):
                        return "DESTRUCTIVE"
            elif isinstance(stmt, (exp.Update, exp.Insert)):
                seen_backfill = True
            elif not isinstance(stmt, exp.Create):
                return "UNKNOWN"

        return "BACKFILL" if seen_backfill else "ADDITIVE_SAFE"

    def _table_fqn(self, table: exp.Table) -> str:
        schema = table.args.get("db")
        name = table.name
        if schema:
            return f"{schema.name if hasattr(schema, 'name') else schema}.{name}"
        return name

    def owned_objects(self, sql: str) -> tuple[str, ...]:
        """Tables/indexes created or altered (the objects this SQL owns)."""
        statements = self._parse(sql)
        owned: list[str] = []
        for stmt in statements:
            if isinstance(stmt, exp.Create):
                this = stmt.this
                table = (
                    this
                    if isinstance(this, exp.Table)
                    else this.this
                    if hasattr(this, "this")
                    else None
                )
                if isinstance(this, exp.Schema):
                    table = this.this
                if isinstance(table, exp.Table):
                    owned.append(self._table_fqn(table))
            elif isinstance(stmt, exp.Alter):
                if isinstance(stmt.this, exp.Table):
                    owned.append(self._table_fqn(stmt.this))
        return tuple(dict.fromkeys(owned))

    def created_objects(self, sql: str) -> tuple[str, ...]:
        """Tables/objects this SQL *creates* (CREATE only, excludes ALTER).

        Used for db-object ownership: a field extension that ``ALTER``s a
        shared table (e.g. ``mdm.customer_profile_ext``) adds columns it owns,
        but it does not own the table itself, so ALTER targets are excluded.
        """
        statements = self._parse(sql)
        created: list[str] = []
        for stmt in statements:
            if isinstance(stmt, exp.Create):
                this = stmt.this
                table = this if isinstance(this, exp.Table) else None
                if isinstance(this, exp.Schema):
                    table = this.this
                if isinstance(table, exp.Table):
                    created.append(self._table_fqn(table))
        return tuple(dict.fromkeys(created))

    def references_objects(self, sql: str) -> tuple[str, ...]:
        """All table references found anywhere in the SQL."""
        statements = self._parse(sql)
        refs: list[str] = []
        for stmt in statements:
            for table in stmt.find_all(exp.Table):
                refs.append(self._table_fqn(table))
        return tuple(dict.fromkeys(refs))

    def is_forbidden_against(self, sql: str, framework_objects: set[str]) -> tuple[str, ...]:
        """Framework-owned objects this SQL creates, alters or drops, and any existing object it alters
        or drops in a framework schema (creating one there is EXT_SCHEMA_ISOLATION)."""
        created = set(self.created_objects(sql))
        changed = (set(self.owned_objects(sql)) - created) | {
            self._table_fqn(table)
            for stmt in self._parse(sql)
            if isinstance(stmt, exp.Drop)
            for table in stmt.find_all(exp.Table)
        }
        return tuple(
            sorted(
                obj
                for obj in created | changed
                if obj in framework_objects
                or (obj in changed and schema_of(obj) in RESERVED_FRAMEWORK_SCHEMAS)
            )
        )
