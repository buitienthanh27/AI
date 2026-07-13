from fastapi.testclient import TestClient

import api.v1.eudr as eudr_router
from main import app
from domain_packs.agriculture.eudr_case_service import (
    EudrCaseService,
    JSONFileEudrCaseRepository,
)
from domain_packs.agriculture.eudr_service import (
    EudrAssessmentRequest,
    EudrComplianceService,
)


def test_eudr_service_exposes_only_coffee_and_rubber_profiles():
    service = EudrComplianceService()

    profiles = service.list_profiles()

    assert [profile.commodity for profile in profiles] == ["coffee", "rubber"]
    assert profiles[0].display_name == "Coffee"
    assert profiles[1].display_name == "Rubber"
    assert "farm_plot_geojson" in profiles[0].required_evidence
    assert "tapping_block_map" in profiles[1].required_evidence


def test_eudr_assessment_blocks_missing_geolocation_for_coffee():
    service = EudrComplianceService()
    request = EudrAssessmentRequest(
        commodity="coffee",
        supplier_name="Dak Lak Cooperative",
        batch_code="COF-2026-001",
        country_of_production="Vietnam",
        total_area_ha=12.5,
        production_volume_kg=26000,
        evidence_documents=["land_use_certificate", "purchase_contract"],
        plots=[],
    )

    assessment = service.assess(request)

    assert assessment.commodity == "coffee"
    assert assessment.risk_level == "blocked"
    assert assessment.readiness_score < 70
    assert any(finding.rule_id == "EUDR-GEO-001" for finding in assessment.findings)
    assert assessment.workflow_stages[0].status == "complete"
    assert assessment.workflow_stages[-1].status == "blocked"


def test_eudr_assessment_warns_on_rubber_yield_and_missing_tapping_map():
    service = EudrComplianceService()
    request = EudrAssessmentRequest(
        commodity="rubber",
        supplier_name="Mekong Rubber Estate",
        batch_code="RUB-2026-004",
        country_of_production="Vietnam",
        total_area_ha=5,
        production_volume_kg=22000,
        evidence_documents=["land_use_certificate", "factory_delivery_note"],
        plots=[
            {
                "plot_id": "PLOT-01",
                "geometry_type": "Polygon",
                "coordinates": [[[106.123456, 11.123456], [106.123999, 11.123456], [106.123999, 11.123999], [106.123456, 11.123456]]],
                "deforestation_alerts_after_2020": False,
            }
        ],
    )

    assessment = service.assess(request)

    assert assessment.commodity == "rubber"
    assert assessment.risk_level == "high"
    assert any(finding.rule_id == "EUDR-YIELD-001" for finding in assessment.findings)
    assert any(finding.rule_id == "EUDR-DOC-RUBBER-001" for finding in assessment.findings)


def test_eudr_api_profiles_and_assessment_endpoints():
    client = TestClient(app)

    profiles_response = client.get("/api/v1/eudr/profiles")
    assert profiles_response.status_code == 200
    assert [item["commodity"] for item in profiles_response.json()] == ["coffee", "rubber"]

    cases_response = client.get("/api/v1/eudr/cases")
    assert cases_response.status_code == 200
    assert isinstance(cases_response.json(), list)

    assessment_response = client.post(
        "/api/v1/eudr/assess",
        json={
            "commodity": "coffee",
            "supplier_name": "Gia Lai Coffee Group",
            "batch_code": "COF-2026-002",
            "country_of_production": "Vietnam",
            "total_area_ha": 8,
            "production_volume_kg": 9800,
            "evidence_documents": [
                "farm_plot_geojson",
                "land_use_certificate",
                "purchase_contract",
                "farmer_list",
                "processing_record",
            ],
            "plots": [
                {
                    "plot_id": "GL-01",
                    "geometry_type": "Polygon",
                    "coordinates": [[[108.123456, 13.123456], [108.123999, 13.123456], [108.123999, 13.123999], [108.123456, 13.123456]]],
                    "deforestation_alerts_after_2020": False,
                }
            ],
        },
    )

    assert assessment_response.status_code == 200
    body = assessment_response.json()
    assert body["commodity"] == "coffee"
    assert body["readiness_score"] >= 80
    assert body["workflow_stages"][-1]["name"] == "DDS approval"


