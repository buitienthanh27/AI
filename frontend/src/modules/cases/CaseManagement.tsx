"use client";

import React, { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Plus, MagnifyingGlass, FileText, CheckCircle, WarningCircle, ClockCountdown, CaretRight, ShieldCheck } from "@phosphor-icons/react";

interface CaseManagementProps {
  moduleName: string; // e.g., "lots", "patients", "requests"
  workspaceId: string;
}

export function CaseManagement({ moduleName, workspaceId }: CaseManagementProps) {
  const [isCreating, setIsCreating] = useState(false);
  const [cases, setCases] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  
  // Format title from module name
  const title = moduleName.charAt(0).toUpperCase() + moduleName.slice(1);
  
  const [selectedCase, setSelectedCase] = useState<any>(null);
  const [searchQuery, setSearchQuery] = useState("");
  const [statusFilter, setStatusFilter] = useState<string | null>(null);


  const fetchCases = async () => {
    try {
      const response = await fetch(`http://127.0.0.1:8000/api/requests`);
      if (response.ok) {
        let data = await response.json();
        // Filter by workspace ID
        data = data.filter((c: any) => c.domain_id === workspaceId);
        setCases(data);
      }
    } catch (e) {
      console.error("Failed to fetch cases:", e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchCases();
    const interval = setInterval(fetchCases, 10000);
    return () => clearInterval(interval);
  }, [workspaceId]);

  if (isCreating) {
    return (
      <CreateRequestView 
        moduleName={title} 
        workspaceId={workspaceId}
        onCancel={() => {
          setIsCreating(false);
          fetchCases();
        }} 
      />
    );
  }

  if (selectedCase) {
    return (
      <CaseDetailView
        caseData={selectedCase}
        onBack={() => {
          setSelectedCase(null);
          fetchCases();
        }}
      />
    );
  }

  // Filter cases based on search and status filter
  const filteredCases = cases.filter(c => {
    const matchesSearch = (c.title || c.case_type || "").toLowerCase().includes(searchQuery.toLowerCase()) || c.id.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesStatus = statusFilter ? c.human_approval === statusFilter : true;
    return matchesSearch && matchesStatus;
  });

  return (
    <div className="flex flex-col gap-8 w-full max-w-5xl">
      <motion.div 
        initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }}
        className="flex justify-between items-end"
      >
        <div>
          <h1 className="text-3xl font-semibold tracking-tight text-slate-900 mb-2">
            {title} Management
          </h1>
          <p className="text-slate-500 text-sm">
            Manage your {moduleName} records, track compliance, and view AI audits.
          </p>
        </div>
        <button 
          onClick={() => setIsCreating(true)}
          className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-slate-900 text-white text-sm font-semibold shadow-md hover:bg-slate-800 hover:shadow-lg transition-all active:scale-[0.98]"
        >
          <Plus weight="bold" />
          New {title}
        </button>
      </motion.div>

      {/* Stats/Filters Bento */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {/* Search */}
        <div className="col-span-1 md:col-span-2 bg-white rounded-2xl p-2 border border-slate-200/50 shadow-sm flex items-center px-4 focus-within:border-blue-300 transition-colors">
           <MagnifyingGlass className="text-slate-400 mr-2" size={20} />
           <input 
             type="text" 
             value={searchQuery}
             onChange={(e) => setSearchQuery(e.target.value)}
             placeholder={`Search ${moduleName}...`}
             className="w-full bg-transparent border-none outline-none text-sm text-slate-900 placeholder:text-slate-400"
           />
        </div>
        {/* Status filters */}
        <div 
          onClick={() => setStatusFilter(statusFilter === "pending" ? null : "pending")}
          className={`bg-white rounded-2xl p-4 border shadow-sm flex items-center justify-between cursor-pointer transition-colors ${statusFilter === "pending" ? "border-amber-400 bg-amber-50/50" : "border-slate-200/50 hover:border-amber-200"}`}
        >
           <div className="flex items-center gap-2 text-amber-600 font-medium text-sm">
             <ClockCountdown weight="fill" size={18} /> Pending
           </div>
           <span className="bg-amber-50 text-amber-700 px-2.5 py-0.5 rounded-md text-xs font-bold">
             {cases.filter(c => c.human_approval === "pending").length}
           </span>
        </div>
        <div 
          onClick={() => setStatusFilter(statusFilter === "approved" ? null : "approved")}
          className={`bg-white rounded-2xl p-4 border shadow-sm flex items-center justify-between cursor-pointer transition-colors ${statusFilter === "approved" ? "border-emerald-400 bg-emerald-50/50" : "border-slate-200/50 hover:border-emerald-200"}`}
        >
           <div className="flex items-center gap-2 text-emerald-600 font-medium text-sm">
             <CheckCircle weight="fill" size={18} /> Cleared
           </div>
           <span className="bg-emerald-50 text-emerald-700 px-2.5 py-0.5 rounded-md text-xs font-bold">
             {cases.filter(c => c.human_approval === "approved").length}
           </span>
        </div>
      </div>

      {/* Data Table */}
      <motion.div 
        initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}
        className="bg-white rounded-[2rem] border border-slate-200/50 shadow-[0_20px_40px_-15px_rgba(0,0,0,0.03)] overflow-hidden"
      >
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-50 border-b border-slate-100">
            <tr className="text-slate-500">
              <th className="py-4 px-6 font-medium">Record ID</th>
              <th className="py-4 px-6 font-medium">Description</th>
              <th className="py-4 px-6 font-medium">Status</th>
              <th className="py-4 px-6 font-medium text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="text-slate-700 divide-y divide-slate-50">
            {loading ? (
              <tr>
                <td colSpan={5} className="py-8 text-center text-slate-500">Loading cases...</td>
              </tr>
            ) : filteredCases.length === 0 ? (
              <tr>
                <td colSpan={5} className="py-8 text-center text-slate-500">No records found.</td>
              </tr>
            ) : (
              filteredCases.map((c) => (
                <tr 
                  key={c.id} 
                  onClick={() => setSelectedCase(c)}
                  className="group hover:bg-slate-50 transition-colors cursor-pointer"
                >
                  <td className="py-4 px-6 font-mono text-slate-900 font-medium">{c.id.substring(0, 10)}</td>
                  <td className="py-4 px-6">{c.title || c.case_type}</td>
                  <td className="py-4 px-6">
                    {c.human_approval === "approved" ? (
                      <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-emerald-50 text-emerald-700 text-xs font-medium border border-emerald-200/50">
                        <CheckCircle weight="bold" /> Valid
                      </span>
                    ) : c.human_approval === "rejected" ? (
                      <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-rose-50 text-rose-700 text-xs font-medium border border-rose-200/50">
                        <WarningCircle weight="bold" /> Rejected
                      </span>
                    ) : (
                      <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-amber-50 text-amber-700 text-xs font-medium border border-amber-200/50">
                        <ClockCountdown weight="bold" /> {c.human_approval}
                      </span>
                    )}
                  </td>
                  <td className="py-4 px-6 text-right">
                    <button
                      type="button"
                      aria-label={`View case ${c.id.substring(0, 10)}`}
                      className="text-slate-400 group-hover:text-slate-900 group-hover:translate-x-1 transition-all"
                    >
                      <CaretRight weight="bold" size={20} />
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </motion.div>
    </div>
  );
}

// Sub-component for viewing and approving a specific case
function CaseDetailView({ caseData, onBack }: { caseData: any; onBack: () => void }) {
  const [decision, setDecision] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const handleDecision = async (status: "approved" | "rejected") => {
    setSubmitting(true);
    try {
      const response = await fetch(`http://127.0.0.1:8000/api/approve`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          request_id: caseData.id,
          decision: status,
          notes: "Approved via Insight Center"
        }),
      });
      if (response.ok) {
        setDecision(status);
        setTimeout(() => {
          onBack();
        }, 1000);
      }
    } catch (e) {
      console.error(e);
      setSubmitting(false);
    }
  };

  return (
    <motion.div 
      initial={{ opacity: 0, scale: 0.98 }} animate={{ opacity: 1, scale: 1 }}
      className="flex flex-col gap-8 w-full max-w-5xl"
    >
      <div className="flex justify-between items-end">
        <div>
          <button 
            onClick={onBack}
            className="mb-4 flex items-center gap-2 text-sm text-slate-500 hover:text-slate-900 transition-colors"
          >
            <CaretRight weight="bold" className="rotate-180" /> Back to list
          </button>
          <h1 className="text-3xl font-semibold tracking-tight text-slate-900 mb-2">
            Record Details
          </h1>
          <p className="text-slate-500 text-sm font-mono">
            ID: {caseData.id}
          </p>
        </div>
        
        <div className="flex items-center gap-3">
          {caseData.human_approval === "pending" && !decision && (
             <>
               <button 
                 onClick={() => handleDecision("rejected")}
                 disabled={submitting}
                 className="px-5 py-2.5 rounded-xl bg-white border border-rose-200 text-rose-600 text-sm font-semibold shadow-sm hover:bg-rose-50 hover:border-rose-300 transition-all active:scale-[0.98] disabled:opacity-50"
               >
                 Reject
               </button>
               <button 
                 onClick={() => handleDecision("approved")}
                 disabled={submitting}
                 className="flex items-center gap-2 px-5 py-2.5 rounded-xl bg-slate-900 text-white text-sm font-semibold shadow-md hover:bg-slate-800 hover:shadow-lg transition-all active:scale-[0.98] disabled:opacity-50"
               >
                 <ShieldCheck weight="bold" /> Approve
               </button>
             </>
          )}
          
          {(decision === "approved" || caseData.human_approval === "approved") && (
             <span className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-emerald-50 text-emerald-700 text-sm font-semibold border border-emerald-200/50">
                <CheckCircle weight="bold" size={20} /> Cleared
             </span>
          )}
          {(decision === "rejected" || caseData.human_approval === "rejected") && (
             <span className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-rose-50 text-rose-700 text-sm font-semibold border border-rose-200/50">
                <WarningCircle weight="bold" size={20} /> Rejected
             </span>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="col-span-1 lg:col-span-2 flex flex-col gap-6">
          <div className="bg-white rounded-[2rem] p-8 border border-slate-200/50 shadow-[0_20px_40px_-15px_rgba(0,0,0,0.03)]">
            <h3 className="font-semibold text-slate-900 mb-4">Extracted Data</h3>
            <pre className="text-sm bg-slate-50 border border-slate-100 text-slate-700 p-6 rounded-2xl overflow-x-auto whitespace-pre-wrap">
              {JSON.stringify(caseData.extracted_data, null, 2)}
            </pre>
          </div>
          
          <div className="bg-white rounded-[2rem] p-8 border border-slate-200/50 shadow-[0_20px_40px_-15px_rgba(0,0,0,0.03)]">
            <h3 className="font-semibold text-slate-900 mb-4">Raw Input</h3>
            <div className="text-sm text-slate-600 bg-slate-50 border border-slate-100 p-6 rounded-2xl whitespace-pre-wrap">
              {caseData.form_text || "No raw text provided."}
            </div>
          </div>
        </div>

        <div className="col-span-1 flex flex-col gap-6">
          <div className="bg-white rounded-[2rem] p-6 border border-slate-200/50 shadow-[0_20px_40px_-15px_rgba(0,0,0,0.03)]">
             <h3 className="font-semibold text-slate-900 mb-4 flex items-center gap-2">
               <WarningCircle className="text-rose-500" /> AI Risk Analysis
             </h3>
             {caseData.risk_flags && caseData.risk_flags.length > 0 ? (
               <ul className="flex flex-col gap-3">
                 {caseData.risk_flags.map((flag: any, i: number) => (
                   <li key={i} className="text-sm text-rose-700 bg-rose-50 p-3 rounded-xl border border-rose-100">
                     <span className="font-semibold block mb-1">Risk Flag:</span>
                     {flag.reason}
                   </li>
                 ))}
               </ul>
             ) : (
               <div className="text-sm text-emerald-700 bg-emerald-50 p-4 rounded-xl border border-emerald-100 flex items-center gap-2">
                 <CheckCircle weight="fill" size={20} /> No critical risks detected.
               </div>
             )}
          </div>
          
          {caseData.recommendations && caseData.recommendations.length > 0 && (
            <div className="bg-white rounded-[2rem] p-6 border border-slate-200/50 shadow-[0_20px_40px_-15px_rgba(0,0,0,0.03)]">
               <h3 className="font-semibold text-slate-900 mb-4 flex items-center gap-2">
                 <ShieldCheck className="text-blue-500" /> Recommendations
               </h3>
               <ul className="flex flex-col gap-2">
                 {caseData.recommendations.map((rec: string, i: number) => (
                   <li key={i} className="text-sm text-slate-600 flex items-start gap-2">
                     <span className="text-blue-500 mt-0.5">•</span>
                     {rec}
                   </li>
                 ))}
               </ul>
            </div>
          )}
        </div>
      </div>
    </motion.div>
  );
}

// Sub-component for Intake/Create Request
function CreateRequestView({ moduleName, workspaceId, onCancel }: { moduleName: string; workspaceId: string; onCancel: () => void }) {
  const [text, setText] = useState("");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);

  const handleExtract = async () => {
    if (!text.trim()) return;
    setLoading(true);
    
    try {
      const response = await fetch(`http://127.0.0.1:8000/api/intake`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          text: text.trim(),
          domain_id: workspaceId,
          input_data: {},
        }),
      });

      if (response.ok) {
        const data = await response.json();
        setResult(data);
      }
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  return (
    <motion.div 
      initial={{ opacity: 0, scale: 0.98 }} animate={{ opacity: 1, scale: 1 }} exit={{ opacity: 0 }}
      className="flex flex-col gap-8 w-full max-w-5xl"
    >
       <div className="flex justify-between items-end">
        <div>
          <h1 className="text-3xl font-semibold tracking-tight text-slate-900 mb-2">
            Create {moduleName}
          </h1>
          <p className="text-slate-500 text-sm">
            Input raw data. The AI will automatically extract entities and populate the schema.
          </p>
        </div>
        <button 
          onClick={onCancel}
          className="px-4 py-2 rounded-xl bg-white border border-slate-200/50 text-slate-600 text-sm font-medium shadow-sm hover:shadow-md transition-all"
        >
          {result ? "Back to List" : "Cancel"}
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
         {/* Raw Input */}
         <div className="bg-white rounded-[2rem] p-8 border border-slate-200/50 shadow-[0_20px_40px_-15px_rgba(0,0,0,0.03)] flex flex-col h-[500px]">
            <h3 className="font-semibold text-slate-900 mb-4 flex items-center gap-2">
               <FileText className="text-blue-500" size={20} />
               Raw Data Input
            </h3>
            <textarea 
              value={text}
              onChange={(e) => setText(e.target.value)}
              disabled={loading || result}
              className="flex-1 w-full resize-none rounded-xl border border-slate-200/50 bg-slate-50 px-4 py-3 text-sm text-slate-900 outline-none placeholder:text-slate-400 focus:border-blue-500/50 focus:bg-white transition-colors shadow-inner disabled:opacity-60"
              placeholder="Paste unstructured notes, documents, or requests here..."
            />
            {!result && (
              <button 
                onClick={handleExtract}
                disabled={loading}
                className="mt-4 w-full py-3 rounded-xl bg-blue-500 text-white font-semibold text-sm shadow-md hover:bg-blue-600 transition-colors disabled:opacity-50 flex justify-center items-center gap-2"
              >
                {loading && <motion.div animate={{ rotate: 360 }} transition={{ repeat: Infinity, duration: 1 }}><MagnifyingGlass /></motion.div>}
                Extract Data with AI
              </button>
            )}
         </div>

         {/* Schema Preview */}
         <div className={`rounded-[2rem] p-8 border border-slate-200/50 flex flex-col h-[500px] transition-all ${result ? 'bg-white shadow-[0_20px_40px_-15px_rgba(0,0,0,0.03)]' : 'bg-slate-50 shadow-inner opacity-75'}`}>
            <h3 className="font-semibold text-slate-900 mb-4">Extracted Schema</h3>
            
            {!result ? (
              <div className="flex-1 flex flex-col items-center justify-center text-center">
                 <ShieldCheck size={48} className="text-slate-300 mb-4" />
                 <p className="text-slate-500 text-sm max-w-[30ch]">
                   The structured form will appear here once the AI processes the raw input.
                 </p>
              </div>
            ) : (
              <div className="flex-1 overflow-y-auto pr-2">
                 <div className="p-4 bg-emerald-50 border border-emerald-100 rounded-xl mb-4 text-emerald-800 text-sm flex gap-2 items-center">
                   <CheckCircle weight="fill" className="text-emerald-500" size={20} />
                   AI Extraction Complete
                 </div>
                 
                 <pre className="text-xs bg-slate-900 text-slate-300 p-4 rounded-xl overflow-x-auto">
                   {JSON.stringify(result.extracted_data, null, 2)}
                 </pre>
                 
                 {result.risk_flags && result.risk_flags.length > 0 && (
                   <div className="mt-4 p-4 bg-rose-50 border border-rose-100 rounded-xl">
                      <h4 className="text-xs font-bold text-rose-800 uppercase mb-2 flex items-center gap-2">
                        <WarningCircle weight="fill" /> Risk Flags
                      </h4>
                      <ul className="text-sm text-rose-700 list-disc pl-4">
                        {result.risk_flags.map((flag: any, i: number) => (
                          <li key={i}>{flag.reason}</li>
                        ))}
                      </ul>
                   </div>
                 )}
              </div>
            )}
         </div>
      </div>
    </motion.div>
  );
}
