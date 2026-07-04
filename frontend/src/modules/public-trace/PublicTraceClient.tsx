"use client";

import { useEffect, useMemo, useState } from "react";
import { CheckCircle, FileText, QrCode, Warning } from "@phosphor-icons/react";

import { API_BASE_URL } from "../config";
import type { CaseRecord } from "../types";

interface PublicTraceClientProps {
  caseId: string;
}

function getReadiness(caseRecord: CaseRecord) {
  const errors = caseRecord.validation_results?.errors.length ?? 0;
  const warnings = caseRecord.validation_results?.warnings.length ?? 0;
  if (errors > 0) return "Cần bổ sung";
  if (warnings > 0) return "Cần rà soát";
  return "Sẵn sàng";
}

export function PublicTraceClient({ caseId }: PublicTraceClientProps) {
  const [caseRecord, setCaseRecord] = useState<CaseRecord | null>(null);
  const [status, setStatus] = useState<"loading" | "ready" | "error">("loading");

  useEffect(() => {
    let active = true;

    async function loadCase() {
      try {
        const response = await fetch(`${API_BASE_URL}/requests/${caseId}`);
        if (!response.ok) throw new Error("Không tìm thấy case.");
        const data = (await response.json()) as CaseRecord;
        if (!active) return;
        setCaseRecord(data);
        setStatus("ready");
      } catch {
        if (active) setStatus("error");
      }
    }

    loadCase();

    return () => {
      active = false;
    };
  }, [caseId]);

  const readiness = useMemo(() => (caseRecord ? getReadiness(caseRecord) : "Đang tải"), [caseRecord]);

  return (
    <main className="min-h-[100dvh] bg-[var(--app-input)] px-4 py-8 text-[var(--app-fg)]">
      <div className="mx-auto max-w-4xl space-y-6">
        <header className="rounded-2xl border border-[var(--app-border-strong)] bg-[var(--app-panel-soft)] p-6">
          <div className="flex items-start justify-between gap-4">
            <div>
              <div className="flex items-center gap-2 text-sky-400">
                <QrCode size={20} />
                <span className="text-xs font-bold uppercase tracking-widest">Public traceability view</span>
              </div>
              <h1 className="mt-3 text-2xl font-semibold tracking-tight">{caseRecord?.title || "Traceability case"}</h1>
              <p className="mt-2 text-sm leading-relaxed text-[var(--app-muted)]">
                Trang tóm tắt dành cho buyer: chỉ hiển thị trạng thái truy xuất, không thay thế kiểm tra pháp lý cuối cùng.
              </p>
            </div>
            <span className="rounded-full border border-[var(--app-border)] bg-[var(--app-input)] px-3 py-1 text-xs font-semibold text-[var(--app-fg)]">
              {readiness}
            </span>
          </div>
        </header>

        {status === "loading" ? (
          <div className="h-48 rounded-2xl border border-[var(--app-border-strong)] bg-[var(--app-panel-soft)] animate-pulse" />
        ) : status === "error" || !caseRecord ? (
          <div className="rounded-2xl border border-rose-500/20 bg-rose-500/5 p-6 text-rose-200">
            Không tải được public trace case.
          </div>
        ) : (
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            <section className="rounded-2xl border border-[var(--app-border-strong)] bg-[var(--app-panel-soft)] p-5">
              <div className="mb-4 flex items-center gap-2 border-b border-[var(--app-border-strong)] pb-3">
                <FileText size={16} className="text-sky-400" />
                <h2 className="text-xs font-bold uppercase tracking-widest text-[var(--app-muted)]">Thông tin lô hàng</h2>
              </div>
              <div className="space-y-3 text-sm">
                {Object.entries(caseRecord.extracted_data).slice(0, 8).map(([key, value]) => (
                  <div key={key} className="flex justify-between gap-4 border-b border-[var(--app-border-strong)] pb-2">
                    <span className="font-mono text-xs text-[var(--app-subtle)]">{key}</span>
                    <span className="text-right text-[var(--app-fg)]">{String(value || "Chưa có")}</span>
                  </div>
                ))}
              </div>
            </section>

            <section className="rounded-2xl border border-[var(--app-border-strong)] bg-[var(--app-panel-soft)] p-5">
              <div className="mb-4 flex items-center gap-2 border-b border-[var(--app-border-strong)] pb-3">
                {caseRecord.validation_results?.is_valid ? (
                  <CheckCircle size={16} className="text-emerald-400" />
                ) : (
                  <Warning size={16} className="text-amber-400" />
                )}
                <h2 className="text-xs font-bold uppercase tracking-widest text-[var(--app-muted)]">Trạng thái kiểm tra</h2>
              </div>
              <p className="text-sm leading-relaxed text-[var(--app-muted)]">
                {caseRecord.validation_results?.is_valid
                  ? "Case không có lỗi nghiêm trọng theo rule hiện tại."
                  : "Case còn điểm cần bổ sung hoặc cần compliance officer rà soát."}
              </p>
              <div className="mt-4 rounded-xl border border-[var(--app-border-strong)] bg-[var(--app-input)] p-4 text-xs text-[var(--app-muted)]">
                Approval: <span className="font-semibold text-[var(--app-fg)]">{caseRecord.approval_status}</span>
              </div>
            </section>
          </div>
        )}
      </div>
    </main>
  );
}
