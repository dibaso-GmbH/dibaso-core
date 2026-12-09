"""PostgreSQL identifier quoting for SQL built from code constants or catalog metadata.

``quote_ident("mdm", "party")`` returns ``"mdm"."party"``; embedded double quotes are doubled,
as PostgreSQL's ``quote_ident`` does. ``ident_sql("DELETE FROM {t}", t=("mdm", "party"))`` fills
a literal template with quoted identifiers only, a tuple for a qualified name. Values never go
through either; they stay bind parameters.
"""


def quote_ident(*parts: str) -> str:
    return ".".join('"' + part.replace('"', '""') + '"' for part in parts)


def ident_sql(template: str, **idents: str | tuple[str, ...]) -> str:
    return template.format_map(
        {k: quote_ident(*v) if isinstance(v, tuple) else quote_ident(v) for k, v in idents.items()}
    )
