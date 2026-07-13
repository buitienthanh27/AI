from __future__ import annotations

import logging
import os
import uuid
from io import BytesIO
from typing import Any, AsyncGenerator

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from PIL import Image as PILImage

logger = logging.getLogger(__name__)
router = APIRouter()

_MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
_ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp", "image/jpg"}
_PIPELINE_TIMEOUT = int(os.getenv("CROPDOCTOR_PIPELINE_TIMEOUT", "120"))


def _bind(pipeline):
    try:
        from rag.app_context import app_context as _ctx
        pipeline.bind_backend(
            embedding=getattr(_ctx, "embedding_provider", None),
            llm=getattr(_ctx, "llm_provider", None),
        )
    except ImportError:
        logger.info("RAG app_context not available — running without knowledge base.")
    try:
        from validation.engine import BusinessValidationPlatform
        pipeline.bind_validator(BusinessValidationPlatform())
    except ImportError:
        logger.info("Validation engine not available — skipping validation.")



# Backward-compat: accept both /analyze and /analyze/stream with same signature
@router.post("/analyze")
async def cropdoctor_analyze(
    file: UploadFile = File(...),
    crop_type: str = Form("tomato"),
    location: str = Form("Vietnam"),
):
    """Alias for /analyze/stream — same logic, forwards to stream pipeline."""
    return await cropdoctor_analyze_stream(file, crop_type, location)

@router.post("/analyze/stream")
async def cropdoctor_analyze_stream(
    file: UploadFile = File(...),
    crop_type: str = Form("tomato"),
    location: str = Form("Vietnam"),
):
    """SSE streaming — each pipeline layer streams results in real-time."""
    import asyncio
    import json
    from cropdoctor_service.pipeline import CropDoctorPipeline

    request_id = str(uuid.uuid4())

    # ── Read & validate file ────────────────────────────────────────────
    try:
        raw = await file.read()
    except Exception as exc:
        raise HTTPException(400, f"Upload failed: {exc}") from exc

    if len(raw) > _MAX_FILE_SIZE:
        raise HTTPException(
            413,
            f"File too large: {len(raw) // 1024 // 1024}MB. Max: {_MAX_FILE_SIZE // 1024 // 1024}MB.",
        )

    content_type = file.content_type or ""
    if content_type not in _ALLOWED_CONTENT_TYPES:
        if raw[:3] in (b"\xff\xd8\xff", b"\x89PN\r\n"):
            pass  # JPEG / PNG magic bytes — accept
        else:
            raise HTTPException(400, "Unsupported file type. Allowed: JPEG, PNG, WebP.")

    try:
        image = PILImage.open(BytesIO(raw)).convert("RGB")
    except Exception as exc:
        raise HTTPException(400, f"Invalid image: {exc}") from exc

    # ── Build pipeline ──────────────────────────────────────────────────
    pipeline = CropDoctorPipeline(demo_mode=False)
    _bind(pipeline)

    # ── SSE generator with per-event timeout ────────────────────────────
    async def event_generator():
        gen = pipeline.stream(
            image=image,
            crop_type=crop_type,
            location=location,
            request_id=request_id,
        )
        try:
            while True:
                try:
                    line = await asyncio.wait_for(gen.__anext__(), timeout=_PIPELINE_TIMEOUT)
                    yield line
                except StopAsyncIteration:
                    break
        except asyncio.TimeoutError:
            logger.error("[%s] Pipeline timeout after %ds", request_id, _PIPELINE_TIMEOUT)
            error_payload = {"event": "error", "step": 0, "message": f"Pipeline timeout after {_PIPELINE_TIMEOUT}s."}
            yield "data: " + json.dumps(error_payload, ensure_ascii=False) + "\n\n"
        except asyncio.CancelledError:
            logger.info("[%s] Stream cancelled (client disconnect).", request_id)
        except Exception as exc:
            logger.exception("[%s] Stream error", request_id)
            error_payload = {"event": "error", "step": 0, "message": str(exc)}
            yield "data: " + json.dumps(error_payload, ensure_ascii=False) + "\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
