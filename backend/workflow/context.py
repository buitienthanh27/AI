import copy
from typing import Any, Dict, List, Optional
import re

class WorkflowContext:
    """Shared state backbone giữa các nodes."""
    
    def __init__(self, initial_data: Dict[str, Any] = None):
        self._data: Dict[str, Any] = copy.deepcopy(initial_data) if initial_data else {}
        self._node_outputs: Dict[str, Dict[str, Any]] = {}  # node_id → output
        self._history: List[Dict] = []  # Audit log mỗi lần set

    def to_dict(self) -> Dict[str, Any]:
        return {
            "data": {k: v for k, v in self._data.items() if not k.startswith("_")},
            "node_outputs": self._node_outputs,
            "history": self._history
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "WorkflowContext":
        ctx = cls()
        ctx._data = copy.deepcopy(data.get("data", {}))
        ctx._node_outputs = copy.deepcopy(data.get("node_outputs", {}))
        ctx._history = copy.deepcopy(data.get("history", []))
        return ctx
    
    def get(self, key: str, default: Any = None) -> Any:
        return self._data.get(key, default)

    def set(self, key: str, value: Any, source_node: str = "") -> None:
        """Ghi data vào context và log history."""
        if key.startswith("_"):
            self._data[key] = value
        else:
            self._data[key] = copy.deepcopy(value)
        self._history.append({
            "action": "set",
            "key": key,
            "source_node": source_node,
            # Skip logging full value to avoid huge history, could just log that it was set
            "timestamp": "now" # In a real system, use actual timestamp
        })

    def get_node_output(self, node_id: str) -> Dict[str, Any]:
        """Lấy output của node cụ thể."""
        return self._node_outputs.get(node_id, {})

    def set_node_output(self, node_id: str, output: Dict[str, Any]) -> None:
        """Ghi output cho node."""
        self._node_outputs[node_id] = copy.deepcopy(output)

    def has(self, key: str) -> bool:
        return key in self._data

    def snapshot(self) -> Dict[str, Any]:
        """Deep copy cho persistence."""
        return copy.deepcopy(self._data)

    def get_history(self) -> List[Dict]:
        """Audit trail."""
        return self._history
    
    def render_template(self, template: str) -> str:
        """Render string template với context data.
        Ví dụ: "Phân tích {farm_name} tại {location}" 
        """
        if not template:
            return template
            
        def replace_var(match):
            key = match.group(1)
            val = self.get(key, f"{{{key}}}") # Keep placeholder if not found
            return str(val)
            
        return re.sub(r'\{([^{}]+)\}', replace_var, template)
