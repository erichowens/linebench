#!/usr/bin/env python3
import argparse
import json
import os
import shutil
from pathlib import Path
from typing import Dict, Any

from .build_evaluation_manifest import load_overlays_and_metrics

"""
Build a dataset-level manifest and per-image evaluation JSON files for the Next.js viewer.

Outputs:
- apps/viewer/public/dataset.json  # Array of image entries
- apps/viewer/public/evaluations/<id>.json  # Per-image evaluation JSON
- apps/viewer/public/assets/<filename>     # Copied base images

Assumptions:
- Input results_dir contains per-image *.json created by runner_smoke.py
- Each JSON: { image, metrics, detections: { lines, junctions, model { name } } }
"""

def normalize_id(path: Path) -> str:
    # Create a stable id from relative path without special chars
    s = path.stem
    return s.replace(" ", "_").replace("/", "_")


def find_images(results_dir: Path):
    for root, _, files in os.walk(results_dir):
        folder = Path(root)
        for f in files:
            if f.endswith('.json'):
                yield folder / f


def build_eval_from_detection(pjson: Path) -> Dict[str, Any]:
    try:
        obj = json.loads(pjson.read_text())
    except Exception:
        obj = {}
    image_url = obj.get("image")
    model_name = None
    if isinstance(obj.get("detections"), dict):
        model_name = (obj["detections"].get("model") or {}).get("name")
    overlays, metrics = load_overlays_and_metrics(pjson)
    # Map metrics to evaluation schema
    eval_metrics = {
        "time_s": metrics.get("time_s"),
        "lines_count": metrics.get("lines_count"),
        "junctions_count": metrics.get("junctions_count"),
        "avg_line_score": metrics.get("avg_line_score"),
        "sum_line_length": metrics.get("sum_line_length"),
        "avg_line_length": metrics.get("avg_line_length"),
    }
    return {
        "image": {"url": image_url},
        "models": [{
            "name": model_name or pjson.stem,
            "active": True,
            "metrics": {k: v for k, v in eval_metrics.items() if v is not None},
            "overlays": overlays,
        }],
        "vlm": {"summary": "", "details": []}
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results/run_smoke", help="Path to results directory")
    ap.add_argument("--out", default="apps/viewer/public", help="Viewer public dir")
    args = ap.parse_args()

    results_dir = Path(args.results)
    public_dir = Path(args.out)
    eval_dir = public_dir / "evaluations"
    assets_dir = public_dir / "assets"
    public_dir.mkdir(parents=True, exist_ok=True)
    eval_dir.mkdir(parents=True, exist_ok=True)
    assets_dir.mkdir(parents=True, exist_ok=True)

    dataset_entries = []
    for pjson in find_images(results_dir):
        ev = build_eval_from_detection(pjson)
        # Copy image into assets and rewrite URL
        img_src = ev["image"].get("url")
        new_url = None
        if img_src:
            src = Path(img_src)
            if src.exists():
                dst = assets_dir / src.name
                try:
                    shutil.copyfile(src, dst)
                    new_url = f"/assets/{src.name}"
                except Exception:
                    new_url = img_src
            else:
                new_url = img_src
        ev["image"]["url"] = new_url or ev["image"].get("url")
        # Write per-image eval
        eid = normalize_id(pjson)
        (eval_dir / f"{eid}.json").write_text(json.dumps(ev, indent=2))
        # Dataset entry
        dataset_entries.append({
            "id": eid,
            "image": ev["image"]["url"],
            "model": ev["models"][0]["name"],
            "metrics": ev["models"][0].get("metrics", {}),
            "path": f"/evaluations/{eid}.json",
        })

    # Sort by time_s if present
    def sort_key(x):
        t = x.get("metrics", {}).get("time_s")
        return (t is None, t)

    dataset_entries.sort(key=sort_key)
    (public_dir / "dataset.json").write_text(json.dumps(dataset_entries, indent=2))
    print(f"Wrote {public_dir/'dataset.json'} with {len(dataset_entries)} items")


if __name__ == "__main__":
    main()