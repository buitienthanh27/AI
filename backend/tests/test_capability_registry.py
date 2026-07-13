import os
import sys
import pytest

# Ensure backend directory is in the path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from registries.capability_registry import CapabilityRegistry


def _write_pack(root, folder_name, pack_id):
    pack_dir = root / folder_name
    pack_dir.mkdir()
    (pack_dir / "manifest.yaml").write_text(
        f"id: {pack_id}\nname: {pack_id.title()}\nversion: 1.0.0\n",
        encoding="utf-8",
    )
    return pack_dir


def test_capability_registry_singleton_reuses_instance(tmp_path):
    from registries.capability_registry import (
        clear_capability_registry_cache,
        get_capability_registry,
    )

    _write_pack(tmp_path, "sample", "sample")
    clear_capability_registry_cache()

    try:
        registry_1 = get_capability_registry(str(tmp_path))
        registry_2 = get_capability_registry(str(tmp_path))

        assert registry_1 is registry_2
        assert registry_1.get_capability("sample") is not None
    finally:
        clear_capability_registry_cache()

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
