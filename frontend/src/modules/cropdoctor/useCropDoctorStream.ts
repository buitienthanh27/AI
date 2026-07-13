"use client";

import { useCallback, useRef, useState } from "react";

const API_BASE = (process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000").replace(/\/+$/, "");
const TOTAL_LAYERS = 6;

const LAYER_NAMES: Record<number, string> = {
  1: "Chất lượng ảnh",
  2: "Thị giác AI",
  3: "Cơ sở tri thức",
  4: "Suy luận LLM",
  5: "Kiểm tra ràng buộc",
  6: "Ghi nhận & theo dõi",
};

type StepEntry = {
  layer: number;
  name: string;
  status: "done" | "error" | "skipped" | "pending";
  message: string;
  latency_ms: number;
};

type UseResult = {
  // Data
  steps: StepEntry[];
  currentStepIndex: number;
  streamedText: string;
  result: import("@/lib/types").AnalyzeResponse | null;
  error: string | null;
  // Flags
  isStreaming: boolean;
  isDone: boolean;
  canAnalyze: boolean;
  // Actions
  stream: (form: FormData) => Promise<import("@/lib/types").AnalyzeResponse | null>;
  reset: () => void;
};

export function useCropDoctorStream(): UseResult {
  const [steps, setSteps] = useState<StepEntry[]>(() =>
    Array.from({ length: TOTAL_LAYERS }, (_, i) => ({
      layer: i + 1,
      name: "",
      status: "pending" as const,
      message: "",
      latency_ms: 0,
    }))
  );
  const [currentStepIndex, setCurrentStepIndex] = useState(0);
  const [streamedText, setStreamedText] = useState("");
  const [result, setResult] = useState<import("@/lib/types").AnalyzeResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isStreaming, setIsStreaming] = useState(false);
  const [isDone, setIsDone] = useState(true);

  const abortRef = useRef<AbortController | null>(null);

  const reset = useCallback(() => {
    abortRef.current?.abort();
    setSteps(
      Array.from({ length: TOTAL_LAYERS }, (_, i) => ({
        layer: i + 1,
        name: LAYER_NAMES[i + 1],
        status: "pending" as const,
        message: "",
        latency_ms: 0,
      }))
    );
    setCurrentStepIndex(0);
    setStreamedText("");
    setResult(null);
    setError(null);
    setIsStreaming(false);
    setIsDone(true);
  }, []);

  const stream = useCallback(
    async (form: FormData): Promise<import("@/lib/types").AnalyzeResponse | null> => {
      // Reset before streaming
      setError(null);
      setResult(null);
      setStreamedText("");
      setIsStreaming(true);
      setIsDone(false);

      setSteps(
        Array.from({ length: TOTAL_LAYERS }, (_, i) => ({
          layer: i + 1,
          name: LAYER_NAMES[i + 1],
          status: "pending" as const,
          message: "",
          latency_ms: 0,
        }))
      );
      setCurrentStepIndex(0);

      abortRef.current?.abort();
      const controller = new AbortController();
      abortRef.current = controller;

      let buffer = "";
      let streamError: string | null = null;

      try {
        const res = await fetch(`${API_BASE}/api/v1/cropdoctor/analyze/stream`, {
          method: "POST",
          body: form,
          signal: controller.signal,
        });

        if (!res.ok) {
          throw new Error(`HTTP ${res.status}: ${res.statusText}`);
        }

        const reader = res.body?.getReader();
        if (!reader) throw new Error("Không đọc được phản hồi streaming.");

        const decoder = new TextDecoder();

        while (true) {
          const { done, value } = await reader.read();
          if (done) break;

          buffer += decoder.decode(value, { stream: true });

          const messages: { event: string; data?: unknown; text?: string }[] = [];
          let boundary = buffer.length;

          for (let i = buffer.length - 1; i >= 0; i--) {
            if (buffer[i] === "\n" && i > 0 && buffer[i - 1] === "\n") {
              boundary = i + 1;
              break;
            }
          }

          const completeBlock = buffer.slice(0, boundary);
          buffer = buffer.slice(boundary);

          for (const rawLine of completeBlock.split("\n")) {
            const line = rawLine.trim();
            if (!line.startsWith("data: ")) continue;
            try {
              const parsed = JSON.parse(line.slice(6));
              messages.push(parsed);
            } catch {
              // skip malformed event
            }
          }

          for (const evt of messages) {
            if (evt.event === "step_update" && evt.data && typeof evt.data === "object") {
              const d = evt.data as {
                layer: number;
                name?: string;
                status: string;
                message?: string;
                latency_ms?: number;
              };
              setSteps((prev) => {
                const next = [...prev];
                const idx = next.findIndex((s) => s.layer === d.layer);
                if (idx >= 0) {
                  next[idx] = {
                    ...next[idx],
                    name: (d.name || next[idx].name || LAYER_NAMES[d.layer] || ""),
                    status: d.status as StepEntry["status"],
                    message: (d.message || next[idx].message) as string,
                    latency_ms: d.latency_ms ?? next[idx].latency_ms,
                  };
                }
                const doneLayers = next
                  .filter((s) => ["done", "error", "skipped"].includes(s.status))
                  .map((s) => s.layer);
                const maxDone = doneLayers.length > 0 ? Math.max(...doneLayers) : 0;
                const activeLayer = next.find(
                  (s) => s.layer > maxDone && s.status !== "done" && s.status !== "error" && s.status !== "skipped"
                );
                const aIdx = activeLayer ? next.indexOf(activeLayer) : maxDone;
                setCurrentStepIndex(aIdx >= 0 ? aIdx : maxDone);
                return next;
              });
            }

            if (evt.event === "token" && typeof evt.text === "string") {
              setStreamedText((prev) => prev + evt.text);
            }

            if (evt.event === "final") {
              // Stream complete; no separate non-stream endpoint to fetch.
            }

            if (evt.event === "error") {
              streamError = typeof evt.data === "string" ? evt.data : "Pipeline error";
            }
          }
        }
      } catch (e) {
        if ((e as Error).name === "AbortError") {
          setIsStreaming(false);
          return null;
        }
        streamError = e instanceof Error ? e.message : "Lỗi kết nối";
      }

      // Finalize layer states
      setSteps((prev) =>
        prev.map((s) =>
          s.status === "pending" ? { ...s, status: "done" as const, message: "Hoàn thành" } : s
        )
      );
      setCurrentStepIndex(TOTAL_LAYERS);

      if (streamError) {
        setError(streamError);
        setIsStreaming(false);
        setIsDone(true);
        return null;
      }

      setIsStreaming(false);
      setIsDone(true);
      return null;
    },
    []
  );

  const canAnalyze = !isStreaming && isDone;

  return {
    steps,
    currentStepIndex,
    streamedText,
    result,
    error,
    isStreaming,
    isDone,
    canAnalyze,
    stream,
    reset,
  };
}
