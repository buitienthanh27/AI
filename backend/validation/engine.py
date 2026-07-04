import asyncio
from typing import Any, Dict, List
from .models import Rule, ValidationReport, RiskFlag
from .registry import EvaluatorRegistry

class ValidationPlanner:
    """
    Decides how to execute rules. Can resolve dependencies and group tasks for parallel execution.
    """
    def __init__(self, rules_config: List[Dict[str, Any]]):
        self.rules = [Rule(**r) for r in rules_config]
        
    def plan(self, data: Dict[str, Any]) -> List[Rule]:
        # Basic planner: just return all rules.
        # In a real system, this would build a DAG based on rule dependencies.
        # e.g., if 'farm_id' is missing, skip GeoJSON rules.
        return self.rules

class BusinessValidationPlatform:
    """
    The main entry point for business rule validation.
    Executes a set of rules against data and returns a ValidationReport.
    """
    def __init__(self):
        # Trigger imports so decorators register evaluators and tools
        from . import evaluators
        from . import tools
        pass
        
    async def validate(self, data: Dict[str, Any], rules_config: Dict[str, Any], context: Dict[str, Any] = None) -> ValidationReport:
        context = context or {}
        planner = ValidationPlanner(rules_config.get("rules", []))
        
        # Get execution plan (list of rules to run)
        planned_rules = planner.plan(data)
        
        violations = []
        warnings = []
        risk_flags = []
        score = 100
        tool_results = {}
        ai_reasoning = {}
        
        # Priority Queue / Parallel Execution preparation
        # Here we run them concurrently for performance
        tasks = []
        for rule in planned_rules:
            try:
                evaluator_cls = EvaluatorRegistry.get(rule.evaluator)
                evaluator = evaluator_cls()
                # Create a task for each rule evaluation
                tasks.append(self._run_rule(evaluator, rule, data, context))
            except Exception as e:
                warnings.append({
                    "rule_id": rule.id,
                    "message": f"Failed to initialize evaluator {rule.evaluator}: {str(e)}"
                })

        # Execute all rules in parallel
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for rule, result in zip(planned_rules, results):
            if isinstance(result, Exception):
                warnings.append({
                    "rule_id": rule.id,
                    "message": f"Execution error: {str(result)}"
                })
                continue
                
            if not result.is_valid:
                violation_data = {
                    "rule_id": rule.id,
                    "name": rule.name,
                    "message": result.message,
                    "details": result.details
                }
                if rule.severity in ["critical", "high"]:
                    violations.append(violation_data)
                else:
                    warnings.append(violation_data)
                    
                score -= result.score_penalty
                
                if result.risk_flag:
                    risk_flags.append(result.risk_flag)
                    
            if rule.evaluator == "tool":
                tool_results[rule.id] = result.details
            elif rule.evaluator == "ai":
                ai_reasoning[rule.id] = result.details
                
        final_score = max(0, score)
        
        # Determine risk level based on severity counts
        risk_level = "low"
        critical_count = sum(1 for f in risk_flags if f.severity == "critical")
        high_count = sum(1 for f in risk_flags if f.severity == "high")
        
        if critical_count > 0 or final_score < 55:
            risk_level = "critical"
        elif high_count > 0 or final_score < 80:
            risk_level = "high"
        elif len(violations) > 0:
            risk_level = "medium"

        return ValidationReport(
            is_valid=len(violations) == 0 and critical_count == 0,
            score=final_score,
            violations=violations,
            warnings=warnings,
            risk_flags=risk_flags,
            risk_level=risk_level,
            tool_results=tool_results,
            ai_reasoning=ai_reasoning
        )
        
    async def _run_rule(self, evaluator, rule, data, context):
        return await evaluator.evaluate(rule, data, context)

# Provide a singleton or factory
validation_platform = BusinessValidationPlatform()
