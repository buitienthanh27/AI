"""Layer 2: Vision Agent using HuggingFace transformers."""
from __future__ import annotations

import logging
import threading
from typing import List

import torch
from PIL import Image
from transformers import AutoImageProcessor, AutoModelForImageClassification

from cropdoctor_service.models import PredictionItem

logger = logging.getLogger(__name__)

_LOCK = threading.Lock()
_MODEL_CACHE: dict[str, AutoModelForImageClassification] = {}
_PROCESSOR_CACHE: dict[str, AutoImageProcessor] = {}


class VisionAgent:
    def __init__(self, model_id: str = "mesabo/agri-plant-disease-resnet50") -> None:
        self.model_id = model_id
        self.name = "VisionAgent"
        self._loaded = False

    def _load(self) -> None:
        if self._loaded:
            return
        with _LOCK:
            if self._loaded:
                return
            try:
                logger.info("Loading vision model: %s", self.model_id)
                processor = AutoImageProcessor.from_pretrained(self.model_id)
                model = AutoModelForImageClassification.from_pretrained(self.model_id)
                model.eval()
                _PROCESSOR_CACHE[self.model_id] = processor
                _MODEL_CACHE[self.model_id] = model
                self._loaded = True
                logger.info("Vision model loaded.")
            except Exception as exc:
                logger.warning("Failed to load vision model: %s", exc)
                self._loaded = False

    def predict(self, image: Image.Image, top_k: int = 3) -> List[PredictionItem]:
        with _LOCK:
            if not self._loaded:
                self._load()
        if not self._loaded:
            logger.warning("Vision model not available - returning empty predictions.")
            return []
        processor = _PROCESSOR_CACHE[self.model_id]
        model = _MODEL_CACHE[self.model_id]
        image = image.convert("RGB")
        inputs = processor(images=image, return_tensors="pt")

        with torch.no_grad():
            outputs = model(**inputs)
        probs = torch.nn.functional.softmax(outputs.logits, dim=-1)[0]

        top = torch.topk(probs, k=min(top_k, max(1, len(probs))))
        results: List[PredictionItem] = []
        for rank, (score, idx) in enumerate(zip(top.values, top.indices), start=1):
            label = model.config.id2label.get(int(idx.item()), str(idx.item()))
            results.append(
                PredictionItem(
                    label=label,
                    confidence=round(float(score.item()), 4),
                    rank=rank,
                )
            )
        return results

    @classmethod
    def fallback_predictions(cls) -> List[PredictionItem]:
        return [
            PredictionItem(label="Tomato___Early_blight", confidence=0.82, rank=1),
            PredictionItem(label="Tomato___Late_blight", confidence=0.11, rank=2),
            PredictionItem(label="Tomato___healthy", confidence=0.07, rank=3),
        ]
