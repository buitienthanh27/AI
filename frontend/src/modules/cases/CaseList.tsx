"use client";

import { ClockCounterClockwise, Plus } from "@phosphor-icons/react";
import { AnimatePresence, motion } from "framer-motion";

import type { CaseRecord } from "../types";

interface CaseListProps {
  cases: CaseRecord[];
  selectedId: string | null;
  onSelect: (id: string) => void;
  onCreateNew: () => void;
}

export function CaseList({ cases, selectedId, onSelect, onCreateNew }: CaseListProps) {
  return (
    <section className="flex min-h-[260px] flex-1 flex-col">
      <div className="mb-4 flex items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <ClockCounterClockwise size={18} className="app-accent" />
          <h2 className="text-xs font-bold uppercase tracking-widest app-muted">Case đã xử lý ({cases.length})</h2>
        </div>
        <button
          type="button"
          onClick={onCreateNew}
          className="flex items-center gap-1.5 text-xs font-semibold app-accent transition-opacity hover:opacity-80 active:scale-[0.98]"
        >
          <Plus size={14} weight="bold" />
          Tạo mới
        </button>
      </div>

      {cases.length === 0 ? (
        <div className="flex flex-1 items-center justify-center rounded-2xl border border-dashed app-border bg-[var(--app-panel-soft)] p-6 text-center">
          <p className="max-w-[34ch] text-sm leading-relaxed app-muted">
            Chưa có case nào. Chọn domain pack và gửi input đầu tiên để bắt đầu workflow.
          </p>
        </div>
      ) : (
        <div className="space-y-3 overflow-y-auto pr-1">
          <AnimatePresence initial={false}>
            {cases.map((item) => {
              const active = item.id === selectedId;
              const status = item.human_approval === "pending" ? "Chờ duyệt" : item.human_approval;

              return (
                <motion.button
                  key={item.id}
                  type="button"
                  onClick={() => onSelect(item.id)}
                  className={`w-full rounded-2xl border p-4 text-left transition-all active:scale-[0.98] ${
                    active
                      ? "border-[color-mix(in_srgb,var(--accent-color)_36%,transparent)] bg-[color-mix(in_srgb,var(--accent-color)_9%,var(--app-panel-strong))] app-text"
                      : "app-border bg-[var(--app-panel-soft)] app-muted hover:bg-[var(--app-panel-strong)]"
                  }`}
                  layout
                  whileHover={{ y: active ? 0 : -1 }}
                >
                  <div className="flex items-start justify-between gap-3">
                    <div className="min-w-0">
                      <p className="truncate text-sm font-semibold app-text">
                        {item.title || item.domain_name || "Case chưa đặt tên"}
                      </p>
                      <p className="mt-1 truncate text-[13px] app-muted">{item.domain_name || item.domain_id}</p>
                    </div>
                    <span className="shrink-0 rounded-lg border app-border bg-[var(--app-input)] px-2.5 py-1 text-[10px] font-bold uppercase tracking-wider app-muted">
                      {status}
                    </span>
                  </div>
                </motion.button>
              );
            })}
          </AnimatePresence>
        </div>
      )}
    </section>
  );
}
