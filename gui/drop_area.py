"""Drag-and-drop file selection widget."""
from __future__ import annotations
from pathlib import Path
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QDragEnterEvent, QDragLeaveEvent, QDropEvent
from PySide6.QtWidgets import QFileDialog, QFrame, QLabel, QPushButton, QVBoxLayout

class DropArea(QFrame):
    file_selected = Signal(str)
    def __init__(self,parent=None):
        super().__init__(parent); self.setAcceptDrops(True); self.setObjectName("dropArea"); self._build_ui()
    def _build_ui(self):
        layout=QVBoxLayout(self); layout.setAlignment(Qt.AlignmentFlag.AlignCenter); layout.setSpacing(16)
        hint=QLabel("Dosyayı buraya sürükleyin"); hint.setObjectName("dropHint"); hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        or_label=QLabel("veya"); or_label.setObjectName("dropOr"); or_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.open_button=QPushButton("Dosya Aç"); self.open_button.setObjectName("openButton"); self.open_button.setCursor(Qt.CursorShape.PointingHandCursor); self.open_button.clicked.connect(self._on_open_clicked)
        layout.addStretch(); layout.addWidget(hint); layout.addWidget(or_label); layout.addWidget(self.open_button,alignment=Qt.AlignmentFlag.AlignCenter); layout.addStretch()
    def _on_open_clicked(self):
        path,_=QFileDialog.getOpenFileName(self,"Dosya Aç","","Tüm Dosyalar (*.*)")
        if path:self.file_selected.emit(path)
    def dragEnterEvent(self,event:QDragEnterEvent):
        if event.mimeData().hasUrls(): self.setProperty("dragActive",True); self._refresh_style(); event.acceptProposedAction()
        else:event.ignore()
    def dragLeaveEvent(self,event:QDragLeaveEvent):
        self.setProperty("dragActive",False); self._refresh_style()
    def dropEvent(self,event:QDropEvent):
        self.setProperty("dragActive",False); self._refresh_style(); urls=event.mimeData().urls()
        if not urls:event.ignore(); return
        local_path=urls[0].toLocalFile()
        if local_path and Path(local_path).is_file(): self.file_selected.emit(local_path); event.acceptProposedAction()
        else:event.ignore()
    def _refresh_style(self):
        style=self.style(); style.unpolish(self); style.polish(self)
