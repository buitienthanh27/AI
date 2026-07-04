import os
import sys
import uuid
import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from functools import lru_cache
from fastapi import APIRouter, HTTPException, Depends, Security, UploadFile, File, Form
from fastapi.security import APIKeyHeader
from fastapi.responses import StreamingResponse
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
from rag.utils.text_splitter import split_text_into_chunks
from rag.utils.pdf_parser import PDFParser
from rag.utils.docx_parser import DocxParser
from rag.utils.excel_parser import ExcelParser
from rag.utils.audit_logger import audit_logger
import time

import logging
logger = logging.getLogger(__name__)

API_KEY_NAME = "X-API-Key"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

def get_api_key(api_key: str = Security(api_key_header)):
    expected_key = os.getenv("API_KEY_SECRET", "my-secret-key-123")
    if api_key == expected_key:
        return api_key
    raise HTTPException(status_code=401, detail="Invalid or missing API Key")

class ChatRequest(BaseModel):
    query: str = Field(..., max_length=1000)
    top_k: int = 3
    session_id: str = "default"
    tenant_id: str = "default"

class ChatResponse(BaseModel):
    query: str
    answer: str
    domain: str

class IngestRequest(BaseModel):
    text: str = Field(..., max_length=100000)
    domain: str = "agriculture"
    source_name: str = "manual_input"
    tenant_id: str = "default"

from core.dependencies import get_llm_provider, get_retriever
from domain_packs.registry import DomainRegistry

@lru_cache()
def get_rag_context():
    try:
        # Get Singleton instances
        llm = get_llm_provider()
        retriever = get_retriever()
        domain_registry = DomainRegistry(retriever=retriever, llm_provider=llm)
        return {"llm": llm, "retriever": retriever, "domain_registry": domain_registry}
    except Exception as e:
        logger.error(f"Failed to initialize RAG core dependencies: {e}")
        return {"llm": None, "retriever": None, "domain_registry": None}

router = APIRouter()

@router.get("/status")
async def rag_status():
    try:
        ctx = _get_ctx()
        domains = ctx["domain_registry"].list_domains()
        return {"status": "ready", "agents": domains}
    except Exception as e:
        return {"status": "error", "detail": str(e)}

@router.post("/chat/{domain}", response_model=ChatResponse)
async def chat_domain(domain: str, req: ChatRequest, api_key: str = Depends(get_api_key)):
    if not req.query.strip():
        raise HTTPException(400, "Query cannot be empty.")
    try:
        ctx = _get_ctx()
        agent = ctx["domain_registry"].get_agent(domain)
        if not agent:
            raise HTTPException(404, f"Domain agent '{domain}' not found.")
            
        start_time = time.time()
        answer = agent.ask(req.query, session_id=req.session_id, tenant_id=req.tenant_id)
        process_time = int((time.time() - start_time) * 1000)
        
        audit_logger.log_chat(req.tenant_id, req.session_id, domain, req.query, answer, process_time)
        return ChatResponse(query=req.query, answer=answer, domain=domain)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, f"Error: {str(e)}")

@router.post("/chat/{domain}/stream")
async def chat_domain_stream(domain: str, req: ChatRequest, api_key: str = Depends(get_api_key)):
    if not req.query.strip():
        raise HTTPException(400, "Query cannot be empty.")
    try:
        ctx = _get_ctx()
        agent = ctx["domain_registry"].get_agent(domain)
        if not agent:
            raise HTTPException(404, f"Domain agent '{domain}' not found.")
            
        return StreamingResponse(
            agent.ask_stream(req.query, session_id=req.session_id, tenant_id=req.tenant_id),
            media_type="text/event-stream"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, f"Error: {str(e)}")

@router.post("/ingest")
async def ingest_document(req: IngestRequest, api_key: str = Depends(get_api_key)):
    if not req.text.strip():
        raise HTTPException(400, "Text cannot be empty.")
    try:
        ctx = _get_ctx()
        paragraphs = split_text_into_chunks(req.text, chunk_size=1000, chunk_overlap=200)

        doc_id = str(uuid.uuid4())[:8]
        chunks = []
        created_at = datetime.datetime.now().isoformat()
        
        for i, para in enumerate(paragraphs):
            chunks.append(Chunk(
                id=f"{doc_id}_c{i}",
                document_id=doc_id,
                knowledge_item_id=f"ki_{doc_id}",
                text=para,
                metadata={
                    "domain": req.domain, 
                    "source": req.source_name,
                    "created_at": created_at,
                    "document_type": "text",
                    "owner": "system",
                    "tenant_id": req.tenant_id
                },
                chunk_index=i
            ))

        success = ctx["vector_store"].add_chunks(chunks)
        if not success:
            raise HTTPException(500, "Failed to store chunks.")

        audit_logger.log_ingest(req.tenant_id, req.domain, req.source_name, doc_id, len(chunks))
        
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

@router.post("/ingest/file")
async def ingest_file(
    file: UploadFile = File(...),
    domain: str = Form("agriculture"),
    tenant_id: str = Form("default"),
    api_key: str = Depends(get_api_key)
):
    try:
        content = await file.read()
        
        filename_lower = file.filename.lower()
        if filename_lower.endswith(".pdf") or file.content_type == "application/pdf":
            text = PDFParser.parse(content)
            doc_type = "pdf"
        elif filename_lower.endswith(".docx") or file.content_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
            text = DocxParser.parse(content)
            doc_type = "docx"
        elif filename_lower.endswith(".xlsx") or file.content_type == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet":
            text = ExcelParser.parse(content)
            doc_type = "excel"
        else:
            # Fallback to plain text decoding
            text = content.decode("utf-8")
            doc_type = "text"
            
        if not text.strip():
            raise HTTPException(400, "File is empty or could not be parsed.")
            
        ctx = _get_ctx()
        paragraphs = split_text_into_chunks(text, chunk_size=1000, chunk_overlap=200)

        doc_id = str(uuid.uuid4())[:8]
        chunks = []
        created_at = datetime.datetime.now().isoformat()
        
        for i, para in enumerate(paragraphs):
            chunks.append(Chunk(
                id=f"{doc_id}_c{i}",
                document_id=doc_id,
                knowledge_item_id=f"ki_{doc_id}",
                text=para,
                metadata={
                    "domain": domain, 
                    "source": file.filename,
                    "created_at": created_at,
                    "document_type": doc_type,
                    "owner": "system",
                    "tenant_id": tenant_id
                },
                chunk_index=i
            ))

        success = ctx["vector_store"].add_chunks(chunks)
        if not success:
            raise HTTPException(500, "Failed to store chunks.")

        audit_logger.log_ingest(tenant_id, domain, file.filename, doc_id, len(chunks))
        
        return {
            "status": "success",
            "message": f"Ingested {len(chunks)} chunks from '{file.filename}' into '{domain}'",
            "document_id": doc_id,
            "chunks_count": len(chunks)
        }
    except ValueError as ve:
        raise HTTPException(400, str(ve))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, f"Error: {str(e)}")
