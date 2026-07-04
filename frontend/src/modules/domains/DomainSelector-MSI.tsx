"use client";

import { Buildings, CheckCircle } from "@phosphor-icons/react";
import { motion } from "framer-motion";

import type { DomainSummary } from "../types";
import { StaggerContainer, StaggerItem } from "../ui/StaggerContainer";
import { SpotlightCard } from "../ui/SpotlightCard";

interface DomainSelectorProps {
  domains: DomainSummary[];
  selectedDomainId: string;
  onSelect: (domainId: string) => void;
  loading?: boolean;
}

export function DomainSelector({ domains, selectedDomainId, onSelect, loading }: DomainSelectorProps) {
  if (loading) {
    return (
      <div className="space-y-2">
        <div className="h-4 w-32 rounded bg-[var(--app-panel-soft)] animate-pulse" />
        <div className="h-20 rounded-xl border border-[var(--app-border-strong)] bg-[var(--app-panel-soft)] animate-pulse" />
        <div className="h-20 rounded-xl border border-[var(--app-border-strong)] bg-[var(--app-panel-soft)] animate-pulse" />
      </div>
    );
  }

  return (
    <section className="space-y-4">
      <div className="flex items-center gap-2">
        <Buildings size={16} className="text-teal-400" />
        <h2 className="text-[11px] font-bold uppercase tracking-widest text-[var(--app-muted)]">Domain pack</h2>
      </div>

      <StaggerContainer className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {domains.map((domain) => {
          const active = domain.domainId === selectedDomainId;

          return (
            <StaggerItem key={domain.domainId} className="h-full">
              <motion.button
                type="button"
                onClick={() => onSelect(domain.domainId)}
                className="w-full h-full text-left"
                whileTap={{ scale: 0.96 }}
              >
                <SpotlightCard
                  className={`h-full p-4 transition-all ${
                    active
                      ? "border-teal-500/50 bg-teal-500/5 text-[var(--app-fg)] shadow-[0_0_20px_rgba(45,212,191,0.15)]"
                      : "border-[var(--app-border)] bg-[var(--app-panel-soft)] text-[var(--app-muted)] hover:border-[var(--app-border)] hover:bg-[var(--app-panel-soft)]"
                  }`}
                >
                  <div className="flex items-start justify-between gap-3">
                    <div className="min-w-0">
                      <p className={`truncate text-sm font-semibold ${active ? "text-teal-400" : ""}`}>
                        {domain.displayName}
                      </p>
                      <p className="mt-1.5 line-clamp-2 text-xs leading-relaxed text-[var(--app-muted)]">
                        {domain.description}
                      </p>
                    </div>
                    {active ? (
                      <CheckCircle size={18} weight="fill" className="shrink-0 text-teal-400 drop-shadow-[0_0_8px_rgba(45,212,191,0.5)]" />
                    ) : null}
                  </div>
                </SpotlightCard>
              </motion.button>
            </StaggerItem>
          );
        })}
      </StaggerContainer>
    </section>
  );
}
