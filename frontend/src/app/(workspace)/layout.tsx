"use client";

import { useEffect, useState } from "react";

import { WorkspaceProvider, useWorkspace } from "@/modules/workspace/WorkspaceContext";
import { WorkflowHeader } from "@/modules/workspace/WorkflowHeader";
import { WorkflowMenu } from "@/modules/workspace/WorkflowMenu";
import { WorkspaceBreadcrumbs } from "@/modules/workspace/WorkspaceBreadcrumbs";

const SIDEBAR_COLLAPSED_KEY = "workflow-sidebar-collapsed";

function WorkspaceShell({ children }: { children: React.ReactNode }) {
  const workspace = useWorkspace();
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);

  useEffect(() => {
    const storedValue = window.localStorage.getItem(SIDEBAR_COLLAPSED_KEY);
    if (storedValue) {
      setSidebarCollapsed(storedValue === "true");
    }
  }, []);

  const handleSidebarCollapsedChange = (collapsed: boolean) => {
    setSidebarCollapsed(collapsed);
    window.localStorage.setItem(SIDEBAR_COLLAPSED_KEY, String(collapsed));
  };

  return (
    <div className="min-h-[100dvh] bg-background text-foreground selection:bg-teal-500/20">
      <WorkflowHeader
        backendStatus={workspace.backendStatus}
        selectedDomainName={workspace.selectedDomain?.displayName}
        sidebarCollapsed={sidebarCollapsed}
        onSidebarCollapsedChange={handleSidebarCollapsedChange}
      />

      <main
        className={`mx-auto grid w-full max-w-[1500px] gap-6 px-4 py-6 sm:px-5 lg:items-start ${
          sidebarCollapsed ? "lg:grid-cols-[86px_minmax(0,1fr)]" : "lg:grid-cols-[320px_minmax(0,1fr)]"
        }`}
      >
        <aside className="lg:sticky lg:top-24 lg:self-start">
          <WorkflowMenu
            activeStep={workspace.step}
            collapsed={sidebarCollapsed}
            onStepChange={workspace.navigateToStep}
            onCollapsedChange={handleSidebarCollapsedChange}
          />
        </aside>

        <section className="min-w-0">
          <WorkspaceBreadcrumbs
            activeStep={workspace.step}
            selectedDomainName={workspace.selectedDomain?.displayName}
          />
          {children}
        </section>
      </main>
    </div>
  );
}

export default function WorkspaceLayout({ children }: { children: React.ReactNode }) {
  return (
    <WorkspaceProvider>
      <WorkspaceShell>{children}</WorkspaceShell>
    </WorkspaceProvider>
  );
}
