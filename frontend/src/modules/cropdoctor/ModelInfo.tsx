"use client";

export function ModelInfo({ info }: { info: Record<string, unknown> }) {
  const vision = (info.vision_model as string) ?? "—";
  const llm = (info.llm_model as string) ?? "—";
  const layers = Array.isArray(info.layers) ? (info.layers as string[]) : [];

  return (
    <div className="app-surface rounded-2xl p-4">
      <p className="text-[11px] font-bold uppercase tracking-widest text-zinc-500 mb-3">
        Thông tin mô hình
      </p>
      <div className="flex flex-wrap items-center gap-2 text-xs">
        <span className="chip-neutral font-mono">{vision}</span>
        <span className="text-zinc-600 text-[10px]">+</span>
        <span className="chip-neutral font-mono">{llm}</span>
        {layers.length > 0 && (
          <>
            <span className="text-zinc-600 text-[10px]">·</span>
            {layers.slice(0, 3).map((l) => (
              <span key={l} className="chip-accent">
                {l}
              </span>
            ))}
            {layers.length > 3 && (
              <span className="text-[11px] text-zinc-600 ml-1">+{layers.length - 3}</span>
            )}
          </>
        )}
      </div>
    </div>
  );
}
