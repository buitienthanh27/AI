"use client";

import React from "react";
import { motion } from "framer-motion";
import { useRouter, usePathname } from "next/navigation";
import { Sparkle, WarningCircle, CheckCircle, ClockCountdown, Lightning } from "@phosphor-icons/react";

export function DashboardAI({ workspaceId }: { workspaceId: string }) {
  const router = useRouter();
  const pathname = usePathname();
  const basePath = pathname.replace('/dashboard', '');

  // Demo static data, to be replaced with real backend capabilities later
  return (
    <div className="flex flex-col gap-8 w-full max-w-5xl">
      {/* Header */}
      <motion.div 
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex justify-between items-end"
      >
        <div>
          <h1 className="text-3xl font-semibold tracking-tight text-slate-900 mb-2">
            Insight Center
          </h1>
          <p className="text-slate-500 text-sm">
            AI-generated summary and real-time operational risks.
          </p>
        </div>
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-slate-900 text-white text-xs font-medium shadow-sm">
          <Sparkle weight="fill" className="text-amber-400" />
          Live AI Agent
        </div>
      </motion.div>

      {/* AI Summary Banner */}
      <motion.div 
        initial={{ opacity: 0, scale: 0.98 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ delay: 0.1 }}
        className="relative overflow-hidden rounded-[2rem] border border-blue-200/50 bg-blue-50/50 p-8 shadow-[0_20px_40px_-15px_rgba(0,0,0,0.02)]"
      >
        <div className="absolute top-0 right-0 w-64 h-64 bg-blue-400/10 rounded-full blur-3xl mix-blend-multiply pointer-events-none" />
        
        <div className="flex gap-4">
          <div className="shrink-0 w-12 h-12 rounded-2xl bg-white border border-blue-100 flex items-center justify-center shadow-sm">
            <Sparkle weight="duotone" className="text-blue-500 w-6 h-6" />
          </div>
          <div>
            <h2 className="text-sm font-bold tracking-widest uppercase text-blue-600 mb-2">Today's Summary</h2>
            <p className="text-slate-700 leading-relaxed max-w-[65ch]">
              Based on overnight processing, we have <strong className="font-semibold text-slate-900">12 new cases</strong> requiring compliance review. 
              The AI has pre-cleared 85% of standard documentation. However, there are <strong className="text-rose-600">3 high-risk alerts</strong> related to missing geolocation data in the recent coffee lot submissions.
            </p>
            <div className="mt-4 flex gap-3">
              <button 
                onClick={() => router.push(`${basePath}/hitl`)}
                className="px-4 py-2 rounded-xl bg-white border border-blue-200/50 text-blue-700 text-sm font-medium shadow-sm hover:shadow-md transition-all"
              >
                Review High-Risk Lots
              </button>
              <button 
                onClick={() => router.push(`${basePath}/reports`)}
                className="px-4 py-2 rounded-xl text-slate-500 hover:text-slate-900 text-sm font-medium transition-colors"
              >
                Generate Full Report
              </button>
            </div>
          </div>
        </div>
      </motion.div>

      {/* Bento Grid layout for Insights */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Risk Alerts */}
        <motion.div 
          initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }}
          className="col-span-1 md:col-span-1 bg-white rounded-[2rem] p-6 border border-slate-200/50 shadow-[0_20px_40px_-15px_rgba(0,0,0,0.03)]"
        >
          <div className="flex items-center gap-3 mb-6">
            <div className="p-2 rounded-xl bg-rose-50 border border-rose-100 text-rose-600">
              <WarningCircle weight="fill" size={20} />
            </div>
            <h3 className="font-medium text-slate-900">Risk Alerts</h3>
          </div>
          
          <div className="space-y-4">
            <div 
              onClick={() => router.push(`${basePath}/hitl`)}
              className="p-4 rounded-2xl bg-slate-50 border border-slate-100 hover:border-rose-200 transition-colors cursor-pointer"
            >
              <div className="flex justify-between items-start mb-2">
                <span className="text-xs font-bold text-rose-600 uppercase tracking-wider">Critical</span>
                <span className="text-[10px] text-slate-400 font-mono">12m ago</span>
              </div>
              <p className="text-sm text-slate-700">Missing Deforestation Polygon for Lot CF2026-89</p>
            </div>
            
            <div 
              onClick={() => router.push(`${basePath}/hitl`)}
              className="p-4 rounded-2xl bg-slate-50 border border-slate-100 hover:border-amber-200 transition-colors cursor-pointer"
            >
              <div className="flex justify-between items-start mb-2">
                <span className="text-xs font-bold text-amber-500 uppercase tracking-wider">Warning</span>
                <span className="text-[10px] text-slate-400 font-mono">1h ago</span>
              </div>
              <p className="text-sm text-slate-700">Certification expiry approaching for Farm A (30 days)</p>
            </div>
          </div>
        </motion.div>

        {/* Pending Approval */}
        <motion.div 
          initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.3 }}
          className="col-span-1 md:col-span-2 bg-white rounded-[2rem] p-6 border border-slate-200/50 shadow-[0_20px_40px_-15px_rgba(0,0,0,0.03)]"
        >
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-xl bg-amber-50 border border-amber-100 text-amber-600">
                <ClockCountdown weight="fill" size={20} />
              </div>
              <h3 className="font-medium text-slate-900">Pending Approvals</h3>
            </div>
            <button 
              onClick={() => router.push(`${basePath}/lots`)}
              className="text-xs font-medium text-blue-600 bg-blue-50 hover:bg-blue-100 px-3 py-1.5 rounded-lg transition-colors"
            >
              View All
            </button>
          </div>

          <table className="w-full text-left text-sm">
            <thead>
              <tr className="text-slate-400 border-b border-slate-100">
                <th className="pb-3 font-medium">Case ID</th>
                <th className="pb-3 font-medium">AI Confidence</th>
                <th className="pb-3 font-medium">Status</th>
                <th className="pb-3 font-medium text-right">Action</th>
              </tr>
            </thead>
            <tbody className="text-slate-700">
              <tr className="border-b border-slate-50 group hover:bg-slate-50 transition-colors">
                <td className="py-4 font-mono">CF-2026-112</td>
                <td className="py-4">
                  <div className="flex items-center gap-2">
                    <div className="w-16 h-1.5 bg-slate-100 rounded-full overflow-hidden">
                      <div className="w-[98%] h-full bg-emerald-500" />
                    </div>
                    <span className="text-xs text-slate-500 font-mono">98%</span>
                  </div>
                </td>
                <td className="py-4">
                  <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-amber-50 text-amber-700 text-xs font-medium border border-amber-200/50">
                    <ClockCountdown weight="bold" /> Human Review
                  </span>
                </td>
                <td className="py-4 text-right">
                  <button 
                    onClick={() => router.push(`${basePath}/hitl`)}
                    className="px-3 py-1.5 rounded-lg bg-white border border-slate-200 text-slate-900 shadow-sm hover:shadow-md transition-all text-xs font-medium"
                  >
                    Review
                  </button>
                </td>
              </tr>
              <tr className="group hover:bg-slate-50 transition-colors">
                <td className="py-4 font-mono">CF-2026-113</td>
                <td className="py-4">
                  <div className="flex items-center gap-2">
                    <div className="w-16 h-1.5 bg-slate-100 rounded-full overflow-hidden">
                      <div className="w-[60%] h-full bg-amber-500" />
                    </div>
                    <span className="text-xs text-slate-500 font-mono">60%</span>
                  </div>
                </td>
                <td className="py-4">
                  <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-rose-50 text-rose-700 text-xs font-medium border border-rose-200/50">
                    <WarningCircle weight="bold" /> Need Clarification
                  </span>
                </td>
                <td className="py-4 text-right">
                  <button 
                    onClick={() => router.push(`${basePath}/hitl`)}
                    className="px-3 py-1.5 rounded-lg bg-white border border-slate-200 text-slate-900 shadow-sm hover:shadow-md transition-all text-xs font-medium"
                  >
                    Review
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </motion.div>
      </div>
    </div>
  );
}
