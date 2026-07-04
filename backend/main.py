import os
import sys
import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
import logging
import uuid
import time

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("api_main")

load_dotenv()

backend_root = os.path.dirname(os.path.abspath(__file__))
if backend_root not in sys.path:
    sys.path.insert(0, backend_root)

app = FastAPI(
    title="AI Business Workflow Copilot API",
    description="RAG-powered AI Business Agent Platform with domain packs.",
    version="2.0.0",
)

allowed_origins_str = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000")
allowed_origins = [origin.strip() for origin in allowed_origins_str.split(",") if origin.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from rag.utils.rate_limiter import SimpleRateLimitMiddleware
app.add_middleware(SimpleRateLimitMiddleware, max_requests=30, window_seconds=60)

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
            
            # Record trace start
            TelemetryDB.log_trace(trace_id=trace_id, endpoint=endpoint, user_id=user_id)
            
            try:
                response = await call_next(request)
                response.headers["X-Trace-Id"] = trace_id
                return response
            finally:
                latency_ms = int((time.time() - start_time) * 1000)
                TelemetryDB.update_trace_latency(trace_id=trace_id, total_latency_ms=latency_ms)
                reset_trace_id(token)

    app.add_middleware(TraceMiddleware)
except ImportError as e:
    logger.warning(f"Failed to load observability middleware: {e}")

try:
    from api.v1.rag import router as rag_router
    app.include_router(rag_router, prefix="/api/v1/rag")
    app.include_router(rag_router, prefix="/api/rag", include_in_schema=False)
except ImportError as e:
    logger.warning(f"RAG routes not found. Error: {e}")

try:
    from api.v1.workflow import router as workflow_router
    app.include_router(workflow_router, prefix="/api/v1/workflow", tags=["workflow"])
    app.include_router(workflow_router, prefix="/api/workflow", include_in_schema=False)
except ImportError as e:
    logger.warning(f"Workflow routes not found. Error: {e}")

try:
    from api.v1.evaluation import router as evaluation_router
    app.include_router(evaluation_router, prefix="/api/v1/evaluation", tags=["evaluation"])
    app.include_router(evaluation_router, prefix="/api/evaluation", include_in_schema=False)
except ImportError as e:
    logger.warning(f"Evaluation routes not found. Error: {e}")

try:
    from api.v1.observability import router as observability_router
    app.include_router(observability_router, prefix="/api/v1/observability", tags=["observability"])
    app.include_router(observability_router, prefix="/api/observability", include_in_schema=False)
except ImportError as e:
    logger.warning(f"Observability routes not found. Error: {e}")

try:
    from app.api.endpoints import router as legacy_router
    app.include_router(legacy_router, prefix="/api", tags=["legacy"])
except ImportError as e:
    logger.warning(f"Legacy routes not found. Error: {e}")

@app.get("/")
async def root():
    return {
        "status": "online",
        "message": "AI Business Workflow Copilot API is running",
        "docs_url": "/docs",
        "rag_status": "/api/rag/status",
    }

from registries.capability_registry import CapabilityRegistry
capability_registry = CapabilityRegistry()

@app.get("/api/system/capabilities", tags=["system"])
async def get_system_capabilities():
    """
    Returns a list of all loaded Business Capability Packs, including their manifest data and UI schemas.
    """
    return capability_registry.list_capabilities()

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")
    uvicorn.run("main:app", host=host, port=port, reload=True)
