"use client";

import { PromptRulesConfigPanel } from "../../customer-config/PromptRulesConfigPanel";
import type { BusinessRulesConfig, CustomerConfig } from "../../types";

interface ConfigStepProps {
  config: CustomerConfig | null;
  loading?: boolean;
  saving?: boolean;
  onSave: (payload: {
    system_prompt: string;
    business_rules: BusinessRulesConfig;
    notes: string;
  }) => Promise<void>;
}

export function ConfigStep({ config, loading, saving, onSave }: ConfigStepProps) {
  if (loading) {
    return (
      <section className="rounded-[2rem] p-6 text-sm app-muted app-surface">
        Đang tải cấu hình domain...
      </section>
    );
  }

  return (
    <PromptRulesConfigPanel
      key={`${config?.domain_id ?? "empty"}-${config?.updated_at ?? "default"}`}
      config={config}
      saving={saving}
      onSave={onSave}
    />
  );
}
