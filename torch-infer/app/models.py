from __future__ import annotations
from pydantic import BaseModel, Field


class ImageRef(BaseModel):
    url: str | None = None
    base64: str | None = None


class VisionRequest(BaseModel):
    request_id: str
    images: list[ImageRef]


class DetectedObject(BaseModel):
    label: str
    score: float
    box: list[int]


class ImageDetection(BaseModel):
    image_index: int
    objects: list[DetectedObject]


class VisionResponse(BaseModel):
    request_id: str
    detections: list[ImageDetection]
    model: str
    notes: str = ""


class TextClassifyRequest(BaseModel):
    request_id: str
    text: str


class Classification(BaseModel):
    label: str
    confidence: float


class TextClassifyResponse(BaseModel):
    request_id: str
    classification: Classification
    model: str
    notes: str = ""


class TextExtractRequest(BaseModel):
    request_id: str
    text: str


class Entity(BaseModel):
    type: str
    value: str


class TextExtractResponse(BaseModel):
    request_id: str
    entities: list[Entity]
    model: str
