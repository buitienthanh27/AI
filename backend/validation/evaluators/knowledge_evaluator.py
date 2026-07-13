from typing import Any, Dict
from validation.evaluators.base import BaseEvaluator
from validation.models import Rule, ValidationResult
from validation.registry import EvaluatorRegistry
from domain_packs.agriculture.knowledge.graph import AgricultureKnowledgeGraph
from domain_packs.agriculture.verification.evidence_verifier import TraceabilityVerifier

@EvaluatorRegistry.register("knowledge")
class KnowledgeGraphEvaluator(BaseEvaluator):
    """
    Evaluator that checks form data against the Agriculture Knowledge Graph
    to verify supply chain traceability and logic.
    """
    def __init__(self, graph: AgricultureKnowledgeGraph = None):
        self.graph = graph or AgricultureKnowledgeGraph()
        self.verifier = TraceabilityVerifier(self.graph)

    async def evaluate(self, rule: Rule, data: Dict[str, Any], context: Dict[str, Any]) -> ValidationResult:
        """
        Evaluates a traceability rule. 
        Example Rule condition: 'traceability_check'
        Expected data structure: {'farm_id': 'F123', 'shipment_id': 'S456'}
        """
        # We assume the rule type or name indicates it's a knowledge graph check
        
        farm_id = data.get("farm_id")
        shipment_id = data.get("shipment_id")
        
        if not farm_id or not shipment_id:
             return ValidationResult(
                rule_id=rule.id,
                is_valid=False,
                message="Missing farm_id or shipment_id for traceability check."
             )
             
        # Use hard Python logic through the TraceabilityVerifier
        is_valid_check, message = self.verifier.verify_farm_in_supply_chain(farm_id, shipment_id)
        
        return ValidationResult(
            rule_id=rule.id,
            is_valid=is_valid_check,
            message=message
        )
