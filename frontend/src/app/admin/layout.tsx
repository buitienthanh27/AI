"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import React from "react";
import { 
  Network, 
  Target, 
  Activity, 
  UserCheck, 
  FileText, 
  LayoutDashboard,
  Cpu,
  Robot,
  Database,
  ShieldCheck
} from "@phosphor-icons/react";

export default function AdminLayout({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();

  const navItems = [
    { name: "Platform Studio", href: "/admin", icon: LayoutDashboard },
    { name: "Domain Packs", href: "/admin/workflows", icon: Network },
    { name: "Agent Studio", href: "/admin/evaluation", icon: Robot },
    { name: "Rule Engine", href: "/admin/hitl", icon: ShieldCheck },
    { name: "Knowledge Graph", href: "/admin/documents", icon: Database },
    { name: "Observability", href: "/admin/observability", icon: Activity },
  ];

  return (
    <div className="flex h-[100dvh] bg-[#f9fafb] text-slate-900 font-sans overflow-hidden">
      {/* Sidebar - Liquid Glass Style */}
      <aside className="w-72 bg-white/60 backdrop-blur-xl border-r border-slate-200/60 flex flex-col shadow-[inset_-1px_0_0_rgba(255,255,255,0.5)] z-20">
        <div className="p-6 border-b border-slate-200/50 flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-slate-900 flex items-center justify-center shadow-lg">
            <Cpu weight="duotone" className="w-5 h-5 text-white" />
          </div>
          <div>
            <h1 className="text-sm font-semibold tracking-tight text-slate-900">Platform Studio</h1>
            <p className="text-xs text-slate-500 mt-1 uppercase tracking-widest font-mono">
              Enterprise Admin
            </p>
          </div>
        </div>
        
        <nav className="flex-1 px-4 py-6 space-y-2 overflow-y-auto">
          {navItems.map((item) => {
            const isActive = pathname === item.href || (pathname?.startsWith(`${item.href}/`) && item.href !== "/admin");
            return (
              <Link 
                key={item.name}
                href={item.href}
                className={`group relative flex items-center gap-3 px-4 py-3 rounded-2xl text-left transition-all duration-300 ${
                  isActive 
                    ? "text-slate-900 font-medium" 
                    : "text-slate-500 hover:bg-slate-50 hover:text-slate-800"
                }`}
              >
                {isActive && (
                  <div className="absolute inset-0 bg-white rounded-2xl border border-slate-200/50 shadow-[0_4px_12px_rgba(0,0,0,0.02)] z-0" />
                )}
                <div className="relative z-10 flex items-center justify-center w-8 h-8 rounded-xl bg-white border border-slate-100 shadow-sm group-hover:shadow-md transition-shadow">
                   <item.icon weight={isActive ? "fill" : "duotone"} className={`w-[18px] h-[18px] ${isActive ? "text-slate-900" : "text-slate-400"}`} />
                </div>
                <span className="relative z-10 text-sm">{item.name}</span>
              </Link>
            );
          })}
        </nav>
        
        <div className="p-4 m-4 border border-blue-200/50 rounded-2xl bg-blue-50 text-xs text-blue-700 text-center relative overflow-hidden">
          <div className="absolute top-[-10%] right-[-10%] w-16 h-16 bg-blue-400/20 rounded-full blur-xl pointer-events-none" />
          <p className="font-semibold mb-1">Architecture Ready</p>
          <p>Schema-Driven Model</p>
        </div>
      </aside>

      {/* Main content wrapper */}
      <main className="flex-1 flex flex-col min-w-0 overflow-y-auto bg-[#f9fafb] relative">
        <div className="absolute top-[-20%] left-[-10%] w-[50%] h-[50%] bg-blue-400/5 rounded-full blur-[120px] pointer-events-none"></div>
        <div className="absolute bottom-[-20%] right-[-10%] w-[40%] h-[40%] bg-emerald-400/5 rounded-full blur-[100px] pointer-events-none"></div>
        
        <div className="relative z-10 w-full h-full p-8">
          {children}
        </div>
      </main>
    </div>
  );
}
