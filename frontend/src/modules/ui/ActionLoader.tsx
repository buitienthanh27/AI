"use client";

import { AnimatePresence, motion } from "framer-motion";

const SPRING_TRANSITION = { type: "spring", stiffness: 100, damping: 20 } as const;

interface ActionLoaderProps {
  isLoading: boolean;
  message?: string;
}

export function ActionLoader({ isLoading, message = "Đang xử lý yêu cầu..." }: ActionLoaderProps) {
  return (
    <AnimatePresence>
      {isLoading && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-[var(--app-input)] p-4 backdrop-blur-[4px]">
          <motion.div
            initial={{ opacity: 0, scale: 0.92, y: 12 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.92, y: 12 }}
            transition={SPRING_TRANSITION}
            className="flex items-center gap-4 rounded-[2rem] px-8 py-5 app-surface-strong"
          >
            <div className="relative flex h-3.5 w-3.5 items-center justify-center">
              <span className="absolute inline-flex h-full w-full animate-ping rounded-full app-accent-bg opacity-75" />
              <span className="relative inline-flex h-2.5 w-2.5 rounded-full app-accent-bg" />
            </div>
            <p className="text-sm font-bold uppercase tracking-wider app-text">{message}</p>
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  );
}
