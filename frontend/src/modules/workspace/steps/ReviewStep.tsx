"use client";

import { ArrowRight, Check, FlowArrow, Folder, ShieldCheck, Warning, X } from "@phosphor-icons/react";
import { AnimatePresence, motion, Variants } from "framer-motion";

import { ValidationPanel } from "../../ai/ValidationPanel";
import { AuditLogTimeline } from "../../audit/AuditLogTimeline";
import { CaseList } from "../../cases/CaseList";
import { EvidencePackPreview } from "../../domain-assets/EvidencePackPreview";
import { GeoJsonMapView } from "../../domain-assets/GeoJsonMapView";
import { QRPublicPreview } from "../../domain-assets/QRPublicPreview";
import { TraceabilityDashboard } from "../../domain-assets/TraceabilityDashboard";
import type { CaseRecord, DomainAssets } from "../../types";
import { SpotlightCard } from "../../ui/SpotlightCard";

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

// Framer Motion Variants for Staggered Orchestration
const containerVariants: Variants = {
  hidden: { opacity: 0 },
  show: {
    opacity: 1,
    transition: {
      staggerChildren: 0.1,
      delayChildren: 0.1,
    },
  },
};

const itemVariants: Variants = {
  hidden: { opacity: 0, y: 20 },
  show: { 
    opacity: 1, 
    y: 0, 
    transition: { type: "spring", stiffness: 100, damping: 20 } 
  },
};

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
  return (
    <section className="grid items-start gap-8 xl:grid-cols-2">
      {/* LEFT COLUMN: STATIC / STICKY INTAKE & LIST */}
      <div className="flex flex-col gap-8 xl:sticky xl:top-24">
        {/* Case List - Liquid Glass styling */}
        <SpotlightCard className="rounded-[2.5rem] border border-white/5 bg-[var(--app-input)] p-8 shadow-[inset_0_1px_0_rgba(255,255,255,0.05)] backdrop-blur-xl">
          <CaseList cases={cases} selectedId={selectedId} onSelect={onSelectCase} onCreateNew={onCreateNew} />
        </SpotlightCard>

        {/* Audit Log Timeline (moved to left to keep right clean for AI analysis) */}
        {selectedCase && (
          <SpotlightCard className="rounded-[2.5rem] border border-white/5 bg-[var(--app-input)] p-8 shadow-[inset_0_1px_0_rgba(255,255,255,0.05)] backdrop-blur-xl">
             <AuditLogTimeline logs={selectedCase.audit_logs ?? []} />
          </SpotlightCard>
        )}
      </div>

      {/* RIGHT COLUMN: DYNAMIC SCROLL & STAGGERED AI REVEAL */}
      <div className="min-w-0">
        <AnimatePresence mode="wait">
          {selectedCase ? (
            <motion.div
              key={selectedCase.id}
              variants={containerVariants}
              initial="hidden"
              animate="show"
              exit={{ opacity: 0, y: -20, transition: { duration: 0.2 } }}
              className="flex flex-col gap-6"
            >
              {/* Header Card */}
              <motion.div variants={itemVariants}>
                <SpotlightCard className="rounded-[2.5rem] border border-white/10 bg-white/[0.02] p-10 shadow-[inset_0_1px_0_rgba(255,255,255,0.1)] backdrop-blur-2xl">
                  <div className="flex items-center justify-between border-b border-white/10 pb-6">
                    <div>
                      <div className="flex items-center gap-3">
                        <FlowArrow size={24} className="text-rose-500" />
                        <h2 className="text-2xl font-medium tracking-tight text-[var(--app-fg)]">{selectedCase.title || "Chi tiết case"}</h2>
                      </div>
                      <p className="mt-2 text-sm text-[var(--app-muted)]">{selectedCase.domain_name || selectedCase.domain_id}</p>
                    </div>
                    <span className="rounded-full border border-[var(--app-border)] bg-[var(--app-panel-soft)] px-4 py-1.5 text-xs font-semibold uppercase tracking-widest text-[var(--app-muted)]">
                      {selectedCase.status}
                    </span>
                  </div>

                  {/* Extracted Data Section */}
                  <div className="mt-8">
                    <h3 className="text-xs font-bold uppercase tracking-widest text-[var(--app-muted)] mb-4">Dữ liệu trích xuất</h3>
                    <div className="divide-y divide-white/5">
                      {Object.entries(selectedCase.extracted_data ?? {}).map(([key, value]) => (
                        <div key={key} className="grid grid-cols-[140px_1fr] gap-4 py-3">
                          <span className="font-mono text-xs text-[var(--app-muted)]">{key}</span>
                          <span className="text-sm font-medium text-[var(--app-fg)]">{formatValue(value)}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                </SpotlightCard>
              </motion.div>

              {/* Validation & RAG Card */}
              <motion.div variants={itemVariants}>
                <SpotlightCard className="rounded-[2.5rem] border border-white/10 bg-white/[0.02] p-10 shadow-[inset_0_1px_0_rgba(255,255,255,0.1)] backdrop-blur-2xl">
                  <div className="flex items-center gap-3 mb-6">
                    <Warning size={20} className="text-amber-500" />
                    <h3 className="text-xs font-bold uppercase tracking-widest text-[var(--app-muted)]">Validation & RAG</h3>
                  </div>
                  <ValidationPanel validation={selectedCase.validation_results} />
                </SpotlightCard>
              </motion.div>

              {/* Recommendations Card */}
              {selectedCase.recommendations?.length ? (
                <motion.div variants={itemVariants}>
                  <SpotlightCard className="rounded-[2.5rem] border border-white/10 bg-white/[0.02] p-10 shadow-[inset_0_1px_0_rgba(255,255,255,0.1)] backdrop-blur-2xl">
                    <span className="block text-xs font-bold uppercase tracking-widest text-[var(--app-muted)] mb-5">Đề xuất hành động</span>
                    <ul className="space-y-4">
                      {selectedCase.recommendations.map((item, index) => (
                        <li key={index} className="flex items-start gap-3 text-sm text-[var(--app-fg)]">
                          <ArrowRight size={16} className="mt-0.5 shrink-0 text-rose-500" />
                          <span className="leading-relaxed">{item}</span>
                        </li>
                      ))}
                    </ul>
                  </SpotlightCard>
                </motion.div>
              ) : null}

              {/* Assets Preview Section */}
              {(domainAssets.geojson || domainAssets.traceability || domainAssets.evidenceTemplate || domainAssets.qrTemplate) ? (
                <motion.div variants={itemVariants} className="space-y-6">
                  <TraceabilityDashboard assets={domainAssets} caseRecord={selectedCase} />
                  <GeoJsonMapView geojson={domainAssets.geojson} />
                  <EvidencePackPreview caseRecord={selectedCase} template={domainAssets.evidenceTemplate} />
                  <QRPublicPreview caseRecord={selectedCase} template={domainAssets.qrTemplate} />
                </motion.div>
              ) : null}

              {/* Approval Actions */}
              <motion.div variants={itemVariants}>
                <SpotlightCard className="rounded-[2.5rem] border border-white/10 bg-white/[0.02] p-8 shadow-[inset_0_1px_0_rgba(255,255,255,0.1)] backdrop-blur-2xl">
                  {selectedCase.human_approval === "pending" ? (
                    <div className="flex items-center justify-end gap-4">
                      <button
                        type="button"
                        onClick={() => onApprove("rejected")}
                        disabled={loadingApproval}
                        className="group inline-flex items-center gap-2 rounded-full border border-[var(--app-border)] bg-[var(--app-input)] px-6 py-3 text-sm font-semibold text-[var(--app-muted)] transition-all hover:border-rose-500/50 hover:text-rose-400 hover:shadow-[0_0_20px_-5px_rgba(244,63,94,0.3)] active:scale-[0.98]"
                      >
                        <X size={16} className="transition-transform group-hover:rotate-90" />
                        Từ chối
                      </button>
                      <button
                        type="button"
                        onClick={() => onApprove("approved")}
                        disabled={loadingApproval}
                        className="group inline-flex items-center gap-2 rounded-full bg-rose-500 px-6 py-3 text-sm font-bold text-white shadow-[0_0_20px_-5px_rgba(244,63,94,0.5)] transition-all hover:bg-rose-400 hover:shadow-[0_0_30px_-5px_rgba(244,63,94,0.6)] active:scale-[0.98]"
                      >
                        <Check size={16} weight="bold" />
                        {loadingApproval ? actionMessage || "Đang xử lý" : "Duyệt case"}
                      </button>
                    </div>
                  ) : (
                    <div className="flex items-center justify-between text-sm text-[var(--app-muted)]">
                      <span className="flex items-center gap-2">
                        <ShieldCheck size={18} className="text-rose-500" />
                        Trạng thái phê duyệt
                      </span>
                      <span className="font-bold uppercase tracking-widest text-rose-500">{selectedCase.human_approval}</span>
                    </div>
                  )}
                </SpotlightCard>
              </motion.div>

            </motion.div>
          ) : (
            <motion.div
              key="empty"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="flex min-h-[60vh] flex-col items-center justify-center rounded-[2.5rem] border border-dashed border-white/10 bg-white/[0.01] p-12 text-center"
            >
              <div className="mb-6 rounded-full border border-white/5 bg-[var(--app-panel-soft)] p-6 shadow-[inset_0_1px_0_rgba(255,255,255,0.05)]">
                <Folder size={40} className="text-[var(--app-subtle)]" />
              </div>
              <h3 className="text-xl font-medium tracking-tight text-[var(--app-fg)]">Chưa chọn case nào</h3>
              <p className="mx-auto mt-4 max-w-[40ch] text-sm leading-relaxed text-[var(--app-muted)]">
                Tạo case mới hoặc chọn một case trong danh sách để xem trích xuất AI, RAG citations, và đánh giá rủi ro.
              </p>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </section>
  );
}
