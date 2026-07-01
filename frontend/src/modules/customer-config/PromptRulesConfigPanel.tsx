"use client";

import { FloppyDisk, GearSix, WarningCircle } from "@phosphor-icons/react";
import { useMemo, useState } from "react";

import type { BusinessRulesConfig, CustomerConfig } from "../types";

interface PromptRulesConfigPanelProps {
  config: CustomerConfig | null;
  saving?: boolean;
  onSave: (payload: {
    system_prompt: string;
    business_rules: BusinessRulesConfig;
    notes: string;
  }) => Promise<void>;
}

const emptyRules: BusinessRulesConfig = { rules: [] };

function formatRules(config: CustomerConfig | null) {
  return JSON.stringify(config?.business_rules ?? emptyRules, null, 2);
}

export function PromptRulesConfigPanel({ config, saving, onSave }: PromptRulesConfigPanelProps) {
  const [systemPrompt, setSystemPrompt] = useState(config?.system_prompt ?? "");
  const [rulesText, setRulesText] = useState(formatRules(config));
  const [notes, setNotes] = useState(config?.notes ?? "");
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");

  const ruleCount = useMemo(() => {
    try {
      const parsed = JSON.parse(rulesText) as BusinessRulesConfig;
      return Array.isArray(parsed.rules) ? parsed.rules.length : 0;
    } catch {
      return 0;
    }
  }, [rulesText]);

  const handleSave = async () => {
    setError("");
    setStatus("");

    let businessRules: BusinessRulesConfig;
    try {
      businessRules = JSON.parse(rulesText) as BusinessRulesConfig;
    } catch {
      setError("Rule JSON chưa hợp lệ. Hãy kiểm tra dấu phẩy, ngoặc nhọn và cấu trúc JSON.");
      return;
    }

    if (!Array.isArray(businessRules.rules)) {
      setError('Rule JSON phải có dạng { "rules": [...] }.');
      return;
    }

    try {
      await onSave({ system_prompt: systemPrompt, business_rules: businessRules, notes });
      setStatus("Đã lưu prompt và rule cho domain hiện tại.");
    } catch {
      setError("Không lưu được cấu hình. Hãy kiểm tra backend và thử lại.");
    }
  };

  return (
    <section className="space-y-6 rounded-[2rem] p-6 app-surface">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <div className="flex items-center gap-2">
            <GearSix size={19} className="app-accent" />
            <h2 className="text-xs font-bold uppercase tracking-widest app-muted">Prompt & Rules</h2>
          </div>
          <p className="mt-2 max-w-[66ch] text-sm leading-relaxed app-muted">
            Đây là lớp cấu hình khách hàng. Domain pack chỉ là mặc định ban đầu, khách hàng có thể thay đổi
            prompt và rule mà không sửa code.
          </p>
        </div>
        <span className="w-fit rounded-full border app-border bg-[var(--app-input)] px-3 py-1.5 text-xs font-mono app-muted">
          {ruleCount} rules
        </span>
      </div>

      <label className="block space-y-2">
        <span className="block text-xs font-bold uppercase tracking-wider app-muted">System prompt bổ sung</span>
        <textarea
          value={systemPrompt}
          onChange={(event) => setSystemPrompt(event.target.value)}
          rows={5}
          className="app-input w-full resize-none rounded-xl border px-3.5 py-3 text-sm leading-relaxed outline-none placeholder:text-[var(--app-subtle)] focus:border-[color-mix(in_srgb,var(--accent-color)_55%,var(--app-border))]"
          placeholder="Ví dụ: Không tự suy diễn dữ liệu còn thiếu, luôn nêu lý do gắn cờ rủi ro, ưu tiên checklist nội bộ của khách hàng."
        />
      </label>

      <label className="block space-y-2">
        <span className="block text-xs font-bold uppercase tracking-wider app-muted">Business rules JSON</span>
        <textarea
          value={rulesText}
          onChange={(event) => setRulesText(event.target.value)}
          rows={13}
          spellCheck={false}
          className="app-input w-full resize-none rounded-xl border px-3.5 py-3 font-mono text-[13px] leading-relaxed outline-none placeholder:text-[var(--app-subtle)] focus:border-[color-mix(in_srgb,var(--accent-color)_55%,var(--app-border))]"
        />
      </label>

      <label className="block space-y-2">
        <span className="block text-xs font-bold uppercase tracking-wider app-muted">Ghi chú cấu hình</span>
        <input
          value={notes}
          onChange={(event) => setNotes(event.target.value)}
          className="app-input w-full rounded-xl border px-3.5 py-3 text-sm outline-none placeholder:text-[var(--app-subtle)] focus:border-[color-mix(in_srgb,var(--accent-color)_55%,var(--app-border))]"
          placeholder="Ví dụ: Bộ rule demo cho khách hàng ngành nông nghiệp"
        />
      </label>

      <button
        type="button"
        onClick={handleSave}
        disabled={saving}
        className="inline-flex items-center gap-2 rounded-xl app-accent-bg px-5 py-3 text-sm font-bold text-zinc-950 transition-opacity hover:opacity-90 active:scale-[0.98] disabled:cursor-not-allowed disabled:opacity-60"
      >
        <FloppyDisk size={17} weight="bold" />
        {saving ? "Đang lưu..." : "Lưu cấu hình"}
      </button>

      {error ? (
        <div className="flex gap-2 rounded-xl border border-rose-500/20 bg-rose-500/10 p-3.5 text-sm leading-relaxed text-rose-300">
          <WarningCircle size={17} className="shrink-0" />
          <span>{error}</span>
        </div>
      ) : null}

      {status ? (
        <div className="rounded-xl border border-[color-mix(in_srgb,var(--accent-color)_24%,transparent)] bg-[color-mix(in_srgb,var(--accent-color)_8%,transparent)] p-3.5 text-sm app-text">
          {status}
        </div>
      ) : null}
    </section>
  );
}
