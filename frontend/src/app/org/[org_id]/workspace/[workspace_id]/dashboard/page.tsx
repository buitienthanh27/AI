import React from "react";
import { DashboardAI } from "@/modules/dashboard/DashboardAI";

export default async function DashboardPage({
  params,
}: {
  params: Promise<{ org_id: string; workspace_id: string }>;
}) {
  const resolvedParams = await params;
  return <DashboardAI workspaceId={resolvedParams.workspace_id} />;
}
