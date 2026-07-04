import sys
import os

# Add backend to path
sys.path.append(os.path.abspath("."))
from app.core.domain_config import load_domain_config
from registries.capability_registry import get_capability_registry

registry = get_capability_registry()
print("Loaded packs:", registry.list_packs())
try:
    print("Trying 07-agriculture-eudr...")
    config = load_domain_config("07-agriculture-eudr")
    print("Success:", config["domain"]["displayName"])
except Exception as e:
    print("Error:", e)
