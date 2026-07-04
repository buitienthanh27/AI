import React from "react";
import { KnowledgeManagement } from "@/modules/knowledge/KnowledgeManagement";
import { CaseManagement } from "@/modules/cases/CaseManagement";
import { EvaluationDashboard } from "@/modules/evaluation/EvaluationDashboard";
import { ObservabilityDashboard } from "@/modules/observability/ObservabilityDashboard";
import { HitlDashboard } from "@/modules/hitl/HitlDashboard";

export default async function ModulePage({
  params,
}: {
  params: Promise<{ org_id: string; workspace_id: string; module: string }>;
}) {
  const resolvedParams = await params;
  const { module, workspace_id } = resolvedParams;

  if (module === "knowledge") {
    return <KnowledgeManagement workspaceId={workspace_id} />;
  }
  if (module === "evaluation") {
    return <EvaluationDashboard workspaceId={workspace_id} />;
  }
  if (module === "observability") {
    return <ObservabilityDashboard workspaceId={workspace_id} />;
  }
  if (module === "hitl") {
    return <HitlDashboard workspaceId={workspace_id} />;
  }

  // Fallback map module string to CaseManagement if it's like "cases", "lots", "patients"
  return <CaseManagement moduleName={module} workspaceId={workspace_id} />;
}

