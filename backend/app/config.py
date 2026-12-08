import os
from pathlib import Path

PROJECT_NAME = "差汲"
DB_PATH = Path(os.environ.get("PATCHDRAW_DB", "/data/patchdraw.db"))
