"use client";

import { Database, UploadSimple, WarningCircle } from "@phosphor-icons/react";
import { useState } from "react";

interface RagUploadPanelProps {
  uploading?: boolean;
  onUpload: (payload: { source_name: string; text: string; file?: File | null }) => Promise<void>;
}

export function RagUploadPanel({ uploading, onUpload }: RagUploadPanelProps) {
  const [sourceName, setSourceName] = useState("");
  const [text, setText] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [fileInputKey, setFileInputKey] = useState(0);
  const [error, setError] = useState("");
  const [status, setStatus] = useState("");

  const handleUpload = async () => {
    setError("");
    setStatus("");

    if (!sourceName.trim() || (!text.trim() && !file)) {
      setError("Cần nhập tên nguồn và nội dung hoặc file tài liệu RAG.");
      return;
    }

    try {
      await onUpload({ source_name: sourceName.trim(), text: text.trim(), file });
      setSourceName("");
      setText("");
      setFile(null);
      setFileInputKey((current) => current + 1);
      setStatus("Đã nạp tài liệu vào RAG cho domain hiện tại.");
    } catch {
      setError("Không nạp được tài liệu RAG. Hãy kiểm tra backend và thử lại.");
    }
  };

  return (
    <section className="space-y-5 rounded-[2rem] border border-[var(--app-border-strong)] bg-[var(--app-input)] p-6 shadow-[inset_0_1px_0_rgba(255,255,255,0.05)]">
      <div>
        <div className="flex items-center gap-2">
          <Database size={17} className="text-teal-400" />
          <h2 className="text-[11px] font-bold uppercase tracking-widest text-[var(--app-muted)]">Knowledge Base / RAG</h2>
        </div>
        <p className="mt-2 max-w-[62ch] text-xs leading-relaxed text-[var(--app-muted)]">
          Dán policy, SOP, checklist hoặc quy định của khách hàng. Tài liệu được gắn với domain hiện tại để retrieval không bị trộn ngữ cảnh.
        </p>
      </div>

      <label className="block space-y-2">
        <span className="block text-[10px] font-bold uppercase tracking-wider text-[var(--app-muted)]">Tên nguồn</span>
        <input
          value={sourceName}
          onChange={(event) => setSourceName(event.target.value)}
          className="w-full rounded-xl border border-[var(--app-border-strong)] bg-[var(--app-input)] px-3 py-2.5 text-xs text-[var(--app-fg)] outline-none placeholder:text-[var(--app-subtle)] focus:border-teal-500/50"
          placeholder="Ví dụ: EUDR Checklist 2026"
        />
      </label>

      <label className="block space-y-2">
        <span className="block text-[10px] font-bold uppercase tracking-wider text-[var(--app-muted)]">Nội dung tài liệu</span>
        <textarea
          value={text}
          onChange={(event) => setText(event.target.value)}
          rows={14}
          className="w-full resize-none rounded-xl border border-[var(--app-border-strong)] bg-[var(--app-input)] px-3 py-2.5 text-xs leading-relaxed text-[var(--app-fg)] outline-none placeholder:text-[var(--app-subtle)] focus:border-teal-500/50"
          placeholder="Dán nội dung tài liệu khách hàng vào đây."
        />
      </label>

      <label className="block space-y-2">
        <span className="block text-[10px] font-bold uppercase tracking-wider text-[var(--app-muted)]">File tài liệu</span>
        <input
          key={fileInputKey}
          type="file"
          accept=".txt,.md,.json,.geojson,.csv,.xlsx,.pdf,.png,.jpg,.jpeg,text/plain,text/markdown,application/json,application/pdf,text/csv,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,image/png,image/jpeg"
          onChange={(event) => setFile(event.target.files?.[0] ?? null)}
          className="w-full rounded-xl border border-[var(--app-border-strong)] bg-[var(--app-input)] px-3 py-2.5 text-xs text-[var(--app-muted)] file:mr-3 file:rounded-lg file:border-0 file:bg-[var(--app-panel)] file:px-3 file:py-1.5 file:text-xs file:font-bold file:text-[var(--app-fg)] hover:file:bg-zinc-700"
        />
        {file ? <p className="text-[10px] text-[var(--app-muted)]">{file.name}</p> : null}
      </label>

      <button
        type="button"
        onClick={handleUpload}
        disabled={uploading}
        className="inline-flex items-center gap-2 rounded-xl bg-teal-400 px-4 py-2.5 text-xs font-bold text-zinc-950 transition-colors hover:bg-teal-300 active:scale-[0.98] disabled:cursor-not-allowed disabled:opacity-60"
      >
        <UploadSimple size={15} weight="bold" />
        {uploading ? "Đang nạp..." : "Nạp vào RAG"}
      </button>

      {error ? (
        <div className="flex gap-2 rounded-xl border border-rose-500/10 bg-rose-500/5 p-3 text-xs text-rose-300">
          <WarningCircle size={15} className="shrink-0" />
          <span>{error}</span>
        </div>
      ) : null}

      {status ? <div className="rounded-xl border border-teal-500/10 bg-teal-500/5 p-3 text-xs text-teal-300">{status}</div> : null}
    </section>
  );
}
