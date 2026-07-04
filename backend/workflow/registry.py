from typing import Dict, Type, List, Optional
from .interfaces import BaseNode
from .models import WorkflowDef

class NodeRegistry:
    """Registry pattern — quản lý tất cả node types."""
    
    _registry: Dict[str, Type[BaseNode]] = {}
    
    @classmethod
    def register(cls, node_type: str):
        """Decorator: @NodeRegistry.register("llm")"""
        def decorator(node_cls: Type[BaseNode]):
            cls._registry[node_type] = node_cls
            node_cls.node_type = node_type
            return node_cls
        return decorator
    
    @classmethod
    def create(cls, node_type: str) -> BaseNode:
        """Factory method tạo node instance."""
        node_cls = cls.get(node_type)
        if not node_cls:
            raise ValueError(f"Unknown node type: {node_type}")
        return node_cls()
    
    @classmethod
    def get(cls, node_type: str) -> Optional[Type[BaseNode]]:
        return cls._registry.get(node_type)
    
    @classmethod
    def list_types(cls) -> List[Dict[str, str]]:
        """Liệt kê tất cả registered node types + descriptions."""
        return [
            {"type": k, "class": v.__name__, "doc": v.__doc__ or ""}
            for k, v in cls._registry.items()
        ]
    
    @classmethod
    def validate_workflow(cls, workflow_def: WorkflowDef) -> List[str]:
        """Check tất cả node types trong workflow có registered."""
        errors = []
        for node in workflow_def.nodes:
            if node.type not in cls._registry:
                errors.append(f"Node '{node.id}' uses unregistered type '{node.type}'")
        return errors
