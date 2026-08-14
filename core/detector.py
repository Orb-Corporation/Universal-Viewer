"""Magic-byte based format detection with container-aware heuristics."""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import zipfile
from .file_reader import read_at

@dataclass(frozen=True)
class Signature:
    name: str
    magic: bytes
    extensions: tuple[str, ...]
    mime: str
    offset: int = 0

SIGNATURES = (
    Signature("PNG image", bytes.fromhex("89504E470D0A1A0A"), (".png",), "image/png"),
    Signature("JPEG image", bytes.fromhex("FFD8FF"), (".jpg", ".jpeg"), "image/jpeg"),
    Signature("PDF document", b"%PDF-", (".pdf",), "application/pdf"),
    Signature("ZIP archive", bytes.fromhex("504B0304"), (".zip",), "application/zip"),
    Signature("GZIP archive", bytes.fromhex("1F8B"), (".gz", ".gzip"), "application/gzip"),
    Signature("ELF executable", bytes.fromhex("7F454C46"), (".elf",), "application/x-elf"),
    Signature("WebP image", b"RIFF", (".webp",), "image/webp"),
    Signature("RIFF container", b"RIFF", (), "application/octet-stream"),
    Signature("Ogg container", b"OggS", (".ogg", ".oga", ".ogv"), "application/ogg"),
    Signature("WAV audio", b"RIFF", (".wav",), "audio/wav"),
    Signature("MP3 audio", b"ID3", (".mp3",), "audio/mpeg"),
    Signature("SQLite database", b"SQLite format 3\x00", (".db", ".sqlite", ".sqlite3"), "application/vnd.sqlite3"),
)

def _zip_variant(path: Path) -> list[tuple[str, float, str]]:
    try:
        with zipfile.ZipFile(path) as z:
            names = set(z.namelist())
            if "AndroidManifest.xml" in names:
                return [("APK archive", 0.99, "application/vnd.android.package-archive")]
            if any(n.endswith(".class") for n in names):
                return [("JAR archive", 0.97, "application/java-archive")]
            if "word/document.xml" in names:
                return [("DOCX document", 0.99, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")]
            if "xl/workbook.xml" in names:
                return [("XLSX workbook", 0.99, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")]
            if "ppt/presentation.xml" in names:
                return [("PPTX presentation", 0.99, "application/vnd.openxmlformats-officedocument.presentationml.presentation")]
            return [("ZIP archive", 0.99, "application/zip")]
    except (OSError, zipfile.BadZipFile):
        return []

def detect(path: str | Path) -> list[tuple[str, float, str]]:
    p = Path(path)
    try:
        head = read_at(p, 0, 64)
    except OSError:
        return []
    results: list[tuple[str,float,str]] = []
    for sig in SIGNATURES:
        if head[sig.offset:sig.offset+len(sig.magic)] == sig.magic:
            score = 0.95 if p.suffix.lower() not in sig.extensions else 0.99
            results.append((sig.name, score, sig.mime))
    if head.startswith(b"RIFF") and len(head) >= 12:
        fourcc = head[8:12]
        results = [r for r in results if r[0] not in {"WebP image", "WAV audio", "RIFF container"}]
        if fourcc == b"WEBP": results.insert(0, ("WebP image", 0.99, "image/webp"))
        elif fourcc == b"WAVE": results.insert(0, ("WAV audio", 0.99, "audio/wav"))
        else: results.append(("RIFF container", 0.90, "application/octet-stream"))
    if head.startswith(b"PK\x03\x04"):
        variants = _zip_variant(p)
        if variants:
            results = [r for r in results if r[0] != "ZIP archive"]
            results = variants + results
    best: dict[str, tuple[str,float,str]] = {}
    for r in results:
        if r[0] not in best or r[1] > best[r[0]][1]: best[r[0]] = r
    return sorted(best.values(), key=lambda x: x[1], reverse=True)
