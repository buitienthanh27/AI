export interface DomainSummary {
  domainId: string;
  name: string;
  displayName: string;
  description: string;
  defaultCaseType?: string;
}

export interface FormField {
  name: string;
  label: string;
  type: "text" | "textarea" | "select" | "number" | "date" | "file";
  required?: boolean;
  options?: string[];
}

export interface FormTemplate {
  domainId: string;
  caseType: string;
  title: string;
  fields: FormField[];
}

export interface MockCase {
  title: string;
  inputText: string;
  expectedRisk?: string;
}

export interface AuditLog {
  timestamp: string;
  step: string;
  message: string;
}

export interface RiskFlag {
  id?: string;
  name?: string;
  severity: string;
  message: string;
  suggested_action?: string;
}

export interface ValidationResults {
  is_valid: boolean;
  errors: string[];
  warnings: string[];
  risk_flags?: RiskFlag[];
  recommendations?: string[];
  rag_reference?: string;
  rag_sources?: RagSource[];
  readiness_score?: number;
  readiness_status?: "ready" | "needs_review" | "blocked" | string;
  severity_counts?: {
    critical: number;
    high: number;
    medium: number;
    low: number;
  };
  total_penalty?: number;
}

export interface RagSource {
  source_name: string;
  document_id?: string;
  chunk_id?: string;
  chunk_index?: number;
  score: number;
  text_preview?: string;
}

export interface CaseRecord {
  id: string;
  domain_id: string;
  domain_name?: string;
  case_type?: string;
  title?: string;
  form_text: string;
  input_data?: Record<string, unknown>;
  extracted_data: Record<string, unknown>;
  validation_results?: ValidationResults;
  risk_flags?: RiskFlag[];
  recommendations?: string[];
  human_approval: string;
  approval_status?: string;
  status: string;
  audit_logs: AuditLog[];
  created_at?: string;
}

export interface GeoJsonFeature {
  type: "Feature";
  properties?: Record<string, unknown>;
  geometry?: {
    type: string;
    coordinates: number[][][] | number[][][][];
  };
}

export interface GeoJsonFeatureCollection {
  type: "FeatureCollection";
  features: GeoJsonFeature[];
}

export interface DomainAssets {
  geojson?: GeoJsonFeatureCollection;
  traceability?: {
    lots?: Array<Record<string, unknown>>;
  };
  evidenceTemplate?: string;
  qrTemplate?: string;
}

export interface BusinessRule {
  id?: string;
  name?: string;
  severity?: "low" | "medium" | "high" | "critical" | string;
  condition?: Record<string, unknown>;
  message?: string;
  suggestedAction?: string;
}

export interface BusinessRulesConfig {
  rules: BusinessRule[];
}

export interface CustomerConfig {
  domain_id: string;
  system_prompt: string;
  business_rules: BusinessRulesConfig;
  notes?: string;
  updated_at?: string;
}

export interface KnowledgeDocument {
  document_id: string;
  domain_id?: string;
  source_name?: string;
  created_at?: string;
  chunks: number;
}
