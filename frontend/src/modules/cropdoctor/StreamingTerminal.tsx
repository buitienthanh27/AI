"use client";

interface StreamingTerminalProps {
  text: string;
  darkMatter?: string;
  speed?: number;
}

export function StreamingTerminal({ text, darkMatter = "", speed = 3 }: StreamingTerminalProps) {
  const target = darkMatter || text;

  return (
    <div className="app-surface rounded-2xl p-5 font-mono text-sm leading-relaxed">
      <div className="mb-2 flex items-center gap-2">
        <span className="h-2 w-2 rounded-full bg-[var(--accent-color)] animate-pulse" />
        <span className="text-xs uppercase tracking-widest text-zinc-500">Suy luận LLM</span>
      </div>
      <p className="text-zinc-200 whitespace-pre-wrap break-words">
        {target}
        {text.length > 0 && <span className="inline-block ml-0.5 h-4 w-1.5 animate-pulse bg-[var(--accent-color)] align-middle" />}
      </p>
    </div>
  );
}
