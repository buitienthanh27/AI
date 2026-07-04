"use client";

import { Database, FloppyDisk, GearSix, UploadSimple, WarningCircle } from "@phosphor-icons/react";
import { useMemo, useState } from "react";

import type { BusinessRulesConfig, CustomerConfig } from "../types";

interface CustomerConfigPanelProps {
  config: CustomerConfig | null;
  loading?: boolean;
  saving?: boolean;
  uploading?: boolean;
  onSave: (payload: {
    system_prompt: string;
    business_rules: BusinessRulesConfig;
    notes: string;
  }) => Promise<void>;
  onUploadRag: (payload: { source_name: string; text: string }) => Promise<void>;
}

interface CustomerConfigEditorProps extends Omit<CustomerConfigPanelProps, "loading"> {
  initialConfig: CustomerConfig | null;
}

const emptyRules: BusinessRulesConfig = { rules: [] };

function formatRules(config: CustomerConfig | null) {
  return JSON.stringify(config?.business_rules ?? emptyRules, null, 2);
}

function CustomerConfigEditor({
  initialConfig,
  saving,
  uploading,
  onSave,
  onUploadRag,
}: CustomerConfigEditorProps) {
  const [systemPrompt, setSystemPrompt] = useState(initialConfig?.system_prompt ?? "");
  const [rulesText, setRulesText] = useState(formatRules(initialConfig));
  const [notes, setNotes] = useState(initialConfig?.notes ?? "");
  const [sourceName, setSourceName] = useState("");
  const [ragText, setRagText] = useState("");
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
      await onSave({
        system_prompt: systemPrompt,
        business_rules: businessRules,
        notes,
      });
      setStatus("Đã lưu cấu hình cho domain hiện tại.");
    } catch {
      setError("Không lưu được cấu hình. Hãy kiểm tra backend và thử lại.");
    }
  };

  const handleUpload = async () => {
    setError("");
    setStatus("");

    if (!sourceName.trim() || !ragText.trim()) {
      setError("Cần nhập tên nguồn và nội dung tài liệu RAG.");
      return;
    }

    try {
      await onUploadRag({ source_name: sourceName.trim(), text: ragText.trim() });
      setSourceName("");
      setRagText("");
      setStatus("Đã nạp tài liệu vào RAG cho domain hiện tại.");
    } catch {
      setError("Không nạp được tài liệu RAG. Hãy kiểm tra backend và thử lại.");
    }
  };

  return (
    <section className="space-y-5 rounded-2xl border border-[var(--app-border-strong)] bg-[var(--app-input)] p-5">
      <div className="flex items-start justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <GearSix size={16} className="text-teal-400" />
            <h3 className="text-[10px] font-bold uppercase tracking-widest text-[var(--app-muted)]">
              Customer Configuration
            </h3>
          </div>
          <p className="mt-2 text-xs leading-relaxed text-[var(--app-muted)]">
            Khách hàng tự cấu hình system prompt, rule nghiệp vụ và tài liệu RAG cho domain này.
          </p>
        </div>
        <span className="rounded-full border border-[var(--app-border)] bg-[var(--app-input)] px-3 py-1 text-[10px] font-mono text-[var(--app-muted)]">
          {ruleCount} rules
        </span>
      </div>

      <label className="block space-y-2">
        <span className="block text-[10px] font-bold uppercase tracking-wider text-[var(--app-muted)]">
          System prompt bổ sung
        </span>
        <textarea
          value={systemPrompt}
          onChange={(event) => setSystemPrompt(event.target.value)}
          rows={4}
          className="w-full resize-none rounded-xl border border-[var(--app-border-strong)] bg-[var(--app-input)] px-3 py-2.5 text-xs leading-relaxed text-[var(--app-fg)] outline-none placeholder:text-[var(--app-subtle)] focus:border-teal-500/50"
          placeholder="Ví dụ: Ưu tiên phát hiện thiếu hồ sơ, không tự suy diễn dữ liệu, luôn nêu rõ rủi ro cần người duyệt."
        />
      </label>

      <label className="block space-y-2">
        <span className="block text-[10px] font-bold uppercase tracking-wider text-[var(--app-muted)]">
          Business rules JSON
        </span>
        <textarea
          value={rulesText}
          onChange={(event) => setRulesText(event.target.value)}
          rows={8}
          spellCheck={false}
          className="w-full resize-none rounded-xl border border-[var(--app-border-strong)] bg-[var(--app-input)] px-3 py-2.5 font-mono text-[11px] leading-relaxed text-[var(--app-fg)] outline-none placeholder:text-[var(--app-subtle)] focus:border-teal-500/50"
        />
      </label>

      <label className="block space-y-2">
        <span className="block text-[10px] font-bold uppercase tracking-wider text-[var(--app-muted)]">
          Ghi chú cấu hình
        </span>
        <input
          value={notes}
          onChange={(event) => setNotes(event.target.value)}
          className="w-full rounded-xl border border-[var(--app-border-strong)] bg-[var(--app-input)] px-3 py-2.5 text-xs text-[var(--app-fg)] outline-none placeholder:text-[var(--app-subtle)] focus:border-teal-500/50"
          placeholder="Ví dụ: Bộ rule dùng cho demo khách hàng A"
        />
      </label>

      <button
        type="button"
        onClick={handleSave}
        disabled={saving}
        className="inline-flex items-center gap-2 rounded-xl bg-teal-400 px-4 py-2.5 text-xs font-bold text-zinc-950 transition-colors hover:bg-teal-300 disabled:cursor-not-allowed disabled:opacity-60"
      >
        <FloppyDisk size={15} weight="bold" />
        {saving ? "Đang lưu..." : "Lưu cấu hình"}
      </button>

      <div className="space-y-3 border-t border-[var(--app-border-strong)] pt-5">
        <div className="flex items-center gap-2">
          <Database size={15} className="text-teal-400" />
          <h4 className="text-[10px] font-bold uppercase tracking-widest text-[var(--app-muted)]">
            Nạp tài liệu RAG
          </h4>
        </div>
        <input
          value={sourceName}
          onChange={(event) => setSourceName(event.target.value)}
          className="w-full rounded-xl border border-[var(--app-border-strong)] bg-[var(--app-input)] px-3 py-2.5 text-xs text-[var(--app-fg)] outline-none placeholder:text-[var(--app-subtle)] focus:border-teal-500/50"
          placeholder="Tên nguồn, ví dụ: EUDR Checklist 2026"
        />
        <textarea
          value={ragText}
          onChange={(event) => setRagText(event.target.value)}
          rows={5}
          className="w-full resize-none rounded-xl border border-[var(--app-border-strong)] bg-[var(--app-input)] px-3 py-2.5 text-xs leading-relaxed text-[var(--app-fg)] outline-none placeholder:text-[var(--app-subtle)] focus:border-teal-500/50"
          placeholder="Dán quy định, checklist, SOP, policy hoặc tài liệu khách hàng vào đây."
        />
        <button
          type="button"
          onClick={handleUpload}
          disabled={uploading}
          className="inline-flex items-center gap-2 rounded-xl border border-[var(--app-border)] bg-[var(--app-input)] px-4 py-2.5 text-xs font-bold text-[var(--app-fg)] transition-colors hover:border-teal-500/40 hover:text-teal-300 disabled:cursor-not-allowed disabled:opacity-60"
        >
          <UploadSimple size={15} />
          {uploading ? "Đang nạp..." : "Nạp vào RAG"}
        </button>
      </div>

      {error ? (
        <div className="flex gap-2 rounded-xl border border-rose-500/10 bg-rose-500/5 p-3 text-xs text-rose-300">
          <WarningCircle size={15} className="shrink-0" />
          <span>{error}</span>
        </div>
      ) : null}

      {status ? (
        <div className="rounded-xl border border-teal-500/10 bg-teal-500/5 p-3 text-xs text-teal-300">
          {status}
        </div>
      ) : null}
    </section>
  );
}

export function CustomerConfigPanel({
  config,
  loading,
  saving,
  uploading,
  onSave,
  onUploadRag,
}: CustomerConfigPanelProps) {
  if (loading) {
    return (
      <section className="rounded-2xl border border-[var(--app-border-strong)] bg-[var(--app-input)] p-5 text-xs text-[var(--app-muted)]">
        Đang tải cấu hình khách hàng...
      </section>
    );
  }

  return (
    <CustomerConfigEditor
      key={`${config?.domain_id ?? "empty"}-${config?.updated_at ?? "default"}`}
      initialConfig={config}
      config={config}
      saving={saving}
      uploading={uploading}
      onSave={onSave}
      onUploadRag={onUploadRag}
    />
  );
}
