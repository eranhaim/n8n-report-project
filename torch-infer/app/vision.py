from __future__ import annotations

import base64
import io
import logging

import httpx
import torch
from PIL import Image
from torchvision.models.detection import (
    fasterrcnn_mobilenet_v3_large_fpn,
    FasterRCNN_MobileNet_V3_Large_FPN_Weights,
)

from .models import (
    DetectedObject,
    ImageDetection,
    ImageRef,
    VisionRequest,
    VisionResponse,
)

logger = logging.getLogger(__name__)

COCO_LABELS = FasterRCNN_MobileNet_V3_Large_FPN_Weights.DEFAULT.meta["categories"]

_model = None


def _get_model():
    global _model
    if _model is None:
        logger.info("Loading Faster R-CNN MobileNet V3 model...")
        weights = FasterRCNN_MobileNet_V3_Large_FPN_Weights.DEFAULT
        _model = fasterrcnn_mobilenet_v3_large_fpn(weights=weights)
        _model.eval()
        logger.info("Vision model loaded.")
    return _model


def _get_transform():
    return FasterRCNN_MobileNet_V3_Large_FPN_Weights.DEFAULT.transforms()


async def _load_image(ref: ImageRef) -> Image.Image | None:
    try:
        if ref.base64:
            data = base64.b64decode(ref.base64)
            return Image.open(io.BytesIO(data)).convert("RGB")
        if ref.url:
            async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
                resp = await client.get(ref.url)
                resp.raise_for_status()
                return Image.open(io.BytesIO(resp.content)).convert("RGB")
    except Exception:
        logger.exception("Failed to load image: %s", ref)
    return None


SCORE_THRESHOLD = 0.5


async def detect(req: VisionRequest) -> VisionResponse:
    model = _get_model()
    transform = _get_transform()
    detections: list[ImageDetection] = []

    for idx, img_ref in enumerate(req.images):
        pil_img = await _load_image(img_ref)
        if pil_img is None:
            detections.append(ImageDetection(image_index=idx, objects=[]))
            continue

        tensor = transform(pil_img).unsqueeze(0)
        with torch.no_grad():
            outputs = model(tensor)[0]

        objects: list[DetectedObject] = []
        for label_id, score, box in zip(
            outputs["labels"], outputs["scores"], outputs["boxes"]
        ):
            if score.item() < SCORE_THRESHOLD:
                continue
            objects.append(
                DetectedObject(
                    label=COCO_LABELS[label_id.item()],
                    score=round(score.item(), 3),
                    box=[int(c) for c in box.tolist()],
                )
            )
        detections.append(ImageDetection(image_index=idx, objects=objects))

    return VisionResponse(
        request_id=req.request_id,
        detections=detections,
        model="fasterrcnn_mobilenet_v3_large_fpn",
    )
