"use client";

import { Robot } from "@phosphor-icons/react";
import { motion, AnimatePresence } from "framer-motion";

import type { BackendStatus } from "./useWorkflowWorkspace";

interface WorkflowHeaderProps {
  backendStatus: BackendStatus;
  selectedDomainName?: string;
}

export function WorkflowHeader({ backendStatus, selectedDomainName }: WorkflowHeaderProps) {
  return (
    <header className="sticky top-0 z-40 border-b border-[var(--app-border-strong)] bg-[var(--app-input)] px-5 py-4 backdrop-blur-xl">
      <div className="mx-auto flex max-w-[1500px] items-center justify-between gap-4">
        <div className="flex items-center gap-4">
          <div className="rounded-2xl border border-[var(--app-border)] bg-[var(--app-panel-soft)] p-2.5 shadow-[inset_0_1px_0_rgba(255,255,255,0.06)]">
            <Robot size={24} className="text-teal-400" />
          </div>
          <div>
            <h1 className="text-lg font-bold tracking-tight text-[var(--app-fg)]">AI Business Workflow Copilot</h1>
            <p className="text-[11px] font-medium text-[var(--app-muted)]">
              {selectedDomainName || "Customer-configurable AI-native workflow"}
            </p>
          </div>
        </div>

        <motion.div
          layout
          className={`flex items-center gap-2 rounded-full border px-3 py-1.5 text-[10px] font-bold uppercase tracking-widest shadow-lg ${
            backendStatus === "online"
              ? "border-teal-500/30 bg-teal-500/10 text-teal-300"
              : backendStatus === "offline"
                ? "border-rose-500/30 bg-rose-500/10 text-rose-300"
                : "border-amber-500/30 bg-amber-500/10 text-amber-300"
          }`}
        >
          <motion.span layout className={`h-1.5 w-1.5 rounded-full bg-current ${backendStatus === "online" ? "animate-breathe" : ""}`} />
          <AnimatePresence mode="wait">
            <motion.span
              key={backendStatus}
              initial={{ opacity: 0, y: -5 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: 5 }}
              className="min-w-[64px] text-center"
            >
              {backendStatus === "online" ? "Online" : backendStatus === "offline" ? "Offline" : "Connecting"}
            </motion.span>
          </AnimatePresence>
        </motion.div>
      </div>
    </header>
  );
}
