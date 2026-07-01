import os
import sys
import uuid
from typing import Optional
from pydantic import BaseModel
from fastapi import APIRouter, HTTPException
from dotenv import load_dotenv

load_dotenv()

backend_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if backend_root not in sys.path:
    sys.path.insert(0, backend_root)

from rag.models import Chunk
from rag.providers.gemini_embedding import GeminiEmbeddingProvider
from rag.providers.gemini_llm import GeminiLLM
from rag.vectorstores.chroma_store import ChromaVectorStore
from rag.retrievers.core_retriever import CoreRetriever
from domain_packs.agriculture.agent import AgricultureAgent

class ChatRequest(BaseModel):
    query: str
    top_k: int = 3

class ChatResponse(BaseModel):
    query: str
    answer: str
    domain: str

class IngestRequest(BaseModel):
    text: str
    domain: str = "agriculture"
    source_name: str = "manual_input"

_ctx = {}

def _get_ctx():
    if not _ctx:
        print("[RAG API] Initializing RAG components...")
        embedding = GeminiEmbeddingProvider()
        db_path = os.path.join(backend_root, ".chroma_db")
        vector_store = ChromaVectorStore(
            embedding_provider=embedding,
            persist_directory=db_path,
            collection_name="rag_core"
        )
        retriever = CoreRetriever(embedding_provider=embedding, vector_store=vector_store)
        llm = GeminiLLM()
        _ctx["vector_store"] = vector_store
        _ctx["retriever"] = retriever
        _ctx["llm"] = llm
        _ctx["agriculture_agent"] = AgricultureAgent(retriever=retriever, llm_provider=llm)
        print("[RAG API] Ready.")
    return _ctx

router = APIRouter()

@router.get("/status")
async def rag_status():
    try:
        _get_ctx()
        return {"status": "ready", "agents": ["agriculture"]}
    except Exception as e:
        return {"status": "error", "detail": str(e)}

@router.post("/chat/agriculture", response_model=ChatResponse)
async def chat_agriculture(req: ChatRequest):
    if not req.query.strip():
        raise HTTPException(400, "Query cannot be empty.")
    try:
        ctx = _get_ctx()
        answer = ctx["agriculture_agent"].ask(req.query)
        return ChatResponse(query=req.query, answer=answer, domain="agriculture")
    except Exception as e:
        raise HTTPException(500, f"Error: {str(e)}")

@router.post("/ingest")
async def ingest_document(req: IngestRequest):
    if not req.text.strip():
        raise HTTPException(400, "Text cannot be empty.")
    try:
        ctx = _get_ctx()
        paragraphs = [p.strip() for p in req.text.split("\n\n") if p.strip()]
        if not paragraphs:
            paragraphs = [req.text.strip()]

        doc_id = str(uuid.uuid4())[:8]
        chunks = []
        for i, para in enumerate(paragraphs):
            chunks.append(Chunk(
                id=f"{doc_id}_c{i}",
                document_id=doc_id,
                knowledge_item_id=f"ki_{doc_id}",
                text=para,
                metadata={"domain": req.domain, "source": req.source_name},
                chunk_index=i
            ))

        success = ctx["vector_store"].add_chunks(chunks)
        if not success:
            raise HTTPException(500, "Failed to store chunks.")

        return {
            "status": "success",
            "message": f"Ingested {len(chunks)} chunks into '{req.domain}'",
            "document_id": doc_id,
            "chunks_count": len(chunks)
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, f"Error: {str(e)}")
