import pytest
import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from validation.models import Rule
from validation.engine import validation_platform
from validation.engine import validation_platform

def test_validation_platform_static_rule():
    data = {"farmer_name": "Nguyen Van A", "farm_size": 1.5}
    rules_config = {
        "rules": [
            {
                "id": "RULE_001",
                "name": "Check farm size",
                "evaluator": "static",
                "severity": "medium",
                "condition": {
                    "field": "farm_size",
                    "operator": ">",
                    "value": 1.0
                }
            }
        ]
    }
    
    report = asyncio.run(validation_platform.validate(data, rules_config))
    assert report.is_valid is True
    assert report.score == 100
    assert len(report.violations) == 0

def test_validation_platform_tool_rule():
    data = {"totalWeightKg": 5000, "farmersCount": 1, "plotsCount": 1, "yieldPerHa": 10, "pricePerKg": 500}
    rules_config = {
        "rules": [
            {
                "id": "RULE_002",
                "name": "Check anomaly",
                "evaluator": "tool",
                "severity": "high",
                "condition": {
                    "tool": "anomaly"
                }
            }
        ]
    }
    
    report = asyncio.run(validation_platform.validate(data, rules_config))
    # the tool is untrained so it returns is_anomaly=False by default
    assert report.is_valid is True
    assert "RULE_002" in report.tool_results
