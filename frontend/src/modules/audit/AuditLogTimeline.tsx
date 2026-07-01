"use client";

import { Terminal } from "@phosphor-icons/react";
import { AnimatePresence, motion } from "framer-motion";

import type { AuditLog } from "../types";

interface AuditLogTimelineProps {
  logs: AuditLog[];
}

export function AuditLogTimeline({ logs }: AuditLogTimelineProps) {
  return (
    <section className="flex min-h-0 flex-1 flex-col gap-4">
      <div className="flex items-center gap-2 border-b app-border pb-3">
        <Terminal size={16} className="app-accent" />
        <span className="text-xs font-bold uppercase tracking-widest app-muted">Agent trace</span>
      </div>

      <div className="flex-1 space-y-3 overflow-y-auto pr-1 font-mono text-xs">
        <AnimatePresence initial={false}>
          {logs.length > 0 ? (
            logs.map((log, index) => (
              <motion.div
                key={`${log.timestamp}-${index}`}
                className="border-l app-border py-1 pl-3.5"
                initial={{ opacity: 0, x: -5 }}
                animate={{ opacity: 1, x: 0 }}
              >
                <div className="flex items-center justify-between gap-3 font-semibold app-subtle">
                  <span>[{log.step.toUpperCase()}]</span>
                  <span>{log.timestamp}</span>
                </div>
                <p className="mt-1.5 leading-relaxed app-muted">{log.message}</p>
              </motion.div>
            ))
          ) : (
            <p className="py-5 text-center text-sm italic app-subtle">Đang chờ luồng agent bắt đầu...</p>
          )}
        </AnimatePresence>
      </div>
    </section>
  );
}
