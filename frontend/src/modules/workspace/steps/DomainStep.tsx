"use client";

import { ClipboardText } from "@phosphor-icons/react";

import { DomainSelector } from "../../domains/DomainSelector";
import type { DomainSummary } from "../../types";

interface DomainStepProps {
  domains: DomainSummary[];
  selectedDomainId: string;
  loading?: boolean;
  onSelect: (domainId: string) => void;
}

export function DomainStep({ domains, selectedDomainId, loading, onSelect }: DomainStepProps) {
  return (
    <section className="grid gap-6 xl:grid-cols-[1.1fr_0.9fr]">
      <div className="rounded-[2rem] p-6 app-surface">
        <DomainSelector domains={domains} selectedDomainId={selectedDomainId} onSelect={onSelect} loading={loading} />
      </div>

      <aside className="rounded-[2rem] p-6 app-surface-soft">
        <div className="flex items-center gap-2">
          <ClipboardText size={19} className="app-accent" />
          <h2 className="text-xs font-bold uppercase tracking-widest app-muted">Thứ tự thao tác</h2>
        </div>
        <ol className="mt-5 space-y-4 text-sm leading-relaxed app-muted">
          <li>
            <span className="mr-2 font-mono app-accent">01</span>
            Chọn domain khách hàng muốn triển khai.
          </li>
          <li>
            <span className="mr-2 font-mono app-accent">02</span>
            Vào Config để nhập prompt và rule riêng.
          </li>
          <li>
            <span className="mr-2 font-mono app-accent">03</span>
            Nạp tài liệu RAG theo domain.
          </li>
          <li>
            <span className="mr-2 font-mono app-accent">04</span>
            Tạo case thử và review kết quả.
          </li>
        </ol>
      </aside>
    </section>
  );
}
