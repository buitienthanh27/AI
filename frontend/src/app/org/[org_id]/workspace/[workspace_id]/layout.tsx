import React from "react";
import { BusinessMenu } from "@/modules/workspace/BusinessMenu";
import { Breadcrumbs } from "@/components/Breadcrumbs";

export default async function WorkspaceLayout({
  children,
  params,
}: {
  children: React.ReactNode;
  params: Promise<{ org_id: string; workspace_id: string }>;
}) {
  const resolvedParams = await params;
  return (
    <div className="flex h-screen w-full bg-[#f9fafb] text-slate-900 font-sans overflow-hidden">
      {/* Dynamic Business Navigation Sidebar */}
      <aside className="w-72 shrink-0 border-r border-slate-200/50 p-6 flex flex-col bg-white overflow-y-auto">
        <BusinessMenu orgId={resolvedParams.org_id} workspaceId={resolvedParams.workspace_id} />
      </aside>

      {/* Main Content Area */}
      <main className="flex-1 flex flex-col min-w-0 overflow-hidden relative">
        <div className="flex-1 overflow-y-auto p-8 relative">
           <div className="max-w-[1400px] mx-auto w-full">
             <Breadcrumbs orgId={resolvedParams.org_id} workspaceId={resolvedParams.workspace_id} />
             {children}
           </div>

        </div>
      </main>
    </div>
  );
}
