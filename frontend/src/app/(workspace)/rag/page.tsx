"use client";

import { useWorkspace } from "@/modules/workspace/WorkspaceContext";
import { RagStep } from "@/modules/workspace/steps/RagStep";

export default function RagPage() {
  const workspace = useWorkspace();
  return (
    <RagStep
      uploading={workspace.uploadingRag}
      onUpload={workspace.uploadRagDocument}
    />
  );
}
