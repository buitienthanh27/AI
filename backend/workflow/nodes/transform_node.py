from typing import Dict, Any, List
import json
from ..interfaces import BaseNode, NodeResult
from ..context import WorkflowContext
from ..registry import NodeRegistry

@NodeRegistry.register("transform")
class TransformNode(BaseNode):
    """Data transformation (extract, map, filter)."""
    
    async def execute(self, context: WorkflowContext, config: Dict[str, Any]) -> NodeResult:
        input_key = config.get("input_key")
        output_key = config.get("output_key", "transformed_data")
        transform_type = config.get("transform_type", "json_parse") # json_parse, map_fields
        
        data = context.get(input_key)
        if data is None:
            return NodeResult(success=False, error=f"Input key '{input_key}' not found in context")
            
        try:
            if transform_type == "json_parse":
                # Thường dùng để parse output của LLM nếu nó trả về JSON block
                if isinstance(data, str):
                    # Clean markdown formatting if any
                    data = data.strip()
                    if data.startswith("```json"):
                        data = data[7:]
                    if data.endswith("```"):
                        data = data[:-3]
                    
                    parsed = json.loads(data)
                    return NodeResult(success=True, output={output_key: parsed})
                return NodeResult(success=True, output={output_key: data}) # already object
                
            elif transform_type == "map_fields":
                mapping = config.get("mapping", {})
                if not isinstance(data, dict):
                    return NodeResult(success=False, error="Input must be dict for map_fields")
                
                result = {}
                for dest_key, src_key in mapping.items():
                    result[dest_key] = data.get(src_key)
                return NodeResult(success=True, output={output_key: result})
                
            return NodeResult(success=False, error=f"Unknown transform type {transform_type}")
            
        except Exception as e:
            return NodeResult(success=False, error=f"Transform failed: {str(e)}")
            
    def validate_config(self, config: Dict[str, Any]) -> List[str]:
        errors = []
        if "input_key" not in config:
            errors.append("TransformNode requires 'input_key' config")
        return errors
