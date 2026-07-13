"use client";

import type { DiagnosisResult, QualityResult } from "@/lib/types";

function severityConfig(s: string) {
  switch (s) {
    case "high":
      return {
        bg: "bg-rose-500/12",
        border: "border-rose-500/35",
        text: "text-rose-400",
        dot: "bg-rose-500",
        label: "Nặng",
      };
    case "low":
      return {
        bg: "bg-emerald-500/12",
        border: "border-emerald-500/35",
        text: "text-emerald-400",
        dot: "bg-emerald-500",
        label: "Nhẹ",
      };
    default:
      return {
        bg: "bg-amber-500/12",
        border: "border-amber-500/35",
        text: "text-amber-400",
        dot: "bg-amber-500",
        label: "Trung bình",
      };
  }
}

export function DiagnosisCard({
  diagnosis,
  quality,
}: {
  diagnosis: DiagnosisResult;
  quality?: QualityResult;
}) {
  const sev = severityConfig(diagnosis.severity);

  return (
    <div className="space-y-5">
      {/* Severity header */}
      <div className="flex items-center justify-between gap-3">
        <div className="flex items-center gap-2.5">
          <span className={`h-2 w-2 rounded-full ${sev.dot}`} />
          <span
            className={`rounded-full px-3 py-1 text-xs font-bold uppercase tracking-widest ${sev.bg} ${sev.border} border ${sev.text}`}
          >
            {sev.label}
          </span>
        </div>
        <div className="flex items-baseline gap-1">
          <span className="text-xs text-zinc-500">Độ tin cậy</span>
          <span className="text-lg font-extrabold text-zinc-100 tabular-nums">
            {Math.round(diagnosis.confidence * 100)}
          </span>
          <span className="text-xs text-zinc-500">%</span>
        </div>
      </div>

      {/* Diagnosis name */}
      <h3 className="text-xl font-extrabold text-zinc-100 leading-snug">
        {diagnosis.diagnosis}
      </h3>

      {/* Reasoning */}
      {diagnosis.reasoning?.length > 0 && (
        <div className="space-y-2">
          <p className="text-[11px] font-bold uppercase tracking-widest text-zinc-500">
            Căn cứ chẩn đoán
          </p>
          <div className="app-surface rounded-xl p-4 space-y-2">
            <ul className="space-y-2">
              {diagnosis.reasoning.map((r, i) => (
                <li key={i} className="flex gap-2.5 text-sm text-zinc-300 list-none">
                  <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-[var(--accent-color)]" />
                  {r}
                </li>
              ))}
            </ul>
          </div>
        </div>
      )}

      {/* Recommended actions */}
      {diagnosis.recommended_actions?.length > 0 && (
        <div className="space-y-2">
          <p className="text-[11px] font-bold uppercase tracking-widest text-zinc-500">
            Hành động đề xuất
          </p>
          <div className="app-surface rounded-xl p-4 space-y-2.5">
            {diagnosis.recommended_actions.map((a, i) => (
              <div
                key={i}
                className="flex gap-2.5 text-sm text-zinc-300"
              >
                <span className="text-[var(--accent-soft)] font-bold">→</span>
                {a}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Follow-up questions */}
      {diagnosis.follow_up_questions?.length > 0 && (
        <div className="space-y-2">
          <p className="text-[11px] font-bold uppercase tracking-widest text-zinc-500">
            Câu hỏi xác nhận
          </p>
          {diagnosis.follow_up_questions.map((q, i) => (
            <div
              key={i}
              className="rounded-xl border border-zinc-800 bg-zinc-900/30 p-3 text-sm text-zinc-300 italic"
            >
              "{q}"
            </div>
          ))}
        </div>
      )}

      {/* Quality badge */}
      {quality && (
        <div className="flex items-center gap-2.5 pt-1">
          <span
            className={`rounded-full border px-2.5 py-1 text-xs font-semibold ${
              quality.status === "good"
                ? "border-emerald-500/30 text-emerald-400"
                : quality.status === "warning"
                  ? "border-amber-500/30 text-amber-400"
                  : "border-rose-500/30 text-rose-400"
            }`}
          >
            {quality.status === "good"
              ? "Đạt"
              : quality.status === "warning"
                ? "Cảnh báo"
                : "Kém"}
          </span>
          <span className="text-xs text-zinc-500">
            Điểm chất lượng:{" "}
            <span className="font-bold text-zinc-300 tabular-nums">
              {quality.score}
            </span>
          </span>
          <span className="text-[11px] text-zinc-600 ml-auto font-mono">
            {quality.resolution_w}×{quality.resolution_h}
          </span>
        </div>
      )}
    </div>
  );
}
