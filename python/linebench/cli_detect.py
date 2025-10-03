#!/usr/bin/env python3
import argparse
import json
import os
from pathlib import Path

from linebench.detectors.lsd import LSDDetector
from linebench.schemas import Detections


def to_json(d: Detections) -> dict:
    return {
        "image_size": {"width": d.image_size.width, "height": d.image_size.height},
        "lines": [
            {"x1": l.x1, "y1": l.y1, "x2": l.x2, "y2": l.y2, "score": l.score}
            for l in d.lines
        ],
        "junctions": [
            {"x": j.x, "y": j.y, "type": j.type, "score": j.score}
            for j in d.junctions
        ],
        "model": d.model.__dict__,
        "thresholds": d.thresholds,
    }


def main():
    parser = argparse.ArgumentParser(description="LineBench detect (baseline LSD)")
    parser.add_argument("image", help="Path to image file")
    parser.add_argument("--out", help="Output JSON path", default=None)
    args = parser.parse_args()

    det = LSDDetector()
    det.load()
    res = det.detect(args.image)

    out = to_json(res)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        with open(args.out, "w") as f:
            json.dump(out, f)
        print(f"Saved detections to {args.out}")
    else:
        print(json.dumps(out))


if __name__ == "__main__":
    main()
