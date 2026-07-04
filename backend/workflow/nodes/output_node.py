from typing import Dict, Any, List
from ..interfaces import BaseNode, NodeResult
from ..context import WorkflowContext
from ..registry import NodeRegistry

@NodeRegistry.register("output")
class OutputNode(BaseNode):
    """Tạo final output (report, response)."""
    
    async def execute(self, context: WorkflowContext, config: Dict[str, Any]) -> NodeResult:
        template = config.get("template")
        output_key = config.get("output_key", "final_report")
        
        if template:
            result = context.render_template(template)
        else:
            # Fallback to gathering specific keys
            gather_keys = config.get("gather_keys", [])
            result = {k: context.get(k) for k in gather_keys if context.has(k)}
            
        return NodeResult(
            success=True,
            output={output_key: result}
        )
            
    def validate_config(self, config: Dict[str, Any]) -> List[str]:
        return []
