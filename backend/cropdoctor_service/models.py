"""Pydantic models for CropDoctor AI pipeline."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class QualityResult(BaseModel):
    score: float = Field(ge=0, le=1)
    status: str  # good | warning | bad
    message: str
    blur_score: float = 0
    brightness: float = 0
    resolution_w: int = 0
    resolution_h: int = 0


class PredictionItem(BaseModel):
    label: str
    confidence: float
    rank: int = 0


class RAGChunk(BaseModel):
    text: str
    chunk_id: str = ""
    metadata: Dict[str, Any] = Field(default_factory=dict)
    rerank_score: Optional[float] = None


class DiagnosisResult(BaseModel):
    diagnosis: str
    confidence: float = Field(ge=0, le=1)
    severity: str  # low | medium | high
    reasoning: List[str] = Field(default_factory=list)
    recommended_actions: List[str] = Field(default_factory=list)
    follow_up_questions: List[str] = Field(default_factory=list)
    safety_notes: List[str] = Field(default_factory=list)


class ValidationResult(BaseModel):
    is_valid: bool = True
    score: int = 100
    violations: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    risk_level: str = "low"  # low | medium | high | critical


class AgentStep(BaseModel):
    layer: int
    name: str
    status: str  # done | error | skipped
    message: str
    latency_ms: int = 0


class ProcessedImage(BaseModel):
    path: str = ""
    width: int = 0
    height: int = 0
    format: str = ""


class AnalyzeResponse(BaseModel):
    request_id: str
    trace_id: str
    image_quality: QualityResult
    top_predictions: List[PredictionItem]
    rag_context: List[RAGChunk] = Field(default_factory=list)
    diagnosis: DiagnosisResult
    validation: ValidationResult
    agent_steps: List[AgentStep]
    model_info: Dict[str, Any] = Field(default_factory=dict)