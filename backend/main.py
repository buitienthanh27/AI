import os
import sys
import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

backend_root = os.path.dirname(os.path.abspath(__file__))
if backend_root not in sys.path:
    sys.path.insert(0, backend_root)

app = FastAPI(
    title="AI Business Workflow Copilot API",
    description="RAG-powered AI Business Agent Platform with domain packs.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

try:
    from app.api.endpoints import router as app_router
    app.include_router(app_router, prefix="/api")
except ImportError as e:
    print(f"[WARN] app.api.endpoints not found — skipping legacy routes. Error: {e}")

from rag.api.rag_endpoints import router as rag_router
app.include_router(rag_router, prefix="/api/rag")

@app.get("/")
async def root():
    return {
        "status": "online",
        "message": "AI Business Workflow Copilot API is running",
        "docs_url": "/docs",
        "rag_status": "/api/rag/status",
    }

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")
    uvicorn.run("main:app", host=host, port=port, reload=True)
