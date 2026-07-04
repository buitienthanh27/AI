"use client";

import {
  Books,
  CaretLeft,
  CaretRight,
  CheckSquare,
  Database,
  GearSix,
  PlayCircle,
  SquaresFour,
  ChartLineUp,
  Eye,
  UsersThree,
  Robot,
} from "@phosphor-icons/react";
import { motion } from "framer-motion";
import { useRouter } from "next/navigation";

import type { WorkspaceStep } from "./useWorkflowWorkspace";

interface WorkflowMenuProps {
  activeStep: WorkspaceStep;
  collapsed: boolean;
  onStepChange: (step: WorkspaceStep) => void;
  onCollapsedChange: (collapsed: boolean) => void;
}

const steps: Array<{
  id: WorkspaceStep;
  label: string;
  description: string;
  icon: typeof SquaresFour;
}> = [
  { id: "domain", label: "Domain", description: "Chọn chủ đề", icon: SquaresFour },
  { id: "config", label: "Config", description: "Prompt & rule", icon: GearSix },
  { id: "rag", label: "RAG", description: "Nạp tài liệu", icon: Database },
  { id: "intake", label: "Run", description: "Tạo case", icon: PlayCircle },
  { id: "review", label: "Review", description: "Duyệt & audit", icon: CheckSquare },
];

