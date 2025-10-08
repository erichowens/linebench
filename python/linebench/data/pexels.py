import os
import time
import hashlib
import json
from pathlib import Path
from typing import List, Dict

import requests
from requests.adapters import HTTPAdapter, Retry
from dotenv import load_dotenv
from tqdm import tqdm
from PIL import Image, ImageOps

from .paths import default_datasets_root, ensure_dir

PEXELS_API = "https://api.pexels.com/v1/search"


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


def pexels_download_category(query: str, per_page: int, max_items: int, out_root: Path, timeout: float = 30.0, retries: int = 3) -> List[Dict]:
    load_dotenv()
    api_key = os.environ.get("PEXELS_API_KEY")
    if not api_key:
        raise RuntimeError("PEXELS_API_KEY not set in environment")

    headers = {"Authorization": api_key}

    # Robust session with retries for 429/5xx
    session = requests.Session()
    retry = Retry(total=retries, backoff_factor=1.0, status_forcelist=[429, 500, 502, 503, 504], allowed_methods=["GET"])
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("http://", adapter)
    session.mount("https://", adapter)

    saved: List[Dict] = []
    page = 1
    seen_hashes = set()

    out_dir = ensure_dir(out_root / "pexels" / query.replace(" ", "_"))
    meta_path = out_dir / "index.json"
    if meta_path.exists():
        try:
            existing = json.loads(meta_path.read_text())
            for m in existing:
                if "sha256" in m:
                    seen_hashes.add(m["sha256"])
            saved.extend(existing)
        except Exception:
            pass

    with tqdm(total=max_items, desc=f"Pexels:{query}") as pbar:
        while len(saved) < max_items:
            params = {"query": query, "per_page": per_page, "page": page}
            r = session.get(PEXELS_API, headers=headers, params=params, timeout=timeout)
            if r.status_code == 429:
                # Respect Retry-After if present
                wait = float(r.headers.get("Retry-After", 2))
                time.sleep(wait)
                continue
            r.raise_for_status()
            data = r.json()
            photos = data.get("photos", [])
            if not photos:
                break
            for ph in photos:
                if len(saved) >= max_items:
                    break
                url = ph.get("src", {}).get("original") or ph.get("url")
                if not url:
                    continue
                # Download original
                fname = url.split("?")[0].split("/")[-1]
                raw_path = out_dir / f"orig_{fname}"
                if not raw_path.exists():
                    rr = session.get(url, headers=headers, timeout=timeout)
                    if rr.status_code != 200:
                        continue
                    raw_path.write_bytes(rr.content)
                # Hash & dedup
                h = sha256_file(raw_path)
                if h in seen_hashes:
                    continue
                seen_hashes.add(h)
                # Normalize
                norm_path = out_dir / f"{h}.png"
                dims = normalize_to_png(raw_path, norm_path)
                meta = {
                    "id": ph.get("id"),
                    "query": query,
                    "source": "pexels",
                    "original_url": url,
                    "path": str(norm_path),
                    "sha256": h,
                    "width": dims["width"],
                    "height": dims["height"],
                    "license": "pexels-standard",
                    "photographer": ph.get("photographer"),
                }
                saved.append(meta)
                pbar.update(1)
            page += 1
            time.sleep(0.5)

    # Persist index
    meta_path.write_text(json.dumps(saved, indent=2))
    return saved
