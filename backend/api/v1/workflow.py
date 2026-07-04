from fastapi import APIRouter, HTTPException, Depends, Header
from typing import List, Dict, Any, Optional, Literal
from pydantic import BaseModel
import os

from workflow.models import WorkflowDef, WorkflowExecution
from workflow.registry import NodeRegistry
from workflow.persistence import JSONFileWorkflowRepository
from workflow.engine import WorkflowEngine
from observability.database import TelemetryDB
# RAG integration (using existing providers)
from rag.providers.gemini_llm import GeminiLLM
from rag.providers.gemini_embedding import GeminiEmbeddingProvider
from rag.vectorstores.chroma_store import ChromaVectorStore
from rag.retrievers.core_retriever import CoreRetriever

router = APIRouter()

from functools import lru_cache

# Simple Dependency Injection for repository
@lru_cache()
def get_repository():
    # In a real app, you might use a DB repository here depending on config
    return JSONFileWorkflowRepository(data_dir="backend/workflow_data")

# Lazy context initialization for RAG (similar to rag_endpoints.py)
_rag_context = {}

from core.dependencies import get_llm_provider, get_retriever

@lru_cache()
def get_engine():
    repo = get_repository()
    # Initialize RAG components if not done yet
    if not _rag_context:
        try:
            # Get Singleton instances
            _rag_context["llm"] = get_llm_provider()
            _rag_context["retriever"] = get_retriever()
        except Exception as e:
            print(f"Warning: Failed to initialize RAG dependencies for Workflow Engine: {e}")
            _rag_context["llm"] = None
            _rag_context["retriever"] = None
            
    # Ensure all nodes are registered
    import workflow.nodes 
    
    return WorkflowEngine(
        registry=NodeRegistry,
        repository=repo,
        llm_provider=_rag_context.get("llm"),
        retriever=_rag_context.get("retriever")
    )

# --- API Key Auth ---
def verify_api_key(x_api_key: str = Header(None)):
    secret = os.getenv("API_KEY_SECRET", "my-secret-key-123")
    if x_api_key != secret:
        raise HTTPException(status_code=401, detail="Invalid API Key")
    return x_api_key

# --- DTOs ---
class ExecuteRequest(BaseModel):
    workflow_id: Optional[str] = None
    workflow_def: Optional[WorkflowDef] = None
    initial_input: Dict[str, Any] = {}

class ResumeRequest(BaseModel):
    action: Literal["APPROVE", "REJECT", "EDIT"]
    comment: str
    override_data: Optional[Dict[str, Any]] = {}

# --- Endpoints ---

@router.get("/node-types")
def list_node_types():
    import workflow.nodes # Ensure registration
    return NodeRegistry.list_types()

@router.post("/definitions", response_model=WorkflowDef)
def create_workflow_def(
    workflow_def: WorkflowDef,
    repo: JSONFileWorkflowRepository = Depends(get_repository),
    _: str = Depends(verify_api_key)
):
    errors = NodeRegistry.validate_workflow(workflow_def)
    if errors:
        raise HTTPException(status_code=400, detail={"errors": errors})
    repo.save_definition(workflow_def)
    return workflow_def

@router.get("/definitions", response_model=List[WorkflowDef])
def list_workflow_defs(repo: JSONFileWorkflowRepository = Depends(get_repository)):
    return repo.list_definitions()

@router.get("/definitions/{workflow_id}", response_model=WorkflowDef)
def get_workflow_def(workflow_id: str, repo: JSONFileWorkflowRepository = Depends(get_repository)):
    w = repo.get_definition(workflow_id)
    if not w:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return w

@router.delete("/definitions/{workflow_id}")
def delete_workflow_def(
    workflow_id: str, 
    repo: JSONFileWorkflowRepository = Depends(get_repository),
    _: str = Depends(verify_api_key)
):
    if not repo.delete_definition(workflow_id):
        raise HTTPException(status_code=404, detail="Workflow not found")
    return {"status": "deleted"}

@router.post("/execute", response_model=WorkflowExecution)
async def execute_workflow(
    req: ExecuteRequest,
    engine: WorkflowEngine = Depends(get_engine),
    _: str = Depends(verify_api_key)
):
    if req.workflow_def:
        w_def = req.workflow_def
        engine._repository.save_definition(w_def)
    elif req.workflow_id:
        w_def = engine._repository.get_definition(req.workflow_id)
        if not w_def:
            raise HTTPException(status_code=404, detail="Workflow definition not found")
    else:
        raise HTTPException(status_code=400, detail="Must provide workflow_id or workflow_def")
        
    try:
        execution = await engine.execute(w_def, req.initial_input)
        return execution
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/pending", response_model=List[WorkflowExecution])
def list_pending_executions(repo: JSONFileWorkflowRepository = Depends(get_repository)):
    return [e for e in repo.list_executions() if e.status == "paused"]

@router.get("/executions", response_model=List[WorkflowExecution])
def list_executions(
    workflow_id: Optional[str] = None,
    repo: JSONFileWorkflowRepository = Depends(get_repository)
):
    return repo.list_executions(workflow_id)

@router.get("/executions/{execution_id}", response_model=WorkflowExecution)
def get_execution(execution_id: str, repo: JSONFileWorkflowRepository = Depends(get_repository)):
    e = repo.get_execution(execution_id)
    if not e:
        raise HTTPException(status_code=404, detail="Execution not found")
    return e

@router.get("/executions/{execution_id}/history")
def get_execution_history(execution_id: str, repo: JSONFileWorkflowRepository = Depends(get_repository)):
    e = repo.get_execution(execution_id)
    if not e:
        raise HTTPException(status_code=404, detail="Execution not found")
    
    # In our simple implementation, history is stored in context_snapshot's _history (if we saved it there)
    # However, we omitted saving full history to snapshot to save space. 
    # The node_executions dict is the primary history.
    
    # We can reconstruct a timeline from node_executions
    timeline = list(e.node_executions.values())
    timeline.sort(key=lambda x: x.started_at.timestamp() if x.started_at else 0)
    
    return {
        "execution_id": execution_id,
        "workflow_id": e.workflow_id,
        "status": e.status,
        "timeline": timeline
    }

@router.post("/executions/{execution_id}/resume", response_model=WorkflowExecution)
async def resume_execution(
    execution_id: str,
    req: ResumeRequest,
    engine: WorkflowEngine = Depends(get_engine),
    _: str = Depends(verify_api_key)
):
    try:
        TelemetryDB.log_event("HITL_DECISION", "system", {
            "execution_id": execution_id,
            "action": req.action,
            "comment": req.comment,
            "override_data": req.override_data
        })
        execution = await engine.resume(execution_id, req.model_dump())
        return execution
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
