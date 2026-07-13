from typing import Dict, Any, List
from ..interfaces import BaseNode, NodeResult
from ..context import WorkflowContext
from ..registry import NodeRegistry

@NodeRegistry.register("condition")
class ConditionNode(BaseNode):
    """Evaluate conditions để quyết định branching."""
    
    async def execute(self, context: WorkflowContext, config: Dict[str, Any]) -> NodeResult:
        conditions = config.get("conditions", [])
        
        for cond in conditions:
            field = cond.get("field")
            operator = cond.get("operator")
            value = cond.get("value")
            target_node = cond.get("target_node")
            
            # Hỗ trợ lấy giá trị lồng nhau qua dấu chấm (ví dụ: parsed_analysis.compliance_score)
            if field and "." in field:
                parts = field.split(".")
                context_val = context.get(parts[0])
                for part in parts[1:]:
                    if isinstance(context_val, dict):
                        context_val = context_val.get(part)
                    else:
                        context_val = None
                        break
            else:
                context_val = context.get(field)
                
            if context_val is None:
                continue
                
            matched = False
            try:
                if operator == "eq": matched = (context_val == value)
                elif operator == "ne": matched = (context_val != value)
                elif operator == "gt": matched = (context_val > value)
                elif operator == "lt": matched = (context_val < value)
                elif operator == "gte": matched = (context_val >= value)
                elif operator == "lte": matched = (context_val <= value)
                elif operator == "contains": matched = (value in context_val)
                elif operator == "in": matched = (context_val in value)
            except Exception:
                pass
                
            if matched:
                return NodeResult(
                    success=True,
                    output={"matched_condition": cond.get("label", ""), "target_node": target_node},
                    next_node_override=target_node
                )
                
        # Fallback to default if provided
        default_target = config.get("default_target")
        if default_target:
            return NodeResult(
                success=True,
                output={"matched_condition": "default", "target_node": default_target},
                next_node_override=default_target
            )
            
        return NodeResult(success=True, output={"matched_condition": "none"})
        
    def validate_config(self, config: Dict[str, Any]) -> List[str]:
        errors = []
        if "conditions" not in config:
            errors.append("ConditionNode requires 'conditions' list in config")
        return errors
