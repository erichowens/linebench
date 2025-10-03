import cv2
import numpy as np
from ..schemas import Detections, ImageSize, Line, Junction, ModelMeta
from .base import Detector

class LSDDetector(Detector):
    """Classical LSD using OpenCV's ximgproc or fallback to fastLineDetector if available.
    Produces line segments but no explicit junctions.
    """

    def __init__(self) -> None:
        self._name = "LSD (OpenCV)"

    def load(self, **kwargs):
        pass

    def detect(self, image_path: str) -> Detections:
        img = cv2.imread(image_path)
        if img is None:
            raise FileNotFoundError(image_path)
        h, w = img.shape[:2]
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        # Try ximgproc LSD
        lines_out = []
        lsd = None
        try:
            lsd = cv2.ximgproc.createFastLineDetector()
        except Exception:
            lsd = None
        if lsd is not None:
            lines = lsd.detect(gray)
            if lines is not None:
                for l in lines:
                    x1, y1, x2, y2 = l[0]
                    lines_out.append(Line(float(x1), float(y1), float(x2), float(y2), None))
        else:
            # Fallback: probabilistic Hough as a very rough baseline
            edges = cv2.Canny(gray, 50, 150, apertureSize=3)
            hlines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=50, minLineLength=30, maxLineGap=5)
            if hlines is not None:
                for x1, y1, x2, y2 in hlines[:, 0, :]:
                    lines_out.append(Line(float(x1), float(y1), float(x2), float(y2), None))

        return Detections(
            image_size=ImageSize(width=w, height=h),
            lines=lines_out,
            junctions=[],
            model=ModelMeta(name=self._name),
            thresholds=None,
        )

    def metadata(self) -> dict:
        return {"name": self._name}
