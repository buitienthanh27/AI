"use client";

import { Buildings, CheckCircle } from "@phosphor-icons/react";
import { motion } from "framer-motion";

import type { DomainSummary } from "../types";

interface DomainSelectorProps {
  domains: DomainSummary[];
  selectedDomainId: string;
  onSelect: (domainId: string) => void;
  loading?: boolean;
}

export function DomainSelector({ domains, selectedDomainId, onSelect, loading }: DomainSelectorProps) {
  if (loading) {
    return (
      <div className="space-y-3">
        <div className="h-5 w-36 animate-pulse rounded bg-[color-mix(in_srgb,var(--app-muted)_18%,transparent)]" />
        <div className="h-24 animate-pulse rounded-2xl app-surface-soft" />
        <div className="h-24 animate-pulse rounded-2xl app-surface-soft" />
      </div>
    );
  }

  return (
    <section className="space-y-4">
      <div className="flex items-center gap-2">
        <Buildings size={18} className="app-accent" />
        <h2 className="text-xs font-bold uppercase tracking-widest app-muted">Domain pack</h2>
      </div>

      <div className="space-y-3">
        {domains.map((domain) => {
          const active = domain.domainId === selectedDomainId;

          return (
            <motion.button
              key={domain.domainId}
              type="button"
              onClick={() => onSelect(domain.domainId)}
              className={`w-full rounded-2xl border p-4 text-left transition-all active:scale-[0.98] ${
                active
                  ? "border-[color-mix(in_srgb,var(--accent-color)_42%,transparent)] bg-[color-mix(in_srgb,var(--accent-color)_10%,var(--app-panel-strong))] app-text shadow-[inset_0_1px_0_rgba(255,255,255,0.07)]"
                  : "app-border bg-[var(--app-panel-soft)] app-muted hover:border-[color-mix(in_srgb,var(--accent-color)_28%,var(--app-border))] hover:bg-[var(--app-panel-strong)]"
              }`}
              layout
              whileHover={{ y: -1 }}
              whileTap={{ scale: 0.98 }}
            >
              <div className="flex items-start justify-between gap-4">
                <div className="min-w-0">
                  <p className="truncate text-sm font-semibold app-text">{domain.displayName}</p>
                  <p className="mt-1.5 line-clamp-2 text-[13px] leading-relaxed app-muted">{domain.description}</p>
                </div>
                {active ? <CheckCircle size={18} weight="fill" className="shrink-0 app-accent" /> : null}
              </div>
            </motion.button>
          );
        })}
      </div>
    </section>
  );
}
