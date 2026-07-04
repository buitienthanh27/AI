from typing import Dict, Any, List
from ..interfaces import BaseNode, NodeResult
from ..context import WorkflowContext
from ..registry import NodeRegistry

# Import the new validation platform
try:
    from validation import validation_platform
except ImportError:
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    from validation import validation_platform

@NodeRegistry.register("validation")
class ValidationNode(BaseNode):
    """Business rule validation using Business Validation Platform."""
    
    async def execute(self, context: WorkflowContext, config: Dict[str, Any]) -> NodeResult:
        input_key = config.get("input_key")
        output_key = config.get("output_key", "validation_result")
        rules_config = {"rules": config.get("rules", [])}
        
        data = context.get(input_key)
        if not data:
            return NodeResult(success=False, error=f"Data for key '{input_key}' not found")
            
        try:
            # We assume context might store domain_id etc.
            val_context = {"domain_id": context.get("domain_id", "default")}
            report = await validation_platform.validate(data, rules_config, val_context)
            
            return NodeResult(
                success=True, 
                output={
                    output_key: report.model_dump()
                }
            )
        except Exception as e:
            return NodeResult(success=False, error=f"Validation error: {str(e)}")
            
    def validate_config(self, config: Dict[str, Any]) -> List[str]:
        errors = []
        if "input_key" not in config:
            errors.append("ValidationNode requires 'input_key' config")
        return errors
