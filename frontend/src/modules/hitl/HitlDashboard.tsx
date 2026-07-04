"use client";

import React, { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { WarningCircle, ShieldCheck, UserSwitch, CaretRight, ShieldWarning } from "@phosphor-icons/react";

export function HitlDashboard({ workspaceId }: { workspaceId: string }) {
  const [items, setItems] = useState<any[]>([]);

  const fetchPending = async () => {
    try {
      const res = await fetch("http://localhost:8000/api/workflow/pending").catch(() => null);
      if (res && res.ok) {
        const data = await res.json();
        const mapped = data.map((d: any) => ({
          id: d.execution_id,
          type: d.workflow_id || "Risk Alert",
          score: 95, // AI confidence fallback
          status: "pending",
          time: "Just now"
        }));
        setItems(prev => {
           // Merge with existing resolved items
           const resolved = prev.filter(p => p.status === "resolved");
           return [...mapped, ...resolved];
        });
      }
    } catch (err) {
      console.error("Failed to fetch pending cases", err);
    }
  };

  useEffect(() => {
    fetchPending();
    const interval = setInterval(fetchPending, 5000);
    return () => clearInterval(interval);
  }, []);

  const resolve = async (id: string, action: string) => {
    // Optimistic UI update
    setItems(prev => prev.map(item => item.id === id ? { ...item, status: "resolved" } : item));
    try {
      await fetch(`http://localhost:8000/api/workflow/executions/${id}/resume`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ action })
      });
    } catch (err) {
      console.error("Failed to resolve", err);
    }
  };

  return (
    <div className="flex flex-col gap-8 w-full max-w-[1400px]">
      <motion.div 
        initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}
        className="flex justify-between items-end"
      >
        <div>
          <h1 className="text-3xl font-semibold tracking-tight text-slate-900 mb-2 flex items-center gap-3">
             HITL Control Center
             <span className="relative flex h-3 w-3">
               <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-rose-400 opacity-75"></span>
               <span className="relative inline-flex rounded-full h-3 w-3 bg-rose-500"></span>
             </span>
          </h1>
          <p className="text-slate-500 text-sm">
            Phase 10: Human-in-the-Loop Risk Overrides
          </p>
        </div>
      </motion.div>

      {/* Grid Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* Urgent Escalations */}
        <div className="col-span-1 lg:col-span-2 flex flex-col gap-4">
           <h3 className="font-semibold text-slate-900 flex items-center gap-2 px-1">
             <ShieldWarning className="text-rose-500" size={20} /> Active Escalations
           </h3>
           
           <AnimatePresence>
             {items.filter(i => i.status === "pending").map((item) => (
               <motion.div 
                 layout
                 key={item.id}
                 initial={{ opacity: 0, scale: 0.95 }}
                 animate={{ opacity: 1, scale: 1 }}
                 exit={{ opacity: 0, scale: 0.95, transition: { duration: 0.2 } }}
                 className="bg-white rounded-[2rem] p-6 border border-rose-200/50 shadow-[0_20px_40px_-15px_rgba(225,29,72,0.1)] relative overflow-hidden"
               >
                 <div className="absolute left-0 top-0 bottom-0 w-1 bg-rose-500"></div>
                 
                 <div className="flex justify-between items-start mb-4">
                   <div>
                     <span className="text-xs font-bold text-rose-500 bg-rose-50 px-2 py-1 rounded-md mb-2 inline-block">AI CONFIDENCE: {item.score}%</span>
                     <h4 className="text-lg font-semibold text-slate-900">{item.type}</h4>
                     <p className="text-sm text-slate-500 font-mono">ID: {item.id} • {item.time}</p>
                   </div>
                 </div>

                 <div className="bg-slate-50 p-4 rounded-xl text-sm text-slate-700 border border-slate-100 mb-6">
                   <p>The AI model flagged this record due to contradictory data points. Human verification is strictly required before this case can proceed to final clearance.</p>
                 </div>

                 <div className="flex gap-3">
                   <button 
                     onClick={() => resolve(item.id, 'reject')}
                     className="flex-1 py-2.5 rounded-xl bg-rose-50 text-rose-700 text-sm font-semibold border border-rose-200 hover:bg-rose-100 transition-colors"
                   >
                     Reject Record
                   </button>
                   <button 
                     onClick={() => resolve(item.id, 'approve')}
                     className="flex-1 py-2.5 rounded-xl bg-slate-900 text-white text-sm font-semibold shadow-md hover:bg-slate-800 transition-colors"
                   >
                     Override & Approve
                   </button>
                 </div>
               </motion.div>
             ))}
             {items.filter(i => i.status === "pending").length === 0 && (
               <div className="bg-emerald-50 text-emerald-700 border border-emerald-100 rounded-[2rem] p-8 text-center flex flex-col items-center justify-center">
                 <ShieldCheck size={48} className="mb-4 text-emerald-400" />
                 <h3 className="font-semibold mb-1">All Clear</h3>
                 <p className="text-sm">No active escalations require human attention.</p>
               </div>
             )}
           </AnimatePresence>
        </div>

        {/* Audit Log / Resolved */}
        <div className="col-span-1 flex flex-col gap-4">
           <h3 className="font-semibold text-slate-900 flex items-center gap-2 px-1">
             <UserSwitch className="text-slate-500" size={20} /> Audit Log
           </h3>
           
           <div className="bg-white rounded-[2rem] border border-slate-200/50 shadow-sm p-6">
             <div className="flex flex-col gap-4">
               <AnimatePresence>
                 {items.filter(i => i.status === "resolved").map((item) => (
                   <motion.div 
                     layout
                     key={item.id}
                     initial={{ opacity: 0, height: 0 }}
                     animate={{ opacity: 1, height: "auto" }}
                     className="pb-4 border-b border-slate-100 last:border-0 last:pb-0"
                   >
                     <div className="flex justify-between items-start mb-1">
                       <span className="font-medium text-slate-900 text-sm">{item.id}</span>
                       <span className="text-xs text-slate-400">{item.time}</span>
                     </div>
                     <p className="text-xs text-slate-500">{item.type}</p>
                     <p className="text-xs font-semibold text-emerald-600 mt-1">Resolved by Admin</p>
                   </motion.div>
                 ))}
               </AnimatePresence>
             </div>
           </div>
        </div>

      </div>
    </div>
  );
}
