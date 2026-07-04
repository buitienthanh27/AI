"use client";

import { CheckCircle, FileText, Gauge, Warning, XCircle } from "@phosphor-icons/react";
import { motion, Variants } from "framer-motion";

import type { ValidationResults } from "../types";
import { AnimatedCounter } from "../ui/AnimatedCounter";

interface ValidationPanelProps {
  validation?: ValidationResults;
}

const statusLabel: Record<string, string> = {
  ready: "Sẵn sàng",
  needs_review: "Cần rà soát",
  blocked: "Đang bị chặn",
};

function readinessTone(status?: string) {
  if (status === "ready") return "border-emerald-500/20 bg-emerald-500/5 text-emerald-400 shadow-[0_0_20px_rgba(16,185,129,0.1)]";
  if (status === "blocked") return "border-rose-500/20 bg-rose-500/5 text-rose-400 shadow-[0_0_20px_rgba(244,63,94,0.1)]";
  return "border-amber-500/20 bg-amber-500/5 text-amber-400 shadow-[0_0_20px_rgba(245,158,11,0.1)]";
}

const staggerContainer: Variants = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.1 } },
};

const staggerItem: Variants = {
  hidden: { opacity: 0, y: 10 },
  show: { opacity: 1, y: 0, transition: { type: "spring", stiffness: 200, damping: 20 } },
};

export function ValidationPanel({ validation }: ValidationPanelProps) {
  if (!validation) {
    return <p className="text-sm text-[var(--app-muted)]">Chưa có kết quả kiểm tra.</p>;
  }

  const hasIssues = validation.errors.length > 0 || validation.warnings.length > 0;
  const readinessScore = validation.readiness_score ?? (validation.is_valid ? 100 : 0);
  const readinessStatus = validation.readiness_status ?? (validation.is_valid ? "ready" : "needs_review");

  return (
    <motion.div className="space-y-6" variants={staggerContainer} initial="hidden" animate="show">
      {/* Readiness Score Card */}
      <motion.div variants={staggerItem} className={`rounded-[2rem] border p-8 backdrop-blur-md transition-all ${readinessTone(readinessStatus)}`}>
        <div className="flex items-start justify-between gap-4">
          <div className="flex items-center gap-3">
            <Gauge size={24} />
            <span className="text-xs font-bold uppercase tracking-widest opacity-80">Readiness score</span>
          </div>
          <span className="font-mono text-4xl font-bold tracking-tighter">
            <AnimatedCounter value={readinessScore} />%
          </span>
        </div>
        <div className="mt-6 h-2 overflow-hidden rounded-full bg-[var(--app-input)]">
          <motion.div
            className="h-full rounded-full bg-current"
            initial={{ width: 0 }}
            animate={{ width: `${Math.max(0, Math.min(100, readinessScore))}%` }}
            transition={{ duration: 1, ease: "easeOut" }}
          />
        </div>
        <div className="mt-4 flex flex-wrap gap-3 text-xs font-bold">
          <span className="uppercase tracking-widest">{statusLabel[readinessStatus] || readinessStatus}</span>
          {validation.severity_counts ? (
            <div className="ml-auto flex gap-4 opacity-70">
              {validation.severity_counts.critical > 0 && <span>Critical {validation.severity_counts.critical}</span>}
              {validation.severity_counts.high > 0 && <span>High {validation.severity_counts.high}</span>}
              {validation.severity_counts.medium > 0 && <span>Medium {validation.severity_counts.medium}</span>}
              {validation.severity_counts.low > 0 && <span>Low {validation.severity_counts.low}</span>}
            </div>
          ) : null}
        </div>
      </motion.div>

      {/* Errors & Warnings */}
      <motion.div variants={staggerContainer} className="space-y-3">
        {validation.errors.map((error, index) => (
          <motion.div
            variants={staggerItem}
            key={`${error}-${index}`}
            className="flex gap-4 rounded-[1.5rem] border border-rose-500/20 bg-rose-500/5 p-5 text-sm leading-relaxed text-rose-200 shadow-[inset_0_1px_0_rgba(255,255,255,0.05)]"
          >
            <XCircle size={20} className="mt-0.5 shrink-0 text-rose-400" />
            <span>{error}</span>
          </motion.div>
        ))}

        {validation.warnings.map((warning, index) => (
          <motion.div
            variants={staggerItem}
            key={`${warning}-${index}`}
            className="flex gap-4 rounded-[1.5rem] border border-amber-500/20 bg-amber-500/5 p-5 text-sm leading-relaxed text-amber-200 shadow-[inset_0_1px_0_rgba(255,255,255,0.05)]"
          >
            <Warning size={20} className="mt-0.5 shrink-0 text-amber-400" />
            <span>{warning}</span>
          </motion.div>
        ))}

        {!hasIssues ? (
          <motion.div variants={staggerItem} className="flex gap-4 rounded-[1.5rem] border border-emerald-500/20 bg-emerald-500/5 p-5 text-sm text-emerald-200 shadow-[inset_0_1px_0_rgba(255,255,255,0.05)]">
            <CheckCircle size={20} className="shrink-0 text-emerald-400" />
            <span>Case hợp lệ theo rule hiện tại. Người phụ trách vẫn là bên ra quyết định cuối cùng.</span>
          </motion.div>
        ) : null}
      </motion.div>

      {/* RAG Citations */}
      <motion.div variants={staggerItem} className="rounded-[2rem] border border-white/5 bg-[var(--app-input)] p-8 shadow-[inset_0_1px_0_rgba(255,255,255,0.05)]">
        <span className="block text-xs font-bold uppercase tracking-widest text-[var(--app-muted)]">
          Tài liệu chính sách đối chiếu (RAG Citations)
        </span>
        <p className="mt-3 text-sm leading-relaxed text-[var(--app-fg)]">
          {validation.rag_reference || "Không tìm thấy chính sách liên quan trực tiếp."}
        </p>

        {validation.rag_sources?.length ? (
          <div className="mt-6 space-y-3">
            {validation.rag_sources.map((source) => (
              <motion.div whileHover={{ scale: 1.01 }} key={source.chunk_id || `${source.source_name}-${source.chunk_index}`} className="rounded-[1.5rem] border border-white/5 bg-white/[0.02] p-5 shadow-[inset_0_1px_0_rgba(255,255,255,0.02)] transition-colors hover:border-teal-500/30 hover:bg-white/[0.04]">
                <div className="flex items-start justify-between gap-4">
                  <div className="flex items-center gap-3">
                    <FileText size={18} className="text-amber-500" />
                    <span className="text-sm font-semibold text-[var(--app-fg)]">{source.source_name}</span>
                  </div>
                  <span className="rounded-full bg-[var(--app-panel-soft)] px-3 py-1 font-mono text-xs text-[var(--app-muted)]">
                    <AnimatedCounter value={Math.round(source.score * 100)} />% Match
                  </span>
                </div>
                {source.text_preview ? (
                  <p className="mt-3 pl-7 line-clamp-3 text-xs leading-relaxed text-[var(--app-muted)] italic">
                    &ldquo;{source.text_preview}&rdquo;
                  </p>
                ) : null}
              </motion.div>
            ))}
          </div>
        ) : null}
      </motion.div>
    </motion.div>
  );
}