def test_eudr_api_case_export_endpoint(monkeypatch, tmp_path):
    monkeypatch.setattr(
        eudr_router,
        "case_service",
        EudrCaseService(repository=JSONFileEudrCaseRepository(tmp_path / "cases.json")),
    )
    client = TestClient(app)

    create_response = client.post(
        "/api/v1/eudr/cases",
        json={
            "commodity": "rubber",
            "supplier_name": "Mekong Rubber Estate",
            "batch_code": "RUB-2026-020",
            "country_of_production": "Vietnam",
            "total_area_ha": 10,
            "production_volume_kg": 18000,
            "evidence_documents": [
                "farm_plot_geojson",
                "land_use_certificate",
                "purchase_contract",
                "farmer_list",
                "tapping_block_map",
                "factory_delivery_note",
                "dry_rubber_content_report",
            ],
            "plots": [
                {
                    "plot_id": "RB-01",
                    "geometry_type": "Polygon",
                    "coordinates": [[[106.123456, 11.123456], [106.123999, 11.123456], [106.123999, 11.123999], [106.123456, 11.123456]]],
                    "deforestation_alerts_after_2020": False,
                }
            ],
        },
    )
    case_id = create_response.json()["case_id"]

    export_response = client.get(f"/api/v1/eudr/cases/{case_id}/export")

    assert export_response.status_code == 200
    body = export_response.json()
    assert body["format_version"] == "greentrace-eudr-export-v1"
    assert body["file_name"] == "greentrace-eudr-rubber-rub2026020-dds.json"
    assert body["dds_sections"]["commodity"] == "rubber"
    assert body["integrity"]["plot_count"] == 1


def test_eudr_api_attach_and_list_case_evidence(monkeypatch, tmp_path):
    monkeypatch.setattr(
        eudr_router,
        "case_service",
        EudrCaseService(repository=JSONFileEudrCaseRepository(tmp_path / "cases.json")),
    )
    client = TestClient(app)
    create_response = client.post(
        "/api/v1/eudr/cases",
        json={
            "commodity": "coffee",
            "supplier_name": "Dak Lak Cooperative",
            "batch_code": "COF-2026-030",
            "country_of_production": "Vietnam",
            "total_area_ha": 12,
            "production_volume_kg": 20000,
            "evidence_documents": ["farm_plot_geojson"],
            "plots": [
                {
                    "plot_id": "DL-01",
                    "geometry_type": "Polygon",
                    "coordinates": [[[108.123456, 13.123456], [108.123999, 13.123456], [108.123999, 13.123999], [108.123456, 13.123456]]],
                    "deforestation_alerts_after_2020": False,
                }
            ],
        },
    )
    case_id = create_response.json()["case_id"]

    attach_response = client.post(
        f"/api/v1/eudr/cases/{case_id}/evidence",
        json={
            "evidence_key": "land_use_certificate",
            "document_id": "doc-land-030",
            "file_name": "land-use-certificate.pdf",
            "document_type": "certificate",
            "source_system": "vrg-dms",
            "issuer": "Local land office",
            "issued_at": "2026-06-30",
            "sha256": "7" * 64,
            "notes": "Uploaded from DMS.",
            "actor": "compliance.operator",
        },
    )
    evidence_response = client.get(f"/api/v1/eudr/cases/{case_id}/evidence")

    assert attach_response.status_code == 200
    assert "land_use_certificate" in attach_response.json()["request"]["evidence_documents"]
    assert attach_response.json()["audit_events"][-1]["action"] == "evidence_attached"
    assert evidence_response.status_code == 200
    assert evidence_response.json()[0]["document_id"] == "doc-land-030"
