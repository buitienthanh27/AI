from typing import Any, Dict
from .base import BaseEvaluator
from ..models import Rule, ValidationResult, RiskFlag
from ..registry import EvaluatorRegistry, ToolRegistry

@EvaluatorRegistry.register("tool")
class ToolEvaluator(BaseEvaluator):
    async def evaluate(self, rule: Rule, data: Dict[str, Any], context: Dict[str, Any]) -> ValidationResult:
        tool_name = rule.condition.get("tool")
        if not tool_name:
            return ValidationResult(
                rule_id=rule.id,
                is_valid=False,
                score_penalty=0,
                message="Tool name missing in rule condition"
            )
            
        try:
            tool_class = ToolRegistry.get(tool_name)
            tool_instance = tool_class()
            # The tool instance should implement a method to run logic, e.g., execute()
            tool_result = await tool_instance.execute(data, rule.condition, context)
            
            is_valid = not tool_result.get("is_anomaly", False) and tool_result.get("success", True)
            
            risk_flag = None
            if not is_valid and "risk_flag" in tool_result:
                risk_flag = RiskFlag(**tool_result["risk_flag"])
            elif not is_valid:
                risk_flag = RiskFlag(
                    id=f"{rule.id}_FLAG",
                    domain_id=context.get("domain_id", "default"),
                    name=rule.name,
                    severity=rule.severity,
                    message=tool_result.get("message", rule.description or "Tool validation failed"),
                    detection_method=tool_name,
                    details=tool_result,
                    suggested_action=rule.suggested_action
                )
                
            return ValidationResult(
                rule_id=rule.id,
                is_valid=is_valid,
                score_penalty=0 if is_valid else rule.weight,
                message="Passed" if is_valid else (rule.description or "Tool check failed"),
                details=tool_result,
                risk_flag=risk_flag
            )
        except Exception as e:
            return ValidationResult(
                rule_id=rule.id,
                is_valid=False,
                score_penalty=0,
                message=f"Error executing tool '{tool_name}': {str(e)}",
                details={"error": str(e)}
            )
