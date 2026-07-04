"use client";

import React, { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  Buildings,
  Leaf,
  Heartbeat,
  GraduationCap,
  ArrowRight,
  Briefcase,
  Sparkle,
} from "@phosphor-icons/react";
import { useRouter } from "next/navigation";

const ORGS = [
  {
    id: "org-vinamilk",
    name: "Vinamilk Group",
    workspaces: [
      {
        id: "07-agriculture-eudr",
        name: "Agriculture & Traceability",
        icon: <Leaf weight="duotone" className="w-8 h-8 text-emerald-500" />,
        color: "bg-emerald-500/10",
        border: "border-emerald-200/50",
        description: "EUDR Compliance, Coffee Lots, Supply Chain Risk",
      },
    ],
  },
  {
    id: "org-hoanmy",
    name: "Hoan My Medical",
    workspaces: [
      {
        id: "08-healthcare-diagnosis",
        name: "Healthcare & Diagnosis",
        icon: <Heartbeat weight="duotone" className="w-8 h-8 text-rose-500" />,
        color: "bg-rose-500/10",
        border: "border-rose-200/50",
        description: "Patient Records, AI Diagnosis, Medical Insights",
      },
    ],
  },
  {
    id: "org-edu",
    name: "FPT Education",
    workspaces: [
      {
        id: "09-education",
        name: "Education Platform",
        icon: <GraduationCap weight="duotone" className="w-8 h-8 text-blue-500" />,
        color: "bg-blue-500/10",
        border: "border-blue-200/50",
        description: "Student Paths, Assessments, Curriculum",
      },
    ],
  },
];

export default function WorkspaceSelector() {
  const router = useRouter();
  const [hoveredOrg, setHoveredOrg] = useState<string | null>(null);

  const handleSelectWorkspace = (orgId: string, workspaceId: string) => {
    // Dynamic routing to the AI Business Platform schema
    router.push(`/org/${orgId}/workspace/${workspaceId}/dashboard`);
  };

  return (
    <div className="min-h-[100dvh] w-full bg-[#f9fafb] text-slate-900 flex flex-col md:flex-row font-sans">
      {/* Left: Branding & Intro (Asymmetric 40%) */}
      <div className="w-full md:w-2/5 p-8 md:p-16 flex flex-col justify-center border-r border-slate-200/50 relative overflow-hidden bg-white/50 backdrop-blur-xl">
        <motion.div
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.8, ease: [0.16, 1, 0.3, 1] }}
          className="relative z-10"
        >
          <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-blue-500/10 text-blue-600 font-medium text-sm mb-8 border border-blue-200/50">
            <Sparkle weight="fill" />
            <span>AI Business Platform</span>
          </div>
          <h1 className="text-4xl md:text-6xl font-semibold tracking-tighter leading-tight mb-6">
            Enter your <br />
            <span className="text-slate-400">Enterprise</span> <br />
            Workspace.
          </h1>
          <p className="text-lg text-slate-500 leading-relaxed max-w-[40ch]">
            Select your organization and domain to access AI-driven insights, dynamic capabilities, and specialized knowledge centers.
          </p>
        </motion.div>
        
        {/* Subtle background decoration */}
        <div className="absolute top-0 left-0 w-full h-full pointer-events-none overflow-hidden">
           <div className="absolute top-[-10%] left-[-10%] w-[50vh] h-[50vh] bg-blue-400/5 rounded-full blur-3xl mix-blend-multiply" />
           <div className="absolute bottom-[-10%] right-[-10%] w-[60vh] h-[60vh] bg-emerald-400/5 rounded-full blur-3xl mix-blend-multiply" />
        </div>
      </div>

      {/* Right: Selection Grid (Asymmetric 60%) */}
      <div className="w-full md:w-3/5 p-8 md:p-16 bg-[#f9fafb] flex flex-col justify-center relative overflow-y-auto">
        <div className="max-w-2xl w-full mx-auto">
          <motion.div 
            className="flex flex-col gap-6"
            variants={{
              show: {
                transition: { staggerChildren: 0.1 }
              }
            }}
            initial="hidden"
            animate="show"
          >
            {ORGS.map((org) => (
              <motion.div 
                key={org.id}
                variants={{
                  hidden: { opacity: 0, y: 20 },
                  show: { opacity: 1, y: 0, transition: { type: "spring", stiffness: 100, damping: 20 } }
                }}
                className="flex flex-col gap-4"
              >
                <div className="flex items-center gap-3 text-sm font-semibold text-slate-400 uppercase tracking-widest pl-2">
                  <Buildings weight="duotone" className="w-5 h-5" />
                  {org.name}
                </div>
                
                <div className="grid grid-cols-1 gap-4">
                  {org.workspaces.map((ws) => (
                    <motion.button
                      key={ws.id}
                      onClick={() => handleSelectWorkspace(org.id, ws.id)}
                      onHoverStart={() => setHoveredOrg(org.id)}
                      onHoverEnd={() => setHoveredOrg(null)}
                      whileHover={{ scale: 1.01, y: -2 }}
                      whileTap={{ scale: 0.98 }}
                      className="group relative flex items-center p-6 bg-white rounded-[2rem] border border-slate-200/50 shadow-[0_20px_40px_-15px_rgba(0,0,0,0.03)] hover:shadow-[0_20px_40px_-15px_rgba(0,0,0,0.08)] transition-shadow text-left overflow-hidden"
                    >
                      {/* Hover background injection */}
                      <motion.div 
                        className={`absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-500 ${ws.color}`}
                      />
                      
                      <div className={`p-4 rounded-2xl bg-white border ${ws.border} shadow-sm z-10 mr-6 group-hover:scale-110 transition-transform duration-500 ease-out`}>
                        {ws.icon}
                      </div>
                      
                      <div className="flex-1 z-10">
                        <h3 className="text-xl font-semibold text-slate-900 mb-1">{ws.name}</h3>
                        <p className="text-sm text-slate-500">{ws.description}</p>
                      </div>
                      
                      <div className="w-12 h-12 rounded-full bg-slate-50 border border-slate-200/50 flex items-center justify-center z-10 group-hover:bg-slate-900 group-hover:text-white transition-colors duration-300">
                        <ArrowRight weight="bold" />
                      </div>
                    </motion.button>
                  ))}
                </div>
              </motion.div>
            ))}
          </motion.div>
        </div>
      </div>
    </div>
  );
}
