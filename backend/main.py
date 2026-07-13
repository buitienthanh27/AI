"""AI Business Workflow Copilot — Main FastAPI entry point."""
from __future__ import annotations

import logging
import os
import sys
import time
import uuid
from contextlib import asynccontextmanager

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("api_main")

load_dotenv()

backend_root = os.path.dirname(os.path.abspath(__file__))
if backend_root not in sys.path:
    sys.path.insert(0, backend_root)


# ---------------------------------------------------------------------------
# AppContext: lazy singleton — init heavy models once on first access
# ---------------------------------------------------------------------------
class _AppContext:
    """Lazy singleton. Heavy models (embedding, vector store, LLM) are
    initialized only on first access, not at import time."""

    _instance: "_AppContext | None" = None
    _lock = os.urandom(16)  # lightweight — actual init is idempotent

    def __new__(cls) -> "_AppContext":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._ready = False
            cls._instance._embedding_provider = None
            cls._instance._vector_store = None
            cls._instance._llm_provider = None
        return cls._instance

    def _ensure_init(self):
        if self._ready:
            return
        try:
            from core.dependencies import (
                get_embedding_provider,
                get_llm_provider,
                get_vector_store,
            )

            logger.info("AppContext: initializing embedding provider...")
            self._embedding_provider = get_embedding_provider()

            logger.info("AppContext: initializing vector store...")
            self._vector_store = get_vector_store()

            logger.info("AppContext: initializing LLM provider...")
            self._llm_provider = get_llm_provider()
            self._ready = True
            logger.info("AppContext: all components initialized.")
        except Exception as exc:
            logger.warning("AppContext lazy init failed: %s", exc)

    @property
    def embedding_provider(self):
        self._ensure_init()
        return self._embedding_provider

    @property
    def vector_store(self):
        self._ensure_init()
        return self._vector_store

    @property
    def llm_provider(self):
        self._ensure_init()
        return self._llm_provider


app_context = _AppContext()


# ---------------------------------------------------------------------------
# Lifespan
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(_app: FastAPI):
    logger.info("Starting AI Business Workflow Copilot API v2.0.0")
    yield
    logger.info("Shutting down.")


app = FastAPI(
    title="AI Business Workflow Copilot API",
    description="RAG-powered AI Business Agent Platform with domain packs.",
    version="2.0.0",
    lifespan=lifespan,
)

# ---------------------------------------------------------------------------
# CORS — restrict to configured origins (never wildcard in production)
# ---------------------------------------------------------------------------
allowed_origins_str = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000")
allowed_origins = [o.strip() for o in allowed_origins_str.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
)

# ---------------------------------------------------------------------------
# Rate limiting
# ---------------------------------------------------------------------------
try:
    from rag.utils.rate_limiter import SimpleRateLimitMiddleware
    app.add_middleware(SimpleRateLimitMiddleware, max_requests=30, window_seconds=60)
except ImportError:
    logger.warning("Rate limiter not available.")

# ---------------------------------------------------------------------------
# Observability middleware
# ---------------------------------------------------------------------------
try:
    from observability.context import set_trace_id, reset_trace_id
    from observability.database import TelemetryDB

    class TraceMiddleware(BaseHTTPMiddleware):
        async def dispatch(self, request: Request, call_next):
            trace_id = str(uuid.uuid4())
            token = set_trace_id(trace_id)
            start_time = time.time()

            user_id = request.headers.get("x-user-id")
            endpoint = request.url.path

            try:
                TelemetryDB.log_trace(
                    trace_id=trace_id, endpoint=endpoint, user_id=user_id
                )
            except Exception:
                pass

            try:
                response = await call_next(request)
                response.headers["X-Trace-Id"] = trace_id
                return response
            finally:
                latency_ms = int((time.time() - start_time) * 1000)
                try:
                    TelemetryDB.update_trace_latency(
                        trace_id=trace_id, total_latency_ms=latency_ms
                    )
                except Exception:
                    pass
                reset_trace_id(token)

    app.add_middleware(TraceMiddleware)
except ImportError as exc:
    logger.warning("Observability middleware not available: %s", exc)

# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------
_RouterImport = [
    ("api.v1.rag", "/api/v1/rag", "rag"),
    ("api.v1.workflow", "/api/v1/workflow", "workflow"),
    ("api.v1.eudr", "/api/v1/eudr", "eudr"),
    ("api.v1.evaluation", "/api/v1/evaluation", "evaluation"),
    ("api.v1.cropdoctor", "/api/v1/cropdoctor", "cropdoctor"),
    ("api.v1.observability", "/api/v1/observability", "observability"),
    ("app.api.endpoints", "/api", "legacy"),
]

for mod_path, prefix, tag in _RouterImport:
    try:
        mod = __import__(mod_path, fromlist=["router"])
        router = getattr(mod, "router")
        app.include_router(router, prefix=prefix, tags=[tag])
        logger.info("Router loaded: %s", prefix)
    except ImportError as exc:
        logger.warning("Router %s not available: %s", prefix, exc)

# ---------------------------------------------------------------------------
# Health & system
# ---------------------------------------------------------------------------
@app.get("/", tags=["system"])
async def root():
    return {
        "status": "online",
        "version": "2.0.0",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health", tags=["system"])
async def health():
    return {"status": "healthy", "timestamp": int(time.time())}


@app.get("/api/system/capabilities", tags=["system"])
async def get_system_capabilities():
    from registries.capability_registry import get_capability_registry
    return get_capability_registry().list_capabilities()


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")
    # reload=True only in development
    is_dev = os.getenv("ENV", "development") != "production"
    uvicorn.run("main:app", host=host, port=port, reload=is_dev)
