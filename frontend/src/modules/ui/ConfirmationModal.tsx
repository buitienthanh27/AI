"use client";

import { AnimatePresence, motion } from "framer-motion";
import type { ReactNode } from "react";

const SPRING_TRANSITION = { type: "spring", stiffness: 100, damping: 20 } as const;

interface ConfirmationModalProps {
  isOpen: boolean;
  title: string;
  description: ReactNode;
  confirmLabel: string;
  cancelLabel?: string;
  type?: "approved" | "rejected" | "default";
  onConfirm: () => void | Promise<void>;
  onClose: () => void;
}

export function ConfirmationModal({
  isOpen,
  title,
  description,
  confirmLabel,
  cancelLabel = "Hủy bỏ",
  type = "default",
  onConfirm,
  onClose,
}: ConfirmationModalProps) {
  const confirmClass =
    type === "approved"
      ? "app-accent-bg text-zinc-950 hover:opacity-90"
      : type === "rejected"
        ? "bg-rose-400 text-zinc-950 hover:bg-rose-300"
        : "bg-[var(--app-fg)] text-[var(--app-bg)] hover:opacity-90";

  return (
    <AnimatePresence>
      {isOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-[var(--app-input)] p-4 backdrop-blur-md">
          <motion.div
            initial={{ opacity: 0, scale: 0.95, y: 10 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.95, y: 10 }}
            transition={SPRING_TRANSITION}
            className="w-full max-w-md rounded-[2rem] p-8 app-surface-strong"
          >
            <h3 className="text-sm font-bold uppercase tracking-wider app-text">{title}</h3>
            <div className="mt-3 text-sm leading-relaxed app-muted">{description}</div>

            <div className="mt-8 flex justify-end gap-3">
              <button
                type="button"
                onClick={onClose}
                className="rounded-xl border app-border bg-[var(--app-input)] px-4 py-2.5 text-sm font-bold app-muted transition-colors hover:text-[var(--app-fg)] active:scale-[0.98]"
              >
                {cancelLabel}
              </button>
              <button
                type="button"
                onClick={onConfirm}
                className={`rounded-xl px-5 py-2.5 text-sm font-bold transition-colors active:scale-[0.98] ${confirmClass}`}
              >
                {confirmLabel}
              </button>
            </div>
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  );
}
