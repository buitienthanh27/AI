"use client";

import { useWorkspace } from "@/modules/workspace/WorkspaceContext";
import { ReviewStep } from "@/modules/workspace/steps/ReviewStep";

export default function ReviewPage() {
  const workspace = useWorkspace();
  return (
    <ReviewStep
      cases={workspace.cases}
      selectedId={workspace.selectedId}
      selectedCase={workspace.selectedCase}
      domainAssets={workspace.domainAssets}
      onSelectCase={workspace.setSelectedId}
      onCreateNew={() => workspace.navigateToStep("intake")}
      onApprove={workspace.approveCase}
      loadingApproval={workspace.loadingApproval}
      actionMessage={workspace.actionMessage}
    />
  );
}
