"use client";

import { List, Robot, SidebarSimple } from "@phosphor-icons/react";

import { ThemeControls } from "../theme/ThemeControls";
import type { BackendStatus } from "./useWorkflowWorkspace";

interface WorkflowHeaderProps {
  backendStatus: BackendStatus;
  selectedDomainName?: string;
  sidebarCollapsed: boolean;
  onSidebarCollapsedChange: (collapsed: boolean) => void;
}

export function WorkflowHeader({
  backendStatus,
  selectedDomainName,
  sidebarCollapsed,
  onSidebarCollapsedChange,
}: WorkflowHeaderProps) {
  return (
    <header className="sticky top-0 z-40 border-b app-border bg-[var(--app-panel-strong)] px-4 py-3 backdrop-blur-xl sm:px-5">
      <div className="mx-auto flex max-w-[1500px] items-center justify-between gap-4">
        <div className="flex min-w-0 items-center gap-3">
          <button
            type="button"
            onClick={() => onSidebarCollapsedChange(!sidebarCollapsed)}
            aria-label={sidebarCollapsed ? "Mở rộng sidebar" : "Thu gọn sidebar"}
            title={sidebarCollapsed ? "Mở rộng sidebar" : "Thu gọn sidebar"}
            className="flex h-10 w-10 shrink-0 items-center justify-center rounded-2xl border app-border bg-[var(--app-input)] app-muted transition-colors hover:text-[var(--app-fg)] active:scale-[0.98]"
          >
            <SidebarSimple size={19} weight="bold" className="hidden lg:block" />
            <List size={19} weight="bold" className="lg:hidden" />
          </button>

          <div className="rounded-2xl border app-border app-surface-soft p-2.5 shadow-[inset_0_1px_0_rgba(255,255,255,0.06)]">
            <Robot size={24} className="app-accent" />
          </div>
          <div className="min-w-0">
            <h1 className="truncate text-base font-bold tracking-tight app-text sm:text-lg">
              AI Business Workflow Copilot
            </h1>
            <p className="truncate text-xs font-medium app-muted">
              {selectedDomainName || "Customer-configurable AI-native workflow"}
            </p>
          </div>
        </div>

        <div className="flex shrink-0 items-center gap-2">
          <ThemeControls />
          <span
            className={`hidden items-center gap-2 rounded-full border px-3 py-1.5 text-xs font-bold uppercase tracking-widest sm:flex ${
              backendStatus === "online"
                ? "border-teal-500/20 bg-teal-500/10 text-teal-500"
                : backendStatus === "offline"
                  ? "border-rose-500/20 bg-rose-500/10 text-rose-500"
                  : "border-amber-500/20 bg-amber-500/10 text-amber-500"
            }`}
          >
            <span className={`h-1.5 w-1.5 rounded-full bg-current ${backendStatus === "online" ? "animate-breathe" : ""}`} />
            {backendStatus === "online" ? "Online" : backendStatus === "offline" ? "Offline" : "Connecting"}
          </span>
        </div>
      </div>
    </header>
  );
}
