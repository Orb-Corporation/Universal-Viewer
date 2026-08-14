"""Generic file analysis."""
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
    format_candidates: list[tuple[str,float,str]] = field(default_factory=list)
    entropy: float = 0.0
    printable_ratio: float = 0.0
    encoding: str | None = None
    sample_size: int = 0
    error: str | None = None

def _entropy(data: bytes) -> float:
    if not data: return 0.0
    counts=[0]*256
    for b in data: counts[b]+=1
    n=len(data)
    return -sum((c/n)*math.log2(c/n) for c in counts if c)

def _encoding(data: bytes) -> str | None:
    if data.startswith((b"\xff\xfe", b"\xfe\xff")): return "UTF-16"
    if not data: return None
    try:
        text=data.decode("utf-8")
        printable=sum(ch.isprintable() or ch in "\r\n\t" for ch in text) / max(1,len(text))
        if printable >= 0.90: return "UTF-8"
    except UnicodeDecodeError: pass
    try:
        text=data.decode("ascii")
        printable=sum(ch.isprintable() or ch in "\r\n\t" for ch in text) / max(1,len(text))
        if printable >= 0.90: return "ASCII"
    except UnicodeDecodeError: pass
    return None

def analyze(path: str | Path, sample_limit: int = 1024*1024) -> AnalysisResult:
    p=Path(path)
    try: size=p.stat().st_size; data=read_sample(p,sample_limit)
    except OSError as e: return AnalysisResult(p,0,error=str(e))
    printable=sum((32 <= b <= 126) or b in (9,10,13) for b in data)/max(1,len(data))
    return AnalysisResult(p,size,detect(p),_entropy(data),printable,_encoding(data),len(data))

def deep_entropy(path: str | Path, chunk_size: int=1024*1024) -> float:
    counts=[0]*256; total=0
    for chunk in iter_chunks(path,chunk_size):
        total += len(chunk)
        for b in chunk: counts[b]+=1
    if not total: return 0.0
    return -sum((c/total)*math.log2(c/total) for c in counts if c)
