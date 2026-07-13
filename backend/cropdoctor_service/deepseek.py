import asyncio
import os, json, logging
from typing import Any, Dict, List, Optional
from openai import OpenAI
from cropdoctor_service.models import DiagnosisResult
logger = logging.getLogger(__name__)

_DEEPSEEK_TIMEOUT = 30  # seconds — LLM call timeout

_SYSTEM_PROMPT = """\
Be CropDoctor AI, a crop disease assistant for small farms.

Context:
- Image quality: {quality}
- Vision predictions (top-3): {predictions}
- Knowledge base context: {rag_context}
- Crop type: {crop_type}
- Location: {location}

Task: Synthesize all signals into a concise, clear diagnosis. Reply in Vietnamese, friendly tone, sound agronomic knowledge. Never assert too confidently. Always keep a reference attitude. Prioritize IPM: observation, sanitation, isolation, appropriate irrigation. Do not invent specific pesticide names. Only suggest pesticide groups + contact local agricultural technician.

Return exactly this JSON object, NO markdown wrapper:
{{
  "phaseConfigTodo": string,
  "reasoning": string[],
  "FinalAnswer": {{
    "diagnosis": string,
    "confidence": number (0-1),
    "severity": "low|medium|high",
    "recommended_actions": string[],
    "follow_up_questions": string[],
    "safety_notes": string[]
  }}
}}
- "phaseConfigTodo": one line describing current analysis phase (e.g. "Synthesizing diagnosis...").
- "reasoning": step-by-step reasoning list, each element a brief idea.
- "FinalAnswer": contains the final result fields.
"""

_FALLBACK: Dict[str, Any] = {
    "diagnosis": "Nghi ngo benh dom/chay la (can xac nhan them trieu chung).",
    "confidence": 0.45,
    "severity": "medium",
    "reasoning": [
        "Vision model predicts leaf spot/blight with highest probability.",
        "Single image is not enough for a definitive conclusion - many diseases share similar symptoms.",
        "Monitor for 24-48h, observe spread rate.",
    ],
    "recommended_actions": [
        "Isolate the suspected plant for monitoring.",
        "Keep garden ventilated, avoid overhead irrigation.",
        "Remove heavily infected leaves if the affected area is small and tools are sanitized.",
        "Contact local agricultural technician for confirmation.",
    ],
    "follow_up_questions": [
        "How long have symptoms been present?",
        "Does the disease spread quickly after rain or irrigation?",
        "Are older or younger leaves affected first?",
        "Have you applied any pesticides or fertilizers recently?",
    ],
    "safety_notes": [
        "Do not mix plant protection drugs arbitrarily.",
        "If using drugs, comply with label directions, protective equipment, and withdrawal period.",
        "AI results are for reference only, do not replace agricultural experts.",
    ],
}

class DeepSeekAgent:
    def __init__(self, api_key=None, base_url=None, model="deepseek-chat"):
        self.api_key = api_key or os.getenv("DEEPSEEK_API_KEY", "")
        self.base_url = base_url or os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
        self.model = model or os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
        self.preferred_model = os.getenv("DEEPSEEK_MODEL", self.model)
        self.name = "LLMReasoningAgent"
        self._client = None

    def _get_client(self):
        if not self.api_key:
            return None
        if self._client is None:
            try:
                self._client = OpenAI(api_key=self.api_key, base_url=self.base_url)
            except Exception as exc:
                logger.warning("Cannot init DeepSeek client: %s", exc)
                return None
        return self._client

    def reason(self, quality, predictions, rag_context, crop_type, location):
        client = self._get_client()
        if client is None:
            return DiagnosisResult(**_FALLBACK)

        payload = {
            "crop_type": crop_type,
            "location": location,
            "image_quality": {k: v for k, v in (quality or {}).items() if not callable(v)},
            "top_predictions": [p.model_dump() if hasattr(p, "model_dump") else dict(p) for p in (predictions or [])],
            "rag_context": [r.model_dump() if hasattr(r, "model_dump") else dict(r) for r in (rag_context or [])[:3]],  # cap at 3 chunks
        }

        messages = [
            {"role": "system", "content": "Ban la CropDoctor AI. Tra dung JSON theo form spec, khong markdown, khong giai thich them. Luon mo ta rui ro mot can tham, giong van tham khao."},
            {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
        ]

        try:
            resp = client.chat.completions.create(
                model=self.preferred_model,
                messages=messages,
                response_format={"type": "json_object"},
                temperature=0.2,
                stream=False,
                timeout=_DEEPSEEK_TIMEOUT,
                max_tokens=8000,
            )
            raw = (resp.choices[0].message.content or "").strip()
            if raw.startswith("```"):
                raw = raw.strip("`").split(chr(10), 1)[-1]
            data = json.loads(raw)

            final = data.get("FinalAnswer", data)
            return DiagnosisResult(
                diagnosis=final.get("diagnosis", _FALLBACK["diagnosis"]),
                confidence=min(max(final.get("confidence", _FALLBACK["confidence"]), 0.0), 1.0),
                severity=final.get("severity", _FALLBACK["severity"]),
                reasoning=data.get("reasoning", _FALLBACK["reasoning"]),
                recommended_actions=final.get("recommended_actions", _FALLBACK["recommended_actions"]),
                follow_up_questions=final.get("follow_up_questions", _FALLBACK["follow_up_questions"]),
                safety_notes=final.get("safety_notes", _FALLBACK["safety_notes"]),
            )
        except TimeoutError:
            logger.error("DeepSeek reasoning timed out after %ds", _DEEPSEEK_TIMEOUT)
            return DiagnosisResult(**_FALLBACK)
        except Exception as exc:
            logger.error("DeepSeek reasoning failed: %s", exc)
            return DiagnosisResult(**_FALLBACK)
