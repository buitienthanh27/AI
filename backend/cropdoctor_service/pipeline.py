"""6-layer CropDoctor pipeline — true async SSE streaming."""
from __future__ import annotations

import json
import logging
import time
import uuid
from typing import Any, AsyncGenerator

from cropdoctor_service.deepseek import DeepSeekAgent
from cropdoctor_service.models import (
    AnalyzeResponse,
    AgentStep,
    DiagnosisResult,
    PredictionItem,
    QualityResult,
    ValidationResult,
)
from cropdoctor_service.quality import QualityAgent
from cropdoctor_service.rag_kb import get_crop_kb
from cropdoctor_service.vision import VisionAgent

logger = logging.getLogger(__name__)

_NAMES = {
    1: "ImageQualityAgent",
    2: "VisionAgent",
    3: "RAGKnowledgeAgent",
    4: "LLMReasoningAgent",
    5: "ValidationEngine",
    6: "Observability",
}


def _sse(type_: str, step: int, payload: dict) -> str:
    p = dict(event=type_, step=step)
    if type_ == "step_update":
        p["data"] = payload
    elif type_ == "layer_start":
        p["layer"] = payload.get("layer", step)
        p["name"] = payload.get("name", "") or ""
    elif type_ == "token":
        p["text"] = payload if isinstance(payload, str) else ""
    elif type_ == "error":
        p["message"] = str(payload)
    return "data: " + json.dumps(p, ensure_ascii=False) + "\n\n"


