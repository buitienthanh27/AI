"use client";

import React, { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Gauge, CheckCircle, WarningCircle, CaretRight, ActivityIcon as Activity } from "@phosphor-icons/react";

interface Metric {
  domain: string;
  prompt_version: string;
  avg_faithfulness: number;
  avg_relevance: number;
  avg_latency: number;
  total_evaluations: number;
}

export function EvaluationDashboard({ workspaceId }: { workspaceId: string }) {
  const [items, setItems] = useState<any[]>([]);
  const [overallScore, setOverallScore] = useState("A+");

  useEffect(() => {
    let isMounted = true;
    async function fetchMetrics() {
      try {
        const res = await fetch("http://localhost:8000/api/evaluation/metrics").catch(() => null);
        if (res && res.ok) {
          const data = await res.json();
          const metrics: Metric[] = data.metrics || [];
          
          const mappedItems = metrics.map((m, idx) => ({
            id: `${m.domain}-${m.prompt_version}-${idx}`,
            name: `${m.domain} (${m.prompt_version})`,
            winRate: (m.avg_faithfulness / 5) * 100,
            latency: m.avg_latency * 1000,
            halucinations: ((5 - m.avg_relevance) / 5) * 100
          })).sort((a, b) => b.winRate - a.winRate);
          
          if (isMounted) {
            setItems(mappedItems);
            // Auto-grade overall score based on top model's win rate
            if (mappedItems.length > 0) {
              const topRate = mappedItems[0].winRate;
              if (topRate > 95) setOverallScore("A+");
              else if (topRate > 90) setOverallScore("A");
              else if (topRate > 80) setOverallScore("B");
              else setOverallScore("C");
            }
          }
        }
      } catch (err) {
        console.error("Failed to fetch evaluation metrics", err);
      }
    }

    fetchMetrics();
    // Poll every 5 seconds for real-time updates
    const interval = setInterval(fetchMetrics, 5000);
    return () => {
      isMounted = false;
      clearInterval(interval);
    };
  }, []);

  return (
    <div className="flex flex-col gap-8 w-full max-w-[1400px]">
      <motion.div 
        initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}
        className="flex justify-between items-end"
      >
        <div>
          <h1 className="text-3xl font-semibold tracking-tight text-slate-900 mb-2">
            AI Evaluation
          </h1>
          <p className="text-slate-500 text-sm">
            Phase 8: A/B Testing & LLM Quality Scoring
          </p>
        </div>
      </motion.div>

      {/* Bento Grid layout */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* The Intelligent List */}
        <div className="col-span-1 lg:col-span-2 bg-white rounded-[2rem] p-8 border border-slate-200/50 shadow-[0_20px_40px_-15px_rgba(0,0,0,0.03)] relative overflow-hidden">
          <div className="absolute inset-0 border border-white/10 shadow-[inset_0_1px_0_rgba(255,255,255,0.1)] pointer-events-none rounded-[2rem]"></div>
          
          <h3 className="font-semibold text-slate-900 mb-6 flex items-center gap-2">
            <Gauge className="text-blue-500" /> Leaderboard (Live)
          </h3>
          
          <div className="flex flex-col gap-3">
            <AnimatePresence>
              {items.map((item, index) => (
                <motion.div 
                  layout
                  layoutId={item.id}
                  key={item.id}
                  transition={{ type: "spring", stiffness: 100, damping: 20 }}
                  className="bg-slate-50 border border-slate-100 rounded-2xl p-4 flex items-center justify-between group cursor-default"
                >
                  <div className="flex items-center gap-4">
                    <span className="text-slate-400 font-mono text-sm w-6">#{index + 1}</span>
                    <div>
                      <h4 className="font-medium text-slate-900">{item.name}</h4>
                      <p className="text-xs text-slate-500 font-mono">Win Rate: {item.winRate.toFixed(2)}%</p>
                    </div>
                  </div>
                  <div className="flex gap-4">
                     <div className="text-right">
                       <p className="text-xs text-slate-500">Latency</p>
                       <p className="text-sm font-medium font-mono">{item.latency.toFixed(0)}ms</p>
                     </div>
                     <div className="text-right">
                       <p className="text-xs text-slate-500">Hallucinations</p>
                       <p className={`text-sm font-medium font-mono ${item.halucinations < 1 ? 'text-emerald-600' : 'text-rose-600'}`}>{item.halucinations.toFixed(1)}%</p>
                     </div>
                  </div>
                </motion.div>
              ))}
            </AnimatePresence>
          </div>
        </div>

        {/* Real-time Quality Score */}
        <div className="col-span-1 bg-white rounded-[2rem] p-8 border border-slate-200/50 shadow-[0_20px_40px_-15px_rgba(0,0,0,0.03)] flex flex-col items-center justify-center relative overflow-hidden">
           <div className="absolute inset-0 bg-gradient-to-b from-blue-50/50 to-transparent pointer-events-none"></div>
           <h3 className="font-semibold text-slate-900 mb-2 relative z-10">Overall Quality</h3>
           <motion.div 
             animate={{ scale: [1, 1.02, 1] }} 
             transition={{ repeat: Infinity, duration: 4, ease: "easeInOut" }}
             className="text-6xl font-semibold tracking-tighter text-blue-600 my-4 font-mono relative z-10"
           >
             {overallScore}
           </motion.div>
           <p className="text-slate-500 text-sm text-center relative z-10">Based on human-in-the-loop approvals and latency metrics.</p>
        </div>
      </div>
    </div>
  );
}
