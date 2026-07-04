"use client";

import React, { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  Database,
  UploadSimple,
  WarningCircle,
  FileText,
  CheckCircle,
  MagnifyingGlass,
  FolderOpen
} from "@phosphor-icons/react";

interface KnowledgeManagementProps {
  workspaceId: string;
}

export function KnowledgeManagement({ workspaceId }: KnowledgeManagementProps) {
  const [sourceName, setSourceName] = useState("");
  const [text, setText] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [status, setStatus] = useState<"idle" | "success" | "error">("idle");
  const [errorMessage, setErrorMessage] = useState("");

  const handleUpload = async () => {
    setStatus("idle");
    setErrorMessage("");

    if (!sourceName.trim() || (!text.trim() && !file)) {
      setStatus("error");
      setErrorMessage("Source Name and Content/File are required.");
      return;
    }

    setUploading(true);

    try {
      const formData = new FormData();
      formData.append("domain", workspaceId);
      formData.append("source_name", sourceName.trim());
      formData.append("text", text.trim());
      if (file) formData.append("file", file);

      const response = await fetch(`http://127.0.0.1:8000/api/knowledge-base/upload`, {
        method: "POST",
        body: formData,
      });

      if (!response.ok) throw new Error("API failed");
      
      setSourceName("");
      setText("");
      setFile(null);
      setStatus("success");
      
      setTimeout(() => setStatus("idle"), 4000);
    } catch {
      setStatus("error");
      setErrorMessage("Failed to upload document. Please try again.");
    } finally {
      setUploading(false);
    }
  };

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
            Knowledge Center
          </h1>
          <p className="text-slate-500 text-sm">
            Upload policies, SOPs, and checklists to enrich the AI Context.
          </p>
        </div>
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-slate-900 text-white text-xs font-medium shadow-sm">
          <Database weight="fill" className="text-teal-400" />
          RAG Active
        </div>
      </motion.div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* Left Column: Upload Form (Bento Card) */}
        <motion.div 
          initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}
          className="col-span-1 lg:col-span-2 bg-white rounded-[2rem] p-8 border border-slate-200/50 shadow-[0_20px_40px_-15px_rgba(0,0,0,0.03)] relative overflow-hidden"
        >
          <div className="absolute top-0 right-0 w-64 h-64 bg-teal-400/5 rounded-full blur-3xl pointer-events-none" />
          
          <div className="relative z-10 flex flex-col gap-6">
            <h3 className="font-semibold text-slate-900 flex items-center gap-2">
              <UploadSimple weight="duotone" className="text-teal-500" size={20} />
              Ingest Document
            </h3>

            <div className="flex flex-col gap-4">
              <label className="flex flex-col gap-2">
                <span className="text-xs font-bold uppercase tracking-wider text-slate-500">Document Name</span>
                <input
                  value={sourceName}
                  onChange={(e) => setSourceName(e.target.value)}
                  className="w-full rounded-xl border border-slate-200/50 bg-slate-50 px-4 py-3 text-sm text-slate-900 outline-none placeholder:text-slate-400 focus:border-teal-500/50 focus:bg-white transition-colors shadow-inner"
                  placeholder="e.g. Compliance Policy 2026"
                />
              </label>

              <label className="flex flex-col gap-2">
                <span className="text-xs font-bold uppercase tracking-wider text-slate-500">Raw Text Content</span>
                <textarea
                  value={text}
                  onChange={(e) => setText(e.target.value)}
                  rows={8}
                  className="w-full resize-none rounded-xl border border-slate-200/50 bg-slate-50 px-4 py-3 text-sm text-slate-900 outline-none placeholder:text-slate-400 focus:border-teal-500/50 focus:bg-white transition-colors shadow-inner"
                  placeholder="Paste rules, standards, or SOP content here..."
                />
              </label>

              <label className="flex flex-col gap-2">
                <span className="text-xs font-bold uppercase tracking-wider text-slate-500">Or Upload File</span>
                <div className="relative flex items-center">
                  <input
                    type="file"
                    onChange={(e) => setFile(e.target.files?.[0] ?? null)}
                    className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                  />
                  <div className="w-full flex items-center gap-3 rounded-xl border border-dashed border-slate-300 bg-slate-50 px-4 py-4 text-sm text-slate-500 group-hover:bg-slate-100 transition-colors">
                     <FolderOpen weight="duotone" size={24} className="text-slate-400" />
                     <span className="font-medium text-slate-600">
                       {file ? file.name : "Click or drag file to upload (.pdf, .docx, .txt)"}
                     </span>
                  </div>
                </div>
              </label>

              <div className="flex items-center justify-between mt-4">
                <AnimatePresence mode="wait">
                  {status === "error" && (
                    <motion.div initial={{ opacity: 0, x: -10 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0 }} className="flex items-center gap-2 text-rose-600 text-sm font-medium bg-rose-50 px-3 py-1.5 rounded-lg border border-rose-100">
                      <WarningCircle weight="fill" /> {errorMessage}
                    </motion.div>
                  )}
                  {status === "success" && (
                    <motion.div initial={{ opacity: 0, x: -10 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0 }} className="flex items-center gap-2 text-emerald-600 text-sm font-medium bg-emerald-50 px-3 py-1.5 rounded-lg border border-emerald-100">
                      <CheckCircle weight="fill" /> Ingested successfully
                    </motion.div>
                  )}
                </AnimatePresence>

                <button
                  onClick={handleUpload}
                  disabled={uploading}
                  className="ml-auto flex items-center gap-2 rounded-xl bg-slate-900 px-6 py-3 text-sm font-semibold text-white shadow-md hover:bg-slate-800 hover:shadow-lg transition-all active:scale-[0.98] disabled:opacity-50"
                >
                  {uploading ? (
                    <span className="flex items-center gap-2">
                       <motion.div animate={{ rotate: 360 }} transition={{ repeat: Infinity, ease: "linear", duration: 1 }}>
                         <Database weight="duotone" />
                       </motion.div>
                       Processing...
                    </span>
                  ) : (
                    <>
                      <UploadSimple weight="bold" />
                      Ingest to Knowledge Graph
                    </>
                  )}
                </button>
              </div>
            </div>
          </div>
        </motion.div>

        {/* Right Column: Knowledge Stats & Search */}
        <motion.div 
          initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }}
          className="col-span-1 flex flex-col gap-6"
        >
          {/* AI Search Card */}
          <div className="bg-white rounded-[2rem] p-6 border border-slate-200/50 shadow-[0_20px_40px_-15px_rgba(0,0,0,0.03)]">
            <h3 className="font-medium text-slate-900 mb-4 flex items-center gap-2">
              <MagnifyingGlass weight="bold" className="text-blue-500" />
              Semantic Search
            </h3>
            <input 
              type="text" 
              placeholder="Ask the Knowledge Base..."
              className="w-full rounded-xl border border-slate-200/50 bg-slate-50 px-4 py-2.5 text-sm outline-none placeholder:text-slate-400 focus:border-blue-500/50 focus:bg-white"
            />
          </div>

          {/* Document Stats */}
          <div className="bg-white rounded-[2rem] p-6 border border-slate-200/50 shadow-[0_20px_40px_-15px_rgba(0,0,0,0.03)] flex-1">
             <h3 className="font-medium text-slate-900 mb-4">Indexed Sources</h3>
             
             <div className="space-y-3">
               {[1, 2, 3].map((_, i) => (
                 <div key={i} className="flex items-start gap-3 p-3 rounded-xl hover:bg-slate-50 transition-colors cursor-pointer border border-transparent hover:border-slate-100">
                   <div className="p-2 rounded-lg bg-teal-50 text-teal-600">
                     <FileText weight="duotone" size={20} />
                   </div>
                   <div>
                     <p className="text-sm font-medium text-slate-900">Standard SOP 202{6-i}</p>
                     <p className="text-xs text-slate-500 mt-0.5">850 chunks • Indexed {i+1} days ago</p>
                   </div>
                 </div>
               ))}
             </div>
          </div>
        </motion.div>

      </div>
    </div>
  );
}
