import React from "react";
import { NodeSidebar } from "@/components/workflow/NodeSidebar";
import { WorkflowCanvas } from "@/components/workflow/WorkflowCanvas";

export default function WorkflowsPage() {
  return (
    <div className="flex h-screen w-full overflow-hidden bg-[#f9fafb]">
      {/* Asymmetric Split Screen layout - Node Sidebar (Fixed Width) */}
      <NodeSidebar />

      {/* Main Canvas Area */}
      <main className="flex-1 relative h-full flex flex-col">
        {/* The ReactFlow Canvas with integrated Header */}
        <WorkflowCanvas />
      </main>
    </div>
  );
}
