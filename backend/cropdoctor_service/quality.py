"""Layer 1: Image Quality Agent using OpenCV."""
from __future__ import annotations

import cv2
import numpy as np
from PIL import Image

from cropdoctor_service.models import QualityResult, ProcessedImage

_BLUR_THRESHOLD = 60.0
_BRIGHTNESS_MIN = 40.0
_BRIGHTNESS_MAX = 225.0
_RESIZE_MIN = 224


def to_cv2_array(image: Image.Image) -> np.ndarray:
    arr = np.array(image.convert("RGB"))
    return cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)


def as_rgb(image: Image.Image) -> np.ndarray:
    return np.array(image.convert("RGB"))


class QualityAgent:
    def __init__(self) -> None:
        self.name = "ImageQualityAgent"

    def check(self, image: Image.Image) -> tuple[QualityResult, ProcessedImage]:
        rgb = as_rgb(image)
        h, w, _ = rgb.shape

        # grayscale for blur and brightness
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        blur = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        brightness = float(np.mean(gray))

        score = 1.0
        messages: list[str] = []

        if blur < _BLUR_THRESHOLD:
            score -= 0.35
            messages.append("Ảnh hơi mờ, nên chụp lại gần và rõ hơn.")
        else:
            messages.append("Độ nét ảnh đạt yêu cầu.")

        if brightness < _BRIGHTNESS_MIN:
            score -= 0.25
            messages.append("Ảnh thiếu sáng.")
        elif brightness > _BRIGHTNESS_MAX:
            score -= 0.25
            messages.append("Ảnh quá sáng/cháy sáng.")
        else:
            messages.append("Độ sáng ảnh phù hợp.")

        if min(h, w) < _RESIZE_MIN:
            score -= 0.2
            messages.append("Độ phân giải hơi thấp, nên chụp gần hơn.")
        else:
            messages.append("Độ phân giải đủ phân tích.")

        score = max(0.0, min(1.0, score))
        status = "good" if score >= 0.7 else "warning" if score >= 0.45 else "bad"

        result = QualityResult(
            score=round(score, 2),
            status=status,
            message=" | ".join(messages),
            blur_score=round(blur, 2),
            brightness=round(brightness, 2),
            resolution_w=w,
            resolution_h=h,
        )
        processed = ProcessedImage(
            path="",
            width=w,
            height=h,
            format=image.format or "RGB",
        )
        return result, processed