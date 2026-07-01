"use client";

import { FileText } from "@phosphor-icons/react";

import type { CaseRecord } from "../types";

interface EvidencePackPreviewProps {
  caseRecord: CaseRecord | null;
  template?: string;
}

function resolveToken(caseRecord: CaseRecord, token: string): string {
  const extracted = caseRecord.extracted_data ?? {};
  const validation = caseRecord.validation_results;
  const riskFlags = caseRecord.risk_flags ?? validation?.risk_flags ?? [];

  if (token === "approvalStatus") return caseRecord.approval_status || caseRecord.human_approval;
  if (token === "riskFlags") return riskFlags.length ? riskFlags.map((flag) => flag.message).join("; ") : "Không có";
  if (token === "validationSummary") {
    return validation ? `${validation.errors.length} lỗi, ${validation.warnings.length} cảnh báo` : "Chưa kiểm tra";
  }

  const value = extracted[token] ?? caseRecord.input_data?.[token];
  if (value === undefined || value === null || value === "") return "Chưa có";
  if (Array.isArray(value)) return value.join(", ");
  return String(value);
}

export function EvidencePackPreview({ caseRecord, template }: EvidencePackPreviewProps) {
  if (!template) return null;

  const content = caseRecord
    ? template.replace(/\{\{(\w+)\}\}/g, (_, token: string) => resolveToken(caseRecord, token))
    : template;

  return (
    <section className="rounded-2xl p-4 app-surface-soft">
      <div className="mb-4 flex items-center gap-2 border-b app-border pb-3">
        <FileText size={18} className="app-accent" />
        <h3 className="text-xs font-bold uppercase tracking-widest app-muted">Evidence pack preview</h3>
      </div>
      <pre className="max-h-[360px] overflow-auto whitespace-pre-wrap rounded-xl border app-border bg-[var(--app-input)] p-4 text-[13px] leading-relaxed app-text">
        {content}
      </pre>
    </section>
  );
}
