import { redirect } from "next/navigation";

export default async function WorkspaceRoot({
  params,
}: {
  params: Promise<{ org_id: string; workspace_id: string }>;
}) {
  const resolvedParams = await params;
  redirect(`/org/${resolvedParams.org_id}/workspace/${resolvedParams.workspace_id}/dashboard`);
}