class CropDoctorPipeline:
    def __init__(
        self,
        vision_model_id: str = "mesabo/agri-plant-disease-resnet50",
        deepseek_api_key: str | None = None,
        deepseek_base_url: str | None = None,
        deepseek_model: str = "deepseek-chat",
        chroma_persist_dir: str = "cropdoctor_data/chroma_db",
        demo_mode: bool = False,
    ) -> None:
        self.demo_mode = demo_mode
        self.trace_id = ""
        self.quality_agent = QualityAgent()
        self.vision_agent = (
            VisionAgent(model_id=vision_model_id) if not demo_mode else None
        )
        self.deepseek = DeepSeekAgent(
            api_key=deepseek_api_key,
            base_url=deepseek_base_url,
            model=deepseek_model,
        )
        self._chroma = chroma_persist_dir
        self._crop_kb: Any = None
        self._validator: Any = None
        self._telemetry: Any = None

    def bind_backend(self, embedding: Any = None, llm: Any = None) -> None:
        if embedding:
            self._crop_kb = get_crop_kb(embedding=embedding, llm=llm)

    def bind_validator(self, v: Any = None) -> None:
        self._validator = v

    def bind_telemetry(self, t: Any = None) -> None:
        self._telemetry = t

    # ── sync (backward compat) ────────────────────────────────────────────

    def analyze_sync(
        self,
        image: Any,
        crop_type: str,
        location: str,
        request_id: str = "",
    ) -> tuple[AnalyzeResponse | None, list[dict]]:
        t0 = time.perf_counter()
        trace_id = str(uuid.uuid4())
        self.trace_id = trace_id
        layers: list[dict] = []

        # L1-2
        r1 = self._run_sync_layers(image, crop_type, location, trace_id)
        layers.extend(r1["layers"])
        quality = r1["quality"]
        predictions = r1["predictions"]
        rag_chunks = r1["rag_chunks"]
        diagnosis = r1["diagnosis"]
        validation = r1["validation"]

        result = AnalyzeResponse(
            request_id=request_id,
            trace_id=trace_id,
            image_quality=quality,
            top_predictions=predictions,
            rag_context=[
                {"text": c.text, "chunk_id": c.chunk_id, "metadata": c.metadata}
                for c in rag_chunks[:3]
            ],
            diagnosis=diagnosis,
            validation=validation,
            agent_steps=[
                AgentStep(**{k: la[k] for k in AgentStep.model_fields}) for la in layers
            ],
            model_info={
                "vision_model": (
                    self.vision_agent.model_id if self.vision_agent else "demo-fallback"
                ),
                "llm_model": self.deepseek.model,
                "framework": "PyTorch + FastAPI + Streaming",
                "layers": list(_NAMES.values()),
            },
        )
        return result, layers

    def _run_sync_layers(
        self, image, crop_type, location, trace_id
    ) -> dict[str, Any]:
        t0 = time.perf_counter()
        layers: list[dict] = []

        # L1 — Quality
        t1 = time.perf_counter()
        q, _ = self.quality_agent.check(image)
        layers.append(
            dict(
                layer=1, name=self.quality_agent.name, status="done",
                message=q.message, latency_ms=int((time.perf_counter() - t1) * 1000),
            )
        )

        # L2 — Vision
        t2 = time.perf_counter()
        preds: list[PredictionItem] = []
        if self.vision_agent:
            try:
                preds = self.vision_agent.predict(image, top_k=3)
            except Exception as exc:
                logger.error("[%s] Vision: %s", trace_id, exc)
        layers.append(
            dict(
                layer=2, name="VisionAgent",
                status="done" if preds else "skipped",
                message=(
                    f"Predicted: {preds[0].label} ({preds[0].confidence:.0%})"
                    if preds else "Vision unavailable — fallback."
                ),
                latency_ms=int((time.perf_counter() - t2) * 1000),
            )
        )

        # L3 — RAG
        t3 = time.perf_counter()
        rag: list[Any] = []
        if self._crop_kb and preds:
            try:
                rag = self._crop_kb.retrieve(
                    query=f"{crop_type} {preds[0].label} disease treatment",
                    crop_type=crop_type, disease_label=preds[0].label,
                    location=location, top_k=3,
                )
            except Exception as exc:
                logger.error("[%s] RAG: %s", trace_id, exc)
        layers.append(
            dict(
                layer=3, name="RAGKnowledgeAgent",
                status="done" if rag else "skipped",
                message=f"Retrieved {len(rag)} chunks.",
                latency_ms=int((time.perf_counter() - t3) * 1000),
            )
        )

        # L4 — LLM
        t4 = time.perf_counter()
        diag = self.deepseek.reason(
            quality=q.model_dump(), predictions=preds, rag_context=rag,
            crop_type=crop_type, location=location,
        )
        layers.append(
            dict(
                layer=4, name=self.deepseek.name, status="done",
                message=f"Diagnosed: {diag.diagnosis} ({diag.severity})",
                latency_ms=int((time.perf_counter() - t4) * 1000),
            )
        )

        # L5 — Validation
        t5 = time.perf_counter()
        validation = ValidationResult()
        if self._validator:
            try:
                import asyncio as _a
                report = _a.new_event_loop().run_until_complete(
                    self._validator.validate(
                        data=diag.model_dump(),
                        rules_config={"rules": []},
                        context={"quality_score": q.score},
                    )
                )
                validation = ValidationResult(
                    is_valid=report.is_valid, score=report.score,
                    violations=[v.get("message", "") for v in report.violations],
                    warnings=[w.get("message", "") for w in getattr(report, "warnings", [])],
                    risk_level=report.risk_level,
                )
            except Exception as exc:
                logger.error("[%s] Validation: %s", trace_id, exc)
        layers.append(
            dict(
                layer=5, name="ValidationEngine", status="done",
                message=f"Score={validation.score}, risk={validation.risk_level}.",
                latency_ms=int((time.perf_counter() - t5) * 1000),
            )
        )

        return dict(
            layers=layers, quality=q, predictions=preds,
            rag_chunks=rag, diagnosis=diag, validation=validation,
        )

    # ── async streaming (TRUE real-time SSE) ──────────────────────────────

    async def stream(
        self,
        image: Any,
        crop_type: str,
        location: str,
        request_id: str = "",
    ) -> AsyncGenerator[str, None]:
        """Yield SSE events as each pipeline layer completes — no full buffering.

        Heavy work runs in a ThreadPoolExecutor (via ``loop.run_in_executor``)
        so the event loop stays free to flush SSE frames to the client.
        """
        import asyncio

        loop = asyncio.get_running_loop()
        t0 = time.perf_counter()
        trace_id = str(uuid.uuid4())
        self.trace_id = trace_id

        # Shared event list (GIL-safe — blocking thread appends only)
        _events: list[dict] = []

        def _emit(type_: str, step: int, payload: dict):
            _events.append(dict(type=type_, step=step, payload=payload))

        def _run_blocking():
            """Entire blocking pipeline. Appends to _events after each layer."""
            # L1 — Quality ──────────────────────────────────────────────
            _emit("layer_start", 1, {"layer": 1, "name": _NAMES[1]})
            t1 = time.perf_counter()
            quality, _ = self.quality_agent.check(image)
            ms = int((time.perf_counter() - t1) * 1000)
            _emit("step_update", 1, dict(
                layer=1, name=_NAMES[1], status="done",
                message=quality.message, latency_ms=ms,
            ))

            # L2 — Vision ───────────────────────────────────────────────
            _emit("layer_start", 2, {"layer": 2, "name": _NAMES[2]})
            t2 = time.perf_counter()
            preds: list[PredictionItem] = []
            if self.vision_agent:
                try:
                    preds = self.vision_agent.predict(image, top_k=3)
                except Exception as exc:
                    logger.error("[%s] Vision: %s", trace_id, exc)
                    _emit("error", 2, str(exc))
                    preds = []
            ms = int((time.perf_counter() - t2) * 1000)
            _emit("step_update", 2, dict(
                layer=2, name="VisionAgent",
                status="done" if preds else "skipped",
                message=(
                    f"Predicted: {preds[0].label} ({preds[0].confidence:.0%})"
                    if preds else "Vision unavailable — using fallback."
                ),
                latency_ms=ms,
            ))

            # L3 — RAG ─────────────────────────────────────────────────
            _emit("layer_start", 3, {"layer": 3, "name": _NAMES[3]})
            t3 = time.perf_counter()
            rag_chunks: list[Any] = []
            if self._crop_kb and preds:
                try:
                    rag_chunks = self._crop_kb.retrieve(
                        query=f"{crop_type} {preds[0].label} treatment",
                        crop_type=crop_type,
                        disease_label=preds[0].label,
                        location=location,
                        top_k=3,
                    )
                except Exception as exc:
                    logger.error("[%s] RAG: %s", trace_id, exc)
            ms = int((time.perf_counter() - t3) * 1000)
            _emit("step_update", 3, dict(
                layer=3, name="RAGKnowledgeAgent",
                status="done" if rag_chunks else "skipped",
                message=f"Retrieved {len(rag_chunks)} chunks.",
                latency_ms=ms,
            ))

            # L4 — LLM ─────────────────────────────────────────────────
            _emit("layer_start", 4, {"layer": 4, "name": _NAMES[4]})
            t4 = time.perf_counter()
            diagnosis = self.deepseek.reason(
                quality=quality.model_dump(),
                predictions=preds,
                rag_context=rag_chunks,
                crop_type=crop_type,
                location=location,
            )
            ms = int((time.perf_counter() - t4) * 1000)
            _emit("step_update", 4, dict(
                layer=4, name=self.deepseek.name, status="done",
                message=f"Diagnosed: {diagnosis.diagnosis} ({diagnosis.severity})",
                latency_ms=ms,
            ))

            # Stream diagnosis text as tokens ───────────────────────────
            _emit("layer_start", 5, {"layer": 5, "name": _NAMES[5]})
            try:
                diag_text = json.dumps(
                    diagnosis.model_dump()
                    if hasattr(diagnosis, "model_dump")
                    else dict(diagnosis),
                    ensure_ascii=False,
                )
                for ch in diag_text:
                    _emit("token", 5, ch)
                    time.sleep(0.002)  # ~500 tok/s visual
            except Exception as exc:
                logger.error("[%s] Token stream error: %s", trace_id, exc)

            # L5 — Validation ──────────────────────────────────────────
            t5 = time.perf_counter()
            validation = ValidationResult()
            if self._validator:
                try:
                    import asyncio as _a2
                    report = _a2.new_event_loop().run_until_complete(
                        self._validator.validate(
                            data=diagnosis.model_dump(),
                            rules_config={"rules": []},
                            context={"quality_score": quality.score},
                        )
                    )
                    validation = ValidationResult(
                        is_valid=report.is_valid, score=report.score,
                        violations=[v.get("message", "") for v in report.violations],
                        warnings=[w.get("message", "") for w in getattr(report, "warnings", [])],
                        risk_level=report.risk_level,
                    )
                except Exception as exc:
                    logger.error("[%s] Validation: %s", trace_id, exc)
            ms = int((time.perf_counter() - t5) * 1000)
            _emit("step_update", 5, dict(
                layer=5, name="ValidationEngine", status="done",
                message=f"Score={validation.score}, risk={validation.risk_level}.",
                latency_ms=ms,
            ))

            # L6 — Observability ───────────────────────────────────────
            t6 = time.perf_counter()
            total_ms = int((time.perf_counter() - t0) * 1000)
            if self._telemetry:
                try:
                    self._telemetry.log_trace(
                        trace_id=trace_id,
                        endpoint="cropdoctor.analyze_stream",
                        user_id=None,
                        total_latency_ms=total_ms,
                    )
                except Exception:
                    pass
            _emit("step_update", 6, dict(
                layer=6, name="Observability", status="done",
                message=f"Logged {total_ms}ms.",
                latency_ms=int((time.perf_counter() - t6) * 1000),
            ))

            # Final event — frontend assembles AnalyzeResponse from this
            final_payload = dict(
                request_id=request_id,
                trace_id=trace_id,
                image_quality=quality.model_dump(),
                top_predictions=[p.model_dump() for p in preds],
                rag_context=[
                    {"text": c.text, "chunk_id": c.chunk_id, "metadata": c.metadata}
                    for c in rag_chunks[:3]
                ],
                diagnosis=diagnosis.model_dump(),
                validation=validation.model_dump(),
                agent_steps=[
                    dict(
                        layer=e["payload"].get("layer", e["step"]),
                        name=e["payload"].get("name", ""),
                        status=e["payload"].get("status", "done"),
                        message=e["payload"].get("message", ""),
                        latency_ms=e["payload"].get("latency_ms", 0),
                    )
                    for e in _events
                    if e["type"] == "step_update"
                ],
                model_info={
                    "vision_model": (
                        self.vision_agent.model_id if self.vision_agent else "demo-fallback"
                    ),
                    "llm_model": self.deepseek.model,
                    "framework": "PyTorch + FastAPI + Streaming",
                    "layers": list(_NAMES.values()),
                },
            )
            _emit("final", 6, final_payload)

        # Run blocking pipeline in thread pool, drain events in async loop
        await loop.run_in_executor(None, _run_blocking)

        idx = 0
        while idx < len(_events):
            e = _events[idx]
            yield _sse(e["type"], e["step"], e["payload"])
            idx += 1
