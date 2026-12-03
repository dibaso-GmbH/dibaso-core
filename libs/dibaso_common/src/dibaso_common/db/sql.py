"""PostgreSQL identifier quoting for SQL built from code constants or catalog metadata.

``quote_ident("mdm", "party")`` returns ``"mdm"."party"``; embedded double quotes are doubled,
as PostgreSQL's ``quote_ident`` does. Values never go through this; they stay bind parameters.
"""

from __future__ import annotations


def quote_ident(*parts: str) -> str:
    return ".".join('"' + part.replace('"', '""') + '"' for part in parts)
