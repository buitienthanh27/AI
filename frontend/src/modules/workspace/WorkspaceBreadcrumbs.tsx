"use client";

import { CaretRight, House } from "@phosphor-icons/react";

import type { WorkspaceStep } from "./useWorkflowWorkspace";

interface BreadcrumbItem {
  label: string;
  value?: string;
}

interface WorkspaceBreadcrumbsProps {
  activeStep: WorkspaceStep;
  selectedDomainName?: string;
}

const stepLabels: Record<WorkspaceStep, string> = {
  domain: "Chọn domain",
  config: "Cấu hình",
  rag: "Knowledge/RAG",
  intake: "Tạo case",
  review: "Review",
};

export function WorkspaceBreadcrumbs({ activeStep, selectedDomainName }: WorkspaceBreadcrumbsProps) {
  const items: BreadcrumbItem[] = [{ label: "AI Workflow" }, { label: stepLabels[activeStep] }];

  if (selectedDomainName) {
    items.push({ label: "Domain", value: selectedDomainName });
  }

  return (
    <nav
      aria-label="Breadcrumb"
      className="sticky top-[73px] z-30 mb-6 flex min-h-12 flex-wrap items-center gap-2 rounded-2xl px-4 py-2 text-sm app-muted app-surface-soft backdrop-blur-xl"
    >
      <House size={16} className="app-accent" />
      {items.map((item, index) => (
        <div key={`${item.label}-${index}`} className="flex min-w-0 items-center gap-2">
          {index > 0 ? <CaretRight size={13} className="shrink-0 app-subtle" /> : null}
          <span className={index === items.length - 1 ? "truncate font-semibold app-text" : "truncate"}>
            {item.value ? `${item.label}: ${item.value}` : item.label}
          </span>
        </div>
      ))}
    </nav>
  );
}
