"use client";

import React from "react";
import { motion } from "framer-motion";
import { Cpu, Network, Robot, ShieldCheck, Database, MagnifyingGlass, GearSix, Sparkle } from "@phosphor-icons/react";

export default function PlatformStudioPage() {
  return (
    <div className="flex flex-col gap-8 w-full max-w-6xl mx-auto py-8">
      {/* Header */}
      <motion.div 
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        className="flex justify-between items-end"
      >
        <div>
          <h1 className="text-3xl font-semibold tracking-tight text-slate-900 mb-2">
            Platform Studio
          </h1>
          <p className="text-slate-500 text-sm">
            Manage Domain Packs, AI Agents, Rules, and System Observability.
          </p>
        </div>
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-slate-900 text-white text-xs font-medium shadow-sm">
          <Cpu weight="fill" className="text-blue-400" />
          System Active
        </div>
      </motion.div>

      {/* Main Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        
        {/* Core Capabilities */}
        <motion.div 
          initial={{ opacity: 0, scale: 0.98 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.1 }}
          className="col-span-1 md:col-span-2 grid grid-cols-2 gap-6"
        >
          {/* Domain Packs */}
          <div className="bg-white rounded-[2rem] p-6 border border-slate-200/50 shadow-[0_20px_40px_-15px_rgba(0,0,0,0.03)] group hover:border-blue-200 transition-colors cursor-pointer relative overflow-hidden">
             <div className="absolute top-0 right-0 w-32 h-32 bg-blue-400/5 rounded-full blur-2xl group-hover:bg-blue-400/10 transition-colors pointer-events-none" />
             <div className="w-12 h-12 rounded-2xl bg-blue-50 border border-blue-100 flex items-center justify-center mb-6">
                <Network weight="duotone" className="text-blue-500 w-6 h-6" />
             </div>
             <h3 className="text-lg font-semibold text-slate-900 mb-2">Domain Packs</h3>
             <p className="text-sm text-slate-500">Configure predefined capabilities for Agriculture, Healthcare, and Education.</p>
          </div>

          {/* Prompt & Agent Studio */}
          <div className="bg-white rounded-[2rem] p-6 border border-slate-200/50 shadow-[0_20px_40px_-15px_rgba(0,0,0,0.03)] group hover:border-emerald-200 transition-colors cursor-pointer relative overflow-hidden">
             <div className="absolute top-0 right-0 w-32 h-32 bg-emerald-400/5 rounded-full blur-2xl group-hover:bg-emerald-400/10 transition-colors pointer-events-none" />
             <div className="w-12 h-12 rounded-2xl bg-emerald-50 border border-emerald-100 flex items-center justify-center mb-6">
                <Robot weight="duotone" className="text-emerald-500 w-6 h-6" />
             </div>
             <h3 className="text-lg font-semibold text-slate-900 mb-2">Agent Studio</h3>
             <p className="text-sm text-slate-500">Design prompts, extraction rules, and multi-agent workflows.</p>
          </div>
          
          {/* Rule Engine */}
          <div className="bg-white rounded-[2rem] p-6 border border-slate-200/50 shadow-[0_20px_40px_-15px_rgba(0,0,0,0.03)] group hover:border-amber-200 transition-colors cursor-pointer relative overflow-hidden">
             <div className="absolute top-0 right-0 w-32 h-32 bg-amber-400/5 rounded-full blur-2xl group-hover:bg-amber-400/10 transition-colors pointer-events-none" />
             <div className="w-12 h-12 rounded-2xl bg-amber-50 border border-amber-100 flex items-center justify-center mb-6">
                <ShieldCheck weight="duotone" className="text-amber-500 w-6 h-6" />
             </div>
             <h3 className="text-lg font-semibold text-slate-900 mb-2">Rule Engine</h3>
             <p className="text-sm text-slate-500">Define compliance checks, risk thresholds, and human-in-the-loop policies.</p>
          </div>

          {/* Vector DB / Knowledge */}
          <div className="bg-white rounded-[2rem] p-6 border border-slate-200/50 shadow-[0_20px_40px_-15px_rgba(0,0,0,0.03)] group hover:border-indigo-200 transition-colors cursor-pointer relative overflow-hidden">
             <div className="absolute top-0 right-0 w-32 h-32 bg-indigo-400/5 rounded-full blur-2xl group-hover:bg-indigo-400/10 transition-colors pointer-events-none" />
             <div className="w-12 h-12 rounded-2xl bg-indigo-50 border border-indigo-100 flex items-center justify-center mb-6">
                <Database weight="duotone" className="text-indigo-500 w-6 h-6" />
             </div>
             <h3 className="text-lg font-semibold text-slate-900 mb-2">Knowledge Graph</h3>
             <p className="text-sm text-slate-500">Manage RAG collections, embeddings, and cross-domain entities.</p>
          </div>
        </motion.div>

        {/* System Observability */}
        <motion.div 
          initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }}
          className="col-span-1 flex flex-col gap-6"
        >
          <div className="bg-white rounded-[2rem] p-6 border border-slate-200/50 shadow-[0_20px_40px_-15px_rgba(0,0,0,0.03)] flex-1">
             <h3 className="font-medium text-slate-900 mb-6 flex items-center gap-2">
               <MagnifyingGlass weight="bold" className="text-blue-500" />
               Observability
             </h3>
             
             <div className="space-y-6">
                <div>
                   <div className="flex justify-between items-end mb-2">
                     <span className="text-xs font-bold uppercase tracking-wider text-slate-500">RAG Engine</span>
                     <span className="text-xs font-mono text-emerald-500">Online</span>
                   </div>
                   <div className="w-full h-1.5 bg-slate-100 rounded-full overflow-hidden">
                      <div className="w-full h-full bg-emerald-500" />
                   </div>
                </div>

                <div>
                   <div className="flex justify-between items-end mb-2">
                     <span className="text-xs font-bold uppercase tracking-wider text-slate-500">Vector Database</span>
                     <span className="text-xs font-mono text-emerald-500">Online</span>
                   </div>
                   <div className="w-full h-1.5 bg-slate-100 rounded-full overflow-hidden">
                      <div className="w-full h-full bg-emerald-500" />
                   </div>
                </div>

                <div>
                   <div className="flex justify-between items-end mb-2">
                     <span className="text-xs font-bold uppercase tracking-wider text-slate-500">LLM Provider (Gemini)</span>
                     <span className="text-xs font-mono text-emerald-500">23ms</span>
                   </div>
                   <div className="w-full h-1.5 bg-slate-100 rounded-full overflow-hidden">
                      <div className="w-full h-full bg-emerald-500" />
                   </div>
                </div>
             </div>

             <div className="mt-8 pt-6 border-t border-slate-100">
               <div className="flex justify-between items-center mb-4">
                 <span className="text-sm font-medium text-slate-900">Total API Requests</span>
                 <span className="text-lg font-semibold text-slate-900">12,390</span>
               </div>
               <div className="flex justify-between items-center">
                 <span className="text-sm font-medium text-slate-900">Total Tokens Used</span>
                 <span className="text-lg font-semibold text-slate-900">4.2M</span>
               </div>
             </div>
          </div>
        </motion.div>

      </div>
    </div>
  );
}
