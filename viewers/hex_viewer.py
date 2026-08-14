"""Lazy hex viewer for large files."""
from __future__ import annotations
from pathlib import Path
from PySide6.QtWidgets import QPlainTextEdit
from PySide6.QtGui import QFont
from PySide6.QtCore import Signal

class HexViewer(QPlainTextEdit):
    """Shows a window of bytes without loading the whole file into memory."""
    page_changed = Signal(int)
    def __init__(self,parent=None):
        super().__init__(parent); self.setReadOnly(True); self.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.setFont(QFont("Consolas",10)); self.path: Path|None=None; self.offset=0; self.page_size=4096
        self.verticalScrollBar().valueChanged.connect(self._scroll)
    def open_file(self,path: str|Path):
        self.path=Path(path); self.offset=0; self._render()
    def _render(self):
        if not self.path:return
        try:
            with self.path.open("rb") as f:
                f.seek(self.offset); data=f.read(self.page_size)
        except OSError as e:
            self.setPlainText(f"Unable to read file: {e}"); return
        lines=[]
        for i in range(0,len(data),16):
            chunk=data[i:i+16]; hx=" ".join(f"{b:02X}" for b in chunk); hx += "   "*(16-len(chunk))
            asc="".join(chr(b) if 32<=b<=126 else "." for b in chunk)
            lines.append(f"{self.offset+i:08X}  {hx}  |{asc}|")
        self.setPlainText("\n".join(lines) or "(empty file)")
    def _scroll(self,value:int):
        bar=self.verticalScrollBar()
        if value >= bar.maximum() and self.path:
            try: size=self.path.stat().st_size
            except OSError:return
            if self.offset+self.page_size < size:
                self.offset += self.page_size; self._render(); bar.setValue(0); self.page_changed.emit(self.offset)
