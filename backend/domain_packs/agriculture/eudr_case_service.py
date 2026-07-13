from __future__ import annotations

import json
import hashlib
from dataclasses import asdict, dataclass, field, replace
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

from domain_packs.agriculture.eudr_service import (
    ComplianceFinding,
    EudrAssessment,
    EudrAssessmentRequest,
    EudrComplianceService,
    WorkflowStage,
)


ApprovalStatus = Literal["pending", "approved", "rejected"]
DecisionValue = Literal["approved", "rejected"]


@dataclass(frozen=True)
class ApprovalDecision:
    decision: DecisionValue
    actor: str
    comment: str


@dataclass(frozen=True)
class AuditEvent:
    timestamp: str
    action: str
    actor: str
    comment: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class EudrDdsDraft:
    dds_id: str
    status: str
    generated_at: str
    sections: dict[str, Any]


@dataclass(frozen=True)
class EudrEvidenceRecord:
    evidence_key: str
    document_id: str
    file_name: str
    document_type: str
    source_system: str
    issuer: str
    issued_at: str
    expires_at: str | None
    sha256: str
    status: str
    notes: str
    attached_by: str
    attached_at: str


@dataclass(frozen=True)
class EudrCaseRecord:
    case_id: str
    tenant_id: str
    approval_status: ApprovalStatus
    request: EudrAssessmentRequest
    assessment: EudrAssessment
    dds_draft: EudrDdsDraft
    audit_events: list[AuditEvent]
    created_at: str
    updated_at: str
    evidence_records: list[EudrEvidenceRecord] = field(default_factory=list)


@dataclass(frozen=True)
class EudrExportPackage:
    package_id: str
    format_version: str
    generated_at: str
    file_name: str
    case_id: str
    tenant_id: str
    dds_id: str
    approval_status: ApprovalStatus
    dds_status: str
    commodity: str
    assessment_summary: dict[str, Any]
    dds_sections: dict[str, Any]
    evidence_manifest: list[dict[str, Any]]
    plot_manifest: list[dict[str, Any]]
    findings: list[dict[str, Any]]
    audit_events: list[dict[str, Any]]
    integrity: dict[str, Any]


