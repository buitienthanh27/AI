import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

class Rule(BaseModel):
    id: str
    name: str
    severity: str = Field(default="medium", description="critical, high, medium, low")
    category: str = Field(default="general", description="compliance, data_integrity, risk, etc.")
    evaluator: str = Field(description="static, tool, ai")
    condition: Dict[str, Any] = Field(default_factory=dict, description="Rule conditions or tool config")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Extra metadata like tool name or prompt name")
    description: Optional[str] = None
    suggested_action: Optional[str] = None
    weight: int = Field(default=10, description="Penalty weight if failed")

class RiskFlag(BaseModel):
    id: str
    domain_id: str
    name: str
    severity: str
    message: str
    suggested_action: Optional[str] = None
    detection_method: str
    details: Dict[str, Any] = Field(default_factory=dict)

class ValidationResult(BaseModel):
    rule_id: str
    is_valid: bool
    score_penalty: int = 0
    message: str
    details: Dict[str, Any] = Field(default_factory=dict)
    risk_flag: Optional[RiskFlag] = None

class ValidationReport(BaseModel):
    is_valid: bool
    score: int = Field(ge=0, le=100)
    violations: List[Dict[str, Any]] = Field(default_factory=list)
    warnings: List[Dict[str, Any]] = Field(default_factory=list)
    risk_flags: List[RiskFlag] = Field(default_factory=list)
    confidence: float = Field(default=1.0)
    risk_level: str = Field(default="low")
    explanation: str = ""
    tool_results: Dict[str, Any] = Field(default_factory=dict)
    ai_reasoning: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime.datetime = Field(default_factory=datetime.datetime.now)
