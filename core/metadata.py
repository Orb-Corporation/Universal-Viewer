"""Filesystem metadata helpers."""
from __future__ import annotations
from pathlib import Path
from datetime import datetime
import mimetypes

def get_metadata(path: str | Path) -> dict[str,str]:
    p=Path(path); st=p.stat()
    mime=mimetypes.guess_type(p.name)[0] or "application/octet-stream"
    return {
        "Name": p.name,
        "Extension": p.suffix.lower() or "(none)",
        "MIME (extension guess)": mime,
        "Size": str(st.st_size),
        "Modified": datetime.fromtimestamp(st.st_mtime).astimezone().isoformat(timespec="seconds"),
    }
