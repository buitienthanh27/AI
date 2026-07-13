from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

from domain_packs.agriculture.eudr_case_service import (
    ApprovalDecision,
    EudrCaseService,
    JSONFileEudrCaseRepository,
)
from domain_packs.agriculture.eudr_service import EudrAssessmentRequest


def compliant_request() -> EudrAssessmentRequest:
    return EudrAssessmentRequest(
        commodity="coffee",
        supplier_name="Gia Lai Coffee Group",
        batch_code="COF-2026-010",
        country_of_production="Vietnam",
        total_area_ha=8,
        production_volume_kg=9800,
        evidence_documents=[
            "farm_plot_geojson",
            "land_use_certificate",
            "purchase_contract",
            "farmer_list",
            "processing_record",
            "harvest_log",
        ],
        plots=[
            {
                "plot_id": "GL-01",
                "geometry_type": "Polygon",
                "coordinates": [
                    [
                        [108.123456, 13.123456],
                        [108.123999, 13.123456],
                        [108.123999, 13.123999],
                        [108.123456, 13.123456],
                    ]
                ],
                "deforestation_alerts_after_2020": False,
            }
        ],
    )


def blocked_request() -> EudrAssessmentRequest:
    return EudrAssessmentRequest(
        commodity="rubber",
        supplier_name="Mekong Rubber Estate",
        batch_code="RUB-2026-099",
        country_of_production="Vietnam",
        total_area_ha=5,
        production_volume_kg=22000,
        evidence_documents=["land_use_certificate"],
        plots=[],
    )


def test_create_case_persists_assessment_dds_and_audit_log():
    with TemporaryDirectory() as tmp:
        repository = JSONFileEudrCaseRepository(Path(tmp) / "cases.json")
        service = EudrCaseService(repository=repository)

        record = service.create_case(compliant_request(), actor="compliance.operator")

        assert record.case_id == "eudr-coffee-cof2026010"
        assert record.approval_status == "pending"
        assert record.assessment.risk_level == "low"
        assert record.dds_draft.status == "draft_ready"
        assert record.dds_draft.sections["commodity"] == "coffee"
        assert record.audit_events[0].action == "case_created"

        reloaded = JSONFileEudrCaseRepository(Path(tmp) / "cases.json")
        assert [case.case_id for case in reloaded.list_cases()] == [record.case_id]


def test_blocked_case_cannot_be_approved():
    with TemporaryDirectory() as tmp:
        service = EudrCaseService(repository=JSONFileEudrCaseRepository(Path(tmp) / "cases.json"))
        record = service.create_case(blocked_request(), actor="gis.reviewer")

        with pytest.raises(ValueError, match="Cannot approve a blocked EUDR case"):
            service.apply_decision(
                record.case_id,
                ApprovalDecision(decision="approved", actor="compliance.manager", comment="Approve for export"),
            )


def test_rejected_case_updates_approval_status_dds_status_and_audit_log():
    with TemporaryDirectory() as tmp:
        service = EudrCaseService(repository=JSONFileEudrCaseRepository(Path(tmp) / "cases.json"))
        record = service.create_case(compliant_request(), actor="compliance.operator")

        updated = service.apply_decision(
            record.case_id,
            ApprovalDecision(decision="rejected", actor="compliance.manager", comment="Need supplier clarification"),
        )

        assert updated.approval_status == "rejected"
        assert updated.dds_draft.status == "revision_required"
        assert updated.audit_events[-1].action == "decision_rejected"
        assert updated.audit_events[-1].comment == "Need supplier clarification"


def test_export_package_contains_dds_manifest_integrity_and_audit_trail():
    with TemporaryDirectory() as tmp:
        service = EudrCaseService(repository=JSONFileEudrCaseRepository(Path(tmp) / "cases.json"))
        record = service.create_case(compliant_request(), actor="compliance.operator")
        service.apply_decision(
            record.case_id,
            ApprovalDecision(decision="approved", actor="compliance.manager", comment="Ready for DDS submission"),
        )

        package = service.build_export_package(record.case_id)

        assert package.format_version == "greentrace-eudr-export-v1"
        assert package.file_name == "greentrace-eudr-coffee-cof2026010-dds.json"
        assert package.case_id == record.case_id
        assert package.dds_id == "dds-eudr-coffee-cof2026010"
        assert package.approval_status == "approved"
        assert package.assessment_summary["risk_level"] == "low"
        assert package.dds_sections["supplier_name"] == "Gia Lai Coffee Group"
        assert package.evidence_manifest[0] == {
            "evidence_key": "farm_plot_geojson",
            "required": True,
            "status": "attached",
        }
        assert package.integrity["audit_event_count"] == 2
        assert package.integrity["missing_evidence_count"] == 0
        assert len(package.integrity["content_sha256"]) == 64


def test_attach_evidence_reassesses_case_and_updates_export_manifest():
    with TemporaryDirectory() as tmp:
        service = EudrCaseService(repository=JSONFileEudrCaseRepository(Path(tmp) / "cases.json"))
        record = service.create_case(blocked_request(), actor="gis.reviewer")

        updated = service.attach_evidence(
            record.case_id,
            {
                "evidence_key": "tapping_block_map",
                "document_id": "doc-tap-001",
                "file_name": "rubber-tapping-block-map.pdf",
                "document_type": "field_map",
                "source_system": "vrg-dms",
                "issuer": "Mekong Rubber GIS Team",
                "issued_at": "2026-07-01",
                "sha256": "8" * 64,
                "notes": "GIS team verified block map.",
            },
            actor="field.officer",
        )

        assert "tapping_block_map" in updated.request.evidence_documents
        assert "tapping_block_map" not in updated.assessment.missing_evidence
        assert updated.evidence_records[0].document_id == "doc-tap-001"
        assert updated.audit_events[-1].action == "evidence_attached"
        assert updated.audit_events[-1].metadata["evidence_key"] == "tapping_block_map"

        package = service.build_export_package(record.case_id)
        manifest_item = next(
            item for item in package.evidence_manifest if item["evidence_key"] == "tapping_block_map"
        )
        assert manifest_item["status"] == "attached"
        assert manifest_item["document_id"] == "doc-tap-001"
        assert manifest_item["sha256"] == "8" * 64
