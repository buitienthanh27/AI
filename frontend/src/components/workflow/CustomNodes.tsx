"use client";

import React, { memo } from "react";
import { Handle, Position, NodeProps } from "@xyflow/react";
import { motion } from "framer-motion";
import { Brain, Database, ArrowsSplit, TextT, Code, CheckCircle, Robot } from "@phosphor-icons/react";

// ----------------------------------------------------------------------
// DESIGN TASTE: Liquid Glass & Perpetual Motion Archetypes
// ----------------------------------------------------------------------

const NodeContainer = ({ title, icon: Icon, children, selected, typeColor }: any) => {
  return (
    <motion.div
      initial={{ scale: 0.95, opacity: 0 }}
      animate={{ scale: 1, opacity: 1 }}
      whileHover={{ y: -2 }}
      transition={{ type: "spring", stiffness: 400, damping: 25 }}
      className={`
        relative w-64 rounded-2xl p-4 flex flex-col gap-3
        bg-white/80 backdrop-blur-xl border border-white/20
        shadow-[inset_0_1px_0_rgba(255,255,255,0.4),0_8px_32px_-12px_rgba(0,0,0,0.1)]
        transition-all duration-300
        ${selected ? "ring-2 ring-offset-2 ring-slate-800 shadow-[0_20px_40px_-15px_rgba(0,0,0,0.15)]" : ""}
      `}
    >
      <div className="flex items-center gap-3">
        <div className={`p-2 rounded-xl flex items-center justify-center ${typeColor} bg-opacity-10 text-opacity-90`}>
          <Icon weight="duotone" size={20} className="text-current" />
        </div>
        <div className="flex flex-col">
          <span className="text-xs font-semibold uppercase tracking-widest text-slate-400">Node</span>
          <span className="text-sm font-medium tracking-tight text-slate-800">{title}</span>
        </div>
      </div>
      <div className="text-xs text-slate-500 font-mono leading-relaxed px-1">
        {children}
      </div>
    </motion.div>
  );
};

// ----------------------------------------------------------------------
// NODE DEFINITIONS
// ----------------------------------------------------------------------

export const LLMNode = memo(({ data, selected }: NodeProps) => (
  <>
    <Handle type="target" position={Position.Left} className="w-3 h-3 bg-slate-300 border-2 border-white" />
    <NodeContainer title="LLM Processor" icon={Brain} selected={selected} typeColor="bg-blue-500 text-blue-600">
      <div className="mt-1 space-y-1">
        <div className="flex justify-between items-center"><span className="text-slate-400">Model:</span> <span className="font-semibold text-slate-700">{String(data.model || "gemini-1.5-pro")}</span></div>
        <div className="flex justify-between items-center"><span className="text-slate-400">Temp:</span> <span className="font-semibold text-slate-700">{String(data.temperature || "0.7")}</span></div>
      </div>
    </NodeContainer>
    <Handle type="source" position={Position.Right} className="w-3 h-3 bg-blue-500 border-2 border-white" />
  </>
));

export const RAGNode = memo(({ data, selected }: NodeProps) => (
  <>
    <Handle type="target" position={Position.Left} className="w-3 h-3 bg-slate-300 border-2 border-white" />
    <NodeContainer title="RAG Retrieval" icon={Database} selected={selected} typeColor="bg-emerald-500 text-emerald-600">
      <div className="mt-1 space-y-1">
        <div className="flex justify-between items-center"><span className="text-slate-400">Collection:</span> <span className="font-semibold text-slate-700 truncate max-w-[100px]">{String(data.collection || "knowledge_base")}</span></div>
        <div className="flex justify-between items-center"><span className="text-slate-400">Top K:</span> <span className="font-semibold text-slate-700">{String(data.top_k || "3")}</span></div>
      </div>
    </NodeContainer>
    <Handle type="source" position={Position.Right} className="w-3 h-3 bg-emerald-500 border-2 border-white" />
  </>
));

export const ConditionNode = memo(({ data, selected }: NodeProps) => (
  <>
    <Handle type="target" position={Position.Left} className="w-3 h-3 bg-slate-300 border-2 border-white" />
    <NodeContainer title="Condition Split" icon={ArrowsSplit} selected={selected} typeColor="bg-amber-500 text-amber-600">
      <div className="mt-1 text-amber-700 bg-amber-50 px-2 py-1 rounded-md text-[10px] break-all border border-amber-100">
        {String(data.expression || "score > 0.8")}
      </div>
    </NodeContainer>
    <Handle type="source" position={Position.Right} id="true" className="w-3 h-3 bg-green-500 border-2 border-white top-1/3" />
    <Handle type="source" position={Position.Right} id="false" className="w-3 h-3 bg-red-500 border-2 border-white top-2/3" />
  </>
));

export const HumanReviewNode = memo(({ data, selected }: NodeProps) => (
  <>
    <Handle type="target" position={Position.Left} className="w-3 h-3 bg-slate-300 border-2 border-white" />
    <NodeContainer title="Human In Loop" icon={Robot} selected={selected} typeColor="bg-rose-500 text-rose-600">
      <div className="mt-1 flex items-center justify-between bg-rose-50 px-2 py-1.5 rounded-lg border border-rose-100">
        <span className="text-[10px] text-rose-600 font-semibold uppercase tracking-wider">Status:</span>
        <span className="flex h-2 w-2 relative">
          <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-rose-400 opacity-75"></span>
          <span className="relative inline-flex rounded-full h-2 w-2 bg-rose-500"></span>
        </span>
      </div>
    </NodeContainer>
    <Handle type="source" position={Position.Right} className="w-3 h-3 bg-rose-500 border-2 border-white" />
  </>
));

// Expose dictionary for ReactFlow
export const nodeTypes = {
  llm: LLMNode,
  rag_retrieval: RAGNode,
  condition: ConditionNode,
  human_review: HumanReviewNode,
};
