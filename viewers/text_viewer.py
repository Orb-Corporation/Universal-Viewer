"""Read-only text preview with bounded memory usage."""
from __future__ import annotations
from pathlib import Path
from PySide6.QtWidgets import QPlainTextEdit
from PySide6.QtGui import QFont

MAX_TEXT_BYTES = 2 * 1024 * 1024

class TextViewer(QPlainTextEdit):
    def __init__(self, parent=None):
        super().__init__(parent); self.setReadOnly(True)
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap); self.setFont(QFont("Consolas", 10))
    def open_file(self, path: str | Path, encoding: str | None = None):
        p = Path(path)
        try:
            with p.open("rb") as f: raw = f.read(MAX_TEXT_BYTES)
            enc = encoding or self._detect(raw)
            if not enc:
                self.setPlainText("No sufficiently confident text encoding was detected.\nUse the Hex tab to inspect the raw bytes.")
                return
            text = raw.decode(enc, errors="replace")
            if p.stat().st_size > MAX_TEXT_BYTES:
                text += "\n\n[Preview truncated to 2 MiB. Use Hex view for the complete file.]"
            self.setPlainText(text)
        except OSError as e: self.setPlainText(f"Unable to read file: {e}")
    @staticmethod
    def _detect(raw: bytes) -> str | None:
        if raw.startswith((b"\xff\xfe", b"\xfe\xff")): return "utf-16"
        if raw.startswith(b"\xef\xbb\xbf"): return "utf-8-sig"
        try:
            raw.decode("utf-8")
            ratio = sum(b < 128 and (32 <= b <= 126 or b in (9,10,13)) for b in raw) / max(1, len(raw))
            return "utf-8" if ratio >= .80 else None
        except UnicodeDecodeError: return None
