"""Read a provider source that is a zip, a directory, a gzip file or a plain file.

Downloads keep no file extension, so the format is detected from the content. ``members`` yields
every file of the source as a binary stream; ``member`` opens one named file of a zip or a
directory.
"""

from __future__ import annotations

import gzip
import zipfile
from collections.abc import Iterator
from pathlib import Path
from typing import IO


def members(path: Path) -> Iterator[IO[bytes]]:
    if path.is_dir():
        for file in sorted(path.iterdir()):
            with file.open("rb") as stream:
                yield stream
    elif zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as archive:
            for name in archive.namelist():
                with archive.open(name) as stream:
                    yield stream
    else:
        with path.open("rb") as raw:
            compressed = raw.read(2) == b"\x1f\x8b"
            raw.seek(0)
            with gzip.open(raw) if compressed else raw as stream:
                yield stream


def member(path: Path, name: str) -> IO[bytes]:
    if path.is_dir():
        return (path / name).open("rb")
    return zipfile.ZipFile(path).open(name)
