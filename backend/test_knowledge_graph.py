import sys
import os
import pytest

# Add backend directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from domain_packs.agriculture.knowledge.graph import AgricultureKnowledgeGraph
from domain_packs.agriculture.verification.evidence_verifier import CrossDocumentVerifier, TraceabilityVerifier
from validation.evaluators.knowledge_evaluator import KnowledgeGraphEvaluator
from validation.models import Rule

def test_knowledge_graph_provenance():
    # 1. Init graph
    graph = AgricultureKnowledgeGraph()
    
    # 2. Add Supply chain: Farm_A -> Lot_1 -> Shipment_X
    graph.add_farm_to_lot("Farm_A", "Lot_1")
    graph.add_lot_to_shipment("Lot_1", "Shipment_X")
    
    # 3. Add Supply chain: Farm_B -> Lot_2 -> Shipment_X
    graph.add_farm_to_lot("Farm_B", "Lot_2")
    graph.add_lot_to_shipment("Lot_2", "Shipment_X")
    
    # 4. Add isolated supply chain: Farm_C -> Lot_3 -> Shipment_Y
    graph.add_farm_to_lot("Farm_C", "Lot_3")
    graph.add_lot_to_shipment("Lot_3", "Shipment_Y")

    # Test Provenance of Shipment X (should be Farm A and Farm B)
    provenance = graph.get_provenance("Shipment_X")
    assert "Farm_A" in provenance
    assert "Farm_B" in provenance
    assert "Farm_C" not in provenance
    
    # Test Affected Shipments if Farm A is compromised
    affected = graph.get_affected_shipments("Farm_A")
    assert "Shipment_X" in affected
    assert "Shipment_Y" not in affected

def test_cross_document_verifier():
    match, msg = CrossDocumentVerifier.verify_entity_match("CERT-12345", "cert-12345 ")
    assert match is True
    
    match, msg = CrossDocumentVerifier.verify_entity_match("CERT-12345", "CERT-99999")
    assert match is False

def test_traceability_verifier():
    graph = AgricultureKnowledgeGraph()
    graph.add_farm_to_lot("Farm_A", "Lot_1")
    graph.add_lot_to_shipment("Lot_1", "Shipment_X")
    
    verifier = TraceabilityVerifier(graph)
    
    # Valid traceability
    is_valid, msg = verifier.verify_farm_in_supply_chain("Farm_A", "Shipment_X")
    assert is_valid is True
    
    # Invalid traceability
    is_valid, msg = verifier.verify_farm_in_supply_chain("Farm_B", "Shipment_X")
    assert is_valid is False
    assert "Farm 'Farm_B' does not exist" in msg

import asyncio

def test_knowledge_evaluator():
    graph = AgricultureKnowledgeGraph()
    graph.add_farm_to_lot("Farm_A", "Lot_1")
    graph.add_lot_to_shipment("Lot_1", "Shipment_X")
    
    evaluator = KnowledgeGraphEvaluator(graph)
    rule = Rule(
        id="rule-1",
        name="Traceability Check",
        type="traceability",
        evaluator="knowledge_evaluator",
        target_field="farm_id",
        condition={"check": "in_supply_chain"}
    )
    
    # Valid data
    data = {"farm_id": "Farm_A", "shipment_id": "Shipment_X"}
    result = asyncio.run(evaluator.evaluate(rule, data, {}))
    assert result.is_valid is True
    
    # Invalid data
    data = {"farm_id": "Farm_B", "shipment_id": "Shipment_X"}
    result = asyncio.run(evaluator.evaluate(rule, data, {}))
    assert result.is_valid is False

if __name__ == "__main__":
    test_knowledge_graph_provenance()
    test_cross_document_verifier()
    test_traceability_verifier()
    print("All Knowledge Graph tests passed!")
