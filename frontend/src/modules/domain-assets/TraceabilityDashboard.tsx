"use client";

import { Gauge } from "@phosphor-icons/react";

import type { CaseRecord, DomainAssets } from "../types";

interface TraceabilityDashboardProps {
  assets: DomainAssets;
  caseRecord: CaseRecord | null;
}

export function TraceabilityDashboard({ assets, caseRecord }: TraceabilityDashboardProps) {
  if (!assets.geojson && !assets.traceability) return null;

  const plotCount = assets.geojson?.features.length ?? Number(caseRecord?.extracted_data?.plotsCount ?? 0);
  const missingGeo = assets.geojson?.features.filter((feature) => feature.properties?.documentStatus !== "available").length ?? 0;
  const lots = assets.traceability?.lots ?? [];
  const riskyLots = lots.filter((lot) => lot.readiness !== "ready").length;
  const readiness = plotCount > 0 ? Math.round(((plotCount - missingGeo) / plotCount) * 100) : 0;

  return (
    <section className="rounded-2xl p-4 app-surface-soft">
      <div className="mb-4 flex items-center gap-2 border-b app-border pb-3">
        <Gauge size={18} className="app-accent" />
        <h3 className="text-xs font-bold uppercase tracking-widest app-muted">Traceability readiness</h3>
      </div>

      <div className="grid grid-cols-2 gap-3">
        <Metric value={`${readiness}%`} label="evidence readiness" />
        <Metric value={missingGeo} label="plot cần bổ sung" />
        <Metric value={lots.length} label="lô truy xuất" />
        <Metric value={riskyLots} label="lô cần review" />
      </div>
    </section>
  );
}

function Metric({ value, label }: { value: string | number; label: string }) {
  return (
    <div className="rounded-xl border app-border bg-[var(--app-input)] p-3.5">
      <p className="font-mono text-xl app-text">{value}</p>
      <p className="mt-1 text-xs app-muted">{label}</p>
    </div>
  );
}
