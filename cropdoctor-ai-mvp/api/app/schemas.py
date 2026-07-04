from pydantic import BaseModel
from typing import List, Optional, Dict, Any


class ImageQuality(BaseModel):
    score: float
    status: str
    message: str


class PredictionItem(BaseModel):
    label: str
    confidence: float


class AgentLog(BaseModel):
    agent: str
    status: str
    message: str
    input_summary: Optional[str] = None
    output_summary: Optional[str] = None
    metadata: Dict[str, Any] = {}


class AnalyzeResponse(BaseModel):
    request_id: str
    image_quality: ImageQuality
    top_predictions: List[PredictionItem]
    diagnosis: str
    confidence: float
    severity: str
    reasoning: List[str]
    recommended_actions: List[str]
    follow_up_questions: List[str]
    safety_notes: List[str]
    agent_logs: List[AgentLog]
    model_info: Dict[str, Any]
