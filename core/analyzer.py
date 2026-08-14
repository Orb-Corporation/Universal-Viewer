"""Generic, non-executing file analysis."""
from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
import math
from .file_reader import read_sample, iter_chunks
from .detector import detect

@dataclass
class AnalysisResult:
    path: Path
    size: int
    format_candidates: list[tuple[str, float, str]] = field(default_factory=list)
    entropy: float = 0.0
    printable_ratio: float = 0.0
    encoding: str | None = None
    sample_size: int = 0
    error: str | None = None
    null_ratio: float = 0.0
    text_ratio: float = 0.0

def _entropy(data: bytes) -> float:
    if not data: return 0.0
    counts = [0] * 256
    for b in data: counts[b] += 1
    n = len(data)
    return -sum((c/n) * math.log2(c/n) for c in counts if c)

def _encoding(data: bytes) -> tuple[str | None, float]:
    if not data: return None, 0.0
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        try:
            text = data.decode("utf-16")
            ratio = sum(ch.isprintable() or ch in "\r\n\t" for ch in text) / max(1, len(text))
            return ("UTF-16", ratio) if ratio >= .75 else (None, ratio)
        except UnicodeDecodeError: pass
    try:
        text = data.decode("utf-8")
        ratio = sum(ch.isprintable() or ch in "\r\n\t" for ch in text) / max(1, len(text))
        if ratio >= .90: return "UTF-8", ratio
    except UnicodeDecodeError: pass
    ascii_ratio = sum(b < 128 and (32 <= b <= 126 or b in (9, 10, 13)) for b in data) / len(data)
    if ascii_ratio >= .90: return "ASCII", ascii_ratio
    return None, ascii_ratio

def analyze(path: str | Path, sample_limit: int = 1024 * 1024) -> AnalysisResult:
    p = Path(path)
    try:
        st = p.stat()
        if not p.is_file(): return AnalysisResult(p, 0, error="Path is not a regular file")
        data = read_sample(p, min(sample_limit, st.st_size))
    except OSError as e:
        return AnalysisResult(p, 0, error=str(e))
    printable = sum((32 <= b <= 126) or b in (9, 10, 13) for b in data) / max(1, len(data))
    null_ratio = data.count(0) / max(1, len(data))
    enc, text_ratio = _encoding(data)
    return AnalysisResult(p, st.st_size, detect(p), _entropy(data), printable, enc, len(data), None, null_ratio, text_ratio)

def deep_entropy(path: str | Path, chunk_size: int = 1024 * 1024) -> float:
    counts = [0] * 256; total = 0
    for chunk in iter_chunks(path, chunk_size):
        total += len(chunk)
        for b in chunk: counts[b] += 1
    if not total: return 0.0
    return -sum((c/total) * math.log2(c/total) for c in counts if c)
