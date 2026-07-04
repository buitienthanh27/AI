"use client";

import React, { useEffect, useState } from "react";
import { Activity, DollarSign, Cpu, Clock, Search, Layers } from "lucide-react";

interface Costs {
  total_cost_usd: number;
  total_tokens: number;
  details: {
    input_tokens: number;
    output_tokens: number;
  };
}

interface Trace {
  trace_id: string;
  name: string;
  start_time: string;
  end_time: string;
  status: string;
  total_tokens: number;
  cost_usd: number;
}

export default function ObservabilityDashboard() {
  const [costs, setCosts] = useState<Costs | null>(null);
  const [traces, setTraces] = useState<Trace[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchData() {
      try {
        const [costRes, traceRes] = await Promise.all([
          fetch("http://localhost:8000/api/observability/costs"),
          fetch("http://localhost:8000/api/observability/traces")
        ]);

        if (costRes.ok) setCosts(await costRes.json());
        if (traceRes.ok) setTraces(await traceRes.json());
      } catch (err) {
        console.error("Failed to fetch observability data", err);
      } finally {
        setLoading(false);
      }
    }
    fetchData();
  }, []);

  return (
    <div className="min-h-[100dvh] bg-transparent p-8 md:p-12 w-full max-w-[1400px] mx-auto font-sans animate-slide-up-fade">
      <div className="mb-12">
        <h1 className="text-4xl md:text-5xl font-bold tracking-tighter text-slate-900 leading-none mb-3">
          Observability
        </h1>
        <p className="text-base text-slate-500 max-w-[65ch] leading-relaxed font-medium">
          Telemetry, costs, and token usage for all LLM operations.
        </p>
      </div>

      {loading ? (
        <div className="space-y-8">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="h-40 bg-white border border-slate-200/50 rounded-[2rem] animate-pulse"></div>
            <div className="h-40 bg-white border border-slate-200/50 rounded-[2rem] animate-pulse"></div>
          </div>
          <div className="h-96 bg-white border border-slate-200/50 rounded-[2rem] animate-pulse"></div>
        </div>
      ) : (
        <div className="space-y-8">
          {/* Top Metrics Bento */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
            <div className="bg-white border border-slate-200/50 rounded-[2.5rem] p-8 shadow-[0_20px_40px_-15px_rgba(0,0,0,0.03)] flex flex-col justify-between relative overflow-hidden">
              <div className="absolute top-0 right-0 p-8 opacity-10">
                <DollarSign className="w-32 h-32 text-slate-900" />
              </div>
              <div className="relative z-10">
                <span className="text-sm font-semibold text-slate-500 uppercase tracking-wider mb-2 block">Total Cost</span>
                <h2 className="text-5xl font-bold text-slate-900 tracking-tight">${costs?.total_cost_usd?.toFixed(4) || "0.0000"}</h2>
              </div>
              <div className="relative z-10 mt-8 pt-6 border-t border-slate-100 flex items-center gap-2">
                <span className="text-sm font-medium text-emerald-600 flex items-center gap-1">
                  <Activity className="w-4 h-4" /> Live Tracking
                </span>
              </div>
            </div>

            <div className="bg-slate-900 border border-slate-800 rounded-[2.5rem] p-8 shadow-[0_20px_40px_-15px_rgba(0,0,0,0.2)] flex flex-col justify-between relative overflow-hidden">
              <div className="absolute top-0 right-0 p-8 opacity-10">
                <Cpu className="w-32 h-32 text-white" />
              </div>
              <div className="relative z-10">
                <span className="text-sm font-semibold text-slate-400 uppercase tracking-wider mb-2 block">Total Tokens</span>
                <h2 className="text-5xl font-bold text-white tracking-tight">{(costs?.total_tokens || 0).toLocaleString()}</h2>
              </div>
              <div className="relative z-10 mt-8 pt-6 border-t border-slate-800 flex justify-between items-center text-sm">
                <span className="font-medium text-slate-400">In: {(costs?.details?.input_tokens || 0).toLocaleString()}</span>
                <span className="font-medium text-slate-400">Out: {(costs?.details?.output_tokens || 0).toLocaleString()}</span>
              </div>
            </div>
          </div>

          {/* Traces Table */}
          <div className="bg-white border border-slate-200/50 rounded-[2.5rem] p-8 shadow-[0_20px_40px_-15px_rgba(0,0,0,0.03)]">
            <div className="flex items-center justify-between mb-8">
              <h3 className="text-xl font-bold text-slate-900 flex items-center gap-2">
                <Layers className="w-5 h-5 text-slate-700" /> Recent Traces
              </h3>
              <div className="relative">
                <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
                <input 
                  type="text" 
                  placeholder="Search traces..." 
                  className="pl-9 pr-4 py-2 bg-slate-50 border border-slate-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-slate-900/10 focus:border-slate-400 transition-all"
                />
              </div>
            </div>

            {traces.length === 0 ? (
              <div className="py-12 text-center">
                <p className="text-sm text-slate-500">No traces recorded yet.</p>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse">
                  <thead>
                    <tr className="border-b border-slate-100">
                      <th className="py-4 px-4 text-xs font-semibold text-slate-500 uppercase tracking-wider">Trace ID</th>
                      <th className="py-4 px-4 text-xs font-semibold text-slate-500 uppercase tracking-wider">Name</th>
                      <th className="py-4 px-4 text-xs font-semibold text-slate-500 uppercase tracking-wider">Status</th>
                      <th className="py-4 px-4 text-xs font-semibold text-slate-500 uppercase tracking-wider text-right">Tokens</th>
                      <th className="py-4 px-4 text-xs font-semibold text-slate-500 uppercase tracking-wider text-right">Cost</th>
                    </tr>
                  </thead>
                  <tbody>
                    {traces.map((t) => (
                      <tr key={t.trace_id} className="border-b border-slate-50 hover:bg-slate-50/50 transition-colors">
                        <td className="py-4 px-4">
                          <span className="font-mono text-xs text-slate-600 bg-slate-100 px-2 py-1 rounded-md">
                            {t.trace_id.substring(0, 8)}...
                          </span>
                        </td>
                        <td className="py-4 px-4 text-sm font-medium text-slate-900">{t.name}</td>
                        <td className="py-4 px-4">
                          <span className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${t.status === 'success' ? 'bg-emerald-50 text-emerald-700 border border-emerald-200' : 'bg-red-50 text-red-700 border border-red-200'}`}>
                            {t.status}
                          </span>
                        </td>
                        <td className="py-4 px-4 text-sm font-mono text-slate-700 text-right">{t.total_tokens?.toLocaleString() || 0}</td>
                        <td className="py-4 px-4 text-sm font-mono text-slate-900 text-right font-medium">${t.cost_usd?.toFixed(5) || "0.00000"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
