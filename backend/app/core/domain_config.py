import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List


DEFAULT_DOMAIN_ID = os.getenv("DEFAULT_DOMAIN_ID", "05-sme-productivity")


def _domain_root() -> Path:
    return Path(__file__).resolve().parents[3] / "domain-packs"


def _read_json(path: Path) -> Dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def _read_text(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


@lru_cache(maxsize=32)
def load_domain_config(domain_id: str = DEFAULT_DOMAIN_ID) -> Dict[str, Any]:
    domain_dir = _domain_root() / domain_id
    if not domain_dir.exists():
        raise ValueError(f"Không tìm thấy domain pack: {domain_id}")

    domain = _read_json(domain_dir / "domain.json")
    form_template = _read_json(domain_dir / domain["formTemplatePath"])
    extraction_schema = _read_json(domain_dir / domain["extractionSchemaPath"])
    business_rules = _read_json(domain_dir / domain["businessRulesPath"])
    prompts = _read_text(domain_dir / domain["promptPath"])
    report_template = _read_text(domain_dir / domain["reportTemplatePath"])

    return {
        "domain": domain,
        "formTemplate": form_template,
        "extractionSchema": extraction_schema,
        "businessRules": business_rules,
        "prompts": prompts,
        "reportTemplate": report_template,
        "domainPath": str(domain_dir),
    }


def list_domain_configs() -> List[Dict[str, Any]]:
    root = _domain_root()
    if not root.exists():
        return []

    domains = []
    for domain_file in sorted(root.glob("*/domain.json")):
        domain = _read_json(domain_file)
        domains.append(
            {
                "domainId": domain["domainId"],
                "name": domain["name"],
                "displayName": domain["displayName"],
                "description": domain.get("description", ""),
                "defaultCaseType": domain.get("defaultCaseType"),
            }
        )
    return domains
