from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


SUPPORTED_COMMODITIES = ("coffee", "rubber")


@dataclass(frozen=True)
class CommodityProfile:
    commodity: str
    display_name: str
    description: str
    required_evidence: list[str]
    yield_warning_kg_per_ha: float
    yield_block_kg_per_ha: float
    material_forms: list[str]


@dataclass(frozen=True)
class EudrPlot:
    plot_id: str
    geometry_type: str
    coordinates: list[Any]
    deforestation_alerts_after_2020: bool = False
    area_ha: float | None = None
    source: str = "operator_upload"


@dataclass(frozen=True)
class EudrAssessmentRequest:
    commodity: str
    supplier_name: str
    batch_code: str
    country_of_production: str
    total_area_ha: float
    production_volume_kg: float
    evidence_documents: list[str] = field(default_factory=list)
    plots: list[dict[str, Any] | EudrPlot] = field(default_factory=list)
    operator_name: str = "GreenTrace Operator"
    tenant_id: str = "default"


@dataclass(frozen=True)
class ComplianceFinding:
    rule_id: str
    title: str
    severity: str
    message: str
    suggested_action: str
    evidence_key: str | None = None


@dataclass(frozen=True)
class WorkflowStage:
    name: str
    status: str
    owner: str
    description: str


@dataclass(frozen=True)
class EudrAssessment:
    assessment_id: str
    commodity: str
    supplier_name: str
    batch_code: str
    risk_level: str
    readiness_score: int
    findings: list[ComplianceFinding]
    missing_evidence: list[str]
    evidence_requirements: list[str]
    workflow_stages: list[WorkflowStage]
    recommendations: list[str]
    generated_at: str


