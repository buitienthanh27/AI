"use client";

import { useWorkspace } from "@/modules/workspace/WorkspaceContext";
import { ConfigStep } from "@/modules/workspace/steps/ConfigStep";

export default function ConfigPage() {
  const workspace = useWorkspace();
  return (
    <ConfigStep
      config={workspace.customerConfig}
      loading={workspace.loadingDomainConfig}
      saving={workspace.savingCustomerConfig}
      onSave={workspace.saveCustomerConfig}
    />
  );
}
