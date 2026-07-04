import os
import yaml
import json
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

class CapabilityRegistry:
    """
    Manages Business Capability Packs.
    Scans domain_packs directories, reads manifest.yaml, and loads necessary assets (UI schemas, etc).
    """
    def __init__(self, packs_dir: str = None):
        if packs_dir is None:
            # Default to backend/domain_packs
            self.packs_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "domain_packs")
        else:
            self.packs_dir = packs_dir
            
        self.capabilities: Dict[str, Dict[str, Any]] = {}
        self._load_all_packs()

    def _load_all_packs(self):
        """Scans the domain_packs directory for valid capability packs."""
        if not os.path.exists(self.packs_dir):
            logger.error(f"Packs directory not found: {self.packs_dir}")
            return

        for item in os.listdir(self.packs_dir):
            item_path = os.path.join(self.packs_dir, item)
            if os.path.isdir(item_path) and not item.startswith("_"):
                self._load_pack(item_path, item)

    def _load_pack(self, pack_path: str, folder_name: str):
        """Loads a single capability pack based on its manifest.yaml."""
        manifest_path = os.path.join(pack_path, "manifest.yaml")
        if not os.path.exists(manifest_path):
            logger.debug(f"Skipping {folder_name}: No manifest.yaml found.")
            return

        try:
            with open(manifest_path, 'r', encoding='utf-8') as f:
                manifest = yaml.safe_load(f)
            
            if not manifest or 'id' not in manifest:
                logger.warning(f"Invalid manifest in {folder_name}: Missing 'id'.")
                return

            pack_id = manifest['id']
            
            # Load UI Schemas
            ui_schemas = self._load_ui_schemas(pack_path)
            
            self.capabilities[pack_id] = {
                "manifest": manifest,
                "ui": ui_schemas,
                "folder_name": folder_name,
                "path": pack_path
            }
            logger.info(f"Successfully loaded capability pack: {pack_id} v{manifest.get('version', 'unknown')}")
        except Exception as e:
            logger.error(f"Error loading capability pack from {folder_name}: {e}")

    def _load_ui_schemas(self, pack_path: str) -> Dict[str, Any]:
        """Loads JSON schemas from the ui/ subdirectory."""
        ui_dir = os.path.join(pack_path, "ui")
        schemas = {}
        if os.path.exists(ui_dir) and os.path.isdir(ui_dir):
            for filename in os.listdir(ui_dir):
                if filename.endswith(".json"):
                    schema_name = filename[:-5] # remove .json
                    try:
                        with open(os.path.join(ui_dir, filename), 'r', encoding='utf-8') as f:
                            schemas[schema_name] = json.load(f)
                    except Exception as e:
                        logger.error(f"Error loading UI schema {filename} in {pack_path}: {e}")
        return schemas

    def get_capability(self, pack_id: str) -> Optional[Dict[str, Any]]:
        return self.capabilities.get(pack_id)

    def get_workflow(self, pack_id: str, workflow_name: str) -> Optional[Any]:
        """
        Dynamically loads a workflow definition from the specified domain pack.
        """
        import importlib
        
        cap = self.get_capability(pack_id)
        if not cap:
            logger.error(f"Capability pack '{pack_id}' not found.")
            return None
            
        module_path = f"domain_packs.{pack_id}.workflows.{workflow_name}"
        try:
            module = importlib.import_module(module_path)
            # Find the builder function, conventionally build_{name}_workflow 
            # or just look for the first function that returns a WorkflowDef
            for attr_name in dir(module):
                if attr_name.startswith("build_") and attr_name.endswith("_workflow"):
                    builder = getattr(module, attr_name)
                    return builder()
                    
            logger.error(f"No builder function found in {module_path}")
            return None
        except ImportError as e:
            logger.error(f"Failed to import workflow {workflow_name} from {pack_id}: {e}")
            return None

    def list_capabilities(self) -> List[Dict[str, Any]]:
        """Returns a list of all loaded capability summaries (manifest + UI schemas)."""
        return [
            {
                "id": pack_id,
                "manifest": data["manifest"],
                "ui": data["ui"]
            }
            for pack_id, data in self.capabilities.items()
        ]
