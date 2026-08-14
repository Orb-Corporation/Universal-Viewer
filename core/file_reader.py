"""Safe, chunked file access utilities."""
from __future__ import annotations
from pathlib import Path
from typing import Iterator

DEFAULT_CHUNK_SIZE = 1024 * 1024

def read_at(path: str | Path, offset: int, size: int) -> bytes:
    if offset < 0 or size < 0:
        raise ValueError("offset and size must be non-negative")
    with Path(path).open("rb") as f:
        f.seek(offset)
        return f.read(size)

def iter_chunks(path: str | Path, chunk_size: int = DEFAULT_CHUNK_SIZE) -> Iterator[bytes]:
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    with Path(path).open("rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                return
            yield chunk

def read_sample(path: str | Path, max_bytes: int = 1024 * 1024) -> bytes:
    return read_at(path, 0, max_bytes)
