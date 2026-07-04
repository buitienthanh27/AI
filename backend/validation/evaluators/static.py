from typing import Any, Dict
from .base import BaseEvaluator
from ..models import Rule, ValidationResult
from ..registry import EvaluatorRegistry

def _get_value(data: Dict[str, Any], field: str) -> Any:
    if not field:
        return None
    if field in data:
        return data[field]
    snake_field = "".join([f"_{c.lower()}" if c.isupper() else c for c in field]).lstrip("_")
    return data.get(snake_field)

def _is_empty(value: Any) -> bool:
    return value is None or value == "" or value == [] or value == {}

def _as_number(value: Any) -> float:
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        cleaned = value.replace(",", "").strip()
        try:
            return float(cleaned) if cleaned else 0
        except ValueError:
            return 0
    return 0

@EvaluatorRegistry.register("static")
class StaticEvaluator(BaseEvaluator):
    async def evaluate(self, rule: Rule, data: Dict[str, Any], context: Dict[str, Any]) -> ValidationResult:
        condition = rule.condition
        field = condition.get("field")
        operator = condition.get("operator", "==")
        expected = condition.get("value")
        
        actual = _get_value(data, field) if field else None
        passed = False
        
        if operator == "is_empty":
            passed = _is_empty(actual)
        elif operator == "is_not_empty":
            passed = not _is_empty(actual)
        elif operator == "==":
            passed = actual == expected
        elif operator == "!=":
            passed = actual != expected
        elif operator == ">":
            passed = _as_number(actual) > _as_number(expected)
        elif operator == ">=":
            passed = _as_number(actual) >= _as_number(expected)
        elif operator == "<":
            passed = _as_number(actual) < _as_number(expected)
        elif operator == "<=":
            passed = _as_number(actual) <= _as_number(expected)
        elif operator == "contains":
            passed = expected in actual if actual else False
        elif operator == "missing_geojson":
            passed = _is_empty(actual)
            
        return ValidationResult(
            rule_id=rule.id,
            is_valid=passed,
            score_penalty=0 if passed else rule.weight,
            message="Passed" if passed else (rule.description or f"Validation failed for {field}"),
            details={"field": field, "actual": actual, "expected": expected, "operator": operator}
        )
