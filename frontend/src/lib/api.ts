import type {
  AnalyzeResponse,
  EudrAssessment,
  EudrAssessmentPayload,
  EudrCaseRecord,
  EudrCommodityProfile,
  EudrDecisionPayload,
  EudrEvidencePayload,
  EudrEvidenceRecord,
  EudrExportPackage,
  EudrWorkspaceBootstrap,
} from "@/lib/types";

const API_BASE = (process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000").replace(/\/+$/, "");

function url(path: string) {
  return `${API_BASE}${path}`;
}

export async function apiGet<T>(path: string): Promise<T> {
  const res = await fetch(url(path));
  if (!res.ok) throw new Error(`GET ${path} failed: ${res.status}`);
  return res.json();
}

export async function apiPost<T>(path: string, body: FormData | unknown): Promise<T> {
  const isForm = body instanceof FormData;
  const res = await fetch(url(path), {
    method: "POST",
    headers: isForm ? {} : { "Content-Type": "application/json" },
    body: isForm ? body : JSON.stringify(body),
  });
  if (!res.ok) throw new Error(`POST ${path} failed: ${res.status}`);
  return res.json();
}

export const cropdoctorApi = {
  health: () => apiGet<{ status: string }>("/api/v1/cropdoctor/health"),
  demo: () => apiGet<AnalyzeResponse>("/api/v1/cropdoctor/demo"),
  analyze: (form: FormData) => apiPost<AnalyzeResponse>("/api/v1/cropdoctor/analyze", form),
};

export const eudrApi = {
  profiles: () => apiGet<EudrCommodityProfile[]>("/api/v1/eudr/profiles"),
  workspace: () => apiGet<EudrWorkspaceBootstrap>("/api/v1/eudr/workspace"),
  assess: (payload: EudrAssessmentPayload) => apiPost<EudrAssessment>("/api/v1/eudr/assess", payload),
  listCases: () => apiGet<EudrCaseRecord[]>("/api/v1/eudr/cases"),
  createCase: (payload: EudrAssessmentPayload) => apiPost<EudrCaseRecord>("/api/v1/eudr/cases", payload),
  listEvidence: (caseId: string) => apiGet<EudrEvidenceRecord[]>(`/api/v1/eudr/cases/${caseId}/evidence`),
  attachEvidence: (caseId: string, payload: EudrEvidencePayload) =>
    apiPost<EudrCaseRecord>(`/api/v1/eudr/cases/${caseId}/evidence`, payload),
  exportCase: (caseId: string) => apiGet<EudrExportPackage>(`/api/v1/eudr/cases/${caseId}/export`),
  decideCase: (caseId: string, payload: EudrDecisionPayload) =>
    apiPost<EudrCaseRecord>(`/api/v1/eudr/cases/${caseId}/decision`, payload),
};
