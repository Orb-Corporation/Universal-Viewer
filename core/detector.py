"""Content-based file format detection."""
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
    Signature("JPEG image", bytes.fromhex("FFD8FF"), (".jpg", ".jpeg", ".jpe"), "image/jpeg"),
    Signature("GIF image", b"GIF8", (".gif",), "image/gif"),
    Signature("BMP image", b"BM", (".bmp",), "image/bmp"),
    Signature("TIFF image", bytes.fromhex("49492A00"), (".tif", ".tiff"), "image/tiff"),
    Signature("TIFF image", bytes.fromhex("4D4D002A"), (".tif", ".tiff"), "image/tiff"),
    Signature("PDF document", b"%PDF-", (".pdf",), "application/pdf"),
    Signature("ZIP archive", bytes.fromhex("504B0304"), (".zip",), "application/zip"),
    Signature("GZIP archive", bytes.fromhex("1F8B"), (".gz", ".gzip"), "application/gzip"),
    Signature("BZIP2 archive", b"BZh", (".bz2",), "application/x-bzip2"),
    Signature("7-Zip archive", bytes.fromhex("377ABCAF271C"), (".7z",), "application/x-7z-compressed"),
    Signature("RAR archive", bytes.fromhex("526172211A07"), (".rar",), "application/vnd.rar"),
    Signature("ELF executable", bytes.fromhex("7F454C46"), (".elf",), "application/x-elf"),
    Signature("Windows PE executable", b"MZ", (".exe", ".dll", ".sys", ".scr"), "application/vnd.microsoft.portable-executable"),
    Signature("SQLite database", b"SQLite format 3\x00", (".db", ".sqlite", ".sqlite3"), "application/vnd.sqlite3"),
    Signature("Ogg container", b"OggS", (".ogg", ".oga", ".ogv"), "application/ogg"),
    Signature("MP3 audio", b"ID3", (".mp3",), "audio/mpeg"),
    Signature("FLAC audio", b"fLaC", (".flac",), "audio/flac"),
)

def _zip_variant(path: Path) -> list[tuple[str, float, str]]:
    try:
        with zipfile.ZipFile(path) as z:
            names = set(z.namelist())
            if "AndroidManifest.xml" in names:
                return [("APK archive", .995, "application/vnd.android.package-archive")]
            if any(n.endswith(".class") for n in names):
                return [("JAR archive", .97, "application/java-archive")]
            if "word/document.xml" in names:
                return [("DOCX document", .995, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")]
            if "xl/workbook.xml" in names:
                return [("XLSX workbook", .995, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")]
            if "ppt/presentation.xml" in names:
                return [("PPTX presentation", .995, "application/vnd.openxmlformats-officedocument.presentationml.presentation")]
            if "META-INF/manifest.xml" in names and any(n.endswith(".odt") for n in names):
                return [("OpenDocument archive", .94, "application/zip")]
            return [("ZIP archive", .99, "application/zip")]
    except (OSError, zipfile.BadZipFile):
        return []

def detect(path: str | Path) -> list[tuple[str, float, str]]:
    p = Path(path)
    try:
        head = read_at(p, 0, 512)
    except OSError:
        return []
    results: list[tuple[str, float, str]] = []
    for sig in SIGNATURES:
        end = sig.offset + len(sig.magic)
        if len(head) >= end and head[sig.offset:end] == sig.magic:
            score = .99 if p.suffix.lower() in sig.extensions else .95
            results.append((sig.name, score, sig.mime))
    if head.startswith(b"RIFF") and len(head) >= 12:
        fourcc = head[8:12]
        if fourcc == b"WEBP": results.insert(0, ("WebP image", .995, "image/webp"))
        elif fourcc == b"WAVE": results.insert(0, ("WAV audio", .995, "audio/wav"))
        else: results.append(("RIFF container", .90, "application/octet-stream"))
    if head.startswith(b"PK\x03\x04"):
        variants = _zip_variant(p)
        if variants:
            results = [r for r in results if r[0] != "ZIP archive"]
            results = variants + results
    # ELF/PE need a little structural validation rather than trusting a 2-byte prefix.
    if head[:2] == b"MZ" and len(head) >= 64:
        pe_offset = int.from_bytes(head[0x3C:0x40], "little")
        try:
            if read_at(p, pe_offset, 4) == b"PE\x00\x00":
                results = [("Windows PE executable", .995 if p.suffix.lower() in (".exe", ".dll", ".sys", ".scr") else .98, "application/vnd.microsoft.portable-executable")] + [r for r in results if r[0] != "Windows PE executable"]
        except OSError:
            pass
    best: dict[str, tuple[str, float, str]] = {}
    for r in results:
        if r[0] not in best or r[1] > best[r[0]][1]: best[r[0]] = r
    return sorted(best.values(), key=lambda x: x[1], reverse=True)
