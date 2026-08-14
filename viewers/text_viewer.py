"""Text viewer with conservative encoding detection."""
from __future__ import annotations
from pathlib import Path
from PySide6.QtWidgets import QPlainTextEdit
from PySide6.QtGui import QFont

MAX_TEXT_BYTES = 1024 * 1024

class TextViewer(QPlainTextEdit):
    def __init__(self,parent=None):
        super().__init__(parent)
        self.setReadOnly(True)
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.setFont(QFont("Consolas",10))

    def open_file(self,path: str|Path, encoding: str|None=None):
        p=Path(path)
        try:
            with p.open("rb") as f:
                raw=f.read(MAX_TEXT_BYTES)
            enc=encoding or self._detect(raw)
            text=raw.decode(enc,errors="replace")
            if p.stat().st_size > MAX_TEXT_BYTES:
                text += "\n\n[Preview truncated to 1 MiB. Use Hex view for the complete file.]"
            self.setPlainText(text)
        except OSError as e:
            self.setPlainText(f"Unable to read file: {e}")

    @staticmethod
    def _detect(raw:bytes)->str:
        if raw.startswith((b"\xff\xfe",b"\xfe\xff")): return "utf-16"
        try:
            raw.decode("utf-8")
            return "utf-8"
        except UnicodeDecodeError:
            return "latin-1"
