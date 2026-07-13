"use client";

import { useEffect, useMemo, useState } from "react";
import type { ReactNode } from "react";
import {
  ArrowClockwise,
  CheckCircle,
  ClipboardText,
  Database,
  DownloadSimple,
  Factory,
  FileText,
  ListChecks,
  MapPin,
  Package,
  SealCheck,
  ShieldCheck,
  Warning,
  XCircle,
} from "@phosphor-icons/react";

import { eudrApi } from "@/lib/api";
import type {
  EudrAssessment,
  EudrAssessmentPayload,
  EudrCaseRecord,
  EudrCommodity,
  EudrCommodityProfile,
  EudrEvidencePayload,
  EudrFinding,
  EudrPlotPayload,
  EudrWorkflowStage,
  EudrWorkspaceBootstrap,
} from "@/lib/types";

const fallbackProfiles: EudrCommodityProfile[] = [
  {
    commodity: "coffee",
    display_name: "Coffee",
    description: "Coffee lots, farm plots, cooperative intake, processing records, and export-ready evidence.",
    required_evidence: [
      "farm_plot_geojson",
      "land_use_certificate",
      "purchase_contract",
      "farmer_list",
      "processing_record",
      "harvest_log",
    ],
    yield_warning_kg_per_ha: 3500,
    yield_block_kg_per_ha: 5500,
    material_forms: ["cherry", "parchment", "green_bean", "roasted"],
  },
  {
    commodity: "rubber",
    display_name: "Rubber",
    description: "Rubber estates, tapping blocks, latex/cup lump/crumb rubber batches, and factory delivery evidence.",
    required_evidence: [
      "farm_plot_geojson",
      "land_use_certificate",
      "purchase_contract",
      "farmer_list",
      "tapping_block_map",
      "factory_delivery_note",
      "dry_rubber_content_report",
    ],
    yield_warning_kg_per_ha: 3000,
    yield_block_kg_per_ha: 4200,
    material_forms: ["latex", "cup_lump", "crumb_rubber", "rss_sheet"],
  },
];

const fallbackWorkspace: EudrWorkspaceBootstrap = {
  domain_id: "eudr-coffee-rubber",
  name: "GreenTrace AI",
  description: "EUDR readiness workspace for coffee and rubber batches.",
  profiles: fallbackProfiles,
  workflow: [
    "Intake normalization",
    "Geolocation validation",
    "Deforestation cutoff check",
    "Evidence completeness",
    "Risk assessment review",
    "DDS approval",
  ],
  risk_levels: ["low", "medium", "high", "blocked"],
  default_tenant_id: "default",
};

const defaultCoordinates = "[[[106.123456,11.123456],[106.123999,11.123456],[106.123999,11.123999],[106.123456,11.123456]]]";

const initialForm = {
  commodity: "coffee" as EudrCommodity,
  supplier_name: "Dak Lak Cooperative",
  batch_code: "COF-2026-001",
  country_of_production: "Vietnam",
  total_area_ha: "12.5",
  production_volume_kg: "26000",
  plot_id: "PLOT-01",
  geometry_type: "Polygon" as EudrPlotPayload["geometry_type"],
  coordinates: defaultCoordinates,
  deforestation_alerts_after_2020: false,
};

const initialEvidenceAttachment = {
  evidence_key: "",
  document_id: "",
  file_name: "",
  document_type: "supporting_document",
  source_system: "operator_upload",
  issuer: "",
  issued_at: "",
  expires_at: "",
  sha256: "",
  notes: "",
};

function evidenceAttachmentForCase(caseRecord: EudrCaseRecord) {
  return {
    ...initialEvidenceAttachment,
    evidence_key:
      caseRecord.assessment.missing_evidence[0] ||
      caseRecord.assessment.evidence_requirements[0] ||
      "",
  };
}

const riskCopy: Record<string, string> = {
  low: "Ready",
  medium: "Review",
  high: "High risk",
  blocked: "Blocked",
};

const riskClass: Record<string, string> = {
  low: "border-emerald-500/40 bg-emerald-500/10 text-emerald-200",
  medium: "border-amber-500/40 bg-amber-500/10 text-amber-200",
  high: "border-orange-500/40 bg-orange-500/10 text-orange-200",
  blocked: "border-red-500/40 bg-red-500/10 text-red-200",
};

const statusClass: Record<string, string> = {
  complete: "border-emerald-500/35 bg-emerald-500/10 text-emerald-200",
  ready: "border-emerald-500/35 bg-emerald-500/10 text-emerald-200",
  approved: "border-emerald-500/35 bg-emerald-500/10 text-emerald-200",
  needs_review: "border-amber-500/35 bg-amber-500/10 text-amber-200",
  pending: "border-amber-500/35 bg-amber-500/10 text-amber-200",
  blocked: "border-red-500/35 bg-red-500/10 text-red-200",
  rejected: "border-red-500/35 bg-red-500/10 text-red-200",
};

const navItems = [
  { label: "Command center", icon: ShieldCheck, id: "command-center" },
  { label: "Batch intake", icon: Package, id: "batch-intake" },
  { label: "Geo evidence", icon: MapPin, id: "geo-evidence" },
  { label: "DDS approval", icon: SealCheck, id: "dds-approval" },
  { label: "Audit trail", icon: Database, id: "audit-trail" },
];

const labelOverrides: Record<string, string> = {
  approved: "Approved",
  blocked: "Blocked",
  case_created: "Case Created",
  complete: "Complete",
  dds_approval: "DDS Approval",
  draft_ready: "Draft Ready",
  dry_rubber_content_report: "Dry Rubber Content Report",
  evidence_attached: "Evidence Attached",
  factory_delivery_note: "Factory Delivery Note",
  farm_plot_geojson: "Farm Plot GeoJSON",
  farmer_list: "Farmer List",
  harvest_log: "Harvest Log",
  land_use_certificate: "Land Use Certificate",
  needs_review: "Needs Review",
  pending: "Pending",
  processing_record: "Processing Record",
  purchase_contract: "Purchase Contract",
  rejected: "Rejected",
  rss_sheet: "RSS Sheet",
  tapping_block_map: "Tapping Block Map",
};

function labelFromKey(value: string) {
  if (labelOverrides[value]) return labelOverrides[value];

  return value
    .split("_")
    .map((part) => part.charAt(0).toUpperCase() + part.slice(1))
    .join(" ");
}

function formatDateTime(value?: string) {
  if (!value) return "-";

  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "-";

  return new Intl.DateTimeFormat("en-GB", {
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    month: "short",
    year: "numeric",
  }).format(date);
}

function shortHash(value: string) {
  if (!value) return "-";
  return value.length > 14 ? `${value.slice(0, 10)}...${value.slice(-4)}` : value;
}

function parseCoordinates(value: string): unknown[] {
  const parsed = JSON.parse(value) as unknown;
  if (!Array.isArray(parsed)) {
    throw new Error("Coordinates must be a JSON array.");
  }
  return parsed;
}

function buildPlot(form: typeof initialForm): EudrPlotPayload {
  return {
    plot_id: form.plot_id,
    geometry_type: form.geometry_type,
    coordinates: parseCoordinates(form.coordinates),
    deforestation_alerts_after_2020: form.deforestation_alerts_after_2020,
    source: "operator_upload",
  };
}

function scoreStroke(score: number) {
  const clamped = Math.max(0, Math.min(100, score));
  return `${clamped}, 100`;
}