class JSONFileEudrCaseRepository:
    def __init__(self, path: Path | str = "backend/data/eudr_cases.json") -> None:
        self.path = Path(path)

    def list_cases(self) -> list[EudrCaseRecord]:
        return [self._record_from_dict(item) for item in self._load()]

    def get_case(self, case_id: str) -> EudrCaseRecord | None:
        for record in self.list_cases():
            if record.case_id == case_id:
                return record
        return None

    def save_case(self, record: EudrCaseRecord) -> EudrCaseRecord:
        records = self._load()
        serialized = self._record_to_dict(record)
        updated = False
        for index, item in enumerate(records):
            if item.get("case_id") == record.case_id:
                records[index] = serialized
                updated = True
                break
        if not updated:
            records.insert(0, serialized)
        self._save(records)
        return record

    def _load(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        with self.path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
        if not isinstance(data, list):
            return []
        return data

    def _save(self, records: list[dict[str, Any]]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("w", encoding="utf-8") as handle:
            json.dump(records, handle, ensure_ascii=False, indent=2)

    def _record_to_dict(self, record: EudrCaseRecord) -> dict[str, Any]:
        return asdict(record)

    def _record_from_dict(self, data: dict[str, Any]) -> EudrCaseRecord:
        assessment_data = data["assessment"]
        assessment = EudrAssessment(
            findings=[ComplianceFinding(**finding) for finding in assessment_data.get("findings", [])],
            workflow_stages=[
                WorkflowStage(**stage) for stage in assessment_data.get("workflow_stages", [])
            ],
            **{
                key: value
                for key, value in assessment_data.items()
                if key not in {"findings", "workflow_stages"}
            },
        )
        return EudrCaseRecord(
            case_id=data["case_id"],
            tenant_id=data.get("tenant_id", "default"),
            approval_status=data.get("approval_status", "pending"),
            request=EudrAssessmentRequest(**data["request"]),
            assessment=assessment,
            dds_draft=EudrDdsDraft(**data["dds_draft"]),
            audit_events=[AuditEvent(**event) for event in data.get("audit_events", [])],
            created_at=data["created_at"],
            updated_at=data["updated_at"],
            evidence_records=[
                EudrEvidenceRecord(**evidence)
                for evidence in data.get("evidence_records", [])
            ],
        )


class EudrCaseService:
    def __init__(
        self,
        repository: JSONFileEudrCaseRepository | None = None,
        compliance_service: EudrComplianceService | None = None,
    ) -> None:
        self.repository = repository or JSONFileEudrCaseRepository()
        self.compliance_service = compliance_service or EudrComplianceService()

    def list_cases(self) -> list[EudrCaseRecord]:
        return self.repository.list_cases()

    def get_case(self, case_id: str) -> EudrCaseRecord:
        record = self.repository.get_case(case_id)
        if not record:
            raise ValueError(f"EUDR case '{case_id}' was not found.")
        return record

    def create_case(self, request: EudrAssessmentRequest, actor: str = "system") -> EudrCaseRecord:
        now = self._now()
        assessment = self.compliance_service.assess(request)
        record = EudrCaseRecord(
            case_id=assessment.assessment_id,
            tenant_id=request.tenant_id,
            approval_status="pending",
            request=request,
            assessment=assessment,
            dds_draft=self._build_dds_draft(assessment, request),
            audit_events=[
                AuditEvent(
                    timestamp=now,
                    action="case_created",
                    actor=actor,
                    comment="EUDR assessment case created.",
                    metadata={
                        "risk_level": assessment.risk_level,
                        "readiness_score": assessment.readiness_score,
                    },
                )
            ],
            created_at=now,
            updated_at=now,
        )
        return self.repository.save_case(record)

    def apply_decision(self, case_id: str, decision: ApprovalDecision) -> EudrCaseRecord:
        record = self.get_case(case_id)
        if decision.decision == "approved" and record.assessment.risk_level == "blocked":
            raise ValueError("Cannot approve a blocked EUDR case. Resolve critical findings first.")

        now = self._now()
        dds_status = "approved" if decision.decision == "approved" else "revision_required"
        updated = replace(
            record,
            approval_status=decision.decision,
            dds_draft=replace(record.dds_draft, status=dds_status),
            audit_events=[
                *record.audit_events,
                AuditEvent(
                    timestamp=now,
                    action=f"decision_{decision.decision}",
                    actor=decision.actor,
                    comment=decision.comment,
                    metadata={"dds_status": dds_status},
                ),
            ],
            updated_at=now,
        )
        return self.repository.save_case(updated)

    def attach_evidence(
        self,
        case_id: str,
        evidence: dict[str, Any],
        actor: str = "system",
    ) -> EudrCaseRecord:
        record = self.get_case(case_id)
        if record.approval_status == "approved":
            raise ValueError("Approved EUDR cases are locked. Create a revision before attaching evidence.")

        evidence_key = str(evidence.get("evidence_key", "")).strip()
        if not evidence_key:
            raise ValueError("Evidence key is required.")
        if evidence_key not in record.assessment.evidence_requirements:
            raise ValueError(f"Evidence key '{evidence_key}' is not required for this commodity.")

        now = self._now()
        evidence_record = EudrEvidenceRecord(
            evidence_key=evidence_key,
            document_id=str(evidence.get("document_id") or f"doc-{record.case_id}-{evidence_key}"),
            file_name=str(evidence.get("file_name") or evidence_key),
            document_type=str(evidence.get("document_type") or "supporting_document"),
            source_system=str(evidence.get("source_system") or "operator_upload"),
            issuer=str(evidence.get("issuer") or ""),
            issued_at=str(evidence.get("issued_at") or ""),
            expires_at=evidence.get("expires_at"),
            sha256=str(evidence.get("sha256") or ""),
            status=str(evidence.get("status") or "attached"),
            notes=str(evidence.get("notes") or ""),
            attached_by=actor,
            attached_at=now,
        )
        evidence_documents = list(dict.fromkeys([*record.request.evidence_documents, evidence_key]))
        updated_request = replace(record.request, evidence_documents=evidence_documents)
        updated_assessment = self.compliance_service.assess(updated_request)
        updated_evidence_records = [
            item for item in record.evidence_records if item.evidence_key != evidence_key
        ]
        updated_evidence_records.insert(0, evidence_record)
        updated = replace(
            record,
            request=updated_request,
            assessment=updated_assessment,
            dds_draft=self._build_dds_draft(updated_assessment, updated_request),
            audit_events=[
                *record.audit_events,
                AuditEvent(
                    timestamp=now,
                    action="evidence_attached",
                    actor=actor,
                    comment=f"Evidence attached for {evidence_key}.",
                    metadata={
                        "evidence_key": evidence_key,
                        "document_id": evidence_record.document_id,
                        "file_name": evidence_record.file_name,
                        "sha256": evidence_record.sha256,
                    },
                ),
            ],
            updated_at=now,
            evidence_records=updated_evidence_records,
        )
        return self.repository.save_case(updated)

    def build_export_package(self, case_id: str) -> EudrExportPackage:
        record = self.get_case(case_id)
        evidence_manifest = self._build_evidence_manifest(record)
        plot_manifest = self._build_plot_manifest(record)
        findings = [asdict(finding) for finding in record.assessment.findings]
        audit_events = [asdict(event) for event in record.audit_events]
        assessment_summary = {
            "assessment_id": record.assessment.assessment_id,
            "risk_level": record.assessment.risk_level,
            "readiness_score": record.assessment.readiness_score,
            "generated_at": record.assessment.generated_at,
            "recommendations": record.assessment.recommendations,
            "workflow_stages": [asdict(stage) for stage in record.assessment.workflow_stages],
        }
        integrity_payload = {
            "case_id": record.case_id,
            "tenant_id": record.tenant_id,
            "approval_status": record.approval_status,
            "dds_status": record.dds_draft.status,
            "assessment_summary": assessment_summary,
            "dds_sections": record.dds_draft.sections,
            "evidence_manifest": evidence_manifest,
            "plot_manifest": plot_manifest,
            "findings": findings,
            "audit_events": audit_events,
        }
        content_sha256 = hashlib.sha256(
            json.dumps(integrity_payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
        ).hexdigest()

        return EudrExportPackage(
            package_id=f"export-{record.case_id}",
            format_version="greentrace-eudr-export-v1",
            generated_at=self._now(),
            file_name=f"greentrace-{record.case_id}-dds.json",
            case_id=record.case_id,
            tenant_id=record.tenant_id,
            dds_id=record.dds_draft.dds_id,
            approval_status=record.approval_status,
            dds_status=record.dds_draft.status,
            commodity=record.assessment.commodity,
            assessment_summary=assessment_summary,
            dds_sections=record.dds_draft.sections,
            evidence_manifest=evidence_manifest,
            plot_manifest=plot_manifest,
            findings=findings,
            audit_events=audit_events,
            integrity={
                "content_sha256": content_sha256,
                "evidence_count": len(evidence_manifest),
                "missing_evidence_count": sum(1 for item in evidence_manifest if item["status"] == "missing"),
                "plot_count": len(plot_manifest),
                "finding_count": len(findings),
                "critical_finding_count": sum(1 for item in findings if item["severity"] == "critical"),
                "audit_event_count": len(audit_events),
            },
        )

    def _build_dds_draft(
        self,
        assessment: EudrAssessment,
        request: EudrAssessmentRequest,
    ) -> EudrDdsDraft:
        generated_at = self._now()
        return EudrDdsDraft(
            dds_id=f"dds-{assessment.assessment_id}",
            status="blocked" if assessment.risk_level == "blocked" else "draft_ready",
            generated_at=generated_at,
            sections={
                "operator_name": request.operator_name,
                "commodity": assessment.commodity,
                "supplier_name": assessment.supplier_name,
                "batch_code": assessment.batch_code,
                "country_of_production": request.country_of_production,
                "risk_level": assessment.risk_level,
                "readiness_score": assessment.readiness_score,
                "plot_count": len(request.plots),
                "evidence_requirements": assessment.evidence_requirements,
                "missing_evidence": assessment.missing_evidence,
                "findings": [asdict(finding) for finding in assessment.findings],
                "declaration_note": (
                    "Draft generated from deterministic GreenTrace checks. "
                    "Final DDS submission requires authorized human approval."
                ),
            },
        )

    def _build_evidence_manifest(self, record: EudrCaseRecord) -> list[dict[str, Any]]:
        attached = set(record.request.evidence_documents)
        records_by_key = {item.evidence_key: item for item in record.evidence_records}
        manifest = []
        for evidence_key in record.assessment.evidence_requirements:
            evidence_record = records_by_key.get(evidence_key)
            item = {
                "evidence_key": evidence_key,
                "required": True,
                "status": "attached" if evidence_key in attached else "missing",
            }
            if evidence_record:
                item.update(
                    {
                        "document_id": evidence_record.document_id,
                        "file_name": evidence_record.file_name,
                        "document_type": evidence_record.document_type,
                        "source_system": evidence_record.source_system,
                        "issuer": evidence_record.issuer,
                        "issued_at": evidence_record.issued_at,
                        "expires_at": evidence_record.expires_at,
                        "sha256": evidence_record.sha256,
                        "notes": evidence_record.notes,
                        "attached_at": evidence_record.attached_at,
                    }
                )
            manifest.append(item)
        return manifest

    def _build_plot_manifest(self, record: EudrCaseRecord) -> list[dict[str, Any]]:
        plot_manifest: list[dict[str, Any]] = []
        for index, plot in enumerate(record.request.plots, start=1):
            coordinates = plot.get("coordinates", [])
            plot_manifest.append(
                {
                    "plot_id": plot.get("plot_id") or f"plot-{index}",
                    "geometry_type": plot.get("geometry_type"),
                    "source": plot.get("source", "operator_upload"),
                    "area_ha": plot.get("area_ha"),
                    "deforestation_alerts_after_2020": bool(plot.get("deforestation_alerts_after_2020", False)),
                    "coordinate_points": self._count_coordinate_points(coordinates),
                }
            )
        return plot_manifest

    def _count_coordinate_points(self, coordinates: Any) -> int:
        if not isinstance(coordinates, list):
            return 0
        if len(coordinates) >= 2 and all(isinstance(value, (int, float)) for value in coordinates[:2]):
            return 1
        return sum(self._count_coordinate_points(item) for item in coordinates)

    def _now(self) -> str:
        return datetime.now(timezone.utc).isoformat()
