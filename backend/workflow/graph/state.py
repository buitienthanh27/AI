from typing import TypedDict, Dict, Any, List, Optional
from ..context import WorkflowContext

class WorkflowState(TypedDict):
    """LangGraph State cho Workflow Engine."""
    
    # Core state, lưu giữ context data
    context: Dict[str, Any]
    
    # Dùng cho dynamic routing / conditional edges
    next_node: Optional[str]
    
    # Tracking errors
    errors: List[str]
    
    # Metadata for execution history
    current_node_id: Optional[str]
    execution_id: str
