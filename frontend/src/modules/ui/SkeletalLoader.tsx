"use client";

import { motion } from "framer-motion";

const SPRING_TRANSITION = { type: "spring", stiffness: 100, damping: 20 } as const;
const skeletonBlock = "rounded bg-[color-mix(in_srgb,var(--app-muted)_18%,transparent)]";

interface SkeletalLoaderProps {
  statusText?: string;
  minHeight?: string;
}

export function SkeletalLoader({
  statusText = "AI đang phân tích và đối chiếu quy trình...",
  minHeight = "450px",
}: SkeletalLoaderProps) {
  return (
    <motion.div
      key="loading-skeleton"
      initial={{ opacity: 0, y: 15 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -15 }}
      transition={SPRING_TRANSITION}
      style={{ minHeight }}
      className="flex flex-1 flex-col justify-between rounded-[2.5rem] p-8 app-surface accent-border-hover"
    >
      <div className="animate-pulse space-y-6">
        <div className="flex items-start justify-between gap-4 border-b app-border pb-5">
          <div className="space-y-2">
            <div className={`h-4 w-36 ${skeletonBlock}`} />
            <div className={`h-3 w-24 ${skeletonBlock}`} />
          </div>
          <div className={`h-5 w-16 rounded-full ${skeletonBlock}`} />
        </div>

        <div className="space-y-6">
          <div className="space-y-3">
            <div className="flex items-center gap-2">
              <div className={`h-4 w-4 ${skeletonBlock}`} />
              <div className={`h-3 w-28 ${skeletonBlock}`} />
            </div>
            <div className="space-y-3 rounded-2xl p-4 app-surface-soft">
              <div className="grid grid-cols-[120px_1fr] gap-3">
                <div className={`h-3 w-16 ${skeletonBlock}`} />
                <div className={`h-3 w-32 ${skeletonBlock}`} />
              </div>
              <div className="grid grid-cols-[120px_1fr] gap-3">
                <div className={`h-3 w-20 ${skeletonBlock}`} />
                <div className={`h-3 w-48 ${skeletonBlock}`} />
              </div>
              <div className="grid grid-cols-[120px_1fr] gap-3">
                <div className={`h-3 w-24 ${skeletonBlock}`} />
                <div className={`h-3 w-28 ${skeletonBlock}`} />
              </div>
            </div>
          </div>

          <div className="space-y-3">
            <div className="flex items-center gap-2">
              <div className={`h-4 w-4 ${skeletonBlock}`} />
              <div className={`h-3 w-32 ${skeletonBlock}`} />
            </div>
            <div className="h-16 rounded-2xl app-surface-soft" />
          </div>
        </div>
      </div>

      <div className="mt-8 flex items-center justify-between border-t app-border pt-5 text-sm app-muted">
        <span className="flex items-center gap-2">
          <span className="h-2 w-2 animate-pulse animate-breathe rounded-full app-accent-bg" />
          {statusText}
        </span>
        <span className="font-mono text-xs">Processing</span>
      </div>
    </motion.div>
  );
}
