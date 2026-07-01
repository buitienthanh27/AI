"use client";

import { useState } from "react";
import { ArrowRight, Check, FlowArrow, Folder, ShieldCheck, Warning, X } from "@phosphor-icons/react";
import { AnimatePresence, motion } from "framer-motion";

import { ValidationPanel } from "../../ai/ValidationPanel";
import { AuditLogTimeline } from "../../audit/AuditLogTimeline";
import { CaseList } from "../../cases/CaseList";
import { EvidencePackPreview } from "../../domain-assets/EvidencePackPreview";
import { GeoJsonMapView } from "../../domain-assets/GeoJsonMapView";
import { QRPublicPreview } from "../../domain-assets/QRPublicPreview";
import { TraceabilityDashboard } from "../../domain-assets/TraceabilityDashboard";
import { ActionLoader } from "../../ui/ActionLoader";
import { ConfirmationModal } from "../../ui/ConfirmationModal";
import type { CaseRecord, DomainAssets } from "../../types";

interface ReviewStepProps {
  cases: CaseRecord[];
  selectedId: string | null;
  selectedCase: CaseRecord | null;
  domainAssets: DomainAssets;
  onSelectCase: (id: string) => void;
  onCreateNew: () => void;
  onApprove: (decision: "approved" | "rejected") => void;
  loadingApproval: boolean;
  actionMessage: string;
}

function formatValue(value: unknown): string {
  if (value === null || value === undefined || value === "") return "Chưa có";
  if (Array.isArray(value)) return value.length ? value.join(", ") : "Chưa có";
  if (typeof value === "object") return JSON.stringify(value, null, 2);
  return String(value);
}

