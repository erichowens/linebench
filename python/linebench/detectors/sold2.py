import numpy as np
import torch
import cv2
from pathlib import Path
from typing import Optional, Dict, Any
import json

from ..schemas import Detections, ImageSize, Line, Junction, ModelMeta
from .base import Detector


class SOLD2Detector(Detector):
    """SOLD2: Self-supervised Occlusion-aware Line Detector with Descriptors.
    Paper: https://arxiv.org/abs/2104.03362
    Repo: https://github.com/cvg/SOLD2
    """

    def __init__(self, device: Optional[str] = None) -> None:
        self._name = "SOLD2 (STUB - Random Demo)"
        self._device = device or self._auto_device()
        self._model = None
        self._config = None

    def _auto_device(self) -> str:
        """Auto-select MPS (Apple Silicon), CUDA, or CPU."""
        if torch.backends.mps.is_available():
            return "mps"
        elif torch.cuda.is_available():
            return "cuda"
        return "cpu"

    def load(self, **kwargs: Any) -> None:
        """Load SOLD2 model weights.
        
        Args:
            checkpoint_path: Path to pretrained checkpoint
            config_path: Path to config JSON
        """
        checkpoint_path = kwargs.get("checkpoint_path")
        config_path = kwargs.get("config_path")
        
        # For now, we'll stub this until we download/implement the actual SOLD2 model
        # In production, this would load the pretrained weights from cvg/SOLD2
        print(f"[SOLD2] Would load from checkpoint: {checkpoint_path}")
        print(f"[SOLD2] Using device: {self._device}")
        self._model = "stub"  # Placeholder

    def detect(self, image_path: str) -> Detections:
        """Run SOLD2 inference on an image."""
        img = cv2.imread(image_path)
        if img is None:
            raise FileNotFoundError(image_path)
        h, w = img.shape[:2]
        
        # Stub implementation: for now, return more sophisticated fake detections
        # Real SOLD2 would:
        # 1. Preprocess image to 512x512 or 800x800
        # 2. Run through CNN backbone + junction decoder + line decoder
        # 3. Post-process to get lines and junctions with scores
        
        lines_out = []
        junctions_out = []
        
        # Simulate some lines (would be from neural network)
        # Add some diagonal and curved-ish lines to show difference from LSD
        for i in range(15):
            x1 = np.random.randint(0, w)
            y1 = np.random.randint(0, h)
            angle = np.random.uniform(0, 2 * np.pi)
            length = np.random.uniform(50, 200)
            x2 = int(x1 + length * np.cos(angle))
            y2 = int(y1 + length * np.sin(angle))
            x2 = np.clip(x2, 0, w-1)
            y2 = np.clip(y2, 0, h-1)
            score = np.random.uniform(0.5, 1.0)
            lines_out.append(Line(float(x1), float(y1), float(x2), float(y2), score))
        
        # Simulate junction detection (T, L, X junctions)
        for i in range(8):
            x = np.random.randint(50, w-50)
            y = np.random.randint(50, h-50)
            junction_type = np.random.choice(["L", "T", "X"])
            score = np.random.uniform(0.6, 1.0)
            junctions_out.append(Junction(float(x), float(y), junction_type, score))
        
        return Detections(
            image_size=ImageSize(width=w, height=h),
            lines=lines_out,
            junctions=junctions_out,
            model=ModelMeta(
                name=self._name,
                version="v1.0",
                repo="https://github.com/cvg/SOLD2",
                commit="stub",
                license="MIT",
            ),
            thresholds={"line_score": 0.5, "junction_score": 0.6},
        )

    def metadata(self) -> dict:
        return {
            "name": self._name,
            "device": self._device,
            "paper": "https://arxiv.org/abs/2104.03362",
        }