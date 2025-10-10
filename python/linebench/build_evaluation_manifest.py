import argparse
import json
import os
from pathlib import Path

"""
Build a LineBench evaluation manifest JSON from existing results.

Heuristics:
- Looks under --results (default: results/run_smoke) for a single image to preview and any per-model JSON outputs.
- Writes the manifest to --out (default: apps/viewer-lite/sample.json) and also mirrors to apps/viewer-next/public/evaluation.json if present.

Expected per-image layout (best effort):
results/run_smoke/<dataset>/<image_stem>/
  - base.(png|jpg|jpeg)
  - <model>.json   # Optional: detections with lines/junctions

If detection JSON is unknown, overlays remain empty; scores can be enriched later.
"""


def guess_image_file(folder: Path) -> Path | None:
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        p = folder / f"base{ext}"
        if p.exists():
            return p
    # Fallback: any image in the folder
    for p in folder.iterdir():
        if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
            return p
    return None


def load_overlays(model_json: Path):
    try:
        obj = json.loads(model_json.read_text())
    except Exception:
        return {"lines": [], "junctions": []}
    # Best-effort adapters for common shapes; adjust as needed when formats are known
    lines = []
    juncs = []
    if isinstance(obj, dict):
        # e.g., obj.get("lines") as list of dicts or arrays
        if isinstance(obj.get("lines"), list):
            for ln in obj["lines"]:
                if isinstance(ln, dict):
                    x1, y1, x2, y2 = ln.get("x1"), ln.get("y1"), ln.get("x2"), ln.get("y2")
                    if all(isinstance(v, (int, float)) for v in (x1, y1, x2, y2)):
                        lines.append([x1, y1, x2, y2])
                elif isinstance(ln, (list, tuple)) and len(ln) >= 4:
                    lines.append([float(ln[0]), float(ln[1]), float(ln[2]), float(ln[3])])
        if isinstance(obj.get("junctions"), list):
            for j in obj["junctions"]:
                if isinstance(j, dict) and isinstance(j.get("x"), (int, float)) and isinstance(j.get("y"), (int, float)):
                    juncs.append({"x": float(j["x"]), "y": float(j["y"])})
    return {"lines": lines, "junctions": juncs}


def build_manifest(results_dir: Path) -> dict:
    # Find first leaf folder that contains an image
    for root, dirs, files in os.walk(results_dir):
        folder = Path(root)
        img = None
        for f in files:
            if Path(f).suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
                img = folder / f
                break
        if img:
            # Collect model JSONs in this folder
            model_entries = []
            for f in files:
                if f.endswith('.json'):
                    model_name = Path(f).stem
                    overlays = load_overlays(folder / f)
                    model_entries.append({
                        "name": model_name,
                        "active": False,
                        "metrics": {},
                        "overlays": overlays,
                    })
            if model_entries:
                model_entries[0]["active"] = True
            return {
                "image": {"url": img.as_posix()},
                "models": model_entries or [{"name": "unknown", "active": True, "metrics": {}, "overlays": {"lines": [], "junctions": []}}],
                "vlm": {"summary": "", "details": []},
            }
    raise FileNotFoundError(f"No images found under {results_dir}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results/run_smoke", help="Path to results directory")
    ap.add_argument("--out", default="apps/viewer-lite/sample.json", help="Output manifest JSON path")
    args = ap.parse_args()

    results_dir = Path(args.results)
    manifest = build_manifest(results_dir)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(manifest, indent=2))

    # Mirror to next viewer if present
    next_out = Path("apps/viewer/public/evaluation.json")
    if next_out.parent.exists():
        next_out.write_text(json.dumps(manifest, indent=2))

    print(f"Wrote {out_path}")
    if next_out.parent.exists():
        print(f"Wrote {next_out}")


if __name__ == "__main__":
    main()