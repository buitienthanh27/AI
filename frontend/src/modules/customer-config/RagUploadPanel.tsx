"use client";

import { Database, UploadSimple, WarningCircle } from "@phosphor-icons/react";
import { useState } from "react";

interface RagUploadPanelProps {
  uploading?: boolean;
  onUpload: (payload: { source_name: string; text: string }) => Promise<void>;
}

export function RagUploadPanel({ uploading, onUpload }: RagUploadPanelProps) {
  const [sourceName, setSourceName] = useState("");
  const [text, setText] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");

  const handleUpload = async () => {
    setError("");
    setStatus("");

    if (!sourceName.trim() || (!text.trim() && !file)) {
      setError("Cần nhập tên nguồn và nội dung tài liệu (hoặc chọn file) RAG.");
      return;
    }

    try {
      await onUpload({ source_name: sourceName.trim(), text: text.trim(), file });
      setSourceName("");
      setText("");
      setFile(null);
      setStatus("Đã nạp tài liệu vào RAG cho domain hiện tại.");
    } catch {
      setError("Không nạp được tài liệu RAG. Hãy kiểm tra backend và thử lại.");
    }
  };

  return (
    <section className="space-y-6 rounded-[2rem] p-6 app-surface">
      <div>
        <div className="flex items-center gap-2">
          <Database size={19} className="app-accent" />
          <h2 className="text-xs font-bold uppercase tracking-widest app-muted">Knowledge Base / RAG</h2>
        </div>
        <p className="mt-2 max-w-[66ch] text-sm leading-relaxed app-muted">
          Dán policy, SOP, checklist hoặc quy định của khách hàng. Tài liệu được gắn với domain hiện tại để
          retrieval không bị trộn ngữ cảnh.
        </p>
      </div>

      <label className="block space-y-2">
        <span className="block text-xs font-bold uppercase tracking-wider app-muted">Tên nguồn</span>
        <input
          value={sourceName}
          onChange={(event) => setSourceName(event.target.value)}
          className="app-input w-full rounded-xl border px-3.5 py-3 text-sm outline-none placeholder:text-[var(--app-subtle)] focus:border-[color-mix(in_srgb,var(--accent-color)_55%,var(--app-border))]"
          placeholder="Ví dụ: EUDR Checklist 2026"
        />
      </label>

      <label className="block space-y-2">
        <span className="block text-xs font-bold uppercase tracking-wider app-muted">Nội dung tài liệu</span>
        <textarea
          value={text}
          onChange={(event) => setText(event.target.value)}
          rows={8}
          className="app-input w-full resize-none rounded-xl border px-3.5 py-3 text-sm leading-relaxed outline-none placeholder:text-[var(--app-subtle)] focus:border-[color-mix(in_srgb,var(--accent-color)_55%,var(--app-border))]"
          placeholder="Dán nội dung tài liệu khách hàng vào đây (tuỳ chọn nếu đã upload file)."
        />
      </label>

      <label className="block space-y-2">
        <span className="block text-xs font-bold uppercase tracking-wider app-muted">Hoặc tải file (Word, Excel, PDF)</span>
        <input
          type="file"
          accept=".pdf,.doc,.docx,.xls,.xlsx"
          onChange={(e) => setFile(e.target.files?.[0] || null)}
          className="app-input w-full rounded-xl border px-3.5 py-3 text-sm outline-none file:mr-4 file:rounded-md file:border-0 file:bg-[color-mix(in_srgb,var(--accent-color)_20%,transparent)] file:px-4 file:py-2 file:text-sm file:font-semibold file:text-[var(--accent-color)] hover:file:bg-[color-mix(in_srgb,var(--accent-color)_30%,transparent)]"
        />
      </label>

      <button
        type="button"
        onClick={handleUpload}
        disabled={uploading}
        className="inline-flex items-center gap-2 rounded-xl app-accent-bg px-5 py-3 text-sm font-bold text-zinc-950 transition-opacity hover:opacity-90 active:scale-[0.98] disabled:cursor-not-allowed disabled:opacity-60"
      >
        <UploadSimple size={17} weight="bold" />
        {uploading ? "Đang nạp..." : "Nạp vào RAG"}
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
