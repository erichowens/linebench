import os
from pathlib import Path
from typing import Optional


def default_datasets_root() -> Path:
    root = os.environ.get("LINEBENCH_DATA_DIR")
    if root:
        return Path(root).expanduser().resolve()
    # Fallback to ~/datasets per user preference
    return Path.home().joinpath("datasets").resolve()


def ensure_dir(p: Path) -> Path:
    p.mkdir(parents=True, exist_ok=True)
    return p
