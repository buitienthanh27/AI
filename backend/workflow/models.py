from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from datetime import datetime
import uuid

# Enums
class NodeStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"
    WAITING_HUMAN = "waiting_human"

class WorkflowStatus(str, Enum):
    CREATED = "created"
    RUNNING = "running"
    PAUSED = "paused"         # Human review đang chờ
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class ErrorStrategy(str, Enum):
    RETRY = "retry"
    SKIP = "skip"
    ABORT = "abort"

# Edge & Condition models
class EdgeCondition(BaseModel):
    field: str                # context key to evaluate
    operator: str             # eq, ne, gt, lt, gte, lte, contains, in
    value: Any

class EdgeDef(BaseModel):
    source_node_id: str
    target_node_id: str
    condition: Optional[EdgeCondition] = None
    label: str = ""           # Mô tả nhánh (vd: "compliance_pass", "need_review")

# Node Definition
class NodeDef(BaseModel):
    id: str
    type: str                 # Maps to NodeRegistry key
    name: str                 # Human-readable name
    config: Dict[str, Any] = Field(default_factory=dict)
    error_strategy: ErrorStrategy = ErrorStrategy.ABORT
    max_retries: int = 3
    timeout_seconds: Optional[int] = None

# Workflow Definition  
class WorkflowDef(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str = ""
    nodes: List[NodeDef]
    edges: List[EdgeDef]
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    version: str = "1.0"

# Execution Records
class NodeExecution(BaseModel):
    node_id: str
    node_type: str
    status: NodeStatus = NodeStatus.PENDING
    input_snapshot: Dict[str, Any] = Field(default_factory=dict)
    output: Dict[str, Any] = Field(default_factory=dict)
    error: Optional[str] = None
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    retry_count: int = 0
    duration_ms: Optional[float] = None

class WorkflowExecution(BaseModel):
    execution_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    workflow_id: str
    workflow_name: str
    status: WorkflowStatus = WorkflowStatus.CREATED
    node_executions: Dict[str, NodeExecution] = Field(default_factory=dict)
    context_snapshot: Dict[str, Any] = Field(default_factory=dict)
    current_node_id: Optional[str] = None
    waiting_node_id: Optional[str] = None   # Node đang chờ human input
    initial_input: Dict[str, Any] = Field(default_factory=dict)
    final_output: Dict[str, Any] = Field(default_factory=dict)
    error: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
