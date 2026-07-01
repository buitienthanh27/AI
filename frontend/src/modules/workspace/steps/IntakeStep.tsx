"use client";

import { Database } from "@phosphor-icons/react";
import { motion } from "framer-motion";

import { DynamicFormRenderer } from "../../dynamic-form/DynamicFormRenderer";
import type { DomainSummary, FormTemplate, MockCase } from "../../types";

interface IntakeStepProps {
  selectedDomain?: DomainSummary | null;
  selectedDomainId: string;
  formTemplate: FormTemplate | null;
  formValues: Record<string, unknown>;
  inputText: string;
  mockCases: MockCase[];
  loading?: boolean;
  onInputTextChange: (value: string) => void;
  onFormValueChange: (name: string, value: unknown) => void;
  onSubmit: () => void;
}

export function IntakeStep({
  selectedDomain,
  selectedDomainId,
  formTemplate,
  formValues,
  inputText,
  mockCases,
  loading,
  onInputTextChange,
  onFormValueChange,
  onSubmit,
}: IntakeStepProps) {
  return (
    <section className="grid gap-6 xl:grid-cols-[0.9fr_1.1fr]">
      <div className="space-y-6 rounded-[2rem] p-6 app-surface">
        <div className="flex flex-col gap-4 border-b app-border pb-5 sm:flex-row sm:items-start sm:justify-between">
          <div>
            <h2 className="text-base font-bold app-text">Tạo case từ dữ liệu khách hàng</h2>
            <p className="mt-2 text-sm leading-relaxed app-muted">
              {selectedDomain?.description || "Chọn domain để tải form và rule tương ứng."}
            </p>
          </div>
          <span className="w-fit rounded-full border app-border bg-[var(--app-input)] px-3 py-1.5 text-xs font-mono app-muted">
            {selectedDomainId || "no-domain"}
          </span>
        </div>

        <label className="block space-y-2">
          <span className="block text-xs font-bold uppercase tracking-wider app-muted">Input tự nhiên</span>
          <textarea
            value={inputText}
            onChange={(event) => onInputTextChange(event.target.value)}
            rows={9}
            className="app-input w-full resize-none rounded-xl border px-3.5 py-3 text-sm leading-relaxed outline-none placeholder:text-[var(--app-subtle)] focus:border-[color-mix(in_srgb,var(--accent-color)_55%,var(--app-border))]"
            placeholder="Dán mô tả case, hồ sơ, yêu cầu nghiệp vụ hoặc dữ liệu thô của khách hàng."
          />
        </label>

        {mockCases.length > 0 ? (
          <div className="space-y-3">
            <div className="flex items-center gap-2">
              <Database size={16} className="app-accent" />
              <span className="text-xs font-bold uppercase tracking-widest app-muted">Mock data</span>
            </div>
            <div className="grid gap-3 md:grid-cols-2">
              {mockCases.map((mock) => (
                <motion.button
                  key={mock.title}
                  type="button"
                  onClick={() => onInputTextChange(mock.inputText)}
                  className="rounded-2xl border p-4 text-left app-border bg-[var(--app-panel-soft)] transition-colors hover:bg-[var(--app-panel-strong)] active:scale-[0.98]"
                  whileHover={{ y: -1 }}
                  whileTap={{ scale: 0.98 }}
                >
                  <p className="truncate text-sm font-semibold app-text">{mock.title}</p>
                  <p className="mt-1.5 truncate text-[13px] app-muted">
                    {mock.expectedRisk || "Nhấn để điền nhanh"}
                  </p>
                </motion.button>
              ))}
            </div>
          </div>
        ) : null}
      </div>

      <div className="rounded-[2rem] p-6 app-surface">
        <DynamicFormRenderer
          template={formTemplate}
          values={formValues}
          onChange={onFormValueChange}
          onSubmit={onSubmit}
          disabled={loading}
        />
      </div>
    </section>
  );
}
