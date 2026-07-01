"use client";

import { useWorkspace } from "@/modules/workspace/WorkspaceContext";
import { DomainStep } from "@/modules/workspace/steps/DomainStep";

export default function DomainPage() {
  const workspace = useWorkspace();
  return (
    <DomainStep
      domains={workspace.domains}
      selectedDomainId={workspace.selectedDomainId}
      loading={workspace.loadingDomains}
      onSelect={workspace.setSelectedDomainId}
    />
  );
}
