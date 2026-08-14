"""Lazy, page-based hexadecimal viewer for files of any practical size."""
from __future__ import annotations
from pathlib import Path
from PySide6.QtWidgets import QPlainTextEdit, QHBoxLayout, QWidget, QPushButton, QLabel
from PySide6.QtGui import QFont
from PySide6.QtCore import Signal

PAGE_SIZE = 16 * 256

class HexViewer(QWidget):
    page_changed = Signal(int)
    def __init__(self, parent=None):
        super().__init__(parent)
        self.path: Path | None = None
        self.offset = 0
        self.size = 0
        self.editor = QPlainTextEdit()
        self.editor.setReadOnly(True)
        self.editor.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.editor.setFont(QFont("Consolas", 10))
        self.prev = QPushButton("← Previous")
        self.next = QPushButton("Next →")
        self.info = QLabel()
        self.prev.clicked.connect(self.previous_page)
        self.next.clicked.connect(self.next_page)
        controls = QHBoxLayout(); controls.addWidget(self.prev); controls.addWidget(self.next); controls.addWidget(self.info, 1)
        layout = QHBoxLayout() if False else __import__('PySide6.QtWidgets', fromlist=['QVBoxLayout']).QVBoxLayout(self)
        layout.addLayout(controls); layout.addWidget(self.editor, 1)
    def open_file(self, path: str | Path):
        self.path = Path(path); self.offset = 0
        try: self.size = self.path.stat().st_size
        except OSError as e: self.size = 0; self.editor.setPlainText(f"Unable to read file: {e}"); return
        self._render()
    def _render(self):
        if self.path is None: return
        try:
            with self.path.open("rb") as f:
                f.seek(self.offset); data = f.read(PAGE_SIZE)
        except OSError as e:
            self.editor.setPlainText(f"Unable to read file: {e}"); return
        lines = []
        for i in range(0, len(data), 16):
            chunk = data[i:i+16]
            hx = " ".join(f"{b:02X}" for b in chunk).ljust(47)
            asc = "".join(chr(b) if 32 <= b <= 126 else "." for b in chunk)
            lines.append(f"{self.offset+i:016X}  {hx}  |{asc}|")
        self.editor.setPlainText("\n".join(lines) or "(empty file)")
        end = min(self.size, self.offset + PAGE_SIZE)
        self.info.setText(f"0x{self.offset:X} – 0x{end:X}  |  {self.size:,} bytes")
        self.prev.setEnabled(self.offset > 0); self.next.setEnabled(end < self.size)
        self.page_changed.emit(self.offset)
    def next_page(self):
        if self.offset + PAGE_SIZE < self.size:
            self.offset += PAGE_SIZE; self._render()
    def previous_page(self):
        if self.offset > 0:
            self.offset = max(0, self.offset - PAGE_SIZE); self._render()