export function ReviewStep({
  cases,
  selectedId,
  selectedCase,
  domainAssets,
  onSelectCase,
  onCreateNew,
  onApprove,
  loadingApproval,
  actionMessage,
}: ReviewStepProps) {
  const [confirmAction, setConfirmAction] = useState<{ type: "approved" | "rejected" } | null>(null);

  return (
    <section className="grid gap-6 xl:grid-cols-[0.72fr_1.28fr]">
      <div className="rounded-[2rem] app-surface p-6">
        <CaseList cases={cases} selectedId={selectedId} onSelect={onSelectCase} onCreateNew={onCreateNew} />
      </div>

      <div className="space-y-6">
        <AnimatePresence mode="wait">
          {selectedCase ? (
            <motion.div
              key={selectedCase.id}
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -12 }}
              className="rounded-[2rem] app-surface p-6"
            >
              <div className="flex items-start justify-between gap-4 border-b app-border pb-5">
                <div>
                  <div className="flex items-center gap-2">
                    <FlowArrow size={17} className="app-accent" />
                    <h2 className="text-sm font-bold app-text">{selectedCase.title || "Chi tiết case"}</h2>
                  </div>
                  <p className="mt-1 text-[11px] font-medium app-muted">{selectedCase.domain_name || selectedCase.domain_id}</p>
                </div>
                <span className="rounded-full border app-border bg-[var(--app-input)] px-3 py-1 text-[10px] font-bold uppercase tracking-wider app-muted">
                  {selectedCase.status}
                </span>
              </div>

              <div className="mt-6 grid gap-6 xl:grid-cols-2">
                <section className="space-y-3">
                  <h3 className="text-[10px] font-bold uppercase tracking-widest app-muted">Dữ liệu trích xuất</h3>
                  <div className="divide-y overflow-hidden rounded-2xl border app-border bg-[var(--app-input)]">
                    {Object.entries(selectedCase.extracted_data ?? {}).map(([key, value]) => (
                      <div key={key} className="grid grid-cols-[120px_1fr] gap-3 px-4 py-3 text-xs">
                        <span className="self-start font-mono text-[10px] app-subtle">{key}</span>
                        <span className="whitespace-pre-wrap break-words font-medium app-text">{formatValue(value)}</span>
                      </div>
                    ))}
                  </div>
                </section>

                <section className="space-y-3">
                  <div className="flex items-center gap-2">
                    <Warning size={16} className="app-accent" />
                    <h3 className="text-[10px] font-bold uppercase tracking-widest app-muted">Validation & RAG</h3>
                  </div>
                  <ValidationPanel validation={selectedCase.validation_results} />
                </section>
              </div>

              {selectedCase.recommendations?.length ? (
                <div className="mt-6 rounded-2xl border app-border bg-[var(--app-input)] p-5">
                  <span className="block text-[9px] font-bold uppercase tracking-widest app-muted">Đề xuất hành động</span>
                  <ul className="mt-3 space-y-2 text-xs">
                    {selectedCase.recommendations.map((item, index) => (
                      <li key={index} className="flex items-start gap-2 app-muted">
                        <ArrowRight size={12} className="mt-1 shrink-0 app-accent" />
                        <span>{item}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              ) : null}

              {selectedCase.human_approval === "pending" ? (
                <div className="mt-6 flex justify-end gap-3 border-t app-border pt-5">
                  <button
                    type="button"
                    onClick={() => setConfirmAction({ type: "rejected" })}
                    className="inline-flex items-center gap-2 rounded-xl border app-border bg-[var(--app-input)] px-4 py-2.5 text-xs font-bold app-muted transition-colors hover:border-rose-500/30 hover:text-rose-400 active:scale-[0.98]"
                  >
                    <X size={14} />
                    Từ chối
                  </button>
                  <button
                    type="button"
                    onClick={() => setConfirmAction({ type: "approved" })}
                    className="inline-flex items-center gap-2 rounded-xl app-accent-bg px-4 py-2.5 text-xs font-bold text-zinc-950 transition-opacity hover:opacity-90 active:scale-[0.98]"
                  >
                    <Check size={14} weight="bold" />
                    Duyệt case
                  </button>
                </div>
              ) : (
                <div className="mt-6 flex items-center justify-between border-t app-border pt-5 text-xs app-muted">
                  <span className="flex items-center gap-1.5">
                    <ShieldCheck size={15} className="app-accent" />
                    Trạng thái phê duyệt
                  </span>
                  <span className="font-bold uppercase tracking-widest app-accent">{selectedCase.human_approval}</span>
                </div>
              )}
            </motion.div>
          ) : (
            <motion.div
              key="empty"
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -12 }}
              className="flex min-h-[360px] flex-col items-center justify-center rounded-[2rem] border border-dashed app-border bg-[var(--app-panel-soft)] p-10 text-center"
            >
              <div className="mb-4 rounded-full border app-border app-surface-soft p-4">
                <Folder size={32} className="app-subtle" />
              </div>
              <h3 className="text-sm font-bold app-text">Chưa chọn case nào</h3>
              <p className="mx-auto mt-2 max-w-[38ch] text-xs leading-relaxed app-muted">
                Tạo case mới hoặc chọn một case trong danh sách để xem extracted data, validation, RAG reference và audit log.
              </p>
            </motion.div>
          )}
        </AnimatePresence>

        <div className="grid gap-6 xl:grid-cols-2">
          <div className="rounded-[2rem] app-surface p-6">
            <AuditLogTimeline logs={selectedCase?.audit_logs ?? []} />
          </div>

          {domainAssets.geojson || domainAssets.traceability || domainAssets.evidenceTemplate || domainAssets.qrTemplate ? (
            <div className="space-y-4 rounded-[2rem] app-surface p-6">
              <TraceabilityDashboard assets={domainAssets} caseRecord={selectedCase} />
              <GeoJsonMapView geojson={domainAssets.geojson} />
              <EvidencePackPreview caseRecord={selectedCase} template={domainAssets.evidenceTemplate} />
              <QRPublicPreview caseRecord={selectedCase} template={domainAssets.qrTemplate} />
            </div>
          ) : null}
        </div>
      </div>

      <ConfirmationModal
        isOpen={!!confirmAction}
        title={confirmAction ? `Xác nhận ${confirmAction.type === "approved" ? "Duyệt" : "Từ chối"} case` : ""}
        type={confirmAction?.type}
        confirmLabel="Xác nhận"
        onConfirm={async () => {
          if (!confirmAction) return;
          const actionType = confirmAction.type;
          setConfirmAction(null);
          await onApprove(actionType);
        }}
        onClose={() => setConfirmAction(null)}
        description={
          confirmAction ? (
            <span>
              Bạn có chắc chắn muốn {confirmAction.type === "approved" ? "phê duyệt" : "từ chối"} hồ sơ{" "}
              <span className="font-semibold app-text">&quot;{selectedCase?.title || "này"}&quot;</span>? Hành động thủ công này sẽ được ghi vào audit log.
            </span>
          ) : null
        }
      />

      <ActionLoader isLoading={loadingApproval} message={actionMessage} />
    </section>
  );
}