export function EudrComplianceWorkspace() {
  const [workspace, setWorkspace] = useState<EudrWorkspaceBootstrap>(fallbackWorkspace);
  const [form, setForm] = useState(initialForm);
  const [evidence, setEvidence] = useState<string[]>([
    "farm_plot_geojson",
    "land_use_certificate",
    "purchase_contract",
    "farmer_list",
  ]);
  const [cases, setCases] = useState<EudrCaseRecord[]>([]);
  const [activeCaseId, setActiveCaseId] = useState<string | null>(null);
  const [assessment, setAssessment] = useState<EudrAssessment | null>(null);
  const [isLoadingWorkspace, setIsLoadingWorkspace] = useState(true);
  const [isAssessing, setIsAssessing] = useState(false);
  const [isDeciding, setIsDeciding] = useState(false);
  const [isExporting, setIsExporting] = useState(false);
  const [backendOnline, setBackendOnline] = useState<boolean | null>(null);
  const [formError, setFormError] = useState("");
  const [evidenceAttachment, setEvidenceAttachment] = useState(initialEvidenceAttachment);
  const [isAttachingEvidence, setIsAttachingEvidence] = useState(false);
  const [evidenceMessage, setEvidenceMessage] = useState("");
  const [evidenceError, setEvidenceError] = useState("");
  const [exportMessage, setExportMessage] = useState("");
  const [exportError, setExportError] = useState("");
  const [approvalComment, setApprovalComment] = useState("Reviewed by compliance manager.");

  useEffect(() => {
    let active = true;

    eudrApi
      .workspace()
      .then((data) => {
        if (!active) return;
        setWorkspace(data);
        setBackendOnline(true);
      })
      .catch(() => {
        if (!active) return;
        setWorkspace(fallbackWorkspace);
        setBackendOnline(false);
      })
      .finally(() => {
        if (active) setIsLoadingWorkspace(false);
      });

    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    let active = true;

    eudrApi
      .listCases()
      .then((data) => {
        if (!active) return;
        setCases(data);
        setActiveCaseId((current) => current ?? data[0]?.case_id ?? null);
        if (data[0]) {
          setEvidence(data[0].request.evidence_documents);
          setEvidenceAttachment(evidenceAttachmentForCase(data[0]));
        }
        setBackendOnline(true);
      })
      .catch(() => {
        if (active) setBackendOnline(false);
      });

    return () => {
      active = false;
    };
  }, []);

  const profiles = workspace.profiles.length ? workspace.profiles : fallbackProfiles;
  const selectedProfile = useMemo(
    () => profiles.find((profile) => profile.commodity === form.commodity) ?? profiles[0],
    [form.commodity, profiles],
  );
  const activeCase = useMemo(
    () => cases.find((item) => item.case_id === activeCaseId) ?? null,
    [activeCaseId, cases],
  );
  const visibleAssessment = activeCase?.assessment ?? assessment;
  const evidenceForDisplay = activeCase?.request.evidence_documents ?? evidence;

  const missingEvidence = useMemo(
    () => selectedProfile.required_evidence.filter((item) => !evidenceForDisplay.includes(item)),
    [evidenceForDisplay, selectedProfile.required_evidence],
  );

  const estimatedYield = useMemo(() => {
    const area = Number(form.total_area_ha);
    const volume = Number(form.production_volume_kg);
    if (!area || area <= 0) return 0;
    return Math.round(volume / area);
  }, [form.production_volume_kg, form.total_area_ha]);

  const toggleEvidence = (key: string) => {
    setEvidence((current) =>
      current.includes(key) ? current.filter((item) => item !== key) : [...current, key],
    );
  };

  const updateCommodity = (commodity: EudrCommodity) => {
    setForm((current) => ({
      ...current,
      commodity,
      batch_code: commodity === "coffee" ? "COF-2026-001" : "RUB-2026-001",
      supplier_name: commodity === "coffee" ? "Dak Lak Cooperative" : "Mekong Rubber Estate",
      production_volume_kg: commodity === "coffee" ? "26000" : "18000",
    }));
    setEvidence(["farm_plot_geojson", "land_use_certificate", "purchase_contract", "farmer_list"]);
    setAssessment(null);
    setActiveCaseId(null);
    setFormError("");
  };

  const assessBatch = async () => {
    setFormError("");

    try {
      const payload: EudrAssessmentPayload = {
        commodity: form.commodity,
        supplier_name: form.supplier_name.trim(),
        batch_code: form.batch_code.trim(),
        country_of_production: form.country_of_production.trim(),
        total_area_ha: Number(form.total_area_ha),
        production_volume_kg: Number(form.production_volume_kg),
        evidence_documents: evidence,
        plots: [buildPlot(form)],
        operator_name: "GreenTrace Operations",
        tenant_id: workspace.default_tenant_id,
      };

      if (!payload.supplier_name || !payload.batch_code || !payload.country_of_production) {
        throw new Error("Supplier, batch, and country are required.");
      }

      if (payload.total_area_ha <= 0 || payload.production_volume_kg <= 0) {
        throw new Error("Area and production volume must be greater than zero.");
      }

      setIsAssessing(true);
      const result = await eudrApi.createCase(payload);
      setCases((current) => [result, ...current.filter((item) => item.case_id !== result.case_id)]);
      setActiveCaseId(result.case_id);
      setAssessment(result.assessment);
      setEvidence(result.request.evidence_documents);
      setEvidenceAttachment(evidenceAttachmentForCase(result));
      setBackendOnline(true);
    } catch (error) {
      setFormError(error instanceof Error ? error.message : "Assessment failed.");
      if (!(error instanceof SyntaxError)) {
        setBackendOnline(false);
      }
    } finally {
      setIsAssessing(false);
    }
  };

  const clearAssessment = () => {
    setAssessment(null);
    setActiveCaseId(null);
    setFormError("");
    setEvidenceAttachment(initialEvidenceAttachment);
  };

  const applyDecision = async (decision: "approved" | "rejected") => {
    if (!activeCase) return;
    setIsDeciding(true);
    setFormError("");

    try {
      const updated = await eudrApi.decideCase(activeCase.case_id, {
        decision,
        actor: "compliance.manager",
        comment: approvalComment,
      });
      setCases((current) => current.map((item) => (item.case_id === updated.case_id ? updated : item)));
      setActiveCaseId(updated.case_id);
      setEvidenceAttachment(evidenceAttachmentForCase(updated));
      setBackendOnline(true);
    } catch (error) {
      setFormError(error instanceof Error ? error.message : "Decision failed.");
      setBackendOnline(false);
    } finally {
      setIsDeciding(false);
    }
  };

  const exportCasePackage = async () => {
    if (!activeCase) return;
    setIsExporting(true);
    setExportError("");
    setExportMessage("");

    try {
      const packageData = await eudrApi.exportCase(activeCase.case_id);
      const blob = new Blob([JSON.stringify(packageData, null, 2)], {
        type: "application/json;charset=utf-8",
      });
      const downloadUrl = window.URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = downloadUrl;
      anchor.download = packageData.file_name || `${activeCase.case_id}-dds.json`;
      document.body.appendChild(anchor);
      anchor.click();
      anchor.remove();
      window.URL.revokeObjectURL(downloadUrl);
      setBackendOnline(true);
      setExportMessage(`Export package downloaded: ${packageData.file_name}`);
    } catch (error) {
      setBackendOnline(false);
      setExportError(error instanceof Error ? error.message : "Could not export DDS package.");
    } finally {
      setIsExporting(false);
    }
  };

  const attachEvidence = async () => {
    if (!activeCase) return;
    setEvidenceError("");
    setEvidenceMessage("");

    const evidenceKey = evidenceAttachment.evidence_key.trim();
    if (!evidenceKey) {
      setEvidenceError("Select an evidence requirement before attaching a document.");
      return;
    }

    const payload: EudrEvidencePayload = {
      evidence_key: evidenceKey,
      document_id:
        evidenceAttachment.document_id.trim() ||
        `doc-${activeCase.case_id}-${evidenceKey}`,
      file_name: evidenceAttachment.file_name.trim() || `${evidenceKey}.pdf`,
      document_type: evidenceAttachment.document_type.trim() || "supporting_document",
      source_system: evidenceAttachment.source_system.trim() || "operator_upload",
      issuer: evidenceAttachment.issuer.trim(),
      issued_at: evidenceAttachment.issued_at.trim(),
      expires_at: evidenceAttachment.expires_at.trim() || null,
      sha256: evidenceAttachment.sha256.trim(),
      notes: evidenceAttachment.notes.trim(),
      actor: "compliance.operator",
    };

    try {
      setIsAttachingEvidence(true);
      const updated = await eudrApi.attachEvidence(activeCase.case_id, payload);
      setCases((current) =>
        current.some((item) => item.case_id === updated.case_id)
          ? current.map((item) => (item.case_id === updated.case_id ? updated : item))
          : [updated, ...current],
      );
      setActiveCaseId(updated.case_id);
      setAssessment(updated.assessment);
      setEvidence(updated.request.evidence_documents);
      setBackendOnline(true);
      setEvidenceMessage(`${labelFromKey(evidenceKey)} attached and case reassessed.`);
      setEvidenceAttachment({
        ...initialEvidenceAttachment,
        evidence_key: updated.assessment.missing_evidence[0] || evidenceKey,
      });
    } catch (error) {
      setBackendOnline(false);
      setEvidenceError(error instanceof Error ? error.message : "Could not attach evidence.");
    } finally {
      setIsAttachingEvidence(false);
    }
  };

  return (
    <main className="min-h-[100dvh] bg-[#07110b] text-zinc-100">
      <div className="mx-auto grid min-h-[100dvh] max-w-[1480px] grid-cols-1 lg:grid-cols-[280px_minmax(0,1fr)]">
        <aside className="border-b border-white/10 bg-black/20 px-5 py-5 lg:border-b-0 lg:border-r">
          <div className="flex items-center gap-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-xl border border-emerald-400/30 bg-emerald-400/10">
              <ShieldCheck size={24} weight="duotone" className="text-emerald-300" />
            </div>
            <div>
              <p className="text-sm font-semibold tracking-wide text-white">GreenTrace AI</p>
              <p className="text-xs text-zinc-500">EUDR operations</p>
            </div>
          </div>

          <div className="mt-7 space-y-2">
            {navItems.map(({ label, icon: Icon, id }) => (
              <button
                key={label}
                type="button"
                onClick={() => {
                  const el = document.getElementById(id);
                  if (el) el.scrollIntoView({ behavior: "smooth" });
                }}
                className="flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-left text-sm text-zinc-300 transition hover:bg-white/5 hover:text-white"
              >
                <Icon size={18} />
                <span>{label}</span>
              </button>
            ))}
          </div>

          <div className="mt-8 rounded-2xl border border-white/10 bg-white/[0.03] p-4">
            <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.18em] text-zinc-500">
              <Factory size={14} />
              Scope
            </div>
            <div className="mt-4 grid grid-cols-2 gap-2">
              {profiles.map((profile) => (
                <button
                  key={profile.commodity}
                  type="button"
                  onClick={() => updateCommodity(profile.commodity)}
                  className={`rounded-xl border px-3 py-3 text-left transition ${
                    form.commodity === profile.commodity
                      ? "border-emerald-400/50 bg-emerald-400/10 text-white"
                      : "border-white/10 bg-black/10 text-zinc-400 hover:border-white/20"
                  }`}
                >
                  <span className="block text-sm font-semibold">{profile.display_name}</span>
                  <span className="mt-1 block text-[11px] text-zinc-500">
                    {profile.material_forms.slice(0, 2).join(", ")}
                  </span>
                </button>
              ))}
            </div>
          </div>

          <div className="mt-5 rounded-2xl border border-white/10 bg-white/[0.03] p-4">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold uppercase tracking-[0.18em] text-zinc-500">
                Backend
              </span>
              <span
                className={`rounded-full px-2.5 py-1 text-xs ${
                  backendOnline === true
                    ? "bg-emerald-400/10 text-emerald-200"
                    : backendOnline === false
                      ? "bg-amber-400/10 text-amber-200"
                      : "bg-zinc-400/10 text-zinc-300"
                }`}
              >
                {backendOnline === true ? "Online" : backendOnline === false ? "Fallback" : "Checking"}
              </span>
            </div>
            <p className="mt-3 text-xs leading-5 text-zinc-500">
              API contract: <span className="font-mono text-zinc-300">/api/v1/eudr</span>
            </p>
          </div>

          <div className="mt-5 rounded-2xl border border-white/10 bg-white/[0.03] p-4">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold uppercase tracking-[0.18em] text-zinc-500">
                Case queue
              </span>
              <span className="rounded-full bg-white/5 px-2 py-0.5 text-xs text-zinc-400">
                {cases.length}
              </span>
            </div>
            <div className="mt-3 overflow-hidden rounded-xl border border-white/10">
              {cases.length ? (
                cases.slice(0, 6).map((item) => (
                  <button
                    key={item.case_id}
                    type="button"
                    onClick={() => {
                      setActiveCaseId(item.case_id);
                      setAssessment(null);
                      setEvidence(item.request.evidence_documents);
                      setEvidenceAttachment(evidenceAttachmentForCase(item));
                    }}
                    className={`w-full border-b border-white/10 p-3 text-left transition last:border-b-0 ${
                      activeCaseId === item.case_id
                        ? "bg-emerald-400/10"
                        : "bg-black/10 hover:bg-white/[0.04]"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="truncate font-mono text-xs text-zinc-300">{item.assessment.batch_code}</span>
                      <span className={`shrink-0 rounded-full border px-2 py-0.5 text-[11px] ${riskClass[item.assessment.risk_level] ?? "border-white/10 text-zinc-300"}`}>
                        {riskCopy[item.assessment.risk_level] ?? item.assessment.risk_level}
                      </span>
                    </div>
                    <p className="mt-1 truncate text-xs text-zinc-500">{item.assessment.supplier_name}</p>
                    <div className="mt-3 grid grid-cols-3 gap-2 text-[11px] text-zinc-500">
                      <span>{item.assessment.readiness_score}%</span>
                      <span>{item.assessment.missing_evidence.length} missing</span>
                      <span>{labelFromKey(item.approval_status)}</span>
                    </div>
                  </button>
                ))
              ) : (
                <p className="px-3 py-4 text-center text-xs text-zinc-500">
                  No saved cases yet.
                </p>
              )}
            </div>
          </div>
        </aside>

        <section id="command-center" className="px-4 py-5 sm:px-6 lg:px-8">
          <header className="flex flex-col gap-4 border-b border-white/10 pb-5 xl:flex-row xl:items-end xl:justify-between">
            <div>
              <p className="text-xs font-semibold uppercase tracking-[0.22em] text-emerald-300">
                Coffee and rubber compliance
              </p>
              <h1 className="mt-3 max-w-4xl text-3xl font-semibold tracking-tight text-white sm:text-4xl">
                EUDR readiness workspace for export batches
              </h1>
              <p className="mt-3 max-w-3xl text-sm leading-6 text-zinc-400">
                Deterministic checks for geolocation, evidence completeness, post-2020 risk flags, yield plausibility, and DDS approval readiness.
              </p>
            </div>
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={clearAssessment}
                className="inline-flex h-10 items-center gap-2 rounded-xl border border-white/10 px-4 text-sm font-medium text-zinc-300 transition hover:border-white/25 hover:text-white active:scale-[0.98]"
              >
                <ArrowClockwise size={16} />
                Reset
              </button>
              <button
                type="button"
                onClick={assessBatch}
                disabled={isAssessing}
                className="inline-flex h-10 items-center gap-2 rounded-xl bg-emerald-400 px-4 text-sm font-semibold text-[#062016] transition hover:bg-emerald-300 disabled:cursor-not-allowed disabled:opacity-60 active:scale-[0.98]"
              >
                <ShieldCheck size={17} weight="bold" />
                {isAssessing ? "Assessing" : "Assess batch"}
              </button>
            </div>
          </header>

          <OperationsContextBar
            activeCase={activeCase}
            backendOnline={backendOnline}
            isLoadingWorkspace={isLoadingWorkspace}
          />

          <div className="grid gap-4 py-5 md:grid-cols-2 xl:grid-cols-4">
            <MetricTile
              icon={<ShieldCheck size={20} />}
              label="Readiness"
              value={visibleAssessment ? `${visibleAssessment.readiness_score}%` : "Not run"}
              tone={visibleAssessment?.risk_level ?? "neutral"}
            />
            <MetricTile
              icon={<Warning size={20} />}
              label="Risk"
              value={visibleAssessment ? riskCopy[visibleAssessment.risk_level] ?? visibleAssessment.risk_level : "Pending"}
              tone={visibleAssessment?.risk_level ?? "neutral"}
            />
            <MetricTile
              icon={<FileText size={20} />}
              label="Missing evidence"
              value={visibleAssessment ? `${visibleAssessment.missing_evidence.length}` : `${missingEvidence.length}`}
              tone={(visibleAssessment?.missing_evidence.length ?? missingEvidence.length) ? "medium" : "low"}
            />
            <MetricTile
              icon={<MapPin size={20} />}
              label="Yield"
              value={estimatedYield ? `${estimatedYield.toLocaleString("en-US")} kg/ha` : "Pending"}
              tone={estimatedYield >= selectedProfile.yield_warning_kg_per_ha ? "medium" : "low"}
            />
          </div>

          <div className="grid gap-5 xl:grid-cols-[minmax(0,520px)_minmax(0,1fr)]">
            <section id="batch-intake" className="rounded-2xl border border-white/10 bg-white/[0.035] p-5">
              <PanelHeader
                icon={<ClipboardText size={18} />}
                title="Batch intake"
                subtitle={selectedProfile.description}
              />

              <div className="mt-5 grid gap-4 sm:grid-cols-2">
                <Field label="Commodity">
                  <select
                    value={form.commodity}
                    onChange={(event) => updateCommodity(event.target.value as EudrCommodity)}
                    className="field-input"
                  >
                    {profiles.map((profile) => (
                      <option key={profile.commodity} value={profile.commodity}>
                        {profile.display_name}
                      </option>
                    ))}
                  </select>
                </Field>
                <Field label="Country">
                  <input
                    value={form.country_of_production}
                    onChange={(event) => setForm((current) => ({ ...current, country_of_production: event.target.value }))}
                    className="field-input"
                  />
                </Field>
                <Field label="Supplier">
                  <input
                    value={form.supplier_name}
                    onChange={(event) => setForm((current) => ({ ...current, supplier_name: event.target.value }))}
                    className="field-input"
                  />
                </Field>
                <Field label="Batch code">
                  <input
                    value={form.batch_code}
                    onChange={(event) => setForm((current) => ({ ...current, batch_code: event.target.value }))}
                    className="field-input font-mono"
                  />
                </Field>
                <Field label="Total area (ha)">
                  <input
                    type="number"
                    min="0"
                    step="0.1"
                    value={form.total_area_ha}
                    onChange={(event) => setForm((current) => ({ ...current, total_area_ha: event.target.value }))}
                    className="field-input"
                  />
                </Field>
                <Field label="Volume (kg)">
                  <input
                    type="number"
                    min="0"
                    step="1"
                    value={form.production_volume_kg}
                    onChange={(event) => setForm((current) => ({ ...current, production_volume_kg: event.target.value }))}
                    className="field-input"
                  />
                </Field>
              </div>

              <div id="geo-evidence" className="mt-6">
                <PanelHeader
                  icon={<MapPin size={18} />}
                  title="Plot geolocation"
                  subtitle="WGS84 coordinates with post-2020 alert status."
                />
                <div className="mt-4 grid gap-4 sm:grid-cols-2">
                  <Field label="Plot ID">
                    <input
                      value={form.plot_id}
                      onChange={(event) => setForm((current) => ({ ...current, plot_id: event.target.value }))}
                      className="field-input font-mono"
                    />
                  </Field>
                  <Field label="Geometry">
                    <select
                      value={form.geometry_type}
                      onChange={(event) =>
                        setForm((current) => ({
                          ...current,
                          geometry_type: event.target.value as EudrPlotPayload["geometry_type"],
                        }))
                      }
                      className="field-input"
                    >
                      <option value="Polygon">Polygon</option>
                      <option value="MultiPolygon">MultiPolygon</option>
                      <option value="Point">Point</option>
                    </select>
                  </Field>
                </div>
                <Field label="Coordinates JSON">
                  <textarea
                    value={form.coordinates}
                    onChange={(event) => setForm((current) => ({ ...current, coordinates: event.target.value }))}
                    className="field-input mt-2 min-h-28 resize-y font-mono text-xs leading-5"
                    spellCheck={false}
                  />
                </Field>
                <label className="mt-3 flex items-center gap-3 rounded-xl border border-white/10 bg-black/20 px-3 py-3 text-sm text-zinc-300">
                  <input
                    type="checkbox"
                    checked={form.deforestation_alerts_after_2020}
                    onChange={(event) =>
                      setForm((current) => ({
                        ...current,
                        deforestation_alerts_after_2020: event.target.checked,
                      }))
                    }
                    className="h-4 w-4 accent-emerald-400"
                  />
                  Satellite alert after 31 Dec 2020
                </label>
              </div>

              {formError ? (
                <div className="mt-4 rounded-xl border border-red-400/30 bg-red-400/10 px-4 py-3 text-sm text-red-200">
                  {formError}
                </div>
              ) : null}
            </section>

            <section className="space-y-5">
              <div className="rounded-2xl border border-white/10 bg-white/[0.035] p-5">
                <PanelHeader
                  icon={<FileText size={18} />}
                  title="Evidence pack"
                  subtitle={`${selectedProfile.display_name} requirements are enforced before DDS approval.`}
                />
                {activeCase ? (
                  <div className="mt-4 flex items-start gap-3 rounded-xl border border-emerald-400/20 bg-emerald-400/[0.05] px-4 py-3 text-sm text-emerald-100">
                    <CheckCircle size={18} weight="duotone" className="mt-0.5 shrink-0" />
                    <p className="leading-5">
                      Checklist is locked to the selected case. Use the evidence dossier below to attach
                      document metadata and trigger reassessment.
                    </p>
                  </div>
                ) : null}
                <div className="mt-5 grid gap-3 md:grid-cols-2">
                  {selectedProfile.required_evidence.map((item) => {
                    const checked = evidenceForDisplay.includes(item);
                    return (
                      <button
                        key={item}
                        type="button"
                        disabled={Boolean(activeCase)}
                        onClick={() => toggleEvidence(item)}
                        className={`flex min-h-16 items-start gap-3 rounded-xl border p-3 text-left transition ${
                          checked
                            ? "border-emerald-400/35 bg-emerald-400/10"
                            : "border-white/10 bg-black/15 hover:border-white/25"
                        } disabled:cursor-not-allowed disabled:opacity-75`}
                      >
                        <span
                          className={`mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full border ${
                            checked ? "border-emerald-300 bg-emerald-300 text-[#052016]" : "border-zinc-600 text-transparent"
                          }`}
                        >
                          <CheckCircle size={14} weight="fill" />
                        </span>
                        <span>
                          <span className="block text-sm font-medium text-zinc-100">{labelFromKey(item)}</span>
                          <span className="mt-1 block text-xs text-zinc-500">{item}</span>
                        </span>
                      </button>
                    );
                  })}
                </div>
              </div>

              {activeCase ? (
                <EvidenceDossierPanel
                  caseRecord={activeCase}
                  evidenceForm={evidenceAttachment}
                  setEvidenceForm={setEvidenceAttachment}
                  onAttach={attachEvidence}
                  isAttaching={isAttachingEvidence}
                  message={evidenceMessage}
                  error={evidenceError}
                />
              ) : null}

              <div id="dds-approval" className="grid gap-5 lg:grid-cols-[280px_minmax(0,1fr)]">
                <ScorePanel assessment={visibleAssessment} isLoading={isAssessing || isLoadingWorkspace} />
                <FindingsPanel assessment={visibleAssessment} />
              </div>

              <div id="audit-trail" className="grid gap-5 lg:grid-cols-2">
                <WorkflowPanel stages={visibleAssessment?.workflow_stages ?? fallbackWorkspace.workflow.map((name) => ({
                  name,
                  status: "pending",
                  owner: "Operations",
                  description: "Awaiting assessment.",
                }))} />
                <RecommendationsPanel assessment={visibleAssessment} />
              </div>

              {activeCase ? (
                <div className="grid gap-5 lg:grid-cols-2">
                  <DdsDraftPanel
                    caseRecord={activeCase}
                    onExport={exportCasePackage}
                    isExporting={isExporting}
                    exportMessage={exportMessage}
                    exportError={exportError}
                  />
                  <DecisionPanel
                    caseRecord={activeCase}
                    approvalComment={approvalComment}
                    setApprovalComment={setApprovalComment}
                    isDeciding={isDeciding}
                    onDecision={applyDecision}
                  />
                </div>
              ) : null}
            </section>
          </div>
        </section>
      </div>
    </main>
  );
}

function OperationsContextBar({
  activeCase,
  backendOnline,
  isLoadingWorkspace,
}: {
  activeCase: EudrCaseRecord | null;
  backendOnline: boolean | null;
  isLoadingWorkspace: boolean;
}) {
  const latestEvent = activeCase?.audit_events[activeCase.audit_events.length - 1];
  const assessment = activeCase?.assessment;
  const evidenceTotal = assessment?.evidence_requirements.length ?? 0;
  const evidenceMissing = assessment?.missing_evidence.length ?? 0;
  const evidenceAttached = evidenceTotal ? evidenceTotal - evidenceMissing : 0;
  const evidenceCoverage = evidenceTotal ? `${evidenceAttached}/${evidenceTotal}` : "0/0";

  const moduleRows = [
    {
      label: "Workspace API",
      value: isLoadingWorkspace ? "Checking" : backendOnline ? "Online" : "Fallback",
      tone: backendOnline ? "low" : "medium",
    },
    {
      label: "Case lifecycle",
      value: activeCase ? labelFromKey(activeCase.approval_status) : "Waiting for case",
      tone: activeCase ? activeCase.assessment.risk_level : "neutral",
    },
    {
      label: "Evidence dossier",
      value: activeCase ? `${evidenceCoverage} complete` : "Waiting for case",
      tone: activeCase && evidenceMissing === 0 ? "low" : activeCase ? "medium" : "neutral",
    },
    {
      label: "DDS package",
      value: activeCase ? labelFromKey(activeCase.dds_draft.status) : "Not generated",
      tone: activeCase ? "low" : "neutral",
    },
    {
      label: "Decision audit",
      value: latestEvent ? formatDateTime(latestEvent.timestamp) : "No events",
      tone: activeCase ? "low" : "neutral",
    },
  ];

  return (
    <section className="mt-5 rounded-2xl border border-emerald-400/20 bg-emerald-400/[0.045] p-4 shadow-[0_18px_50px_-34px_rgba(0,147,68,0.65)]">
      <div className="grid gap-4 xl:grid-cols-[minmax(0,1fr)_360px]">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <span className="inline-flex items-center gap-2 rounded-full border border-emerald-400/25 bg-emerald-400/10 px-3 py-1 text-xs font-semibold text-emerald-100">
              <ListChecks size={14} weight="bold" />
              Active operation
            </span>
            {assessment ? (
              <span className={`rounded-full border px-3 py-1 text-xs ${riskClass[assessment.risk_level] ?? "border-white/10 text-zinc-300"}`}>
                {riskCopy[assessment.risk_level] ?? labelFromKey(assessment.risk_level)}
              </span>
            ) : null}
          </div>
          <h2 className="mt-4 text-xl font-semibold tracking-tight text-white">
            {activeCase ? activeCase.assessment.batch_code : "No active case selected"}
          </h2>
          <p className="mt-2 max-w-3xl text-sm leading-6 text-zinc-400">
            {activeCase
              ? `${activeCase.assessment.supplier_name} - ${labelFromKey(activeCase.assessment.commodity)} batch under deterministic EUDR review.`
              : "Run an assessment to create a governed case, evidence dossier, DDS export package, and decision audit trail."}
          </p>

          <div className="mt-4 grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
            <ContextFact label="Case ID" value={activeCase?.case_id ?? "-"} mono />
            <ContextFact label="Evidence" value={activeCase ? evidenceCoverage : "-"} />
            <ContextFact label="Approval" value={activeCase ? labelFromKey(activeCase.approval_status) : "-"} />
            <ContextFact
              label="Last event"
              value={latestEvent ? labelFromKey(latestEvent.action) : "-"}
            />
          </div>
        </div>

        <div className="divide-y divide-white/10 rounded-xl border border-white/10 bg-black/15">
          {moduleRows.map((row) => (
            <div key={row.label} className="flex items-center justify-between gap-3 px-4 py-3">
              <span className="text-xs font-semibold uppercase tracking-[0.14em] text-zinc-500">
                {row.label}
              </span>
              <span className={`shrink-0 rounded-full border px-2.5 py-1 text-xs ${riskClass[row.tone] ?? "border-white/10 bg-white/[0.03] text-zinc-300"}`}>
                {row.value}
              </span>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

function ContextFact({ label, value, mono = false }: { label: string; value: string; mono?: boolean }) {
  return (
    <div className="border-l border-white/10 pl-3">
      <p className="text-[11px] font-semibold uppercase tracking-[0.16em] text-zinc-500">{label}</p>
      <p className={`mt-1 truncate text-sm font-medium text-zinc-200 ${mono ? "font-mono" : ""}`}>
        {value}
      </p>
    </div>
  );
}

function MetricTile({
  icon,
  label,
  value,
  tone,
}: {
  icon: ReactNode;
  label: string;
  value: string;
  tone: string;
}) {
  const toneClass = riskClass[tone] ?? "border-white/10 bg-white/[0.035] text-zinc-200";
  return (
    <div className="min-h-28 rounded-2xl border border-white/10 bg-white/[0.035] p-4">
      <div className="flex items-center justify-between text-zinc-500">
        <span className="text-xs font-semibold uppercase tracking-[0.18em]">{label}</span>
        <span className={`rounded-lg border p-2 ${toneClass}`}>{icon}</span>
      </div>
      <div className="mt-5 text-2xl font-semibold tracking-tight text-white">{value}</div>
    </div>
  );
}

function PanelHeader({
  icon,
  title,
  subtitle,
}: {
  icon: ReactNode;
  title: string;
  subtitle: string;
}) {
  return (
    <div className="flex items-start gap-3">
      <div className="mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-emerald-400/20 bg-emerald-400/10 text-emerald-200">
        {icon}
      </div>
      <div>
        <h2 className="text-base font-semibold text-white">{title}</h2>
        <p className="mt-1 text-sm leading-5 text-zinc-500">{subtitle}</p>
      </div>
    </div>
  );
}

function Field({ label, children }: { label: string; children: ReactNode }) {
  return (
    <label className="block">
      <span className="text-xs font-semibold uppercase tracking-[0.16em] text-zinc-500">{label}</span>
      <div className="mt-2">{children}</div>
    </label>
  );
}

function EvidenceDossierPanel({
  caseRecord,
  evidenceForm,
  setEvidenceForm,
  onAttach,
  isAttaching,
  message,
  error,
}: {
  caseRecord: EudrCaseRecord;
  evidenceForm: typeof initialEvidenceAttachment;
  setEvidenceForm: (value: typeof initialEvidenceAttachment) => void;
  onAttach: () => void;
  isAttaching: boolean;
  message: string;
  error: string;
}) {
  const evidenceRecords = caseRecord.evidence_records ?? [];
  const declaredEvidenceCount = caseRecord.request.evidence_documents.length;
  const isLocked = caseRecord.approval_status === "approved";

  return (
    <div className="rounded-2xl border border-white/10 bg-white/[0.035] p-5">
      <PanelHeader
        icon={<Database size={18} />}
        title="Evidence dossier"
        subtitle="Attach document metadata to the active case and update the compliance snapshot."
      />
      <div className="mt-5 grid gap-4 lg:grid-cols-[minmax(0,1fr)_260px]">
        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="Requirement">
            <select
              value={evidenceForm.evidence_key}
              onChange={(event) => setEvidenceForm({ ...evidenceForm, evidence_key: event.target.value })}
              className="field-input"
              disabled={isLocked}
            >
              {caseRecord.assessment.evidence_requirements.map((item) => (
                <option key={item} value={item}>
                  {labelFromKey(item)}
                </option>
              ))}
            </select>
          </Field>
          <Field label="Document ID">
            <input
              value={evidenceForm.document_id}
              onChange={(event) => setEvidenceForm({ ...evidenceForm, document_id: event.target.value })}
              className="field-input font-mono"
              placeholder={`doc-${caseRecord.case_id}`}
              disabled={isLocked}
            />
          </Field>
          <Field label="File name">
            <input
              value={evidenceForm.file_name}
              onChange={(event) => setEvidenceForm({ ...evidenceForm, file_name: event.target.value })}
              className="field-input"
              placeholder="land-use-certificate.pdf"
              disabled={isLocked}
            />
          </Field>
          <Field label="Document type">
            <input
              value={evidenceForm.document_type}
              onChange={(event) => setEvidenceForm({ ...evidenceForm, document_type: event.target.value })}
              className="field-input"
              disabled={isLocked}
            />
          </Field>
          <Field label="Source system">
            <input
              value={evidenceForm.source_system}
              onChange={(event) => setEvidenceForm({ ...evidenceForm, source_system: event.target.value })}
              className="field-input"
              placeholder="vrg-dms"
              disabled={isLocked}
            />
          </Field>
          <Field label="Issuer">
            <input
              value={evidenceForm.issuer}
              onChange={(event) => setEvidenceForm({ ...evidenceForm, issuer: event.target.value })}
              className="field-input"
              placeholder="Local authority"
              disabled={isLocked}
            />
          </Field>
          <Field label="Issued at">
            <input
              type="date"
              value={evidenceForm.issued_at}
              onChange={(event) => setEvidenceForm({ ...evidenceForm, issued_at: event.target.value })}
              className="field-input"
              disabled={isLocked}
            />
          </Field>
                <Field label="SHA-256">
            <input
              value={evidenceForm.sha256}
              onChange={(event) => setEvidenceForm({ ...evidenceForm, sha256: event.target.value })}
              className="field-input font-mono"
              placeholder="Optional document hash"
              disabled={isLocked}
            />
          </Field>
          <div className="sm:col-span-2">
            <Field label="Notes">
              <textarea
                value={evidenceForm.notes}
                onChange={(event) => setEvidenceForm({ ...evidenceForm, notes: event.target.value })}
                className="field-input min-h-20 resize-y text-sm"
                placeholder="Evidence provenance, reviewer note, or DMS reference."
                disabled={isLocked}
              />
            </Field>
          </div>
        </div>

        <div className="rounded-xl border border-white/10 bg-black/15 p-4">
          <p className="text-sm font-semibold text-zinc-100">Dossier status</p>
          <div className="mt-4 divide-y divide-white/10 overflow-hidden rounded-lg border border-white/10">
            <div className="flex items-center justify-between gap-3 px-3 py-2">
              <p className="text-[11px] uppercase tracking-[0.14em] text-zinc-500">Declared</p>
              <p className="text-sm font-semibold text-white">{declaredEvidenceCount}</p>
            </div>
            <div className="flex items-center justify-between gap-3 px-3 py-2">
              <p className="text-[11px] uppercase tracking-[0.14em] text-zinc-500">Records</p>
              <p className="text-sm font-semibold text-white">{evidenceRecords.length}</p>
            </div>
            <div className="flex items-center justify-between gap-3 px-3 py-2">
              <p className="text-[11px] uppercase tracking-[0.14em] text-zinc-500">Missing</p>
              <p className="text-sm font-semibold text-white">{caseRecord.assessment.missing_evidence.length}</p>
            </div>
          </div>
          <button
            type="button"
            onClick={onAttach}
            disabled={isLocked || isAttaching}
            className="mt-4 inline-flex h-11 w-full items-center justify-center gap-2 rounded-xl bg-emerald-400 text-sm font-semibold text-[#062016] transition hover:bg-emerald-300 disabled:cursor-not-allowed disabled:opacity-50 active:scale-[0.98]"
          >
            <FileText size={17} weight="bold" />
            {isAttaching ? "Attaching" : isLocked ? "Locked" : "Attach evidence"}
          </button>
          {message ? <p className="mt-3 text-xs leading-5 text-emerald-200">{message}</p> : null}
          {error ? <p className="mt-3 text-xs leading-5 text-red-200">{error}</p> : null}
        </div>
      </div>

      <div className="mt-5 overflow-hidden rounded-xl border border-white/10">
        {evidenceRecords.length ? (
          evidenceRecords.map((item) => (
            <div key={`${item.evidence_key}-${item.document_id}`} className="grid gap-3 border-b border-white/10 bg-black/10 p-4 last:border-b-0 md:grid-cols-[minmax(0,1fr)_180px]">
              <div>
                <div className="flex flex-wrap items-center gap-2">
                  <span className="text-sm font-semibold text-zinc-100">{labelFromKey(item.evidence_key)}</span>
                  <span className="rounded-full border border-emerald-400/30 bg-emerald-400/10 px-2 py-0.5 text-xs text-emerald-200">
                    {item.status}
                  </span>
                </div>
                <p className="mt-1 text-sm text-zinc-400">{item.file_name}</p>
                <p className="mt-1 text-xs text-zinc-600">
                  {item.source_system} - {item.issuer || "issuer not set"}
                </p>
              </div>
              <div className="font-mono text-xs leading-5 text-zinc-500 md:text-right">
                <p>{item.document_id}</p>
                <p>{shortHash(item.sha256)}</p>
              </div>
            </div>
          ))
        ) : (
          <div className="px-4 py-8 text-center">
            <p className="text-sm font-medium text-zinc-200">No evidence documents attached yet</p>
            <p className="mt-1 text-xs text-zinc-500">Create a case, then attach source metadata for each required document.</p>
          </div>
        )}
      </div>
    </div>
  );
}

function ScorePanel({
  assessment,
  isLoading,
}: {
  assessment: EudrAssessment | null;
  isLoading: boolean;
}) {
  const score = assessment?.readiness_score ?? 0;
  const risk = assessment?.risk_level ?? "pending";
  return (
    <div className="rounded-2xl border border-white/10 bg-white/[0.035] p-5">
      <PanelHeader
        icon={<SealCheck size={18} />}
        title="Readiness score"
        subtitle="Rule-based score for current batch evidence."
      />
      <div className="mt-6 flex items-center justify-center">
        <div className="relative h-44 w-44">
          <svg viewBox="0 0 36 36" className="h-full w-full -rotate-90">
            <path
              d="M18 2.5a15.5 15.5 0 1 1 0 31a15.5 15.5 0 0 1 0-31"
              fill="none"
              stroke="rgba(255,255,255,0.08)"
              strokeWidth="3"
            />
            <path
              d="M18 2.5a15.5 15.5 0 1 1 0 31a15.5 15.5 0 0 1 0-31"
              fill="none"
              stroke="rgb(52, 211, 153)"
              strokeLinecap="round"
              strokeDasharray={scoreStroke(score)}
              strokeWidth="3"
            />
          </svg>
          <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
            <span className="text-4xl font-semibold text-white">{assessment ? score : "--"}</span>
            <span className="mt-1 text-xs uppercase tracking-[0.2em] text-zinc-500">
              {isLoading ? "Loading" : "Score"}
            </span>
          </div>
        </div>
      </div>
      <div className={`mt-5 rounded-xl border px-4 py-3 text-sm ${riskClass[risk] ?? "border-white/10 bg-black/20 text-zinc-300"}`}>
        {assessment ? riskCopy[risk] ?? risk : "Run assessment"}
      </div>
    </div>
  );
}

function FindingsPanel({ assessment }: { assessment: EudrAssessment | null }) {
  const findings = assessment?.findings ?? [];

  return (
    <div className="rounded-2xl border border-white/10 bg-white/[0.035] p-5">
      <PanelHeader
        icon={<Warning size={18} />}
        title="Findings"
        subtitle="Deterministic rule output with audit-ready action text."
      />
      <div className="mt-5 overflow-hidden rounded-xl border border-white/10">
        {findings.length ? (
          findings.map((finding) => <FindingRow key={finding.rule_id} finding={finding} />)
        ) : (
          <div className="flex min-h-44 flex-col items-center justify-center px-6 text-center">
            <CheckCircle size={28} weight="duotone" className="text-emerald-300" />
            <p className="mt-3 text-sm font-medium text-zinc-200">No active findings</p>
            <p className="mt-1 text-xs text-zinc-500">Assessment output will appear here.</p>
          </div>
        )}
      </div>
    </div>
  );
}

function FindingRow({ finding }: { finding: EudrFinding }) {
  return (
    <div className="border-b border-white/10 bg-black/10 p-4 last:border-b-0">
      <div className="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <span className="font-mono text-xs text-zinc-500">{finding.rule_id}</span>
            <span className={`rounded-full border px-2 py-0.5 text-xs ${riskClass[finding.severity] ?? "border-white/10 text-zinc-300"}`}>
              {finding.severity}
            </span>
          </div>
          <h3 className="mt-2 text-sm font-semibold text-white">{finding.title}</h3>
          <p className="mt-1 text-sm leading-5 text-zinc-400">{finding.message}</p>
        </div>
        <div className="max-w-sm rounded-lg border border-white/10 bg-white/[0.03] px-3 py-2 text-xs leading-5 text-zinc-400">
          {finding.suggested_action}
        </div>
      </div>
    </div>
  );
}

function WorkflowPanel({ stages }: { stages: EudrWorkflowStage[] }) {
  return (
    <div className="rounded-2xl border border-white/10 bg-white/[0.035] p-5">
      <PanelHeader
        icon={<Package size={18} />}
        title="Workflow"
        subtitle="Operational gates for compliance review."
      />
      <div className="mt-5 space-y-3">
        {stages.map((stage) => (
          <div key={stage.name} className="grid grid-cols-[28px_minmax(0,1fr)] gap-3">
            <div className="flex h-7 w-7 items-center justify-center rounded-full border border-white/10 bg-black/20">
              {stage.status === "blocked" ? (
                <XCircle size={16} className="text-red-300" />
              ) : stage.status === "complete" || stage.status === "ready" ? (
                <CheckCircle size={16} className="text-emerald-300" />
              ) : (
                <Warning size={16} className="text-amber-300" />
              )}
            </div>
            <div className="pb-3">
              <div className="flex flex-wrap items-center gap-2">
                <h3 className="text-sm font-semibold text-white">{stage.name}</h3>
                <span className={`rounded-full border px-2 py-0.5 text-[11px] ${statusClass[stage.status] ?? "border-white/10 text-zinc-300"}`}>
                  {stage.status.replace("_", " ")}
                </span>
              </div>
              <p className="mt-1 text-xs leading-5 text-zinc-500">{stage.description}</p>
              <p className="mt-1 text-[11px] text-zinc-600">{stage.owner}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function RecommendationsPanel({ assessment }: { assessment: EudrAssessment | null }) {
  const recommendations = assessment?.recommendations ?? [
    "Run assessment to generate batch-specific compliance actions.",
    "Keep evidence source names stable for audit replay.",
  ];

  return (
    <div className="rounded-2xl border border-white/10 bg-white/[0.035] p-5">
      <PanelHeader
        icon={<Database size={18} />}
        title="Next actions"
        subtitle="Operational actions for the current batch."
      />
      <div className="mt-5 space-y-3">
        {recommendations.map((item) => (
          <div key={item} className="flex gap-3 rounded-xl border border-white/10 bg-black/15 p-3">
            <CheckCircle size={18} weight="duotone" className="mt-0.5 shrink-0 text-emerald-300" />
            <p className="text-sm leading-5 text-zinc-300">{item}</p>
          </div>
        ))}
      </div>
    </div>
  );
}

function DdsDraftPanel({
  caseRecord,
  onExport,
  isExporting,
  exportMessage,
  exportError,
}: {
  caseRecord: EudrCaseRecord;
  onExport: () => void;
  isExporting: boolean;
  exportMessage: string;
  exportError: string;
}) {
  const sections = caseRecord.dds_draft.sections;
  const fields = [
    ["DDS ID", caseRecord.dds_draft.dds_id],
    ["Status", caseRecord.dds_draft.status],
    ["Commodity", sections.commodity],
    ["Supplier", sections.supplier_name],
    ["Batch", sections.batch_code],
    ["Country", sections.country_of_production],
    ["Readiness", `${sections.readiness_score}%`],
  ];
  const evidenceCount = Array.isArray(sections.evidence_requirements)
    ? sections.evidence_requirements.length
    : 0;
  const missingEvidence = Array.isArray(sections.missing_evidence)
    ? sections.missing_evidence.length
    : 0;

  return (
    <div className="rounded-2xl border border-white/10 bg-white/[0.035] p-5">
      <PanelHeader
        icon={<FileText size={18} />}
        title="DDS draft"
        subtitle="Draft package generated from the locked assessment snapshot."
      />
      <div className="mt-5 divide-y divide-white/10 overflow-hidden rounded-xl border border-white/10">
        {fields.map(([label, value]) => (
          <div key={label as string} className="grid grid-cols-[120px_minmax(0,1fr)] gap-3 bg-black/10 px-4 py-3">
            <span className="text-xs uppercase tracking-[0.16em] text-zinc-500">{label as string}</span>
            <span className="truncate text-sm font-medium text-zinc-200">{String(value ?? "-")}</span>
          </div>
        ))}
      </div>
      <div className="mt-4 rounded-xl border border-emerald-400/15 bg-emerald-400/[0.04] p-4">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="text-sm font-semibold text-emerald-100">DDS audit package</p>
            <p className="mt-1 text-xs leading-5 text-zinc-500">
              JSON export includes DDS sections, evidence manifest, plot manifest, findings, audit trail, and checksum.
            </p>
          </div>
          <button
            type="button"
            onClick={onExport}
            disabled={isExporting}
            className="inline-flex h-11 shrink-0 items-center justify-center gap-2 rounded-xl bg-emerald-400 px-4 text-sm font-semibold text-[#062016] transition hover:bg-emerald-300 disabled:cursor-not-allowed disabled:opacity-50 active:scale-[0.98]"
          >
            <DownloadSimple size={17} weight="bold" />
            {isExporting ? "Exporting" : "Export JSON"}
          </button>
        </div>
        <div className="mt-4 grid gap-2 sm:grid-cols-3">
          {[
            ["Evidence", evidenceCount],
            ["Missing", missingEvidence],
            ["Audit events", caseRecord.audit_events.length],
          ].map(([label, value]) => (
            <div key={label as string} className="rounded-lg border border-white/10 bg-black/15 px-3 py-2">
              <p className="text-[11px] uppercase tracking-[0.14em] text-zinc-500">{label as string}</p>
              <p className="mt-1 text-sm font-semibold text-zinc-200">{String(value)}</p>
            </div>
          ))}
        </div>
        {exportMessage ? (
          <p className="mt-3 text-xs leading-5 text-emerald-200">{exportMessage}</p>
        ) : null}
        {exportError ? (
          <p className="mt-3 text-xs leading-5 text-red-200">{exportError}</p>
        ) : null}
      </div>
      <p className="mt-4 rounded-xl border border-white/10 bg-black/15 p-3 text-xs leading-5 text-zinc-500">
        {String(sections.declaration_note ?? "Final submission requires authorized approval.")}
      </p>
    </div>
  );
}

function DecisionPanel({
  caseRecord,
  approvalComment,
  setApprovalComment,
  isDeciding,
  onDecision,
}: {
  caseRecord: EudrCaseRecord;
  approvalComment: string;
  setApprovalComment: (value: string) => void;
  isDeciding: boolean;
  onDecision: (decision: "approved" | "rejected") => void;
}) {
  const canApprove = caseRecord.assessment.risk_level !== "blocked" && caseRecord.approval_status === "pending";
  const canReject = caseRecord.approval_status === "pending";

  return (
    <div className="rounded-2xl border border-white/10 bg-white/[0.035] p-5">
      <PanelHeader
        icon={<SealCheck size={18} />}
        title="Human decision"
        subtitle="Approval writes an audit event and locks the DDS draft status."
      />
      <div className="mt-5 rounded-xl border border-white/10 bg-black/15 p-4">
        <div className="flex items-center justify-between gap-3">
          <span className="text-xs font-semibold uppercase tracking-[0.18em] text-zinc-500">
            Approval status
          </span>
          <span className={`rounded-full border px-3 py-1 text-xs ${statusClass[caseRecord.approval_status] ?? "border-white/10 text-zinc-300"}`}>
            {caseRecord.approval_status}
          </span>
        </div>
        <textarea
          value={approvalComment}
          onChange={(event) => setApprovalComment(event.target.value)}
          className="field-input mt-4 min-h-20 resize-y text-sm"
          placeholder="Decision comment"
        />
        <div className="mt-3 grid gap-3 sm:grid-cols-2">
          <button
            type="button"
            disabled={!canReject || isDeciding}
            onClick={() => onDecision("rejected")}
            className="inline-flex h-11 items-center justify-center gap-2 rounded-xl border border-red-400/30 bg-red-400/10 text-sm font-semibold text-red-200 transition hover:bg-red-400/15 disabled:cursor-not-allowed disabled:opacity-45 active:scale-[0.98]"
          >
            <XCircle size={17} />
            Reject
          </button>
          <button
            type="button"
            disabled={!canApprove || isDeciding}
            onClick={() => onDecision("approved")}
            className="inline-flex h-11 items-center justify-center gap-2 rounded-xl bg-emerald-400 text-sm font-semibold text-[#062016] transition hover:bg-emerald-300 disabled:cursor-not-allowed disabled:opacity-45 active:scale-[0.98]"
          >
            <SealCheck size={17} weight="bold" />
            Approve DDS
          </button>
        </div>
        {caseRecord.assessment.risk_level === "blocked" ? (
          <p className="mt-3 text-xs leading-5 text-red-200">
            Blocked cases cannot be approved until critical findings are resolved.
          </p>
        ) : null}
      </div>

      <div className="mt-5 space-y-3">
        {caseRecord.audit_events.map((event) => (
          <div key={`${event.timestamp}-${event.action}`} className="rounded-xl border border-white/10 bg-black/10 p-3">
            <div className="flex items-center justify-between gap-3">
              <span className="text-sm font-medium text-zinc-200">{labelFromKey(event.action)}</span>
              <span className="font-mono text-[11px] text-zinc-600">
                {new Date(event.timestamp).toLocaleString()}
              </span>
            </div>
            <p className="mt-1 text-xs text-zinc-500">{event.actor}</p>
            <p className="mt-2 text-sm leading-5 text-zinc-400">{event.comment}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
