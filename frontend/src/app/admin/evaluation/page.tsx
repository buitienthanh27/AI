"use client";

import { useEffect, useState } from "react";
import type { Metric } from "./types";

import { Activity, CheckCircle2, Brain, Target, Zap } from "lucide-react";

export default function EvaluationDashboard() {
  const [error, setError] = useState<string | null>(null);
  const [metrics, setMetrics] = useState<Metric[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchMetrics() {
      try {
        const res = await fetch("http://localhost:8000/api/evaluation/metrics");
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        const data = await res.json();
        setMetrics(data.metrics || []);
        setError(null);
      } catch (err) {
        console.error("Failed to fetch evaluation metrics", err);
        setError(err instanceof Error ? err.message : "Failed to fetch evaluation metrics");
      } finally {
        setLoading(false);
      }
    }
    fetchMetrics();
  }, []);

  return (
    <div className="min-h-[100dvh] bg-transparent p-8 md:p-12 w-full max-w-[1400px] mx-auto font-sans animate-slide-up-fade">
      <div className="mb-12">
        <h1 className="text-4xl md:text-5xl font-bold tracking-tighter text-slate-900 leading-none mb-3">
          AI Evaluation
        </h1>
        <p className="text-base text-slate-500 max-w-[65ch] leading-relaxed font-medium">
          LLM-as-a-judge scores and telemetry for enterprise RAG accuracy.
        </p>
      </div>

      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {[1, 2, 3].map((i) => (
            <div key={i} className="h-64 bg-white border border-slate-200/50 rounded-[2.5rem] animate-pulse"></div>
          ))}
        </div>
      ) : error ? (
        <p className="text-sm text-red-400 bg-red-500/10 border border-red-500/20 rounded-2xl p-6">{error}</p>
      ) : metrics.length === 0 ? (
        <div className="flex flex-col items-center justify-center py-20 bg-white border border-slate-200/50 rounded-[2.5rem] shadow-[0_20px_40px_-15px_rgba(0,0,0,0.02)]">
          <Activity className="w-12 h-12 text-slate-300 mb-4" />
          <h3 className="text-lg font-semibold text-slate-700">No evaluation data</h3>
          <p className="text-sm text-slate-500 mt-2">Run some queries to generate LLM-as-a-judge metrics.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          {metrics.map((metric, idx) => (
            <div 
              key={idx} 
              className="bg-white border border-slate-200/50 rounded-[2.5rem] p-8 shadow-[0_20px_40px_-15px_rgba(0,0,0,0.03)] flex flex-col justify-between transition-transform duration-300 hover:-translate-y-1 hover:shadow-[0_30px_60px_-15px_rgba(0,0,0,0.05)]"
            >
              <div>
                <div className="flex items-start justify-between mb-8">
                  <div className="w-12 h-12 rounded-2xl bg-slate-50 border border-slate-100 flex items-center justify-center shadow-sm">
                    <Brain className="w-6 h-6 text-slate-700" />
                  </div>
                  <span className="px-3 py-1 bg-slate-100 text-slate-600 rounded-full text-xs font-semibold uppercase tracking-wider">
                    {metric.domain}
                  </span>
                </div>

                <div className="space-y-6">
                  <div>
                    <div className="flex justify-between items-center mb-2">
                      <span className="text-sm font-semibold text-slate-600 flex items-center gap-2">
                        <CheckCircle2 className="w-4 h-4 text-emerald-500" /> Faithfulness
                      </span>
                      <span className="font-mono text-sm font-medium text-slate-900">{metric.avg_faithfulness}/5</span>
                    </div>
                    <div className="w-full h-2 rounded-full overflow-hidden bg-slate-100">
                      <div 
                        className="h-full bg-slate-900 rounded-full" 
                        style={{ width: `${(metric.avg_faithfulness / 5) * 100}%` }}
                      ></div>
                    </div>
                  </div>

                  <div>
                    <div className="flex justify-between items-center mb-2">
                      <span className="text-sm font-semibold text-slate-600 flex items-center gap-2">
                        <Target className="w-4 h-4 text-blue-500" /> Relevance
                      </span>
                      <span className="font-mono text-sm font-medium text-slate-900">{metric.avg_relevance}/5</span>
                    </div>
                    <div className="w-full h-2 rounded-full overflow-hidden bg-slate-100">
                      <div 
                        className="h-full bg-slate-900 rounded-full" 
                        style={{ width: `${(metric.avg_relevance / 5) * 100}%` }}
                      ></div>
                    </div>
                  </div>
                </div>
              </div>

              <div className="mt-8 pt-6 border-t border-slate-100 flex justify-between items-center">
                <div className="flex flex-col">
                  <span className="text-xs font-medium text-slate-400 uppercase tracking-wider">Latency</span>
                  <span className="text-sm font-semibold text-slate-700 flex items-center gap-1 mt-1">
                    <Zap className="w-3.5 h-3.5 text-amber-500" /> {metric.avg_latency}s
                  </span>
                </div>
                <div className="flex flex-col items-end">
                  <span className="text-xs font-medium text-slate-400 uppercase tracking-wider">Samples</span>
                  <span className="text-sm font-mono font-medium text-slate-700 mt-1">
                    {metric.total_evaluations}
                  </span>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
