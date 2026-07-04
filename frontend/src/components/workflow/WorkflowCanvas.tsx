"use client";

import React, { useCallback, useRef, useState } from "react";
import {
  ReactFlow,
  ReactFlowProvider,
  addEdge,
  useNodesState,
  useEdgesState,
  Controls,
  Background,
  Connection,
  Edge,
  Node,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";
import { nodeTypes } from "./CustomNodes";

// --- API Service for Workflow ---
const deployWorkflowToBackend = async (nodes: Node[], edges: Edge[]) => {
  // Map ReactFlow format to Backend WorkflowDef format
  const backendNodes = nodes.map((n) => ({
    id: n.id,
    type: n.type,
    name: n.data?.label || `${n.type} Node`,
    config: { ...n.data },
    error_strategy: "abort",
  }));

  const backendEdges = edges.map((e) => ({
    source_node_id: e.source,
    target_node_id: e.target,
    label: e.label || "",
  }));

  const payload = {
    name: "Custom UI Workflow",
    description: "Deployed from Visual Builder",
    nodes: backendNodes,
    edges: backendEdges,
  };

  const response = await fetch("http://localhost:8000/api/workflow/definitions", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "x-api-key": "my-secret-key-123", // Default API key
    },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const err = await response.json();
    throw new Error(err.detail ? JSON.stringify(err.detail) : "Failed to deploy workflow");
  }

  return response.json();
};

const initialNodes: Node[] = [
  {
    id: "1",
    type: "llm",
    position: { x: 250, y: 150 },
    data: { model: "gemini-1.5-pro", temperature: 0.7 },
  },
];

const initialEdges: Edge[] = [];

const WorkflowCanvasCore = () => {
  const reactFlowWrapper = useRef<HTMLDivElement>(null);
  const [nodes, setNodes, onNodesChange] = useNodesState(initialNodes);
  const [edges, setEdges, onEdgesChange] = useEdgesState(initialEdges);
  const [reactFlowInstance, setReactFlowInstance] = useState<any>(null);
  const [isDeploying, setIsDeploying] = useState(false);

  const handleDeploy = async () => {
    setIsDeploying(true);
    try {
      await deployWorkflowToBackend(nodes, edges);
      alert("🎉 Workflow deployed successfully!");
    } catch (error: any) {
      alert(`❌ Error deploying workflow: ${error.message}`);
    } finally {
      setIsDeploying(false);
    }
  };

  const onConnect = useCallback(
    (params: Connection | Edge) => setEdges((eds) => addEdge({ ...params, animated: true }, eds)),
    [setEdges]
  );

  const onDragOver = useCallback((event: React.DragEvent) => {
    event.preventDefault();
    event.dataTransfer.dropEffect = "move";
  }, []);

  const onDrop = useCallback(
    (event: React.DragEvent) => {
      event.preventDefault();

      const type = event.dataTransfer.getData("application/reactflow");
      if (typeof type === "undefined" || !type) return;

      if (reactFlowInstance) {
        const position = reactFlowInstance.screenToFlowPosition({
          x: event.clientX,
          y: event.clientY,
        });
        const newNode: Node = {
          id: `node_${Date.now()}`,
          type,
          position,
          data: { label: `${type} node` },
        };
        setNodes((nds) => nds.concat(newNode));
      }
    },
    [reactFlowInstance, setNodes]
  );

  return (
    <div className="flex-1 h-full w-full relative bg-[#f9fafb]" ref={reactFlowWrapper}>
      {/* Top Header / Toolbar Area overlaying the canvas */}
      <div className="absolute top-0 left-0 right-0 z-10 p-6 pointer-events-none">
        <div className="flex items-center justify-between pointer-events-auto">
          <div>
            <h1 className="text-3xl font-bold tracking-tight text-slate-900">Workflow Builder</h1>
            <p className="text-sm text-slate-500 font-medium mt-1">Design your automated business logic.</p>
          </div>
          <div className="flex items-center gap-3">
            <button className="px-4 py-2 rounded-xl text-sm font-semibold text-slate-700 bg-white border border-slate-200/80 shadow-sm hover:bg-slate-50 transition-colors">
              Discard
            </button>
            <button 
              onClick={handleDeploy}
              disabled={isDeploying}
              className={`px-5 py-2 rounded-xl text-sm font-semibold text-white bg-slate-900 shadow-lg shadow-slate-900/20 transition-all ${isDeploying ? 'opacity-70 cursor-not-allowed' : 'hover:bg-slate-800 hover:-translate-y-[1px]'}`}
            >
              {isDeploying ? "Deploying..." : "Deploy Workflow"}
            </button>
          </div>
        </div>
      </div>

      <ReactFlow
        nodes={nodes}
        edges={edges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        onConnect={onConnect}
        onInit={setReactFlowInstance}
        onDrop={onDrop}
        onDragOver={onDragOver}
        nodeTypes={nodeTypes}
        fitView
        className="w-full h-full"
      >
        <Background color="#cbd5e1" gap={24} size={2} />
        <Controls className="bg-white border-slate-200 shadow-xl rounded-xl overflow-hidden" />
      </ReactFlow>
    </div>
  );
};

export const WorkflowCanvas = () => (
  <ReactFlowProvider>
    <WorkflowCanvasCore />
  </ReactFlowProvider>
);
