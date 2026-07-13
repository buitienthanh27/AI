"use client";

import { motion, AnimatePresence } from "framer-motion";
import type { AgentStep } from "@/lib/types";

export function AgentTimeline({
  steps,
  currentStepIndex,
}: {
  steps: AgentStep[];
  currentStepIndex: number;
}) {
  return (
    <div className="space-y-2.5">
      {steps.map((step, i) => {
        const done = i < currentStepIndex;
        const active = i === currentStepIndex;
        const status = step.status || (done ? "done" : "pending");

        const statusBadge: Record<string, string> = {
          done: "bg-[var(--accent-color)] text-black font-extrabold",
          error: "bg-rose-500 text-white font-bold",
          skipped: "bg-zinc-600 text-zinc-200",
          pending: "bg-zinc-800 text-zinc-500",
          active: "bg-[var(--accent-color)] text-black font-extrabold animate-pulse",
        };

        const statusLabel: Record<string, string> = {
          done: "Hoàn thành",
          error: "Lỗi",
          skipped: "Bỏ qua",
          pending: "Chờ",
          active: "Đang chạy",
        };

        return (
          <motion.div
            key={step.layer}
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: i * 0.04, duration: 0.25 }}
            className={`flex items-center gap-3 rounded-xl px-3 py-2.5 transition-colors ${
              active ? "bg-[var(--accent-glow)]" : done ? "bg-zinc-900/30" : ""
            }`}
          >
            {/* Number + status */}
            <div className="relative flex h-7 w-7 shrink-0 items-center justify-center">
              {(done || active) && status !== "pending" && status !== "skipped" ? (
                <motion.span
                  className={`inline-flex h-5 w-5 items-center justify-center rounded-full text-[10px] ${
                    statusBadge[status] || statusBadge.pending
                  }`}
                  initial={{ scale: 0 }}
                  animate={{ scale: 1 }}
                  transition={{ type: "spring", stiffness: 400, damping: 18 }}
                >
                  {status === "done" ? "✓" : "●"}
                </motion.span>
              ) : (
                <span className="h-2.5 w-2.5 rounded-full border border-zinc-600" />
              )}
            </div>

            {/* Layer label + message */}
            <div className="flex-1 min-w-0">
              <p className="text-[13px] font-semibold text-zinc-200 truncate">
                {step.name}
              </p>
              {step.message && (
                <p className="text-[11px] text-zinc-500 truncate">{step.message}</p>
              )}
            </div>

            {/* Status badge */}
            <span
              className={`text-[10px] px-2 py-0.5 rounded-full font-bold uppercase tracking-wider shrink-0 ${
                statusBadge[status] || statusBadge.pending
              }`}
            >
              {statusLabel[status] || status}
            </span>

            {/* Latency */}
            {done && step.latency_ms > 0 && (
              <span className="text-[11px] font-mono text-zinc-600 shrink-0 w-14 text-right">
                {step.latency_ms}ms
              </span>
            )}
          </motion.div>
        );
      })}

      <AnimatePresence>
        {currentStepIndex >= steps.length && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="flex items-center gap-2 pt-1 text-xs text-[var(--accent-soft)] font-semibold"
          >
            <span className="h-1.5 w-1.5 rounded-full bg-[var(--accent-color)]" />
            Tất cả tầng hoàn thành · đang chuẩn bị kết quả...
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
