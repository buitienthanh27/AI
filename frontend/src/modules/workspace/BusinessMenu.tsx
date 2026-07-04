"use client";

import React from "react";
import Link from "next/link";
import { motion, AnimatePresence } from "framer-motion";
import { usePathname, useRouter } from "next/navigation";
import * as PhosphorIcons from "@phosphor-icons/react";
import navSchema from "@/config/ui-schema/navigation.json";

// Component wrapper for dynamic phosphor icons
function DynamicIcon({ iconName, active, ...props }: { iconName: string; active?: boolean } & React.ComponentProps<any>) {
  const Icon = (PhosphorIcons as any)[iconName] || PhosphorIcons.Placeholder;
  return <Icon weight={active ? "fill" : "duotone"} {...props} />;
}

export function BusinessMenu({ orgId, workspaceId }: { orgId: string; workspaceId: string }) {
  const router = useRouter();
  const pathname = usePathname();

  // Determine capabilities based on workspaceId
  // In a real app, this comes from backend API. For now, we mock via the schema.
  const capabilities = (navSchema.domain_defaults as any)[workspaceId] || ["traceability", "knowledge", "reports"];

  // Generate menu items by flattening mapped capabilities
  const menuItems = capabilities.flatMap((cap: string) => {
    return (navSchema.capabilities_mapping as any)[cap] || [];
  });

  return (
    <nav className="flex flex-col h-full">
      {/* Branding Header */}
      <div className="mb-10 flex items-center gap-3">
        <div className="w-10 h-10 rounded-xl bg-slate-900 text-white flex items-center justify-center shadow-lg">
          <PhosphorIcons.Buildings weight="duotone" size={20} />
        </div>
        <div>
          <h2 className="text-sm font-semibold tracking-tight leading-none text-slate-900">Workspace</h2>
          <p className="text-xs text-slate-500 mt-1 uppercase tracking-widest font-mono">
            {workspaceId.split("-")[1] || workspaceId}
          </p>
        </div>
      </div>

      <div className="flex flex-col gap-2 relative">
        <AnimatePresence>
          {menuItems.map((item: any) => {
            const fullPath = `/org/${orgId}/workspace/${workspaceId}/${item.path}`;
            const active = pathname.includes(fullPath);

            return (
              <Link
                key={item.id}
                href={fullPath}
                className={`group relative flex items-center gap-3 px-4 py-3 rounded-2xl text-left transition-all duration-300 ${
                  active
                    ? "text-slate-900 font-medium"
                    : "text-slate-500 hover:bg-slate-50 hover:text-slate-800"
                }`}
              >
                {/* Active Indicator (Liquid Pill) */}
                {active && (
                  <motion.div
                    layoutId="active-nav-pill"
                    className="absolute inset-0 bg-white rounded-2xl border border-slate-200/50 shadow-[0_4px_12px_rgba(0,0,0,0.02)] z-0"
                    transition={{ type: "spring", stiffness: 200, damping: 20 }}
                  />
                )}

                <div className="relative z-10 flex items-center justify-center w-8 h-8 rounded-xl bg-white border border-slate-100 shadow-sm group-hover:shadow-md transition-shadow">
                   <DynamicIcon iconName={item.icon} active={active} size={18} className={active ? "text-slate-900" : "text-slate-400"} />
                </div>
                <span className="relative z-10 text-sm">{item.label}</span>
              </Link>
            );
          })}
        </AnimatePresence>
      </div>

      <div className="mt-auto pt-6 border-t border-slate-100">
        <button className="flex items-center w-full gap-3 px-4 py-2 text-sm text-slate-400 hover:text-slate-700 transition-colors">
           <PhosphorIcons.GearSix weight="duotone" size={18} />
           <span>Settings</span>
        </button>
      </div>
    </nav>
  );
}
