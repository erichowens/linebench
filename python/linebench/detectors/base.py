from abc import ABC, abstractmethod
from typing import Any
from ..schemas import Detections

class Detector(ABC):
    """Abstract detector interface."""

    @abstractmethod
    def load(self, **kwargs: Any) -> None:
        """Load weights/config onto device."""
        ...

    @abstractmethod
    def detect(self, image_path: str) -> Detections:
        """Run inference on an image path and return normalized detections."""
        ...

    @abstractmethod
    def metadata(self) -> dict:
        """Return model metadata (name, version, repo, commit, license)."""
        ...
