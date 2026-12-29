import os
import sys
from pathlib import Path


def environment_path() -> Path:
    override = os.environ.get("MARKDOWN_PDF_HOME")
    if override:
        base = Path(override).expanduser().resolve()
    elif sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
        base /= "markdown-to-pdf"
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support" / "markdown-to-pdf"
    else:
        base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
        base /= "markdown-to-pdf"
    return base / "venv"


def environment_python() -> Path:
    folder = environment_path()
    return folder / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
