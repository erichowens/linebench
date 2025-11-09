import argparse
import json
import os
from pathlib import Path
from typing import Optional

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


def load_overlays_and_metrics(model_json: Path):
    try:
        obj = json.loads(model_json.read_text())
    except Exception:
        return {"lines": [], "junctions": []}, {}
    # Best-effort adapters for common shapes; adjust as needed when formats are known
    lines = []
    juncs = []
    metrics = {}
    if isinstance(obj, dict):
        # New runner_smoke output
        if isinstance(obj.get("detections"), dict):
            det = obj["detections"]
            if isinstance(det.get("lines"), list):
                for ln in det["lines"]:
                    if isinstance(ln, dict):
                        x1, y1, x2, y2 = ln.get("x1"), ln.get("y1"), ln.get("x2"), ln.get("y2")
                        if all(isinstance(v, (int, float)) for v in (x1, y1, x2, y2)):
                            lines.append([x1, y1, x2, y2])
                    elif isinstance(ln, (list, tuple)) and len(ln) >= 4:
                        lines.append([float(ln[0]), float(ln[1]), float(ln[2]), float(ln[3])])
            if isinstance(det.get("junctions"), list):
                for j in det["junctions"]:
                    if isinstance(j, dict) and isinstance(j.get("x"), (int, float)) and isinstance(j.get("y"), (int, float)):
                        juncs.append({"x": float(j["x"]), "y": float(j["y"])})
        # Legacy/other shapes fallback
        elif isinstance(obj.get("lines"), list):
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
        # Pull metrics if present at top-level
        if isinstance(obj.get("metrics"), dict):
            metrics = obj["metrics"]
    return {"lines": lines, "junctions": juncs}, metrics


def find_overlay_images(folder: Path) -> dict[str, Path]:
    """Find overlay images in a folder."""
    overlays = {}
    for p in folder.iterdir():
        if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
            if "overlay" in p.name.lower():
                # Extract model name from filename
                model_name = p.stem.replace("_overlay", "").replace("-overlay", "")
                overlays[model_name] = p
    return overlays


def run_vlm_judge(
    base_image: Path, folder: Path, model_metrics: dict[str, dict], provider: str = "anthropic"
) -> Optional[dict]:
    """Run VLM judge if configured."""
    try:
        from linebench.vlm_judge import VLMJudge

        # Check if API key is available
        import os

        if provider == "anthropic" and not os.getenv("ANTHROPIC_API_KEY"):
            return None
        if provider == "openai" and not os.getenv("OPENAI_API_KEY"):
            return None

        # Find overlay images
        overlay_images = find_overlay_images(folder)
        if not overlay_images:
            return None

        # Initialize judge
        judge = VLMJudge(provider=provider)

        # Run judgment
        judgment = judge.judge(base_image, overlay_images, model_metrics)

        # Convert to manifest format
        return judge.to_manifest_format(judgment)
    except Exception as e:
        print(f"Warning: VLM judge failed: {e}")
        return None


def build_manifest(results_dir: Path, enable_vlm: bool = False, vlm_provider: str = "anthropic") -> dict:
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
            model_metrics = {}
            for f in files:
                if f.endswith('.json') and 'vlm_judgment' not in f:
                    pjson = folder / f
                    try:
                        obj = json.loads(pjson.read_text())
                    except Exception:
                        obj = None
                    model_name = None
                    if isinstance(obj, dict) and isinstance(obj.get("detections"), dict):
                        model_name = (obj["detections"].get("model") or {}).get("name")
                    model_name = model_name or Path(f).stem
                    overlays, metrics = load_overlays_and_metrics(pjson)
                    # Map metrics to evaluation.metrics fields
                    eval_metrics = {
                        "time_s": metrics.get("time_s"),
                        "lines_count": metrics.get("lines_count"),
                        "junctions_count": metrics.get("junctions_count"),
                        "avg_line_score": metrics.get("avg_line_score"),
                    }
                    model_entries.append({
                        "name": model_name,
                        "active": False,
                        "metrics": {k: v for k, v in eval_metrics.items() if v is not None},
                        "overlays": overlays,
                    })
                    model_metrics[model_name] = metrics
            if model_entries:
                model_entries[0]["active"] = True

            # Run VLM judge if enabled
            vlm_data = {"summary": "", "details": []}
            if enable_vlm:
                vlm_result = run_vlm_judge(img, folder, model_metrics, vlm_provider)
                if vlm_result:
                    vlm_data = vlm_result
                    print(f"VLM judgment completed: {vlm_result.get('summary', '')[:80]}...")

            return {
                "image": {"url": img.as_posix()},
                "models": model_entries or [{"name": "unknown", "active": True, "metrics": {}, "overlays": {"lines": [], "junctions": []}}],
                "vlm": vlm_data,
            }
    raise FileNotFoundError(f"No images found under {results_dir}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results/run_smoke", help="Path to results directory")
    ap.add_argument("--out", default="apps/viewer-lite/sample.json", help="Output manifest JSON path")
    ap.add_argument("--vlm", action="store_true", help="Enable VLM judge (requires API key)")
    ap.add_argument("--vlm-provider", choices=["anthropic", "openai"], default="anthropic", help="VLM provider")
    args = ap.parse_args()

    results_dir = Path(args.results)
    manifest = build_manifest(results_dir, enable_vlm=args.vlm, vlm_provider=args.vlm_provider)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(manifest, indent=2))

    # Mirror to Next viewer if present: also copy image into /public/assets and rewrite URL
    next_out = Path("apps/viewer/public/evaluation.json")
    if next_out.parent.exists():
        try:
            img_src = Path(manifest["image"]["url"]) if manifest["image"]["url"] else None
        except Exception:
            img_src = None
        next_manifest = json.loads(json.dumps(manifest))
        assets_dir = next_out.parent / "assets"
        assets_dir.mkdir(parents=True, exist_ok=True)
        if img_src and img_src.exists():
            dst = assets_dir / img_src.name
            try:
                import shutil
                shutil.copyfile(img_src, dst)
                next_manifest["image"]["url"] = f"/assets/{img_src.name}"
            except Exception:
                pass
        next_out.write_text(json.dumps(next_manifest, indent=2))

    print(f"Wrote {out_path}")
    if next_out.parent.exists():
        print(f"Wrote {next_out}")


if __name__ == "__main__":
    main()