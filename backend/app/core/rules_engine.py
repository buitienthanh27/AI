from typing import Any, Dict, List


SEVERITY_WEIGHTS = {
    "critical": 35,
    "high": 22,
    "medium": 12,
    "low": 5,
}


def _get_value(data: Dict[str, Any], field: str) -> Any:
    if field in data:
        return data[field]

    snake_field = "".join([f"_{c.lower()}" if c.isupper() else c for c in field]).lstrip("_")
    return data.get(snake_field)


def _is_empty(value: Any) -> bool:
    return value is None or value == "" or value == [] or value == {}


def _as_number(value: Any) -> float:
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        cleaned = value.replace(",", "").strip()
        return float(cleaned) if cleaned else 0
    return 0


def _evaluate_condition(condition: Dict[str, Any], data: Dict[str, Any]) -> bool:
    if "all" in condition:
        return all(_evaluate_condition(item, data) for item in condition["all"])
    if "any" in condition:
        return any(_evaluate_condition(item, data) for item in condition["any"])

    field = condition.get("field")
    operator = condition.get("operator")
    expected = condition.get("value")
    actual = _get_value(data, field) if field else None

    if operator == "is_empty":
        return _is_empty(actual)
    if operator == "is_not_empty":
        return not _is_empty(actual)
    if operator == "==":
        return actual == expected
    if operator == "!=":
        return actual != expected
    if operator == ">":
        return _as_number(actual) > _as_number(expected)
    if operator == ">=":
        return _as_number(actual) >= _as_number(expected)
    if operator == "<":
        return _as_number(actual) < _as_number(expected)
    if operator == "<=":
        return _as_number(actual) <= _as_number(expected)
    if operator == "missing_geojson":
        return _is_empty(actual)

    return False


def _readiness_score(risk_flags: List[Dict[str, Any]]) -> Dict[str, Any]:
    severity_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
    total_penalty = 0

    for flag in risk_flags:
        severity = str(flag.get("severity", "medium")).lower()
        if severity not in severity_counts:
            severity = "medium"

        severity_counts[severity] += 1
        total_penalty += SEVERITY_WEIGHTS[severity]

    score = max(0, 100 - total_penalty)
    status = "ready"
    if severity_counts["critical"] > 0 or score < 55:
        status = "blocked"
    elif severity_counts["high"] > 0 or score < 80:
        status = "needs_review"

    return {
        "readiness_score": score,
        "readiness_status": status,
        "severity_counts": severity_counts,
        "total_penalty": total_penalty,
    }


def validate_rules(domain_id: str, data: Dict[str, Any], business_rules: Dict[str, Any]) -> Dict[str, Any]:
    errors: List[str] = []
    warnings: List[str] = []
    risk_flags: List[Dict[str, Any]] = []
    recommendations: List[str] = []

    # PyTorch Anomaly Detection (EUDR specific)
    if domain_id == "07-agriculture-eudr":
        try:
            from app.core.anomaly_detector import anomaly_detector
            anomaly_result = anomaly_detector.detect(
                record=data,
                feature_names=["totalWeightKg", "farmersCount", "plotsCount", "yieldPerHa", "pricePerKg"],
            )
            if anomaly_result.get("is_anomaly"):
                risk_flag = {
                    "id": "ANOMALY_DETECTION",
                    "domain_id": domain_id,
                    "name": "Phát hiện dữ liệu bất thường",
                    "severity": "high",
                    "message": f"AI phát hiện dữ liệu bất thường (score: {anomaly_result['anomaly_score']})",
                    "suggested_action": "Kiểm tra lại dữ liệu sản lượng và diện tích vùng trồng",
                    "detection_method": "pytorch_autoencoder",
                    "details": anomaly_result,
                }
                risk_flags.append(risk_flag)
                errors.append(risk_flag["message"])
                recommendations.append(risk_flag["suggested_action"])
        except Exception as e:
            print(f"[Anomaly] Detection error: {e}")
            pass

    for rule in business_rules.get("rules", []):
        if not _evaluate_condition(rule.get("condition", {}), data):
            continue

        severity = str(rule.get("severity", "medium")).lower()
        message = rule.get("message", "Phát hiện vấn đề cần rà soát.")
        suggested_action = rule.get("suggestedAction")
        risk_flag = {
            "id": rule.get("id"),
            "domain_id": domain_id,
            "name": rule.get("name"),
            "severity": severity,
            "message": message,
            "suggested_action": suggested_action,
        }
        risk_flags.append(risk_flag)

        if severity in ["critical", "high"]:
            errors.append(message)
        else:
            warnings.append(message)

        if suggested_action:
            recommendations.append(suggested_action)

    readiness = _readiness_score(risk_flags)

    return {
        "is_valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "risk_flags": risk_flags,
        "recommendations": recommendations,
        **readiness,
    }
