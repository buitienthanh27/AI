"use client";

import React from "react";
import { motion } from "framer-motion";
import { Brain, Database, ArrowsSplit, Robot } from "@phosphor-icons/react";

const NODE_TYPES = [
  { type: "llm", label: "LLM Processor", desc: "Process text via Gemini/GPT", icon: Brain, color: "text-blue-600 bg-blue-100" },
  { type: "rag_retrieval", label: "RAG Retrieval", desc: "Fetch context from VectorDB", icon: Database, color: "text-emerald-600 bg-emerald-100" },
  { type: "condition", label: "Condition Split", desc: "Branching logic expression", icon: ArrowsSplit, color: "text-amber-600 bg-amber-100" },
  { type: "human_review", label: "Human In Loop", desc: "Pause for manual review", icon: Robot, color: "text-rose-600 bg-rose-100" },
];

export const NodeSidebar = () => {
  const onDragStart = (event: any, nodeType: string) => {
    event.dataTransfer.setData("application/reactflow", nodeType);
    event.dataTransfer.effectAllowed = "move";
  };

  return (
    <div className="w-[320px] h-full flex flex-col bg-white border-r border-slate-200/60 shadow-[4px_0_24px_rgba(0,0,0,0.02)] z-10">
      <div className="p-8 pb-4">
        <h2 className="text-2xl font-bold tracking-tight text-slate-900 mb-1">Nodes</h2>
        <p className="text-sm text-slate-500 font-medium leading-relaxed">Drag components to build.</p>
      </div>
      
      <div className="flex-1 overflow-y-auto px-6 py-4 space-y-4">
        {NODE_TYPES.map((node, i) => {
          const Icon = node.icon;
          return (
            <motion.div
              key={node.type}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.1, type: "spring", stiffness: 300, damping: 24 }}
              whileHover={{ scale: 1.02, x: 4 }}
              whileTap={{ scale: 0.98 }}
              onDragStart={(event) => onDragStart(event, node.type)}
              draggable
              className="group cursor-grab flex items-start gap-4 p-4 rounded-[1.25rem] border border-slate-200/50 bg-white shadow-[0_4px_12px_rgba(0,0,0,0.02)] hover:shadow-[0_12px_24px_-8px_rgba(0,0,0,0.08)] hover:border-slate-300 transition-all"
            >
              <div className={`p-2.5 rounded-xl flex items-center justify-center ${node.color}`}>
                <Icon weight="duotone" size={24} />
              </div>
              <div className="flex flex-col">
                <span className="text-sm font-bold tracking-tight text-slate-800 group-hover:text-slate-950 transition-colors">{node.label}</span>
                <span className="text-xs text-slate-500 font-medium leading-relaxed mt-0.5">{node.desc}</span>
              </div>
            </motion.div>
          );
        })}
      </div>
    </div>
  );
};
