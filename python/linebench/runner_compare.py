#!/usr/bin/env python3
"""Run multiple detectors and create comparative visualizations."""

import argparse
import json
from pathlib import Path
from typing import List, Dict
import time

from linebench.detectors.lsd import LSDDetector
from linebench.detectors.sold2 import SOLD2Detector
from linebench.visualize import draw_overlay
from linebench.schemas import Detections


DETECTORS = {
    "lsd": LSDDetector,
    "sold2": SOLD2Detector,
}


def run_detector_on_image(detector, image_path: str, output_dir: Path) -> Dict:
    """Run a single detector on an image and save results."""
    start = time.time()
    detections = detector.detect(image_path)
    elapsed = time.time() - start
    
    stem = Path(image_path).stem
    detector_name = detector.metadata()["name"].lower().replace(" ", "_")
    
    # Save detection JSON
    det_path = output_dir / f"{stem}_{detector_name}.json"
    det_path.write_text(json.dumps({
        "image": image_path,
        "detector": detector_name,
        "elapsed_sec": elapsed,
        "detections": {
            "image_size": {"width": detections.image_size.width, "height": detections.image_size.height},
            "lines": [{"x1": l.x1, "y1": l.y1, "x2": l.x2, "y2": l.y2, "score": l.score} for l in detections.lines],
            "junctions": [{"x": j.x, "y": j.y, "type": j.type, "score": j.score} for j in detections.junctions],
            "model": detections.model.__dict__,
        }
    }, indent=2))
    
    # Save overlay
    overlay_path = output_dir / f"{stem}_{detector_name}_overlay.png"
    draw_overlay(image_path, detections, str(overlay_path))
    
    return {
        "detector": detector_name,
        "image": image_path,
        "num_lines": len(detections.lines),
        "num_junctions": len(detections.junctions),
        "elapsed_sec": elapsed,
        "overlay": str(overlay_path.name),
    }


def main():
    parser = argparse.ArgumentParser(description="Compare multiple line detectors")
    parser.add_argument("--detectors", default="lsd,sold2", help="Comma-separated detector names")
    parser.add_argument("--images", required=True, help="Comma-separated image paths or dataset index.json")
    parser.add_argument("--limit", type=int, default=5, help="Max images to process")
    parser.add_argument("--out", default="results/compare", help="Output directory")
    args = parser.parse_args()
    
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    
    # Parse detector list
    detector_names = args.detectors.split(",")
    detectors = {}
    for name in detector_names:
        if name in DETECTORS:
            det = DETECTORS[name]()
            det.load()
            detectors[name] = det
            print(f"Loaded: {name}")
    
    # Parse image list
    images = []
    if args.images.endswith(".json"):
        # Load from index
        index = json.loads(Path(args.images).read_text())
        for item in index[:args.limit]:
            images.append(item["path"])
    else:
        # Direct paths
        images = args.images.split(",")[:args.limit]
    
    # Run all detector-image combinations
    results = []
    for img_path in images:
        print(f"\nProcessing: {Path(img_path).name}")
        for name, detector in detectors.items():
            print(f"  Running {name}...")
            result = run_detector_on_image(detector, img_path, out_dir)
            results.append(result)
    
    # Save comparison manifest
    manifest_path = out_dir / "comparison.json"
    manifest_path.write_text(json.dumps(results, indent=2))
    
    # Generate comparison HTML
    html = generate_comparison_html(results, detector_names)
    (out_dir / "compare.html").write_text(html)
    
    print(f"\nComparison complete. Results in: {out_dir}")
    print(f"View at: {out_dir}/compare.html")


def generate_comparison_html(results: List[Dict], detector_names: List[str]) -> str:
    """Generate an HTML page showing side-by-side comparisons."""
    # Group by image
    by_image = {}
    for r in results:
        img = Path(r["image"]).name
        if img not in by_image:
            by_image[img] = {}
        by_image[img][r["detector"]] = r
    
    rows_html = ""
    for img_name, detectors in by_image.items():
        row = f'<div class="comparison-row"><h3>{img_name}</h3><div class="detector-grid">'
        for det_name in detector_names:
            if det_name in detectors:
                d = detectors[det_name]
                row += f'''
                <div class="detector-result">
                    <img src="{d['overlay']}" />
                    <div class="stats">
                        <strong>{det_name.upper()}</strong><br/>
                        Lines: {d['num_lines']}<br/>
                        Junctions: {d['num_junctions']}<br/>
                        Time: {d['elapsed_sec']:.3f}s
                    </div>
                </div>
                '''
        row += "</div></div>"
        rows_html += row
    
    return f'''
<!doctype html>
<html>
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>LineBench Detector Comparison</title>
    <style>
        body {{ font-family: ui-sans-serif, system-ui; background: #0b0f14; color: #e6f0ff; margin: 0; }}
        header {{ position: sticky; top: 0; backdrop-filter: blur(12px); background: rgba(20, 28, 38, 0.8); padding: 16px; border-bottom: 1px solid rgba(255,255,255,0.1); }}
        h1 {{ margin: 0; font-size: 1.5rem; }}
        .comparison-row {{ margin: 20px; }}
        .comparison-row h3 {{ color: #00ff88; margin-bottom: 10px; }}
        .detector-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(400px, 1fr)); gap: 20px; }}
        .detector-result {{ background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.1); border-radius: 8px; overflow: hidden; }}
        .detector-result img {{ width: 100%; display: block; }}
        .stats {{ padding: 10px; font-size: 0.9rem; background: rgba(0,0,0,0.3); }}
        .stats strong {{ color: #00ff88; }}
    </style>
</head>
<body>
    <header>
        <h1>LineBench Detector Comparison</h1>
        <p style="margin: 5px 0 0 0; opacity: 0.8;">Comparing: {', '.join(detector_names)}</p>
    </header>
    {rows_html}
</body>
</html>
    '''


if __name__ == "__main__":
    main()