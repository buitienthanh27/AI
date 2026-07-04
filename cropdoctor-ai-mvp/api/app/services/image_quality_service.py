import cv2
import numpy as np
from PIL import Image


def check_image_quality(image: Image.Image):
    arr = np.array(image.convert("RGB"))
    gray = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)

    blur_score = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    brightness = float(np.mean(gray))
    h, w = gray.shape

    score = 1.0
    messages = []

    if blur_score < 50:
        score -= 0.35
        messages.append("Ảnh hơi mờ, nên chụp lại gần và rõ hơn.")

    if brightness < 45:
        score -= 0.25
        messages.append("Ảnh thiếu sáng.")
    elif brightness > 220:
        score -= 0.25
        messages.append("Ảnh quá sáng/cháy sáng.")

    if min(h, w) < 224:
        score -= 0.2
        messages.append("Độ phân giải thấp.")

    score = max(0.0, min(1.0, score))
    status = "good" if score >= 0.7 else "warning" if score >= 0.45 else "bad"

    return {
        "score": round(score, 2),
        "status": status,
        "message": " ".join(messages) if messages else "Ảnh đạt yêu cầu để phân tích.",
    }
