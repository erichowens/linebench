#!/usr/bin/env python3
import argparse
import tarfile
import zipfile
from pathlib import Path
from typing import Optional
import urllib.request

from linebench.data.paths import default_datasets_root, ensure_dir

# NOTE: Wireframe dataset hosting sometimes changes.
# This script expects you to provide a direct URL or place the archive manually.


def download(url: str, out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    if not out.exists():
        urllib.request.urlretrieve(url, out)
    return out


def extract(archive: Path, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    if archive.suffix in [".zip"]:
        with zipfile.ZipFile(archive, 'r') as zf:
            zf.extractall(out_dir)
    elif archive.suffix in [".tar", ".gz", ".tgz", ".bz2"]:
        with tarfile.open(archive, 'r:*') as tf:
            tf.extractall(out_dir)
    else:
        raise ValueError(f"Unsupported archive: {archive}")


def main():
    parser = argparse.ArgumentParser(description="Ingest Wireframe dataset")
    parser.add_argument("--url", required=True, help="URL to Wireframe archive (zip/tar)")
    parser.add_argument("--name", default="wireframe", help="Dataset folder name under ~/datasets")
    args = parser.parse_args()

    root = default_datasets_root()
    ds_dir = ensure_dir(root / args.name)

    archive = ds_dir / "wireframe_download"
    download(args.url, archive)
    extract(archive, ds_dir)
    print(f"Wireframe dataset ready at {ds_dir}")


if __name__ == "__main__":
    main()
