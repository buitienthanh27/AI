"use client";

import Link from "next/link";
import { ArrowSquareOut, QrCode } from "@phosphor-icons/react";

import type { CaseRecord } from "../types";

interface QRPublicPreviewProps {
  caseRecord: CaseRecord | null;
  template?: string;
}

function pseudoQrBits(seed: string) {
  const chars = seed || "trace";
  return Array.from({ length: 81 }, (_, index) => {
    const code = chars.charCodeAt(index % chars.length);
    return (code + index * 17 + chars.length * 7) % 3 !== 0;
  });
}

export function QRPublicPreview({ caseRecord, template }: QRPublicPreviewProps) {
  if (!template) return null;

  const seed = `${caseRecord?.id ?? "preview"}-${caseRecord?.title ?? "traceability"}`;
  const bits = pseudoQrBits(seed);
  const publicUrl = caseRecord ? `/public-trace/${caseRecord.id}` : null;

  return (
    <section className="rounded-2xl p-4 app-surface-soft">
      <div className="mb-4 flex items-center justify-between border-b app-border pb-3">
        <div className="flex items-center gap-2">
          <QrCode size={18} className="app-accent" />
          <h3 className="text-xs font-bold uppercase tracking-widest app-muted">QR public view</h3>
        </div>
        {publicUrl ? (
          <Link
            href={publicUrl}
            className="flex items-center gap-1 rounded-lg border app-border bg-[var(--app-input)] px-2.5 py-1.5 text-xs font-semibold app-muted transition-colors hover:text-[var(--accent-color)]"
          >
            Mở view
            <ArrowSquareOut size={13} />
          </Link>
        ) : null}
      </div>

      <div className="grid grid-cols-[92px_1fr] gap-4">
        <div className="grid h-[92px] w-[92px] grid-cols-9 gap-0.5 rounded-xl border border-zinc-300 bg-white p-2">
          {bits.map((active, index) => (
            <span key={index} className={active ? "rounded-[1px] bg-[var(--app-panel-soft)]" : "rounded-[1px] bg-white"} />
          ))}
        </div>
        <div className="min-w-0">
          <p className="truncate text-sm font-semibold app-text">{caseRecord?.title || "Traceability preview"}</p>
          <p className="mt-1.5 text-[13px] leading-relaxed app-muted">
            Buyer-facing page hiển thị tóm tắt lô hàng, trạng thái kiểm tra và mức sẵn sàng evidence pack.
          </p>
          <p className="mt-3 rounded-lg border app-border bg-[var(--app-input)] px-3 py-2 font-mono text-xs app-muted">
            {publicUrl || "/public-trace/{caseId}"}
          </p>
        </div>
      </div>
    </section>
  );
}
