"""Main PySide6 window."""
from __future__ import annotations
from pathlib import Path
from PySide6.QtWidgets import QLabel, QMainWindow, QPushButton, QStackedWidget, QVBoxLayout, QWidget, QTabWidget, QTableWidget, QTableWidgetItem, QMessageBox
from gui.drop_area import DropArea
from core.analyzer import analyze
from core.metadata import get_metadata
from viewers.hex_viewer import HexViewer
from viewers.text_viewer import TextViewer
from viewers.preview_viewer import PreviewViewer

def _format_size(n: int) -> str:
    size = float(n)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024 or unit == "TB": return f"{int(size)} {unit}" if unit == "B" else f"{size:.2f} {unit}"
        size /= 1024
    return f"{size:.2f} TB"

class FilePanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent); self.path: Path | None = None
        root = QVBoxLayout(self); self.title = QLabel(); self.title.setObjectName("fileName"); root.addWidget(self.title)
        self.tabs = QTabWidget(); root.addWidget(self.tabs, 1)
        self.preview = PreviewViewer(); self.summary = QWidget(); self.text = TextViewer(); self.hex = HexViewer()
        self._build_summary()
        self.tabs.addTab(self.preview, "Preview"); self.tabs.addTab(self.summary, "Summary"); self.tabs.addTab(self.text, "Text"); self.tabs.addTab(self.hex, "Hex")
        self.back = QPushButton("Open Another File"); root.addWidget(self.back)
    def _build_summary(self):
        layout = QVBoxLayout(self.summary); self.table = QTableWidget(0, 2); self.table.setHorizontalHeaderLabels(["Property", "Value"]); self.table.horizontalHeader().setStretchLastSection(True); layout.addWidget(self.table)
        self.candidates = QLabel(); self.candidates.setWordWrap(True); layout.addWidget(self.candidates)
    def load(self, path: Path):
        if not path.exists() or not path.is_file(): raise ValueError("The selected path is not a regular file.")
        self.path = path; result = analyze(path); self.title.setText(path.name); self.table.setRowCount(0)
        if result.error: raise OSError(result.error)
        metadata = get_metadata(path)
        best = result.format_candidates[0][0] if result.format_candidates else "Unknown"
        rows = list(metadata.items()) + [
            ("Detected format", best), ("Encoding", result.encoding or "Not detected"),
            ("Entropy (sample)", f"{result.entropy:.3f} bits/byte"), ("Printable ratio", f"{result.printable_ratio*100:.1f}%"),
            ("Null-byte ratio", f"{result.null_ratio*100:.1f}%"), ("Text-like ratio", f"{result.text_ratio*100:.1f}%"),
            ("Analyzed bytes", _format_size(result.sample_size))]
        for k, v in rows:
            r = self.table.rowCount(); self.table.insertRow(r); self.table.setItem(r, 0, QTableWidgetItem(str(k))); self.table.setItem(r, 1, QTableWidgetItem(str(v)))
        if result.format_candidates:
            lines = [f"{name} — {score*100:.1f}% — {mime}" for name, score, mime in result.format_candidates]
            self.candidates.setText("Format candidates:\n" + "\n".join(lines))
        else:
            self.candidates.setText("Format candidates:\nNone detected. The file is still available through generic analysis and Hex view.")
        self.preview.open_file(path, best); self.hex.open_file(path); self.text.open_file(path, result.encoding); self.tabs.setCurrentIndex(0)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__(); self.setWindowTitle("Universal File Viewer"); self.resize(1050, 760)
        self.stack = QStackedWidget(); self.setCentralWidget(self.stack)
        self.drop = DropArea(); self.drop.file_selected.connect(self._handle_file); self.panel = FilePanel(); self.panel.back.clicked.connect(lambda: self.stack.setCurrentWidget(self.drop))
        self.stack.addWidget(self.drop); self.stack.addWidget(self.panel); self.stack.setCurrentWidget(self.drop); self._apply_style()
    def _handle_file(self, file_path: str):
        try:
            self.panel.load(Path(file_path)); self.stack.setCurrentWidget(self.panel)
        except Exception as e:
            QMessageBox.critical(self, "Analysis error", f"The file could not be analyzed safely.\n\n{e}")
    def _apply_style(self):
        self.setStyleSheet("""QMainWindow{background:#1e1f22;} QTabWidget,QTableWidget,QPlainTextEdit{background:#202225;color:#e6e6e6;} #dropArea{border:2px dashed #4a4d55;border-radius:12px;margin:24px;background:#26282c;} #dropArea[dragActive=\"true\"]{border-color:#5b8dee;background:#2a2f3a;} #dropHint{color:#e6e6e6;font-size:16px;} #dropOr{color:#8a8d93;font-size:12px;} #openButton,QPushButton{background:#5b8dee;color:white;border:none;border-radius:6px;padding:8px 20px;} QPushButton:hover{background:#6f9bf0;} #fileName{color:#e6e6e6;font-size:18px;padding:8px;} QTableWidget{gridline-color:#3a3c40;} QHeaderView::section{background:#2b2d31;color:#ddd;padding:6px;border:none;}""")
