#!/usr/bin/env python3
import argparse
import hashlib
import json
import shutil
from pathlib import Path
from typing import Dict, List

from PIL import Image, ImageOps

from linebench.data.paths import default_datasets_root, ensure_dir

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".JPG", ".PNG"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def normalize_to_png(src: Path, dst: Path) -> Dict:
    img = Image.open(src)
    img = ImageOps.exif_transpose(img).convert("RGB")
    dst.parent.mkdir(parents=True, exist_ok=True)
    img.save(dst, format="PNG")
    return {"width": img.width, "height": img.height}


def crawl_and_ingest(src_root: Path, out_root: Path) -> List[Dict]:
    out_dir = ensure_dir(out_root / "wedding")
    meta_path = out_dir / "index.json"
    saved: List[Dict] = []

    for p in src_root.rglob("*"):
        if not p.is_file():
            continue
        if p.suffix not in IMAGE_EXTS:
            continue
        try:
            h = sha256_file(p)
        except Exception:
            continue
        norm_path = out_dir / f"{h}.png"
        try:
            dims = normalize_to_png(p, norm_path)
        except Exception:
            # As a fallback, copy without normalization
            shutil.copy2(p, norm_path)
            img = Image.open(norm_path)
            dims = {"width": img.width, "height": img.height}
        meta = {
            "source": "wedding",
            "original_path": str(p),
            "path": str(norm_path),
            "sha256": h,
            "width": dims["width"],
            "height": dims["height"],
            "license": "personal",
        }
        saved.append(meta)

    # Persist index
    meta_path.write_text(json.dumps(saved, indent=2))
    return saved


def main():
    parser = argparse.ArgumentParser(description="Ingest wedding photos into ~/datasets/wedding")
    parser.add_argument("--src", required=True, help="Source directory to crawl (wedding repo root)")
    args = parser.parse_args()

    src_root = Path(args.src).expanduser().resolve()
    if not src_root.exists():
        raise SystemExit(f"Source path not found: {src_root}")

    out_root = default_datasets_root()
    out_root.mkdir(parents=True, exist_ok=True)

    items = crawl_and_ingest(src_root, out_root)
    print(f"Ingested {len(items)} images into {out_root/ 'wedding'}")


if __name__ == "__main__":
    main()
