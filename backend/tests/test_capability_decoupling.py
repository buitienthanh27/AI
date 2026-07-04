import pytest
import os

def test_capability_registry_workflow_loading():
    """
    BDD Test:
    Given the capability registry is initialized
    When we ask for the 'agriculture' capability's workflow named 'eudr_compliance'
    Then it should return the workflow definition dictionary without hardcoding the python module
    """
    from registries.capability_registry import CapabilityRegistry
    
    registry = CapabilityRegistry()
    # It auto-loads in __init__
    
    agri_cap = registry.get_capability("agriculture")
    assert agri_cap is not None, "Agriculture capability should be loaded"
    
    workflow_def = registry.get_workflow("agriculture", "eudr_compliance")
    assert workflow_def is not None, "Should return EUDR workflow definition"
    assert getattr(workflow_def, "name", None) == "EUDR Compliance Check", "Should be the EUDR workflow"
