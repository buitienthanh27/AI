export interface QualityResult {
  score: number;
  status: "good" | "warning" | "bad";
  message: string;
  blur_score: number;
  brightness: number;
  resolution_w: number;
  resolution_h: number;
}

export interface PredictionItem {
  label: string;
  confidence: number;
  rank: number;
}

export interface RAGChunk {
  text: string;
  chunk_id: string;
  metadata: Record<string, unknown>;
  rerank_score?: number;
}

export interface DiagnosisResult {
  diagnosis: string;
  confidence: number;
  severity: "low" | "medium" | "high";
  reasoning: string[];
  recommended_actions: string[];
  follow_up_questions: string[];
  safety_notes: string[];
}

export interface ValidationResult {
  is_valid: boolean;
  score: number;
  violations: string[];
  warnings: string[];
  risk_level: "low" | "medium" | "high" | "critical";
}

export interface AgentStep {
  layer: number;
  name: string;
  status: "pending" | "active" | "done" | "error" | "skipped";
  message: string;
  latency_ms: number;
}

export interface AnalyzeResponse {
  request_id: string;
  trace_id: string;
  image_quality: QualityResult;
  top_predictions: PredictionItem[];
  rag_context: RAGChunk[];
  diagnosis: DiagnosisResult;
  validation: ValidationResult;
  agent_steps: AgentStep[];
  model_info: Record<string, unknown>;
}

export type EudrCommodity = "coffee" | "rubber";

export interface EudrCommodityProfile {
  commodity: EudrCommodity;
  display_name: string;
  description: string;
  required_evidence: string[];
  yield_warning_kg_per_ha: number;
  yield_block_kg_per_ha: number;
  material_forms: string[];
}

export interface EudrPlotPayload {
  plot_id: string;
  geometry_type: "Point" | "Polygon" | "MultiPolygon";
  coordinates: unknown[];
  deforestation_alerts_after_2020: boolean;
  area_ha?: number | null;
  source?: string;
}

export interface EudrAssessmentPayload {
  commodity: EudrCommodity;
  supplier_name: string;
  batch_code: string;
  country_of_production: string;
  total_area_ha: number;
  production_volume_kg: number;
  evidence_documents: string[];
  plots: EudrPlotPayload[];
  operator_name?: string;
  tenant_id?: string;
}

export interface EudrFinding {
  rule_id: string;
  title: string;
  severity: "critical" | "high" | "medium" | "low" | string;
  message: string;
  suggested_action: string;
  evidence_key?: string | null;
}

export interface EudrWorkflowStage {
  name: string;
  status: "complete" | "needs_review" | "ready" | "blocked" | string;
  owner: string;
  description: string;
}

export interface EudrAssessment {
  assessment_id: string;
  commodity: EudrCommodity;
  supplier_name: string;
  batch_code: string;
  risk_level: "low" | "medium" | "high" | "blocked" | string;
  readiness_score: number;
  findings: EudrFinding[];
  missing_evidence: string[];
  evidence_requirements: string[];
  workflow_stages: EudrWorkflowStage[];
  recommendations: string[];
  generated_at: string;
}

export interface EudrDdsDraft {
  dds_id: string;
  status: "draft_ready" | "blocked" | "approved" | "revision_required" | string;
  generated_at: string;
  sections: Record<string, unknown>;
}

export interface EudrAuditEvent {
  timestamp: string;
  action: string;
  actor: string;
  comment: string;
  metadata: Record<string, unknown>;
}

export interface EudrEvidenceRecord {
  evidence_key: string;
  document_id: string;
  file_name: string;
  document_type: string;
  source_system: string;
  issuer: string;
  issued_at: string;
  expires_at?: string | null;
  sha256: string;
  status: string;
  notes: string;
  attached_by: string;
  attached_at: string;
}

export interface EudrCaseRecord {
  case_id: string;
  tenant_id: string;
  approval_status: "pending" | "approved" | "rejected" | string;
  request: EudrAssessmentPayload;
  assessment: EudrAssessment;
  dds_draft: EudrDdsDraft;
  audit_events: EudrAuditEvent[];
  created_at: string;
  updated_at: string;
  evidence_records: EudrEvidenceRecord[];
}

export interface EudrEvidencePayload {
  evidence_key: string;
  document_id: string;
  file_name: string;
  document_type: string;
  source_system: string;
  issuer: string;
  issued_at: string;
  expires_at?: string | null;
  sha256: string;
  notes: string;
  actor: string;
}

export interface EudrExportPackage {
  package_id: string;
  format_version: string;
  generated_at: string;
  file_name: string;
  case_id: string;
  tenant_id: string;
  dds_id: string;
  approval_status: "pending" | "approved" | "rejected" | string;
  dds_status: string;
  commodity: EudrCommodity | string;
  assessment_summary: Record<string, unknown>;
  dds_sections: Record<string, unknown>;
  evidence_manifest: Array<{
    evidence_key: string;
    required: boolean;
    status: "attached" | "missing" | string;
  }>;
  plot_manifest: Array<Record<string, unknown>>;
  findings: EudrFinding[];
  audit_events: EudrAuditEvent[];
  integrity: {
    content_sha256: string;
    evidence_count: number;
    missing_evidence_count: number;
    plot_count: number;
    finding_count: number;
    critical_finding_count: number;
    audit_event_count: number;
  };
}

export interface EudrDecisionPayload {
  decision: "approved" | "rejected";
  actor: string;
  comment: string;
}

export interface EudrWorkspaceBootstrap {
  domain_id: string;
  name: string;
  description: string;
  profiles: EudrCommodityProfile[];
  workflow: string[];
  risk_levels: string[];
  default_tenant_id: string;
}
