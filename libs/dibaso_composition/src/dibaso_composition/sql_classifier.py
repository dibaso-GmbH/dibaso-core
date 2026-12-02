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

Classification = Literal["ADDITIVE_SAFE", "BACKFILL", "DESTRUCTIVE", "UNKNOWN"]

_DESTRUCTIVE = (exp.Drop,)


class SqlClassifier:
    """Parser-based SQL classifier for extension migration safety gates."""

    def __init__(self, dialect: str = "postgres") -> None:
        self._dialect = dialect

    def _parse(self, sql: str) -> list[exp.Expression]:
        return [s for s in sqlglot.parse(sql, read=self._dialect) if s is not None]

    def classify(self, sql: str) -> Classification:
        try:
            statements = self._parse(sql)
        except Exception:
            return "UNKNOWN"
        if not statements:
            return "UNKNOWN"

        seen_additive = False
        seen_backfill = False
        for stmt in statements:
            # DROP / TRUNCATE / destructive ALTER → DESTRUCTIVE
            if isinstance(stmt, exp.Drop):
                return "DESTRUCTIVE"
            if isinstance(stmt, exp.TruncateTable):
                return "DESTRUCTIVE"
            if isinstance(stmt, exp.Delete):
                seen_backfill = True
                continue
            if isinstance(stmt, exp.Alter):
                for action in stmt.args.get("actions") or []:
                    if isinstance(action, exp.Drop):
                        return "DESTRUCTIVE"
                    # column type change / rename are not additive-safe
                    if isinstance(action, (exp.AlterColumn, exp.RenameColumn, exp.AlterRename)):
                        return "DESTRUCTIVE"
                seen_additive = True
                continue
            if isinstance(stmt, (exp.Create,)):
                seen_additive = True
                continue
            if isinstance(stmt, exp.Update):
                seen_backfill = True
                continue
            if isinstance(stmt, exp.Insert):
                seen_backfill = True
                continue

        if seen_backfill:
            return "BACKFILL"
        if seen_additive:
            return "ADDITIVE_SAFE"
        return "UNKNOWN"

    def _table_fqn(self, table: exp.Table) -> str:
        parts = [p.name for p in (table.args.get("db"), table.args.get("catalog")) if p]
        schema = table.args.get("db")
        name = table.name
        if schema:
            return f"{schema.name if hasattr(schema, 'name') else schema}.{name}"
        return name

    def owned_objects(self, sql: str) -> tuple[str, ...]:
        """Tables/indexes created or altered (the objects this SQL owns)."""
        try:
            statements = self._parse(sql)
        except Exception:
            return ()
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
        try:
            statements = self._parse(sql)
        except Exception:
            return ()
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
        try:
            statements = self._parse(sql)
        except Exception:
            return ()
        refs: list[str] = []
        for stmt in statements:
            for table in stmt.find_all(exp.Table):
                refs.append(self._table_fqn(table))
        return tuple(dict.fromkeys(refs))

    def is_forbidden_against(self, sql: str, framework_objects: set[str]) -> tuple[str, ...]:
        """Return framework objects this SQL mutates (CREATE/ALTER/DROP).

        Reads of framework tables are allowed; only ownership mutation of a
        framework-owned object is forbidden.
        """
        mutated = set(self.owned_objects(sql))
        return tuple(sorted(mutated & framework_objects))
