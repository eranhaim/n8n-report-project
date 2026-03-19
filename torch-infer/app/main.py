import logging

from fastapi import FastAPI

from .models import (
    TextClassifyRequest,
    TextClassifyResponse,
    TextExtractRequest,
    TextExtractResponse,
    VisionRequest,
    VisionResponse,
)
from .vision import detect
from .text import classify, extract

logging.basicConfig(level=logging.INFO)

app = FastAPI(title="Torch-Infer API", version="1.0.0")


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/vision/detect", response_model=VisionResponse)
async def vision_detect(req: VisionRequest):
    return await detect(req)


@app.post("/text/classify", response_model=TextClassifyResponse)
async def text_classify(req: TextClassifyRequest):
    return await classify(req)


@app.post("/text/extract", response_model=TextExtractResponse)
async def text_extract(req: TextExtractRequest):
    return await extract(req)
