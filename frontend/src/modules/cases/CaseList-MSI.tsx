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
    <section className="flex min-h-[240px] flex-1 flex-col">
      <div className="mb-6 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <ClockCounterClockwise size={20} className="text-[var(--app-muted)]" />
          <h2 className="text-xs font-bold uppercase tracking-widest text-[var(--app-muted)]">Case đã xử lý ({cases.length})</h2>
        </div>
        <button
          type="button"
          onClick={onCreateNew}
          className="group flex items-center gap-2 rounded-full border border-white/10 bg-white/[0.02] px-4 py-2 text-xs font-semibold text-[var(--app-fg)] transition-all hover:border-rose-500/50 hover:bg-rose-500/10 hover:text-rose-400 active:scale-[0.98]"
        >
          <Plus size={14} className="transition-transform group-hover:rotate-90" />
          Tạo mới
        </button>
      </div>

      {cases.length === 0 ? (
        <div className="flex flex-1 items-center justify-center rounded-[2rem] border border-dashed border-white/10 bg-white/[0.01] p-8 text-center">
          <p className="text-sm text-[var(--app-muted)]">Chưa có case nào. Chọn domain pack và gửi input đầu tiên.</p>
        </div>
      ) : (
        <div className="space-y-3 overflow-y-auto pr-2">
          <AnimatePresence initial={false}>
            {cases.map((item) => {
              const active = item.id === selectedId;
              const status = item.human_approval === "pending" ? "Chờ duyệt" : item.human_approval;

              return (
                <motion.button
                  key={item.id}
                  type="button"
                  onClick={() => onSelect(item.id)}
                  className={`group w-full rounded-[1.5rem] border p-5 text-left transition-all active:scale-[0.98] ${
                    active
                      ? "border-rose-500/30 bg-rose-500/5 shadow-[inset_0_1px_0_rgba(255,255,255,0.05),0_0_20px_-5px_rgba(244,63,94,0.15)] text-[var(--app-fg)]"
                      : "border-white/5 bg-white/[0.01] text-[var(--app-muted)] hover:border-white/20 hover:bg-white/[0.03]"
                  }`}
                  layout
                  whileHover={{ y: active ? 0 : -2 }}
                >
                  <div className="flex items-start justify-between gap-4">
                    <div className="min-w-0">
                      <p className={`truncate text-sm font-semibold transition-colors ${active ? "text-rose-100" : "group-hover:text-[var(--app-fg)]"}`}>
                        {item.title || item.domain_name || "Case chưa đặt tên"}
                      </p>
                      <p className="mt-1.5 truncate text-xs text-[var(--app-muted)]">{item.domain_name || item.domain_id}</p>
                    </div>
                    <span className={`shrink-0 rounded-full border px-3 py-1 font-mono text-[10px] font-bold uppercase tracking-wider ${
                      active ? "border-rose-500/30 bg-rose-500/10 text-rose-300" : "border-[var(--app-border)] bg-[var(--app-panel-soft)] text-[var(--app-muted)]"
                    }`}>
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
