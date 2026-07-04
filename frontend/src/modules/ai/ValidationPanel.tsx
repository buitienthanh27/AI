"use client";

import { CheckCircle, FileText, Gauge, Warning, XCircle } from "@phosphor-icons/react";

import type { ValidationResults } from "../types";

interface ValidationPanelProps {
  validation?: ValidationResults;
}

const statusLabel: Record<string, string> = {
  ready: "Sẵn sàng",
  needs_review: "Cần rà soát",
  blocked: "Đang bị chặn",
};

function readinessTone(status?: string) {
  if (status === "ready") return "border-emerald-500/20 bg-emerald-500/10 text-emerald-400";
  if (status === "blocked") return "border-rose-500/20 bg-rose-500/10 text-rose-400";
  return "border-amber-500/20 bg-amber-500/10 text-amber-400";
}

export function ValidationPanel({ validation }: ValidationPanelProps) {
  if (!validation) {
    return <p className="text-sm app-muted">Chưa có kết quả kiểm tra.</p>;
  }

  const errors = validation.errors || [];
  const warnings = validation.warnings || [];
  const hasIssues = errors.length > 0 || warnings.length > 0;
  const readinessScore = validation.readiness_score ?? (validation.is_valid ? 100 : 0);
  const readinessStatus = validation.readiness_status ?? (validation.is_valid ? "ready" : "needs_review");

  return (
    <div className="space-y-4">
      <div className={`rounded-2xl border p-4 ${readinessTone(readinessStatus)}`}>
        <div className="flex items-start justify-between gap-4">
          <div className="flex items-center gap-2">
            <Gauge size={18} />
            <span className="text-xs font-bold uppercase tracking-widest">Readiness score</span>
          </div>
          <span className="font-mono text-2xl font-bold">{readinessScore}%</span>
        </div>
        <div className="mt-3 h-2 overflow-hidden rounded-full bg-[color-mix(in_srgb,currentColor_18%,transparent)]">
          <div
            className="h-full rounded-full bg-current transition-all"
            style={{ width: `${Math.max(0, Math.min(100, readinessScore))}%` }}
          />
        </div>
        <div className="mt-3 flex flex-wrap gap-2 text-xs font-semibold">
          <span>{statusLabel[readinessStatus] || readinessStatus}</span>
          {validation.severity_counts ? (
            <>
              <span>Critical {validation.severity_counts.critical}</span>
              <span>High {validation.severity_counts.high}</span>
              <span>Medium {validation.severity_counts.medium}</span>
              <span>Low {validation.severity_counts.low}</span>
            </>
          ) : null}
        </div>
      </div>

      {errors.map((error, index) => (
        <div
          key={`${error}-${index}`}
          className="flex gap-3 rounded-xl border border-rose-500/20 bg-rose-500/10 p-3.5 text-sm leading-relaxed text-rose-400"
        >
          <XCircle size={17} className="mt-0.5 shrink-0" />
          <span>{error}</span>
        </div>
      ))}

      {warnings.map((warning, index) => (
        <div
          key={`${warning}-${index}`}
          className="flex gap-3 rounded-xl border border-amber-500/20 bg-amber-500/10 p-3.5 text-sm leading-relaxed text-amber-400"
        >
          <Warning size={17} className="mt-0.5 shrink-0" />
          <span>{warning}</span>
        </div>
      ))}

      {!hasIssues ? (
        <div className="flex gap-3 rounded-xl border border-emerald-500/20 bg-emerald-500/10 p-3.5 text-sm leading-relaxed text-emerald-400">
          <CheckCircle size={17} className="shrink-0" />
          <span>Case hợp lệ theo rule hiện tại. Người phụ trách vẫn là bên ra quyết định cuối cùng.</span>
        </div>
      ) : null}

      <div className="rounded-2xl p-4 app-surface-soft">
        <span className="block text-xs font-bold uppercase tracking-widest app-muted">
          Tài liệu chính sách đối chiếu
        </span>
        <p className="mt-2 text-sm leading-relaxed app-muted">
          {validation.rag_reference || "Không tìm thấy chính sách liên quan trực tiếp."}
        </p>

        {validation.rag_sources?.length ? (
          <div className="mt-4 space-y-3">
            {validation.rag_sources.map((source) => (
              <div key={source.chunk_id || `${source.source_name}-${source.chunk_index}`} className="rounded-xl border app-border bg-[var(--app-input)] p-3.5">
                <div className="flex items-start justify-between gap-3">
                  <div className="flex items-center gap-2">
                    <FileText size={16} className="app-accent" />
                    <span className="text-sm font-bold app-text">{source.source_name}</span>
                  </div>
                  <span className="font-mono text-xs app-subtle">{Math.round(source.score * 100)}%</span>
                </div>
                {source.text_preview ? (
                  <p className="mt-2 line-clamp-3 text-[13px] leading-relaxed app-muted">{source.text_preview}</p>
                ) : null}
              </div>
            ))}
          </div>
        ) : null}
      </div>
    </div>
  );
}
