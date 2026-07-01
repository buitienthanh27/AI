"use client";

import { createContext, useContext, useEffect, useMemo, useState } from "react";

export type ThemeMode = "dark" | "light";
export type AccentTone = "teal" | "emerald" | "blue" | "rose";

interface ThemeContextValue {
  mode: ThemeMode;
  accent: AccentTone;
  setMode: (mode: ThemeMode) => void;
  setAccent: (accent: AccentTone) => void;
}

const ThemeContext = createContext<ThemeContextValue | null>(null);

function readStoredMode(): ThemeMode {
  if (typeof window === "undefined") return "dark";
  const stored = window.localStorage.getItem("workflow-theme-mode");
  return stored === "light" ? "light" : "dark";
}

function readStoredAccent(): AccentTone {
  if (typeof window === "undefined") return "teal";
  const stored = window.localStorage.getItem("workflow-theme-accent");
  if (stored === "emerald" || stored === "blue" || stored === "rose") return stored;
  return "teal";
}

export function ThemeProvider({ children }: { children: React.ReactNode }) {
  const [mode, setModeState] = useState<ThemeMode>("dark");
  const [accent, setAccentState] = useState<AccentTone>("teal");
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
    const storedMode = window.localStorage.getItem("workflow-theme-mode");
    if (storedMode === "light" || storedMode === "dark") {
      setModeState(storedMode);
    }
    const storedAccent = window.localStorage.getItem("workflow-theme-accent");
    if (storedAccent === "emerald" || storedAccent === "blue" || storedAccent === "rose" || storedAccent === "teal") {
      setAccentState(storedAccent);
    }
  }, []);

  useEffect(() => {
    if (!mounted) return;
    document.documentElement.dataset.theme = mode;
    document.documentElement.dataset.accent = accent;
    window.localStorage.setItem("workflow-theme-mode", mode);
    window.localStorage.setItem("workflow-theme-accent", accent);
  }, [mode, accent, mounted]);

  const value = useMemo(
    () => ({
      mode,
      accent,
      setMode: setModeState,
      setAccent: setAccentState,
    }),
    [mode, accent],
  );

  return <ThemeContext.Provider value={value}>{children}</ThemeContext.Provider>;
}

export function useTheme() {
  const context = useContext(ThemeContext);
  if (!context) {
    throw new Error("useTheme must be used inside ThemeProvider");
  }
  return context;
}
