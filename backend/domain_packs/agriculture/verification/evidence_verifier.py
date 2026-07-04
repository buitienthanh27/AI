from typing import Dict, Any, Tuple
from domain_packs.agriculture.knowledge.graph import AgricultureKnowledgeGraph

class CrossDocumentVerifier:
    """
    Verifies consistencies between two different documents or data sources.
    Example: Verifies if the Certificate ID in a Transport Document matches the Farm's Certificate.
    """
    
    @staticmethod
    def verify_entity_match(entity_doc_a: str, entity_doc_b: str) -> Tuple[bool, str]:
        """
        Hard logic comparison between two entity strings.
        """
        if not entity_doc_a or not entity_doc_b:
            return False, "Missing entity for comparison."
            
        a_clean = str(entity_doc_a).strip().upper()
        b_clean = str(entity_doc_b).strip().upper()
        
        if a_clean == b_clean:
            return True, "Entities match exactly."
        else:
            return False, f"Mismatch: '{entity_doc_a}' != '{entity_doc_b}'"

class TraceabilityVerifier:
    """
    Uses the AgricultureKnowledgeGraph to verify supply chain continuity.
    """
    def __init__(self, graph: AgricultureKnowledgeGraph):
        self.graph = graph

    def verify_farm_in_supply_chain(self, farm_id: str, shipment_id: str) -> Tuple[bool, str]:
        """
        Verifies if a specific farm is part of the provenance of a shipment.
        """
        # Ensure nodes exist
        if not self.graph.graph.has_node(farm_id):
            return False, f"Farm '{farm_id}' does not exist in the supply chain knowledge graph."
        if not self.graph.graph.has_node(shipment_id):
            return False, f"Shipment '{shipment_id}' does not exist in the supply chain knowledge graph."

        provenance_farms = self.graph.get_provenance(shipment_id)
        
        if farm_id in provenance_farms:
            return True, f"Farm '{farm_id}' is a verified source for Shipment '{shipment_id}'."
        else:
            return False, f"Farm '{farm_id}' is NOT part of the supply chain for Shipment '{shipment_id}'."
