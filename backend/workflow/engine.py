from typing import Dict, Any, Optional, List
from datetime import datetime
import traceback
import uuid
import sqlite3

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.checkpoint.memory import MemorySaver
import os
from langchain_core.runnables import RunnableConfig

from .models import (
    WorkflowDef, WorkflowExecution, NodeExecution,
    WorkflowStatus, NodeStatus, ErrorStrategy
)
from .context import WorkflowContext
from .registry import NodeRegistry
from .persistence import BaseWorkflowRepository
from .graph.state import WorkflowState

from rag.interfaces.llm import BaseLLMProvider
from rag.interfaces.retriever import BaseRetriever


class WorkflowEngine:
    """Orchestrator thực thi workflow sử dụng LangGraph StateGraph."""
    
    def __init__(
        self, 
        registry: NodeRegistry,
        repository: BaseWorkflowRepository,
        llm_provider: Optional[BaseLLMProvider] = None,
        retriever: Optional[BaseRetriever] = None,
    ):
        self._registry = registry
        self._repository = repository
        self._llm_provider = llm_provider
        self._retriever = retriever
        # Sử dụng MemorySaver vì LangGraph ainvoke() không tương thích với SqliteSaver
        self._memory = MemorySaver()
        
        self._compiled_graphs = {}

    def _get_or_compile_graph(self, workflow_def: WorkflowDef):
        """Builds a LangGraph StateGraph from the WorkflowDef."""
        if workflow_def.id in self._compiled_graphs:
            return self._compiled_graphs[workflow_def.id]
            
        workflow = StateGraph(WorkflowState)
        
        # Analyze graph topology
        outgoing = {n.id: [] for n in workflow_def.nodes}
        incoming = {n.id: [] for n in workflow_def.nodes}
        
        for edge in workflow_def.edges:
            if edge.source_node_id in outgoing:
                outgoing[edge.source_node_id].append(edge.target_node_id)
            if edge.target_node_id in incoming:
                incoming[edge.target_node_id].append(edge.source_node_id)
                
        human_review_nodes = []
        
        # 1. Add Nodes
        for node_def in workflow_def.nodes:
            if node_def.type == "human_review":
                human_review_nodes.append(node_def.id)
                
            # Tạo closure để bắt node_def
            async def node_func(state: WorkflowState, node_def=node_def) -> WorkflowState:
                context = WorkflowContext.from_dict(state["context"])
                execution_id = state.get("execution_id")
                execution = self._repository.get_execution(execution_id) if execution_id else None
                
                if execution:
                    if node_def.id not in execution.node_executions:
                        execution.node_executions[node_def.id] = NodeExecution(
                            node_id=node_def.id, node_type=node_def.type
                        )
                    node_exec = execution.node_executions[node_def.id]
                    node_exec.status = NodeStatus.RUNNING
                    node_exec.started_at = datetime.utcnow()
                    node_exec.input_snapshot = context.snapshot()
                    execution.current_node_id = node_def.id
                    self._repository.save_execution(execution)
                else:
                    node_exec = None
                    
                try:
                    # Inject dependencies
                    if self._llm_provider:
                        context.set("_llm_provider", self._llm_provider)
                    if self._retriever:
                        context.set("_retriever", self._retriever)
                        
                    # Instantiate plugin
                    node_instance = self._registry.create(node_def.type)
                    
                    # Execute
                    result = await node_instance.execute(context, node_def.config)
                    
                    if node_exec:
                        node_exec.finished_at = datetime.utcnow()
                        node_exec.duration_ms = (node_exec.finished_at - node_exec.started_at).total_seconds() * 1000
                    
                    # Reset dynamic routing state
                    state["next_node"] = None
                    
                    if result.success:
                        if node_exec:
                            node_exec.status = NodeStatus.COMPLETED
                            node_exec.output = result.output
                            
                        # Update context
                        context.set_node_output(node_def.id, result.output)
                        for k, v in result.output.items():
                            context.set(k, v, source_node=node_def.id)
                            
                        # Set override for conditional edge routing
                        if result.next_node_override:
                            state["next_node"] = result.next_node_override
                            
                        # If a node natively returns needs_human_review = True but isn't
                        # caught by interrupt_before, we can signal the graph to pause (by ending).
                        # But typically we use interrupt_before.
                            
                    else:
                        if node_exec:
                            node_exec.status = NodeStatus.FAILED
                            node_exec.error = result.error or "Unknown error"
                            if node_def.error_strategy == ErrorStrategy.SKIP:
                                node_exec.status = NodeStatus.SKIPPED
                            else:
                                state["errors"].append(f"Node {node_def.id} failed: {node_exec.error}")
                        else:
                            state["errors"].append(f"Node {node_def.id} failed: {result.error}")
                            
                    if execution:
                        self._repository.save_execution(execution)
                        
                except Exception as e:
                    if node_exec:
                        node_exec.finished_at = datetime.utcnow()
                        node_exec.status = NodeStatus.FAILED
                        node_exec.error = f"Exception: {str(e)}\n{traceback.format_exc()}"
                    state["errors"].append(f"Node {node_def.id} exception: {str(e)}")
                    if execution:
                        self._repository.save_execution(execution)
                        
                state["context"] = context.to_dict()
                state["current_node_id"] = node_def.id
                return state

            workflow.add_node(node_def.id, node_func)
            
        # 2. Determine Entry Point
        start_nodes = [nid for nid in incoming if not incoming[nid]]
        if not start_nodes:
            raise ValueError("No start nodes found. Graph cannot be fully cyclic without entry.")
            
        if len(start_nodes) == 1:
            workflow.add_edge(START, start_nodes[0])
        else:
            # LangGraph allows conditional entry points
            def route_start(state: WorkflowState) -> List[str]:
                return start_nodes
            workflow.add_conditional_edges(START, route_start)
            
        # 3. Add Edges & Conditional Routing
        for node_id, out_nodes in outgoing.items():
            if not out_nodes:
                workflow.add_edge(node_id, END)
            elif len(out_nodes) == 1:
                # Default edge, but still check for dynamic override or errors
                def route_single(state: WorkflowState, default_next=out_nodes[0]) -> str:
                    if state.get("errors"):
                        return END
                    return state.get("next_node") or default_next
                workflow.add_conditional_edges(node_id, route_single)
            else:
                # Multiple outgoing edges (e.g. from Condition node)
                def route_multi(state: WorkflowState, node_id=node_id) -> str:
                    if state.get("errors"):
                        return END
                    nxt = state.get("next_node")
                    if nxt:
                        return nxt
                    raise ValueError(f"Node {node_id} has multiple branches but didn't set next_node_override in its output")
                workflow.add_conditional_edges(node_id, route_multi)

        # 4. Compile Graph with Checkpointer
        app = workflow.compile(
            checkpointer=self._memory,
            interrupt_before=human_review_nodes
        )
        self._compiled_graphs[workflow_def.id] = app
        return app

    async def execute(
        self, 
        workflow_def: WorkflowDef, 
        initial_input: Dict[str, Any] = None
    ) -> WorkflowExecution:
        """Thực thi workflow sử dụng LangGraph."""
        
        execution = WorkflowExecution(
            workflow_id=workflow_def.id,
            workflow_name=workflow_def.name,
            initial_input=initial_input or {},
            status=WorkflowStatus.RUNNING,
            started_at=datetime.utcnow()
        )
        self._repository.save_execution(execution)
        
        context = WorkflowContext(initial_input)
        state: WorkflowState = {
            "context": context.to_dict(),
            "next_node": None,
            "errors": [],
            "current_node_id": None,
            "execution_id": execution.execution_id
        }
        
        # Thread config cho memory checkpointer
        config = {"configurable": {"thread_id": execution.execution_id}}
        
        app = self._get_or_compile_graph(workflow_def)
        
        # Run graph
        result_state = await app.ainvoke(state, config=config)
        
        # Kiểm tra graph state để xem có pause không
        graph_state = app.get_state(config)
        
        if graph_state.next:
            # Còn node tiếp theo nhưng bị interrupt -> PAUSED
            execution.status = WorkflowStatus.PAUSED
            execution.waiting_node_id = graph_state.next[0]
        else:
            if result_state.get("errors"):
                execution.status = WorkflowStatus.FAILED
                execution.error = "; ".join(result_state["errors"])
            else:
                execution.status = WorkflowStatus.COMPLETED
            execution.finished_at = datetime.utcnow()
            execution.final_output = WorkflowContext.from_dict(result_state["context"]).snapshot()
            
        execution.context_snapshot = WorkflowContext.from_dict(result_state["context"]).snapshot()
        self._repository.save_execution(execution)
        return execution
        
    async def resume(
        self, 
        execution_id: str, 
        human_input: Dict[str, Any] = None
    ) -> WorkflowExecution:
        """Resume một workflow đang PAUSED."""
        execution = self._repository.get_execution(execution_id)
        if not execution:
            raise ValueError(f"Execution {execution_id} not found")
            
        if execution.status != WorkflowStatus.PAUSED:
            raise ValueError(f"Execution {execution_id} is not paused")
            
        workflow_def = self._repository.get_definition(execution.workflow_id)
        if not workflow_def:
            raise ValueError(f"Workflow {execution.workflow_id} not found")
            
        app = self._get_or_compile_graph(workflow_def)
        config = {"configurable": {"thread_id": execution_id}}
        
        # Fetch current state from checkpointer
        graph_state = app.get_state(config)
        
        if not graph_state.next:
            raise ValueError("No next nodes found in LangGraph state")
            
        current_state = graph_state.values
        
        # Inject human input into context
        if human_input:
            context = WorkflowContext.from_dict(current_state["context"])
            for k, v in human_input.items():
                context.set(k, v, source_node="human_input")
                
            # Ghi đề (update) lại state bằng Command
            app.update_state(config, {"context": context.to_dict()})
            
        execution.status = WorkflowStatus.RUNNING
        execution.waiting_node_id = None
        self._repository.save_execution(execution)
        
        # Resume chạy tiếp (ainvoke truyền None sẽ tiếp tục từ graph state)
        result_state = await app.ainvoke(None, config=config)
        
        # Re-check status
        new_graph_state = app.get_state(config)
        if new_graph_state.next:
            execution.status = WorkflowStatus.PAUSED
            execution.waiting_node_id = new_graph_state.next[0]
        else:
            if result_state.get("errors"):
                execution.status = WorkflowStatus.FAILED
                execution.error = "; ".join(result_state["errors"])
            else:
                execution.status = WorkflowStatus.COMPLETED
            execution.finished_at = datetime.utcnow()
            execution.final_output = WorkflowContext.from_dict(result_state["context"]).snapshot()
            
        execution.context_snapshot = WorkflowContext.from_dict(result_state["context"]).snapshot()
        self._repository.save_execution(execution)
        return execution

    def get_execution(self, execution_id: str) -> Optional[WorkflowExecution]:
        return self._repository.get_execution(execution_id)
        
    def list_executions(self, workflow_id: str = None) -> List[WorkflowExecution]:
        return self._repository.list_executions(workflow_id)