class EudrComplianceService:
    """Deterministic EUDR readiness checks for coffee and rubber.

    This service intentionally avoids LLM decisions. AI/RAG can explain policy
    context around the result, but readiness scoring must stay replayable.
    """

    def __init__(self) -> None:
        self._profiles = {
            "coffee": CommodityProfile(
                commodity="coffee",
                display_name="Coffee",
                description="Coffee lots, farm plots, cooperative intake, processing records, and export-ready evidence.",
                required_evidence=[
                    "farm_plot_geojson",
                    "land_use_certificate",
                    "purchase_contract",
                    "farmer_list",
                    "processing_record",
                    "harvest_log",
                ],
                yield_warning_kg_per_ha=3500,
                yield_block_kg_per_ha=5500,
                material_forms=["cherry", "parchment", "green_bean", "roasted"],
            ),
            "rubber": CommodityProfile(
                commodity="rubber",
                display_name="Rubber",
                description="Rubber estates, tapping blocks, latex/cup lump/crumb rubber batches, and factory delivery evidence.",
                required_evidence=[
                    "farm_plot_geojson",
                    "land_use_certificate",
                    "purchase_contract",
                    "farmer_list",
                    "tapping_block_map",
                    "factory_delivery_note",
                    "dry_rubber_content_report",
                ],
                yield_warning_kg_per_ha=3000,
                yield_block_kg_per_ha=4200,
                material_forms=["latex", "cup_lump", "crumb_rubber", "rss_sheet"],
            ),
        }

    def list_profiles(self) -> list[CommodityProfile]:
        return [self._profiles[key] for key in SUPPORTED_COMMODITIES]

    def get_profile(self, commodity: str) -> CommodityProfile:
        normalized = commodity.strip().lower()
        if normalized not in self._profiles:
            supported = ", ".join(SUPPORTED_COMMODITIES)
            raise ValueError(f"Unsupported EUDR commodity '{commodity}'. Supported commodities: {supported}.")
        return self._profiles[normalized]

    def assess(self, request: EudrAssessmentRequest) -> EudrAssessment:
        profile = self.get_profile(request.commodity)
        plots = [self._coerce_plot(plot) for plot in request.plots]
        findings: list[ComplianceFinding] = []

        findings.extend(self._check_chain_of_custody(request))
        findings.extend(self._check_geolocation(plots))
        findings.extend(self._check_cutoff_alerts(plots))

        missing_evidence = [
            evidence
            for evidence in profile.required_evidence
            if evidence not in set(request.evidence_documents)
        ]
        if missing_evidence:
            findings.append(
                ComplianceFinding(
                    rule_id=f"EUDR-DOC-{profile.commodity.upper()}-001",
                    title=f"{profile.display_name} evidence pack is incomplete",
                    severity="high" if profile.commodity == "rubber" else "medium",
                    message=f"Missing required evidence: {', '.join(missing_evidence)}.",
                    suggested_action="Collect and attach the missing evidence before DDS approval.",
                    evidence_key="evidence_documents",
                )
            )

        findings.extend(self._check_yield(profile, request.total_area_ha, request.production_volume_kg))

        readiness_score = self._score(findings)
        risk_level = self._risk_level(findings, readiness_score)

        return EudrAssessment(
            assessment_id=self._assessment_id(request.batch_code, profile.commodity),
            commodity=profile.commodity,
            supplier_name=request.supplier_name,
            batch_code=request.batch_code,
            risk_level=risk_level,
            readiness_score=readiness_score,
            findings=findings,
            missing_evidence=missing_evidence,
            evidence_requirements=profile.required_evidence,
            workflow_stages=self._workflow_stages(findings, missing_evidence, risk_level),
            recommendations=self._recommendations(risk_level, findings),
            generated_at=datetime.now(timezone.utc).isoformat(),
        )

    def _coerce_plot(self, raw: dict[str, Any] | EudrPlot) -> EudrPlot:
        if isinstance(raw, EudrPlot):
            return raw
        return EudrPlot(
            plot_id=str(raw.get("plot_id") or raw.get("id") or "unknown_plot"),
            geometry_type=str(raw.get("geometry_type") or raw.get("type") or ""),
            coordinates=raw.get("coordinates") or [],
            deforestation_alerts_after_2020=bool(raw.get("deforestation_alerts_after_2020", False)),
            area_ha=raw.get("area_ha"),
            source=str(raw.get("source") or "operator_upload"),
        )

    def _check_chain_of_custody(self, request: EudrAssessmentRequest) -> list[ComplianceFinding]:
        missing = []
        if not request.supplier_name.strip():
            missing.append("supplier_name")
        if not request.batch_code.strip():
            missing.append("batch_code")
        if not request.country_of_production.strip():
            missing.append("country_of_production")

        if not missing:
            return []

        return [
            ComplianceFinding(
                rule_id="EUDR-TRACE-001",
                title="Batch chain of custody is incomplete",
                severity="critical",
                message=f"Missing chain-of-custody fields: {', '.join(missing)}.",
                suggested_action="Complete supplier, batch, and country data before starting risk assessment.",
                evidence_key="batch_identity",
            )
        ]

    def _check_geolocation(self, plots: list[EudrPlot]) -> list[ComplianceFinding]:
        if not plots:
            return [
                ComplianceFinding(
                    rule_id="EUDR-GEO-001",
                    title="Farm plot geolocation is missing",
                    severity="critical",
                    message="No farm plot geolocation was provided for this batch.",
                    suggested_action="Upload a GeoJSON polygon or validated point coordinates for every production plot.",
                    evidence_key="farm_plot_geojson",
                )
            ]

        findings: list[ComplianceFinding] = []
        for plot in plots:
            if plot.geometry_type not in {"Polygon", "MultiPolygon", "Point"}:
                findings.append(
                    ComplianceFinding(
                        rule_id="EUDR-GEO-002",
                        title="Unsupported geolocation geometry",
                        severity="high",
                        message=f"Plot {plot.plot_id} uses unsupported geometry '{plot.geometry_type}'.",
                        suggested_action="Use WGS84 Point, Polygon, or MultiPolygon coordinates.",
                        evidence_key="farm_plot_geojson",
                    )
                )
            elif not self._has_valid_coordinates(plot.coordinates):
                findings.append(
                    ComplianceFinding(
                        rule_id="EUDR-GEO-003",
                        title="Geolocation coordinates are incomplete",
                        severity="high",
                        message=f"Plot {plot.plot_id} has missing or invalid coordinates.",
                        suggested_action="Re-export the plot boundary with longitude and latitude pairs.",
                        evidence_key="farm_plot_geojson",
                    )
                )
            elif not self._has_min_precision(plot.coordinates):
                findings.append(
                    ComplianceFinding(
                        rule_id="EUDR-GEO-004",
                        title="Coordinate precision is low",
                        severity="medium",
                        message=f"Plot {plot.plot_id} coordinates do not show enough decimal precision for reliable matching.",
                        suggested_action="Collect GPS coordinates with at least five decimal places where possible.",
                        evidence_key="farm_plot_geojson",
                    )
                )
        return findings

    def _check_cutoff_alerts(self, plots: list[EudrPlot]) -> list[ComplianceFinding]:
        alerted = [plot.plot_id for plot in plots if plot.deforestation_alerts_after_2020]
        if not alerted:
            return []

        return [
            ComplianceFinding(
                rule_id="EUDR-CUTOFF-001",
                title="Potential deforestation after 31 Dec 2020",
                severity="critical",
                message=f"Plots with post-2020 deforestation alerts: {', '.join(alerted)}.",
                suggested_action="Escalate to compliance review with satellite evidence before any DDS approval.",
                evidence_key="satellite_analysis",
            )
        ]

    def _check_yield(
        self,
        profile: CommodityProfile,
        total_area_ha: float,
        production_volume_kg: float,
    ) -> list[ComplianceFinding]:
        if total_area_ha <= 0:
            return [
                ComplianceFinding(
                    rule_id="EUDR-YIELD-AREA-001",
                    title="Production area is invalid",
                    severity="critical",
                    message="Total area must be greater than zero to validate batch yield.",
                    suggested_action="Correct farm plot area before assessing yield plausibility.",
                    evidence_key="total_area_ha",
                )
            ]

        yield_kg_per_ha = production_volume_kg / total_area_ha
        if yield_kg_per_ha >= profile.yield_block_kg_per_ha:
            severity = "high"
        elif yield_kg_per_ha >= profile.yield_warning_kg_per_ha:
            severity = "medium"
        else:
            return []

        return [
            ComplianceFinding(
                rule_id="EUDR-YIELD-001",
                title="Production volume needs plausibility review",
                severity=severity,
                message=(
                    f"{profile.display_name} yield is {yield_kg_per_ha:.0f} kg/ha, "
                    f"above the {profile.yield_warning_kg_per_ha:.0f} kg/ha review threshold."
                ),
                suggested_action="Ask the supplier for harvest, processing, and aggregation evidence for this batch.",
                evidence_key="production_volume_kg",
            )
        ]

    def _score(self, findings: list[ComplianceFinding]) -> int:
        penalties = {"critical": 45, "high": 25, "medium": 12, "low": 5}
        score = 100 - sum(penalties.get(finding.severity, 8) for finding in findings)
        return max(0, min(100, score))

    def _risk_level(self, findings: list[ComplianceFinding], score: int) -> str:
        severities = {finding.severity for finding in findings}
        if "critical" in severities:
            return "blocked"
        if "high" in severities or score < 70:
            return "high"
        if "medium" in severities or score < 85:
            return "medium"
        return "low"

    def _workflow_stages(
        self,
        findings: list[ComplianceFinding],
        missing_evidence: list[str],
        risk_level: str,
    ) -> list[WorkflowStage]:
        rule_ids = {finding.rule_id for finding in findings}
        return [
            WorkflowStage(
                name="Intake normalization",
                status="complete",
                owner="Data operator",
                description="Supplier, batch, commodity, and country data are normalized.",
            ),
            WorkflowStage(
                name="Geolocation validation",
                status="blocked" if "EUDR-GEO-001" in rule_ids else "needs_review" if any(rule_id.startswith("EUDR-GEO-") for rule_id in rule_ids) else "complete",
                owner="GIS reviewer",
                description="Plot geometry and coordinate quality are checked before risk scoring.",
            ),
            WorkflowStage(
                name="Deforestation cutoff check",
                status="blocked" if "EUDR-CUTOFF-001" in rule_ids else "complete",
                owner="Compliance analyst",
                description="Post-2020 deforestation alerts are escalated with satellite evidence.",
            ),
            WorkflowStage(
                name="Evidence completeness",
                status="needs_review" if missing_evidence else "complete",
                owner="Document controller",
                description="Required commodity evidence is attached and ready for audit.",
            ),
            WorkflowStage(
                name="Risk assessment review",
                status="blocked" if risk_level == "blocked" else "needs_review" if risk_level in {"high", "medium"} else "complete",
                owner="Compliance officer",
                description="Deterministic rule findings are reviewed before final sign-off.",
            ),
            WorkflowStage(
                name="DDS approval",
                status="blocked" if risk_level == "blocked" else "ready",
                owner="Authorized signatory",
                description="Final due diligence statement can be drafted only after evidence review.",
            ),
        ]

    def _recommendations(self, risk_level: str, findings: list[ComplianceFinding]) -> list[str]:
        if not findings:
            return [
                "Draft the DDS package and keep the evidence version locked for audit replay.",
                "Schedule periodic supplier data refresh before shipment consolidation.",
            ]

        recommendations = [finding.suggested_action for finding in findings]
        if risk_level == "blocked":
            recommendations.insert(0, "Do not approve DDS until critical findings are resolved.")
        return list(dict.fromkeys(recommendations))

    def _assessment_id(self, batch_code: str, commodity: str) -> str:
        normalized = "".join(ch for ch in batch_code.lower() if ch.isalnum())[:12] or "batch"
        return f"eudr-{commodity}-{normalized}"

    def _has_valid_coordinates(self, coordinates: list[Any]) -> bool:
        pairs = list(self._coordinate_pairs(coordinates))
        return bool(pairs) and all(len(pair) >= 2 for pair in pairs)

    def _has_min_precision(self, coordinates: list[Any]) -> bool:
        pairs = list(self._coordinate_pairs(coordinates))
        if not pairs:
            return False
        return all(self._decimal_places(pair[0]) >= 5 and self._decimal_places(pair[1]) >= 5 for pair in pairs[:8])

    def _coordinate_pairs(self, value: Any):
        if (
            isinstance(value, list)
            and len(value) >= 2
            and isinstance(value[0], (int, float))
            and isinstance(value[1], (int, float))
        ):
            yield value
            return

        if isinstance(value, list):
            for item in value:
                yield from self._coordinate_pairs(item)

    def _decimal_places(self, value: float) -> int:
        text = f"{value:.10f}".rstrip("0")
        if "." not in text:
            return 0
        return len(text.split(".", 1)[1])
