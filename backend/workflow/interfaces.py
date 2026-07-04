from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, ClassVar
from .context import WorkflowContext

class NodeResult:
    """Kết quả trả về từ mỗi node execution."""
    def __init__(
        self,
        success: bool,
        output: Dict[str, Any] = None,
        next_node_override: Optional[str] = None,
        error: Optional[str] = None,
        needs_human_review: bool = False
    ):
        self.success = success
        self.output = output or {}
        self.next_node_override = next_node_override
        self.error = error
        self.needs_human_review = needs_human_review

class BaseNode(ABC):
    """Interface cho mọi workflow node."""
    node_type: ClassVar[str]       # Unique identifier (vd: "llm", "rag_retrieval")
    
    @abstractmethod
    async def execute(self, context: WorkflowContext, config: Dict[str, Any]) -> NodeResult:
        """Execute node logic. Async cho I/O operations."""
        pass
    
    @abstractmethod
    def validate_config(self, config: Dict[str, Any]) -> List[str]:
        """Validate config trước khi chạy. Trả về list lỗi (empty = valid)."""
        pass
    
    def get_required_context_keys(self) -> List[str]:
        """Optional: Khai báo keys cần có trong context."""
        return []
