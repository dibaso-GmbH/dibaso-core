"""``sha256:<hex>`` checksums of extension files, migration SQL and capsules."""

import hashlib
from pathlib import Path


def text_checksum(text: str) -> str:
    return f"sha256:{hashlib.sha256(text.encode('utf-8')).hexdigest()}"


def file_checksum(path: str | Path) -> str:
    return f"sha256:{hashlib.sha256(Path(path).read_bytes()).hexdigest()}"