export function WorkflowMenu({ activeStep, collapsed, onStepChange, onCollapsedChange }: WorkflowMenuProps) {
  const ToggleIcon = collapsed ? CaretRight : CaretLeft;
  const router = useRouter();

  return (
    <nav
      aria-label="Customer workflow"
      className={`h-fit rounded-[2rem] app-surface p-2 transition-[width] duration-300 ${
        collapsed ? "w-[86px]" : "w-full"
      }`}
    >
      <div className={`mb-2 flex items-center ${collapsed ? "justify-center" : "justify-between"} px-2 py-2`}>
        <div className={`flex min-w-0 items-center gap-2 ${collapsed ? "justify-center" : ""}`}>
          <Books size={18} className="app-accent" />
          {!collapsed ? (
            <span className="truncate text-xs font-bold uppercase tracking-widest app-muted">Customer workflow</span>
          ) : null}
        </div>
        <button
          type="button"
          onClick={() => onCollapsedChange(!collapsed)}
          aria-label={collapsed ? "Mở rộng menu" : "Thu gọn menu"}
          title={collapsed ? "Mở rộng menu" : "Thu gọn menu"}
          className="hidden h-9 w-9 items-center justify-center rounded-xl border app-border bg-[var(--app-input)] app-muted transition-colors hover:text-[var(--app-fg)] active:scale-[0.98] lg:flex"
        >
          <ToggleIcon size={16} weight="bold" />
        </button>
      </div>

      <div className="grid grid-cols-1 gap-1 sm:grid-cols-5 lg:grid-cols-1">
        {steps.map((step, index) => {
          const Icon = step.icon;
          const active = step.id === activeStep;

          return (
            <motion.button
              key={step.id}
              type="button"
              onClick={() => onStepChange(step.id)}
              aria-label={collapsed ? `${step.label}: ${step.description}` : undefined}
              title={collapsed ? `${step.label} - ${step.description}` : undefined}
              className={`relative overflow-hidden rounded-2xl border text-left transition-colors active:scale-[0.98] ${
                collapsed ? "px-2 py-3" : "px-3 py-3"
              } ${
                active
                  ? "border-[color-mix(in_srgb,var(--accent-color)_42%,transparent)] bg-[color-mix(in_srgb,var(--accent-color)_10%,var(--app-panel-strong))] app-text"
                  : "border-transparent app-muted hover:border-[var(--app-border)] hover:bg-[var(--app-panel-soft)] hover:text-[var(--app-fg)]"
              }`}
              layout
              whileHover={{ y: active ? 0 : -1 }}
              whileTap={{ scale: 0.98 }}
            >
              {active ? (
                <motion.div layoutId="active-step" className="absolute inset-y-2 left-0 w-0.5 rounded-full app-accent-bg" />
              ) : null}
              <div className={`flex items-center ${collapsed ? "justify-center" : "gap-3"}`}>
                <span className="relative flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border app-border bg-[var(--app-input)]">
                  <Icon size={18} className={active ? "app-accent" : "app-muted"} />
                  <span className="absolute -right-1 -top-1 flex h-4 min-w-4 items-center justify-center rounded-full border app-border bg-[var(--app-panel-strong)] px-1 font-mono text-[9px] app-subtle">
                    {String(index + 1).padStart(2, "0")}
                  </span>
                </span>
                {!collapsed ? (
                  <div className="min-w-0 flex-1">
                    <span className="text-sm font-bold">{step.label}</span>
                    <p className="mt-0.5 truncate text-xs app-subtle">{step.description}</p>
                  </div>
                ) : null}
              </div>
            </motion.button>
          );
        })}
      </div>

      <div className={`mt-6 mb-2 flex items-center ${collapsed ? "justify-center" : "justify-between"} px-2 py-2`}>
        <div className={`flex min-w-0 items-center gap-2 ${collapsed ? "justify-center" : ""}`}>
          <Robot size={18} className="app-accent" />
          {!collapsed ? (
            <span className="truncate text-xs font-bold uppercase tracking-widest app-muted">AI Copilot</span>
          ) : null}
        </div>
      </div>

      <div className="grid grid-cols-1 gap-1 sm:grid-cols-5 lg:grid-cols-1">
        <button
          type="button"
          onClick={() => router.push("/copilot")}
          aria-label={collapsed ? "Chat Copilot" : undefined}
          title={collapsed ? "Chat Copilot" : undefined}
          className={`relative overflow-hidden rounded-2xl border text-left transition-colors active:scale-[0.98] ${
            collapsed ? "px-2 py-3" : "px-3 py-3"
          } border-transparent app-muted hover:border-[var(--app-border)] hover:bg-[var(--app-panel-soft)] hover:text-[var(--app-fg)]`}
        >
          <div className={`flex items-center ${collapsed ? "justify-center" : "gap-3"}`}>
            <span className="relative flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border app-border bg-[var(--app-input)]">
              <Robot size={18} className="app-muted" />
            </span>
            {!collapsed ? (
              <div className="min-w-0 flex-1">
                <span className="text-sm font-bold">Chat Copilot</span>
                <p className="mt-0.5 truncate text-xs app-subtle">Hỗ trợ nghiệp vụ</p>
              </div>
            ) : null}
          </div>
        </button>
      </div>

      <div className={`mt-6 mb-2 flex items-center ${collapsed ? "justify-center" : "justify-between"} px-2 py-2`}>
        <div className={`flex min-w-0 items-center gap-2 ${collapsed ? "justify-center" : ""}`}>
          <GearSix size={18} className="app-accent" />
          {!collapsed ? (
            <span className="truncate text-xs font-bold uppercase tracking-widest app-muted">System Admin</span>
          ) : null}
        </div>
      </div>

      <div className="grid grid-cols-1 gap-1 sm:grid-cols-5 lg:grid-cols-1">
        <button
          type="button"
          onClick={() => router.push("/admin/evaluation")}
          aria-label={collapsed ? "AI Evaluation" : undefined}
          title={collapsed ? "AI Evaluation" : undefined}
          className={`relative overflow-hidden rounded-2xl border text-left transition-colors active:scale-[0.98] ${
            collapsed ? "px-2 py-3" : "px-3 py-3"
          } border-transparent app-muted hover:border-[var(--app-border)] hover:bg-[var(--app-panel-soft)] hover:text-[var(--app-fg)]`}
        >
          <div className={`flex items-center ${collapsed ? "justify-center" : "gap-3"}`}>
            <span className="relative flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border app-border bg-[var(--app-input)]">
              <ChartLineUp size={18} className="app-muted" />
            </span>
            {!collapsed ? (
              <div className="min-w-0 flex-1">
                <span className="text-sm font-bold">Evaluation</span>
                <p className="mt-0.5 truncate text-xs app-subtle">LLM & RAG Audit</p>
              </div>
            ) : null}
          </div>
        </button>

        <button
          type="button"
          onClick={() => router.push("/admin/observability")}
          aria-label={collapsed ? "Observability" : undefined}
          title={collapsed ? "Observability" : undefined}
          className={`relative overflow-hidden rounded-2xl border text-left transition-colors active:scale-[0.98] ${
            collapsed ? "px-2 py-3" : "px-3 py-3"
          } border-transparent app-muted hover:border-[var(--app-border)] hover:bg-[var(--app-panel-soft)] hover:text-[var(--app-fg)]`}
        >
          <div className={`flex items-center ${collapsed ? "justify-center" : "gap-3"}`}>
            <span className="relative flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border app-border bg-[var(--app-input)]">
              <Eye size={18} className="app-muted" />
            </span>
            {!collapsed ? (
              <div className="min-w-0 flex-1">
                <span className="text-sm font-bold">Observability</span>
                <p className="mt-0.5 truncate text-xs app-subtle">Traces & Costs</p>
              </div>
            ) : null}
          </div>
        </button>

        <button
          type="button"
          onClick={() => router.push("/admin/hitl")}
          aria-label={collapsed ? "HITL Console" : undefined}
          title={collapsed ? "HITL Console" : undefined}
          className={`relative overflow-hidden rounded-2xl border text-left transition-colors active:scale-[0.98] ${
            collapsed ? "px-2 py-3" : "px-3 py-3"
          } border-transparent app-muted hover:border-[var(--app-border)] hover:bg-[var(--app-panel-soft)] hover:text-[var(--app-fg)]`}
        >
          <div className={`flex items-center ${collapsed ? "justify-center" : "gap-3"}`}>
            <span className="relative flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border app-border bg-[var(--app-input)]">
              <UsersThree size={18} className="app-muted" />
            </span>
            {!collapsed ? (
              <div className="min-w-0 flex-1">
                <span className="text-sm font-bold">HITL Console</span>
                <p className="mt-0.5 truncate text-xs app-subtle">Human in the loop</p>
              </div>
            ) : null}
          </div>
        </button>
      </div>
    </nav>
  );
}
