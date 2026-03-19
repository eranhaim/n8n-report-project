from __future__ import annotations

import logging

from transformers import pipeline

from .models import (
    Classification,
    Entity,
    TextClassifyRequest,
    TextClassifyResponse,
    TextExtractRequest,
    TextExtractResponse,
)

logger = logging.getLogger(__name__)

_classifier = None
_ner = None

CLASSIFY_MODEL = "distilbert-base-uncased-finetuned-sst-2-english"
NER_MODEL = "dslim/bert-base-NER"


def _get_classifier():
    global _classifier
    if _classifier is None:
        logger.info("Loading text classifier: %s", CLASSIFY_MODEL)
        _classifier = pipeline("sentiment-analysis", model=CLASSIFY_MODEL, device=-1)
        logger.info("Text classifier loaded.")
    return _classifier


def _get_ner():
    global _ner
    if _ner is None:
        logger.info("Loading NER model: %s", NER_MODEL)
        _ner = pipeline("ner", model=NER_MODEL, aggregation_strategy="simple", device=-1)
        logger.info("NER model loaded.")
    return _ner


async def classify(req: TextClassifyRequest) -> TextClassifyResponse:
    clf = _get_classifier()
    result = clf(req.text, truncation=True, max_length=512)[0]

    return TextClassifyResponse(
        request_id=req.request_id,
        classification=Classification(
            label=result["label"].lower(),
            confidence=round(result["score"], 4),
        ),
        model=CLASSIFY_MODEL,
    )


async def extract(req: TextExtractRequest) -> TextExtractResponse:
    ner = _get_ner()
    results = ner(req.text)

    entities = [
        Entity(type=ent["entity_group"], value=ent["word"])
        for ent in results
    ]

    return TextExtractResponse(
        request_id=req.request_id,
        entities=entities,
        model=NER_MODEL,
    )
