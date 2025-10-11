#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

from linebench.detectors.lsd import LSDDetector
from linebench.visualize import draw_overlay


def iter_index(index_path: Path, limit: int):
    items = json.loads(index_path.read_text())
    for i, m in enumerate(items[:limit]):
        yield m["path"], m


def main():
    parser = argparse.ArgumentParser(description="Run a small sample with LSD baseline and render overlays")
    parser.add_argument("--wedding-index", default=str(Path.home()/"datasets/wedding/index.json"))
    parser.add_argument("--pexels-arch-index", default=str(Path.home()/"datasets/pexels/architecture/index.json"))
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--out", default=str(Path("results/run_smoke").absolute()))
    args = parser.parse_args()

    out_root = Path(args.out)

    det = LSDDetector()
    det.load()

    # Wedding
    w_index = Path(args.wedding_index)
    if w_index.exists():
        for img_path, meta in iter_index(w_index, args.limit):
            # Time detect
            import time
            t0 = time.perf_counter()
            res = det.detect(img_path)
            dt = time.perf_counter() - t0
            # Basic metrics
            lines_count = len(res.lines)
            junctions_count = len(res.junctions)
            avg_line_score = sum((l.score or 0.0) for l in res.lines) / lines_count if lines_count else 0.0
            # Save detections
            out_dir = out_root / "wedding"
            out_dir.mkdir(parents=True, exist_ok=True)
            stem = Path(img_path).stem
            (out_dir / f"{stem}.json").write_text(json.dumps({
                "image": img_path,
                "metrics": {
                    "time_s": round(dt, 4),
                    "lines_count": lines_count,
                    "junctions_count": junctions_count,
                    "avg_line_score": round(avg_line_score, 4),
                },
                "detections": {
                    "image_size": {"width": res.image_size.width, "height": res.image_size.height},
                    "lines": [{"x1": l.x1, "y1": l.y1, "x2": l.x2, "y2": l.y2, "score": l.score} for l in res.lines],
                    "junctions": [{"x": j.x, "y": j.y, "type": j.type, "score": j.score} for j in res.junctions],
                    "model": res.model.__dict__,
                }
            }, indent=2))
            # Overlay
            draw_overlay(img_path, res, str(out_dir / f"{stem}_overlay.png"))

    # Pexels architecture
    p_index = Path(args.pexels_arch_index)
    if p_index.exists():
        for img_path, meta in iter_index(p_index, args.limit):
            import time
            t0 = time.perf_counter()
            res = det.detect(img_path)
            dt = time.perf_counter() - t0
            lines_count = len(res.lines)
            junctions_count = len(res.junctions)
            avg_line_score = sum((l.score or 0.0) for l in res.lines) / lines_count if lines_count else 0.0
            out_dir = out_root / "pexels_architecture"
            out_dir.mkdir(parents=True, exist_ok=True)
            stem = Path(img_path).stem
            (out_dir / f"{stem}.json").write_text(json.dumps({
                "image": img_path,
                "metrics": {
                    "time_s": round(dt, 4),
                    "lines_count": lines_count,
                    "junctions_count": junctions_count,
                    "avg_line_score": round(avg_line_score, 4),
                },
                "detections": {
                    "image_size": {"width": res.image_size.width, "height": res.image_size.height},
                    "lines": [{"x1": l.x1, "y1": l.y1, "x2": l.x2, "y2": l.y2, "score": l.score} for l in res.lines],
                    "junctions": [{"x": j.x, "y": j.y, "type": j.type, "score": j.score} for j in res.junctions],
                    "model": res.model.__dict__,
                }
            }, indent=2))
            draw_overlay(img_path, res, str(out_dir / f"{stem}_overlay.png"))

    print(f"Done. Artifacts under: {out_root}")


if __name__ == "__main__":
    main()
