import { PublicTraceClient } from "@/modules/public-trace/PublicTraceClient";

interface PublicTracePageProps {
  params: Promise<{
    caseId: string;
  }>;
}

export default async function PublicTracePage({ params }: PublicTracePageProps) {
  const { caseId } = await params;
  return <PublicTraceClient caseId={caseId} />;
}
