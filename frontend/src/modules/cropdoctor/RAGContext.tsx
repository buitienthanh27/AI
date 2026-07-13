"use client";

import { motion } from "framer-motion";
import type { RAGChunk } from "@/lib/types";

export function RAGContext({ chunks }: { chunks: RAGChunk[] }) {
  if (!chunks.length) return null;
  return (
    <div className="app-surface rounded-2xl p-5 space-y-3">
      <p className="text-[11px] font-bold uppercase tracking-widest text-zinc-500">
        Kiến thức tham chiếu
      </p>
      <div className="space-y-2.5">
        {chunks.map((c, i) => (
          <motion.div
            key={c.chunk_id || i}
            initial={{ opacity: 0, y: 6 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.06, duration: 0.3 }}
            className="rounded-xl border border-zinc-800/80 bg-zinc-900/40 p-3.5 text-sm text-zinc-300 leading-relaxed"
          >
            <p>{c.text}</p>
            {c.metadata && ((c.metadata.crop as string) || (c.metadata.disease as string)) && (
              <div className="mt-2 flex flex-wrap gap-2">
                {(c.metadata.crop as string) && (
                  <span className="chip-accent">{(c.metadata.crop as string)}</span>
                )}
                {(c.metadata.disease as string) && (
                  <span className="chip-neutral">{(c.metadata.disease as string)}</span>
                )}
              </div>
            )}
          </motion.div>
        ))}
      </div>
    </div>
  );
}
