from abc import ABC, abstractmethod
from typing import Any, Dict
from ..models import Rule, ValidationResult

class BaseEvaluator(ABC):
    @abstractmethod
    async def evaluate(self, rule: Rule, data: Dict[str, Any], context: Dict[str, Any]) -> ValidationResult:
        """
        Evaluate a single rule against the provided data.
        Returns a ValidationResult object.
        """
        pass
