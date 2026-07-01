"use client";

import { createContext, useContext } from "react";
import { useWorkflowWorkspace } from "./useWorkflowWorkspace";

type WorkspaceContextType = ReturnType<typeof useWorkflowWorkspace>;

const WorkspaceContext = createContext<WorkspaceContextType | null>(null);

export function WorkspaceProvider({ children }: { children: React.ReactNode }) {
  const value = useWorkflowWorkspace();
  return <WorkspaceContext.Provider value={value}>{children}</WorkspaceContext.Provider>;
}

export function useWorkspace() {
  const context = useContext(WorkspaceContext);
  if (!context) {
    throw new Error("useWorkspace must be used within a WorkspaceProvider");
  }
  return context;
}
