from __future__ import annotations

from dataclasses import asdict
from typing import Any, Literal

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from domain_packs.agriculture.eudr_case_service import (
    ApprovalDecision,
    EudrCaseService,
)
from domain_packs.agriculture.eudr_service import (
    EudrAssessmentRequest,
    EudrComplianceService,
)

router = APIRouter()
service = EudrComplianceService()
case_service = EudrCaseService(compliance_service=service)


class EudrPlotPayload(BaseModel):
    plot_id: str = Field(..., min_length=1)
    geometry_type: str = Field(..., min_length=1)
    coordinates: list[Any] = Field(default_factory=list)
    deforestation_alerts_after_2020: bool = False
    area_ha: float | None = None
    source: str = "operator_upload"


class EudrAssessmentPayload(BaseModel):
    commodity: str
    supplier_name: str
    batch_code: str
    country_of_production: str
    total_area_ha: float
    production_volume_kg: float
    evidence_documents: list[str] = Field(default_factory=list)
    plots: list[EudrPlotPayload] = Field(default_factory=list)
    operator_name: str = "GreenTrace Operator"
    tenant_id: str = "default"


class EudrDecisionPayload(BaseModel):
    decision: Literal["approved", "rejected"]
    actor: str = "compliance.manager"
    comment: str = ""


class EudrEvidencePayload(BaseModel):
    evidence_key: str = Field(..., min_length=1)
    document_id: str = Field(..., min_length=1)
    file_name: str = Field(..., min_length=1)
    document_type: str = "supporting_document"
    source_system: str = "operator_upload"
    issuer: str = ""
    issued_at: str = ""
    expires_at: str | None = None
    sha256: str = ""
    notes: str = ""
    actor: str = "compliance.operator"


def _payload_to_request(payload: EudrAssessmentPayload) -> EudrAssessmentRequest:
    return EudrAssessmentRequest(
        commodity=payload.commodity,
        supplier_name=payload.supplier_name,
        batch_code=payload.batch_code,
        country_of_production=payload.country_of_production,
        total_area_ha=payload.total_area_ha,
        production_volume_kg=payload.production_volume_kg,
        evidence_documents=payload.evidence_documents,
        plots=[plot.model_dump() for plot in payload.plots],
        operator_name=payload.operator_name,
        tenant_id=payload.tenant_id,
    )


@router.get("/profiles")
def list_profiles():
    return [asdict(profile) for profile in service.list_profiles()]


@router.get("/workspace")
def get_workspace_bootstrap():
    profiles = [asdict(profile) for profile in service.list_profiles()]
    return {
        "domain_id": "eudr-coffee-rubber",
        "name": "GreenTrace AI",
        "description": "EUDR readiness workspace for coffee and rubber batches.",
        "profiles": profiles,
        "workflow": [
            "Intake normalization",
            "Geolocation validation",
            "Deforestation cutoff check",
            "Evidence completeness",
            "Risk assessment review",
            "DDS approval",
        ],
        "risk_levels": ["low", "medium", "high", "blocked"],
        "default_tenant_id": "default",
    }


@router.post("/assess")
def assess(payload: EudrAssessmentPayload):
    try:
        request = _payload_to_request(payload)
        result = service.assess(request)
        return asdict(result)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/cases")
def list_cases():
    return [asdict(record) for record in case_service.list_cases()]


@router.post("/cases")
def create_case(payload: EudrAssessmentPayload):
    try:
        record = case_service.create_case(_payload_to_request(payload), actor=payload.operator_name)
        return asdict(record)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/cases/{case_id}")
def get_case(case_id: str):
    try:
        return asdict(case_service.get_case(case_id))
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/cases/{case_id}/export")
def export_case(case_id: str):
    try:
        return asdict(case_service.build_export_package(case_id))
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/cases/{case_id}/evidence")
def list_case_evidence(case_id: str):
    try:
        return [asdict(item) for item in case_service.get_case(case_id).evidence_records]
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/cases/{case_id}/evidence")
def attach_case_evidence(case_id: str, payload: EudrEvidencePayload):
    try:
        record = case_service.attach_evidence(
            case_id,
            payload.model_dump(exclude={"actor"}),
            actor=payload.actor,
        )
        return asdict(record)
    except ValueError as exc:
        detail = str(exc)
        status_code = 404 if "was not found" in detail else 400
        raise HTTPException(status_code=status_code, detail=detail) from exc


@router.post("/cases/{case_id}/decision")
def apply_decision(case_id: str, payload: EudrDecisionPayload):
    try:
        record = case_service.apply_decision(
            case_id,
            ApprovalDecision(
                decision=payload.decision,
                actor=payload.actor,
                comment=payload.comment,
            ),
        )
        return asdict(record)
    except ValueError as exc:
        detail = str(exc)
        status_code = 404 if "was not found" in detail else 400
        raise HTTPException(status_code=status_code, detail=detail) from exc
