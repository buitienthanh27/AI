"use client";

import { Books, CheckSquare, Database, GearSix, PlayCircle, SquaresFour } from "@phosphor-icons/react";
import { motion } from "framer-motion";

import type { WorkspaceStep } from "./useWorkflowWorkspace";
import { BreathingDot } from "../ui/BreathingDot";

interface WorkflowMenuProps {
  activeStep: WorkspaceStep;
  onStepChange: (step: WorkspaceStep) => void;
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

export function WorkflowMenu({ activeStep, onStepChange }: WorkflowMenuProps) {
  return (
    <nav className="rounded-[2rem] border border-[var(--app-border-strong)] bg-[var(--app-input)] p-2 shadow-[inset_0_1px_0_rgba(255,255,255,0.05)]">
      <div className="mb-2 flex items-center gap-2 px-3 py-2">
        <Books size={16} className="text-teal-400" />
        <span className="text-[10px] font-bold uppercase tracking-widest text-[var(--app-muted)]">Customer workflow</span>
      </div>
      <div className="grid grid-cols-1 gap-1 sm:grid-cols-5 lg:grid-cols-1 relative">
        {steps.map((step, index) => {
          const Icon = step.icon;
          const active = step.id === activeStep;

          return (
            <motion.button
              key={step.id}
              type="button"
              onClick={() => onStepChange(step.id)}
              className={`relative overflow-hidden rounded-2xl border px-3 py-3 text-left transition-colors ${
                active
                  ? "border-teal-500/30 bg-[var(--app-panel-soft)] text-[var(--app-fg)] z-10 shadow-lg"
                  : "border-transparent text-[var(--app-muted)] hover:border-[var(--app-border-strong)] hover:bg-[var(--app-panel-soft)] hover:text-[var(--app-fg)]"
              }`}
              layout
              whileHover={{ scale: 1.05, y: -2, zIndex: 20 }}
              whileTap={{ scale: 0.95 }}
            >
              {active ? <motion.div layoutId="active-step" className="absolute inset-y-2 left-0 w-0.5 rounded-full bg-teal-400" /> : null}
              <div className="flex items-center gap-3">
                <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-xl border border-[var(--app-border)] bg-[var(--app-input)] font-mono text-[10px]">
                  {active ? <BreathingDot color="bg-teal-400" /> : String(index + 1).padStart(2, "0")}
                </span>
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-2">
                    <Icon size={15} className={active ? "text-teal-400" : "text-[var(--app-muted)]"} />
                    <span className="text-xs font-bold">{step.label}</span>
                  </div>
                  <p className="mt-0.5 truncate text-[10px] text-[var(--app-subtle)]">{step.description}</p>
                </div>
              </div>
            </motion.button>
          );
        })}
      </div>
    </nav>
  );
}
