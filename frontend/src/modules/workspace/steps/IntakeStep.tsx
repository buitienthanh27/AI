"use client";

import { Database } from "@phosphor-icons/react";
import { motion } from "framer-motion";

import { DynamicFormRenderer } from "../../dynamic-form/DynamicFormRenderer";
import type { DomainSummary, FormTemplate, MockCase } from "../../types";
import { SpotlightCard } from "../../ui/SpotlightCard";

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
      <SpotlightCard className="space-y-6 rounded-[2rem] border border-[var(--app-border)] bg-[var(--app-input)] p-8 shadow-xl backdrop-blur-xl transition-colors">
        <div className="flex items-start justify-between gap-4 border-b border-[var(--app-border)] pb-6">
          <div>
            <h2 className="text-base font-bold text-[var(--app-fg)] tracking-tight">Tạo case từ dữ liệu khách hàng</h2>
            <p className="mt-2 text-xs leading-relaxed text-[var(--app-muted)]">
              {selectedDomain?.description || "Chọn domain để tải form và rule tương ứng."}
            </p>
          </div>
          <span className="rounded-full border border-[var(--app-border)] bg-[var(--app-panel-soft)] px-4 py-1.5 text-[10px] font-mono text-[var(--app-muted)] uppercase tracking-widest shadow-sm">
            {selectedDomainId || "no-domain"}
          </span>
        </div>

        <label className="block space-y-3">
          <span className="block text-[10px] font-bold uppercase tracking-wider text-teal-500/80">Input tự nhiên</span>
          <textarea
            value={inputText}
            onChange={(event) => onInputTextChange(event.target.value)}
            rows={9}
            className="w-full resize-none rounded-xl border border-[var(--app-border)] bg-[var(--app-input)] px-4 py-3 text-sm leading-relaxed text-[var(--app-fg)] outline-none placeholder:text-[var(--app-subtle)] focus:border-teal-500/50 focus:ring-1 focus:ring-teal-500/50 transition-all shadow-inner"
            placeholder="Dán mô tả case, hồ sơ, yêu cầu nghiệp vụ hoặc dữ liệu thô của khách hàng..."
          />
        </label>

        {mockCases.length > 0 ? (
          <div className="space-y-4 pt-2">
            <div className="flex items-center gap-2">
              <Database size={14} className="text-teal-400" />
              <span className="text-[10px] font-bold uppercase tracking-widest text-[var(--app-muted)]">Mock data mẫu</span>
            </div>
            <div className="grid gap-3 md:grid-cols-2">
              {mockCases.map((mock) => (
                <motion.button
                  key={mock.title}
                  type="button"
                  onClick={() => onInputTextChange(mock.inputText)}
                  className="rounded-xl border border-[var(--app-border)] bg-[var(--app-panel-soft)] p-4 text-left transition-all hover:border-teal-500/30 hover:bg-teal-500/5 active:scale-[0.98] shadow-sm"
                  whileHover={{ y: -2 }}
                  whileTap={{ scale: 0.98 }}
                >
                  <p className="truncate text-xs font-bold text-[var(--app-fg)]">{mock.title}</p>
                  <p className="mt-1.5 truncate text-[10px] text-[var(--app-muted)] font-medium">{mock.expectedRisk || "Nhấn để điền nhanh"}</p>
                </motion.button>
              ))}
            </div>
          </div>
        ) : null}
      </SpotlightCard>

      <SpotlightCard className="rounded-[2rem] border border-[var(--app-border)] bg-[var(--app-input)] p-8 shadow-xl backdrop-blur-xl">
        <DynamicFormRenderer
          template={formTemplate}
          values={formValues}
          onChange={onFormValueChange}
          onSubmit={onSubmit}
          disabled={loading}
        />
      </SpotlightCard>
    </section>
  );
}
