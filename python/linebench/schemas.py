from dataclasses import dataclass
from typing import List, Optional, Literal, Tuple

JunctionType = Literal["L", "T", "X"]

@dataclass
class Line:
    x1: float
    y1: float
    x2: float
    y2: float
    score: Optional[float] = None

@dataclass
class Junction:
    x: float
    y: float
    type: Optional[JunctionType] = None
    score: Optional[float] = None

@dataclass
class ImageSize:
    width: int
    height: int

@dataclass
class ModelMeta:
    name: str
    version: Optional[str] = None
    repo: Optional[str] = None
    commit: Optional[str] = None
    license: Optional[str] = None

@dataclass
class Detections:
    image_size: ImageSize
    lines: List[Line]
    junctions: List[Junction]
    model: ModelMeta
    thresholds: Optional[dict] = None

BBox = Tuple[int, int, int, int]
