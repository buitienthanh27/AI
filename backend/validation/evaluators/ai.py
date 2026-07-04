from typing import Any, Dict
from pydantic import BaseModel, Field
import json

from .base import BaseEvaluator
from ..models import Rule, ValidationResult, RiskFlag
from ..registry import EvaluatorRegistry, PromptRegistry

try:
    from app.core.llm import llm_service
except ImportError:
    llm_service = None

class AIEvaluationResult(BaseModel):
    is_valid: bool = Field(description="True if rule passed, False if violated")
    confidence: float = Field(description="Confidence score from 0.0 to 1.0")
    reasoning: str = Field(description="Explanation of the evaluation")
    risk_level: str = Field(description="low, medium, high, critical")

@EvaluatorRegistry.register("ai")
class AIEvaluator(BaseEvaluator):
    async def evaluate(self, rule: Rule, data: Dict[str, Any], context: Dict[str, Any]) -> ValidationResult:
        domain_id = context.get("domain_id", "default")
        prompt_name = rule.metadata.get("prompt_name", rule.id)
        
        try:
            system_prompt = PromptRegistry.get_prompt(domain_id, prompt_name)
        except Exception as e:
            return ValidationResult(
                rule_id=rule.id,
                is_valid=False,
                message=f"Prompt '{prompt_name}' not found: {str(e)}"
            )
            
        if not llm_service:
            return ValidationResult(
                rule_id=rule.id,
                is_valid=False,
                message="LLM service not configured"
            )
            
        data_json = json.dumps(data, ensure_ascii=False, indent=2)
        user_prompt = f"Evaluate the following data against the rule '{rule.name}':\n\n{data_json}"
        
        try:
            # We mock async call here, or if llm_service has async, we call it
            # Assuming llm_service has a structured output method
            llm_result = llm_service.extract_structured_data(user_prompt, AIEvaluationResult, system_prompt)
            result_obj = llm_result
            
            is_valid = result_obj.is_valid
            
            risk_flag = None
            if not is_valid:
                risk_flag = RiskFlag(
                    id=f"{rule.id}_AI_FLAG",
                    domain_id=domain_id,
                    name=rule.name,
                    severity=result_obj.risk_level if result_obj.risk_level in ["low", "medium", "high", "critical"] else rule.severity,
                    message=result_obj.reasoning,
                    detection_method="llm-as-a-judge",
                    suggested_action=rule.suggested_action,
                    details={"confidence": result_obj.confidence}
                )
                
            return ValidationResult(
                rule_id=rule.id,
                is_valid=is_valid,
                score_penalty=0 if is_valid else rule.weight,
                message="Passed" if is_valid else result_obj.reasoning,
                details={"confidence": result_obj.confidence, "reasoning": result_obj.reasoning},
                risk_flag=risk_flag
            )
            
        except Exception as e:
            return ValidationResult(
                rule_id=rule.id,
                is_valid=False,
                message=f"AI evaluation failed: {str(e)}",
                details={"error": str(e)}
            )
