"""Safe previews for formats that can be inspected without executing them."""
from __future__ import annotations
from pathlib import Path
import zipfile
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTreeWidget, QTreeWidgetItem, QScrollArea
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt

class PreviewViewer(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent); self.layout = QVBoxLayout(self)
        self.status = QLabel(); self.status.setWordWrap(True); self.layout.addWidget(self.status)
        self.image_scroll = QScrollArea(); self.image_scroll.setWidgetResizable(True); self.image = QLabel(); self.image.setAlignment(Qt.AlignmentFlag.AlignCenter); self.image_scroll.setWidget(self.image); self.layout.addWidget(self.image_scroll, 1)
        self.tree = QTreeWidget(); self.tree.setHeaderLabels(["Archive entry", "Size"]); self.layout.addWidget(self.tree, 1)
        self.clear()
    def clear(self):
        self.status.setText("No preview available."); self.image.clear(); self.tree.clear(); self.image_scroll.hide(); self.tree.hide()
    def open_file(self, path: str | Path, format_name: str = ""):
        self.clear(); p = Path(path); name = format_name.lower()
        if name in ("png image", "jpeg image", "gif image", "bmp image", "tiff image", "webp image"):
            pix = QPixmap(str(p))
            if not pix.isNull():
                self.image.setPixmap(pix.scaled(1200, 900, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)); self.status.setText(f"Image preview • {pix.width()} × {pix.height()} px"); self.image_scroll.show(); return
        if name in ("zip archive", "apk archive", "jar archive", "docx document", "xlsx workbook", "pptx presentation"):
            try:
                with zipfile.ZipFile(p) as z:
                    self.tree.clear()
                    for info in z.infolist():
                        item = QTreeWidgetItem([info.filename, f"{info.file_size:,} bytes"]); self.tree.addTopLevelItem(item)
                    self.status.setText(f"Archive preview • {len(z.infolist()):,} entries"); self.tree.show(); return
            except (OSError, zipfile.BadZipFile) as e: self.status.setText(f"Archive preview unavailable: {e}"); return
        self.status.setText("No safe visual preview is available for this format. Use Text or Hex.")
