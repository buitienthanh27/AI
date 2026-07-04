import json
import networkx as nx
from typing import List, Dict, Any, Optional

class AgricultureKnowledgeGraph:
    """
    In-memory Knowledge Graph for the Agriculture Domain using NetworkX.
    Nodes represent entities (Farm, Lot, Shipment, Certificate, Risk).
    Edges represent relationships (PRODUCES, CONTAINS, SHIPS, HAS_CERTIFICATE, HAS_RISK).
    """
    def __init__(self):
        self.graph = nx.DiGraph()

    def add_node(self, node_id: str, node_type: str, properties: Dict[str, Any] = None):
        """Adds a node to the graph with a specific type and properties."""
        if properties is None:
            properties = {}
        properties['type'] = node_type
        self.graph.add_node(node_id, **properties)

    def add_edge(self, source_id: str, target_id: str, relation: str, properties: Dict[str, Any] = None):
        """Adds a directed edge between two nodes."""
        if properties is None:
            properties = {}
        properties['relation'] = relation
        self.graph.add_edge(source_id, target_id, **properties)

    # Specific helper methods for agriculture
    def add_farm_to_lot(self, farm_id: str, lot_id: str):
        """Farm PRODUCES Lot"""
        self.add_node(farm_id, "Farm")
        self.add_node(lot_id, "Lot")
        self.add_edge(farm_id, lot_id, "PRODUCES")

    def add_lot_to_shipment(self, lot_id: str, shipment_id: str):
        """Shipment CONTAINS Lot"""
        self.add_node(lot_id, "Lot")
        self.add_node(shipment_id, "Shipment")
        self.add_edge(shipment_id, lot_id, "CONTAINS") # Reverse direction to show shipment contains lot, or could be LOT PART_OF SHIPMENT. We'll use SHIPMENT CONTAINS LOT

    def get_affected_shipments(self, farm_id: str) -> List[str]:
        """
        If a farm is compromised/has a risk, find all shipments that contain lots from this farm.
        Path: Farm --PRODUCES--> Lot <--CONTAINS-- Shipment
        """
        shipments = set()
        if farm_id not in self.graph:
            return []
            
        for neighbor in self.graph.successors(farm_id):
            edge_data = self.graph.get_edge_data(farm_id, neighbor)
            if edge_data and edge_data.get('relation') == 'PRODUCES':
                lot_id = neighbor
                # Now find shipments containing this lot
                for pred in self.graph.predecessors(lot_id):
                    pred_edge = self.graph.get_edge_data(pred, lot_id)
                    if pred_edge and pred_edge.get('relation') == 'CONTAINS':
                        if self.graph.nodes[pred].get('type') == 'Shipment':
                            shipments.add(pred)
        return list(shipments)

    def get_provenance(self, shipment_id: str) -> List[str]:
        """
        Given a shipment, trace back to all farms that produced the lots within it.
        Path: Shipment --CONTAINS--> Lot <--PRODUCES-- Farm
        """
        farms = set()
        if shipment_id not in self.graph:
            return []
            
        for neighbor in self.graph.successors(shipment_id):
            edge_data = self.graph.get_edge_data(shipment_id, neighbor)
            if edge_data and edge_data.get('relation') == 'CONTAINS':
                lot_id = neighbor
                # Find farms that produced this lot
                for pred in self.graph.predecessors(lot_id):
                    pred_edge = self.graph.get_edge_data(pred, lot_id)
                    if pred_edge and pred_edge.get('relation') == 'PRODUCES':
                        if self.graph.nodes[pred].get('type') == 'Farm':
                            farms.add(pred)
        return list(farms)

    def save_to_json(self, filepath: str):
        """Serializes the graph to a JSON file."""
        data = nx.node_link_data(self.graph)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load_from_json(self, filepath: str):
        """Deserializes the graph from a JSON file."""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        self.graph = nx.node_link_graph(data)
