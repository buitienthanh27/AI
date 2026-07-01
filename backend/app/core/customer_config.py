import datetime
import json
import os
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


CONFIG_FILE = os.getenv("CUSTOMER_CONFIG_FILE", "customer_configs.json")


class CustomerConfigUpdate(BaseModel):
    system_prompt: Optional[str] = None
    business_rules: Optional[Dict[str, Any]] = None
    notes: Optional[str] = None


class CustomerConfigRecord(BaseModel):
    domain_id: str
    system_prompt: str = ""
    business_rules: Dict[str, Any] = Field(default_factory=lambda: {"rules": []})
    notes: str = ""
    updated_at: Optional[str] = None


def _load_store() -> Dict[str, Dict[str, Any]]:
    if not os.path.exists(CONFIG_FILE):
        return {}

    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return {}


def _save_store(store: Dict[str, Dict[str, Any]]):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(store, f, ensure_ascii=False, indent=2)


def get_customer_config(domain_id: str) -> CustomerConfigRecord:
    store = _load_store()
    data = store.get(domain_id, {})
    return CustomerConfigRecord(domain_id=domain_id, **data)


def update_customer_config(domain_id: str, update: CustomerConfigUpdate) -> CustomerConfigRecord:
    store = _load_store()
    current = get_customer_config(domain_id).model_dump(exclude={"domain_id"})
    incoming = update.model_dump(exclude_unset=True)

    next_config = {
        **current,
        **incoming,
        "updated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    store[domain_id] = next_config
    _save_store(store)
    return CustomerConfigRecord(domain_id=domain_id, **next_config)


def reset_customer_config(domain_id: str) -> CustomerConfigRecord:
    store = _load_store()
    if domain_id in store:
        del store[domain_id]
        _save_store(store)
    return get_customer_config(domain_id)


def validate_customer_rules(business_rules: Dict[str, Any]) -> Dict[str, Any]:
    errors = []

    if not isinstance(business_rules, dict):
        errors.append("business_rules phải là JSON object.")
        return {"is_valid": False, "errors": errors}

    rules = business_rules.get("rules")
    if not isinstance(rules, list):
        errors.append("business_rules phải có dạng {'rules': [...]}.")
        return {"is_valid": False, "errors": errors}

    for index, rule in enumerate(rules):
        if not isinstance(rule, dict):
            errors.append(f"Rule #{index + 1} phải là object.")
            continue

        if not rule.get("id"):
            errors.append(f"Rule #{index + 1} thiếu id.")
        if not rule.get("condition"):
            errors.append(f"Rule {rule.get('id', index + 1)} thiếu condition.")
        if rule.get("severity", "medium") not in ["critical", "high", "medium", "low"]:
            errors.append(f"Rule {rule.get('id', index + 1)} có severity không hợp lệ.")
        if not rule.get("message"):
            errors.append(f"Rule {rule.get('id', index + 1)} thiếu message.")

    return {
        "is_valid": len(errors) == 0,
        "errors": errors,
        "rules_count": len(rules),
    }


def apply_customer_overrides(config: Dict[str, Any]) -> Dict[str, Any]:
    domain_id = config["domain"]["domainId"]
    customer_config = get_customer_config(domain_id)
    merged = dict(config)

    if customer_config.system_prompt.strip():
        merged["prompts"] = f"{config.get('prompts', '')}\n\n# Customer system prompt\n{customer_config.system_prompt.strip()}"

    if customer_config.business_rules.get("rules"):
        merged["businessRules"] = customer_config.business_rules

    merged["customerConfig"] = customer_config.model_dump()
    return merged
