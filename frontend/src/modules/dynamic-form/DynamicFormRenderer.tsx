"use client";

import { FileArrowUp, PaperPlaneRight } from "@phosphor-icons/react";
import { motion } from "framer-motion";
import type { ChangeEvent, FormEvent } from "react";

import type { FormField, FormTemplate } from "../types";

interface DynamicFormRendererProps {
  template: FormTemplate | null;
  values: Record<string, unknown>;
  onChange: (name: string, value: unknown) => void;
  onSubmit: () => void;
  disabled?: boolean;
}

function renderField(
  field: FormField,
  value: unknown,
  onChange: (name: string, value: unknown) => void,
  disabled?: boolean,
) {
  const baseClass =
    "app-input w-full rounded-xl border px-3.5 py-3 text-sm outline-none transition-colors placeholder:text-[var(--app-subtle)] focus:border-[color-mix(in_srgb,var(--accent-color)_55%,var(--app-border))] disabled:cursor-not-allowed disabled:opacity-55";

  if (field.type === "textarea") {
    return (
      <textarea
        title={field.label}
        placeholder={(field as { placeholder?: string }).placeholder ?? `Nhập ${field.label}`}
        value={String(value ?? "")}
        onChange={(event) => onChange(field.name, event.target.value)}
        disabled={disabled}
        rows={4}
        className={`${baseClass} resize-none leading-relaxed`}
      />
    );
  }

  if (field.type === "select") {
    return (
      <select
        title={field.label}
        value={String(value ?? "")}
        onChange={(event) => onChange(field.name, event.target.value)}
        disabled={disabled}
        className={baseClass}
      >
        <option value="">Chọn giá trị</option>
        {(field.options ?? []).map((option) => (
          <option key={option} value={option}>
            {option}
          </option>
        ))}
      </select>
    );
  }

  if (field.type === "file") {
    return (
      <label className="flex cursor-pointer items-center gap-2 rounded-xl border border-dashed app-border bg-[var(--app-input)] px-3.5 py-3 text-sm app-muted transition-colors hover:border-[color-mix(in_srgb,var(--accent-color)_45%,var(--app-border))] hover:text-[var(--app-fg)]">
        <FileArrowUp size={17} className="app-accent" />
        <span className="truncate">{String(value || "Chọn file demo")}</span>
        <input
          type="file"
          disabled={disabled}
          className="hidden"
          onChange={(event: ChangeEvent<HTMLInputElement>) => {
            const file = event.target.files?.[0];
            onChange(field.name, file ? file.name : "");
          }}
        />
      </label>
    );
  }

  return (
    <input
      title={field.label}
      placeholder={(field as { placeholder?: string }).placeholder ?? `Nhập ${field.label}`}
      type={field.type}
      value={String(value ?? "")}
      onChange={(event) => {
        const nextValue = field.type === "number" ? Number(event.target.value) : event.target.value;
        onChange(field.name, nextValue);
      }}
      disabled={disabled}
      className={baseClass}
    />
  );
}

export function DynamicFormRenderer({
  template,
  values,
  onChange,
  onSubmit,
  disabled,
}: DynamicFormRendererProps) {
  if (!template) {
    return (
      <div className="rounded-2xl border border-dashed app-border bg-[var(--app-panel-soft)] p-8 text-center text-sm app-muted">
        Chưa có form-template cho domain này.
      </div>
    );
  }

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    onSubmit();
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-5">
      <div>
        <h3 className="text-base font-semibold app-text">{template.title}</h3>
        <p className="mt-1.5 text-sm leading-relaxed app-muted">
          Form được render trực tiếp từ <span className="font-mono">form-template.json</span>.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
        {template.fields.map((field) => (
          <label key={field.name} className={field.type === "textarea" ? "space-y-2 md:col-span-2" : "space-y-2"}>
            <span className="block text-xs font-bold uppercase tracking-wider app-muted">
              {field.label}
              {field.required ? <span className="app-accent"> *</span> : null}
            </span>
            {renderField(field, values[field.name], onChange, disabled)}
          </label>
        ))}
      </div>

      <motion.button
        type="submit"
        disabled={disabled}
        className="inline-flex items-center gap-2 rounded-xl app-accent-bg px-5 py-3 text-sm font-bold text-zinc-950 transition-opacity hover:opacity-90 active:scale-[0.98] disabled:cursor-not-allowed disabled:opacity-60"
        whileHover={{ y: disabled ? 0 : -1 }}
        whileTap={{ scale: disabled ? 1 : 0.98 }}
      >
        <PaperPlaneRight size={17} weight="bold" />
        Tạo case bằng AI
      </motion.button>
    </form>
  );
}
