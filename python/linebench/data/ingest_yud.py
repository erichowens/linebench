#!/usr/bin/env python3
import argparse
import zipfile
from pathlib import Path
import urllib.request

from linebench.data.paths import default_datasets_root, ensure_dir

# York Urban Database (YUD) ingestion helper.


def download(url: str, out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    if not out.exists():
        urllib.request.urlretrieve(url, out)
    return out


def extract_zip(archive: Path, out_dir: Path) -> None:
    with zipfile.ZipFile(archive, 'r') as zf:
        zf.extractall(out_dir)


def main():
    parser = argparse.ArgumentParser(description="Ingest York Urban Database (YUD)")
    parser.add_argument("--url", required=True, help="URL to YUD zip")
    parser.add_argument("--name", default="yud", help="Dataset folder name under ~/datasets")
    args = parser.parse_args()

    root = default_datasets_root()
    ds_dir = ensure_dir(root / args.name)

    archive = ds_dir / "yud.zip"
    download(args.url, archive)
    extract_zip(archive, ds_dir)
    print(f"YUD dataset ready at {ds_dir}")


if __name__ == "__main__":
    main()
