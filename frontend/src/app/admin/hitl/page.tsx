"use client";

import React, { useEffect, useState } from "react";
import { UserCheck, Clock, Check, X, Edit3, ShieldAlert, Workflow } from "lucide-react";

interface WorkflowExecution {
  execution_id: string;
  workflow_id: string;
  status: string;
  started_at: string;
  context_snapshot: any;
}

export default function HITLConsole() {
  const [pending, setPending] = useState<WorkflowExecution[]>([]);
  const [loading, setLoading] = useState(true);
  const [processingId, setProcessingId] = useState<string | null>(null);

  const fetchPending = async () => {
    try {
      const res = await fetch("http://localhost:8000/api/workflow/pending");
      if (res.ok) {
        setPending(await res.json());
      }
    } catch (err) {
      console.error("Failed to fetch pending workflows", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPending();
  }, []);

  const handleAction = async (executionId: string, action: "APPROVE" | "REJECT", comment: string) => {
    setProcessingId(executionId);
    try {
      const res = await fetch(`http://localhost:8000/api/workflow/executions/${executionId}/resume`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "x-api-key": "my-secret-key-123"
        },
        body: JSON.stringify({
          action,
          comment,
          override_data: {}
        })
      });
      if (res.ok) {
        await fetchPending();
      } else {
        alert("Action failed.");
      }
    } catch (err) {
      console.error("Action error", err);
    } finally {
      setProcessingId(null);
    }
  };

  return (
    <div className="min-h-[100dvh] bg-transparent p-8 md:p-12 w-full max-w-[1400px] mx-auto font-sans animate-slide-up-fade">
      <div className="mb-12">
        <h1 className="text-4xl md:text-5xl font-bold tracking-tighter text-slate-900 leading-none mb-3">
          Human In The Loop
        </h1>
        <p className="text-base text-slate-500 max-w-[65ch] leading-relaxed font-medium">
          Review and approve AI workflow decisions before they proceed.
        </p>
      </div>

      {loading ? (
        <div className="space-y-6">
          <div className="h-64 bg-white border border-slate-200/50 rounded-[2rem] animate-pulse"></div>
          <div className="h-64 bg-white border border-slate-200/50 rounded-[2rem] animate-pulse"></div>
        </div>
      ) : pending.length === 0 ? (
        <div className="flex flex-col items-center justify-center py-24 bg-white border border-slate-200/50 rounded-[2.5rem] shadow-[0_20px_40px_-15px_rgba(0,0,0,0.02)]">
          <UserCheck className="w-12 h-12 text-slate-300 mb-4" />
          <h3 className="text-lg font-semibold text-slate-700">No Pending Approvals</h3>
          <p className="text-sm text-slate-500 mt-2">All workflows are currently executing automatically.</p>
        </div>
      ) : (
        <div className="space-y-6">
          {pending.map((execution) => (
            <div 
              key={execution.execution_id} 
              className="bg-white border border-slate-200/50 rounded-[2.5rem] p-8 shadow-[0_20px_40px_-15px_rgba(0,0,0,0.03)]"
            >
              <div className="flex flex-col md:flex-row gap-8">
                {/* Left side: Context details */}
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-6">
                    <div className="w-10 h-10 rounded-2xl bg-amber-50 border border-amber-100 flex items-center justify-center">
                      <ShieldAlert className="w-5 h-5 text-amber-600" />
                    </div>
                    <div>
                      <h3 className="text-lg font-bold text-slate-900">Approval Required</h3>
                      <p className="text-sm text-slate-500 flex items-center gap-2">
                        <Workflow className="w-3.5 h-3.5" /> Workflow: {execution.workflow_id}
                      </p>
                    </div>
                  </div>

                  <div className="bg-slate-50 border border-slate-200/50 rounded-[1.5rem] p-6 mb-6">
                    <h4 className="text-xs font-semibold text-slate-500 uppercase tracking-wider mb-4">Current Context Snapshot</h4>
                    <pre className="text-xs font-mono text-slate-700 whitespace-pre-wrap max-h-48 overflow-y-auto">
                      {JSON.stringify(execution.context_snapshot, null, 2)}
                    </pre>
                  </div>
                  
                  <div className="flex items-center gap-4 text-xs font-medium text-slate-500">
                    <span className="flex items-center gap-1"><Clock className="w-3.5 h-3.5" /> Started: {new Date(execution.started_at).toLocaleString()}</span>
                    <span>ID: <span className="font-mono text-slate-600 bg-slate-100 px-1.5 py-0.5 rounded">{execution.execution_id.substring(0,8)}</span></span>
                  </div>
                </div>

                {/* Right side: Actions */}
                <div className="w-full md:w-72 flex flex-col gap-3 justify-center border-t md:border-t-0 md:border-l border-slate-100 pt-6 md:pt-0 md:pl-8">
                  <h4 className="text-sm font-semibold text-slate-900 mb-2">Actions</h4>
                  
                  <button 
                    onClick={() => handleAction(execution.execution_id, "APPROVE", "Approved by admin")}
                    disabled={processingId === execution.execution_id}
                    className="w-full flex items-center justify-center gap-2 bg-emerald-600 hover:bg-emerald-700 text-white py-3 px-4 rounded-2xl font-medium transition-all shadow-[0_4px_14px_0_rgba(16,185,129,0.39)] disabled:opacity-50"
                  >
                    <Check className="w-4 h-4" /> Approve & Continue
                  </button>
                  
                  <button 
                    onClick={() => handleAction(execution.execution_id, "REJECT", "Rejected by admin")}
                    disabled={processingId === execution.execution_id}
                    className="w-full flex items-center justify-center gap-2 bg-white hover:bg-slate-50 border border-slate-200 text-red-600 py-3 px-4 rounded-2xl font-medium transition-all shadow-sm disabled:opacity-50"
                  >
                    <X className="w-4 h-4" /> Reject & Terminate
                  </button>

                  <button 
                    className="w-full flex items-center justify-center gap-2 bg-white hover:bg-slate-50 border border-slate-200 text-slate-700 py-3 px-4 rounded-2xl font-medium transition-all shadow-sm opacity-50 cursor-not-allowed"
                    title="Coming soon"
                  >
                    <Edit3 className="w-4 h-4" /> Edit Payload (Soon)
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
