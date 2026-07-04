"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { CaretRight, House } from "@phosphor-icons/react";

export function Breadcrumbs({ orgId, workspaceId }: { orgId: string, workspaceId: string }) {
  const pathname = usePathname();
  
  // Example pathname: /org/acme/workspace/agri/lots
  const segments = pathname.split("/").filter(Boolean);
  
  // Find the index of workspace to start breadcrumbs from the module level
  const workspaceIndex = segments.findIndex(seg => seg === "workspace");
  const moduleSegment = workspaceIndex !== -1 && segments.length > workspaceIndex + 2 
    ? segments[workspaceIndex + 2] 
    : null;

  const formatSegment = (seg: string) => {
    const map: Record<string, string> = {
      dashboard: "Dashboard",
      lots: "Coffee Lots",
      patients: "Patients",
      knowledge: "Knowledge Center",
      reports: "Reports",
      evaluation: "AI Evaluation",
      observability: "Observability",
      hitl: "HITL Control"
    };
    return map[seg] || seg.charAt(0).toUpperCase() + seg.slice(1);
  };

  return (
    <nav className="flex items-center gap-2 text-sm text-slate-500 font-medium mb-6 px-1">
      <Link 
        href={`/org/${orgId}/workspace/${workspaceId}/dashboard`}
        className="hover:text-slate-900 transition-colors flex items-center gap-1"
      >
        <House size={16} /> Home
      </Link>
      
      {moduleSegment && moduleSegment !== "dashboard" && (
        <>
          <CaretRight size={14} className="text-slate-300" />
          <span className="text-slate-900 bg-slate-100 px-2 py-0.5 rounded-md shadow-sm border border-slate-200/50">
            {formatSegment(moduleSegment)}
          </span>
        </>
      )}
    </nav>
  );
}
