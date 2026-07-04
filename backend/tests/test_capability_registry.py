import os
import sys
import pytest

# Ensure backend directory is in the path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from registries.capability_registry import CapabilityRegistry

def test_capability_registry_loads_agriculture():
    registry = CapabilityRegistry()
    
    # Verify agriculture is loaded
    ag_cap = registry.get_capability("agriculture")
    assert ag_cap is not None, "Agriculture capability pack should be loaded."
    
    # Verify manifest details
    manifest = ag_cap.get("manifest", {})
    assert manifest.get("id") == "agriculture"
    assert "eudr_compliance" in manifest.get("capabilities", [])
    
    # Verify UI schemas are loaded
    ui = ag_cap.get("ui", {})
    assert "dashboard" in ui
    assert "form" in ui
    assert ui["dashboard"]["title"] == "Agriculture Dashboard"

def test_capability_registry_list_all():
    registry = CapabilityRegistry()
    caps = registry.list_capabilities()
    
    # We expect 7 capabilities
    assert len(caps) >= 7
    ids = [cap["id"] for cap in caps]
    expected_ids = ["agriculture", "healthcare", "education", "disaster", "innovation", "sme", "government"]
    for eid in expected_ids:
        assert eid in ids
