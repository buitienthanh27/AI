"use client";

import { motion } from "framer-motion";
import type { PredictionItem } from "@/lib/types";

const RANK_GLYPH = ["①", "②", "③", "④", "⑤"];

export function PredictionBars({ predictions }: { predictions: PredictionItem[] }) {
  return (
    <div className="space-y-3">
      {predictions.map((p, i) => {
        const pct = Math.round(p.confidence * 100);
        const label = p.label.replace(/_/g, " ").replace("___", " → ");
        const rankGlyph = RANK_GLYPH[i] ?? `${i + 1}`;
        return (
          <motion.div
            key={p.label + i}
            initial={{ opacity: 0, x: -8 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: i * 0.08, duration: 0.35 }}
            className="space-y-1.5"
          >
            <div className="flex items-center gap-2">
              <span className="text-[11px] font-bold text-zinc-600 w-4 shrink-0">
                {rankGlyph}
              </span>
              <span className="text-sm font-medium text-zinc-200 flex-1">{label}</span>
              <span className="text-sm font-bold text-[var(--accent-color)] tabular-nums">
                {pct}%
              </span>
            </div>
            <div className="h-[6px] w-full overflow-hidden rounded-full bg-zinc-800/80 ml-6">
              <motion.div
                className="h-full rounded-full confidence-bar-fill"
                initial={{ width: 0 }}
                animate={{ width: `${pct}%` }}
                transition={{ duration: 0.7, delay: i * 0.12, ease: "easeOut" }}
              />
            </div>
          </motion.div>
        );
      })}
    </div>
  );
}
