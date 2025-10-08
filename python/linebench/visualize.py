import json
from pathlib import Path
from typing import Tuple

import cv2
import numpy as np

from .schemas import Detections


def draw_overlay(image_path: str, det: Detections, out_path: str) -> None:
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(image_path)

    # Draw lines
    for l in det.lines:
        p1 = (int(round(l.x1)), int(round(l.y1)))
        p2 = (int(round(l.x2)), int(round(l.y2)))
        cv2.line(img, p1, p2, (0, 255, 0), 2)

    # Draw junctions if any
    for j in det.junctions:
        p = (int(round(j.x)), int(round(j.y)))
        cv2.circle(img, p, 3, (0, 0, 255), -1)

    # Legend
    legend = f"{det.model.name} | lines: {len(det.lines)} | junctions: {len(det.junctions)}"
    cv2.rectangle(img, (10, 10), (10 + 700, 40), (0, 0, 0), -1)
    cv2.putText(img, legend, (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 1)

    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(out_path, img)
