"use client";

import { Moon, Palette, Sun } from "@phosphor-icons/react";

import type { AccentTone } from "./ThemeProvider";
import { useTheme } from "./ThemeProvider";

const tones: Array<{ id: AccentTone; label: string; className: string }> = [
  { id: "teal", label: "Teal", className: "bg-teal-400" },
  { id: "emerald", label: "Emerald", className: "bg-emerald-400" },
  { id: "blue", label: "Blue", className: "bg-blue-400" },
  { id: "rose", label: "Rose", className: "bg-rose-400" },
];

export function ThemeControls() {
  const { mode, accent, setMode, setAccent } = useTheme();

  return (
    <div className="flex items-center gap-2">
      <div className="flex rounded-full border app-border app-surface-soft p-1">
        <button
          type="button"
          onClick={() => setMode("dark")}
          aria-label="Bật giao diện tối"
          title="Giao diện tối"
          className={`flex h-8 w-8 items-center justify-center rounded-full transition-all active:scale-[0.98] ${
            mode === "dark" ? "app-accent-bg text-zinc-950" : "app-muted hover:text-[var(--app-fg)]"
          }`}
        >
          <Moon size={15} weight={mode === "dark" ? "fill" : "regular"} />
        </button>
        <button
          type="button"
          onClick={() => setMode("light")}
          aria-label="Bật giao diện sáng"
          title="Giao diện sáng"
          className={`flex h-8 w-8 items-center justify-center rounded-full transition-all active:scale-[0.98] ${
            mode === "light" ? "app-accent-bg text-zinc-950" : "app-muted hover:text-[var(--app-fg)]"
          }`}
        >
          <Sun size={15} weight={mode === "light" ? "fill" : "regular"} />
        </button>
      </div>

      <div className="hidden items-center gap-2 rounded-full border app-border app-surface-soft px-2 py-1 md:flex">
        <Palette size={14} className="app-muted" />
        {tones.map((tone) => (
          <button
            key={tone.id}
            type="button"
            onClick={() => setAccent(tone.id)}
            aria-label={`Chọn tone ${tone.label}`}
            title={tone.label}
            className={`h-5 w-5 rounded-full border transition-all active:scale-[0.95] ${tone.className} ${
              accent === tone.id ? "border-white ring-2 ring-[var(--accent-color)]" : "border-transparent"
            }`}
          />
        ))}
      </div>
    </div>
  );
}
