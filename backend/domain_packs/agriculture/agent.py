import os
import json
import uuid
import yaml
from rag.interfaces.retriever import BaseRetriever
from rag.interfaces.llm import BaseLLMProvider
from rag.interfaces.domain_agent import BaseDomainAgent
from rag.pipelines.generator import RAGGenerator
from rag.agentic.nodes import AgenticNodes
from rag.agentic.graph import create_agentic_graph
from memory.session_memory import conversation_store
from memory.entity_memory import MemoryExtractor
import threading
from rag.utils.rule_engine import RuleEngine
from rag.utils.audit_logger import audit_logger
from rag.evaluation.llm_judge import LLMJudgeEvaluator
from domain_packs.agriculture.knowledge.graph import AgricultureKnowledgeGraph


from workflow.engine import WorkflowEngine
from workflow.registry import NodeRegistry
from workflow.persistence import JSONFileWorkflowRepository
from workflow.models import WorkflowExecution
from .workflows.eudr_compliance import build_eudr_workflow


class AgricultureAgent(BaseDomainAgent):
    """
    AI Business Agent for the Agriculture Domain.
    Acts as a wrapper around the core RAG platform, injecting domain-specific
    system prompts and metadata filters.
    """
    
    @property
    def name(self) -> str:
        return "agriculture"
    
    def __init__(self, retriever: BaseRetriever, llm_provider: BaseLLMProvider):
        self.retriever = retriever
        self.llm_provider = llm_provider
        self.generator = RAGGenerator(llm_provider)
        self.rule_engine = RuleEngine()
        self.memory_extractor = MemoryExtractor(llm_provider)
        
        # Init LangGraph
        self.agentic_nodes = AgenticNodes(llm=llm_provider, retriever=retriever)
        self.agentic_graph = create_agentic_graph(self.agentic_nodes)
        
        # Init Knowledge Graph
        self.knowledge_graph = AgricultureKnowledgeGraph()
        
        # Note: In a real system, you'd load the graph from a database or JSON file here.
        # For this prototype, we'll initialize it with some dummy data if it's empty, or you can build an API to populate it.

        
        # Load system prompts for A/B Testing
        self.prompts = {}
        prompt_dir = os.path.join(os.path.dirname(__file__), "prompts")
        for version in ["v1", "v2"]:
            prompt_path = os.path.join(prompt_dir, f"prompt_{version}.yaml")
            try:
                with open(prompt_path, "r", encoding="utf-8") as f:
                    config = yaml.safe_load(f)
                    self.prompts[version] = config.get("system_prompt", "Bạn là trợ lý Nông nghiệp.")
            except Exception:
                self.prompts[version] = "Bạn là trợ lý Nông nghiệp mặc định."
                
        # Initialize Judge
        self.evaluator = LLMJudgeEvaluator(llm=llm_provider)

    def ask(self, query: str, session_id: str = "default", tenant_id: str = "default") -> str:
        """
        Processes a user query using Agentic LangGraph.
        """
        # Pre-process
        query = self.rule_engine.pre_process_query(query)
        
        # Save user message
        conversation_store.add_message(session_id, "user", query)
        
        # A/B Testing: Pick prompt based on session_id
        prompt_version = "v1" if hash(session_id) % 2 == 0 else "v2"
        chosen_prompt = self.prompts[prompt_version]
        
        # Extract facts in background
        threading.Thread(
            target=self.memory_extractor.extract_and_store,
            args=(session_id, tenant_id, query)
        ).start()
        
        # Retrieve facts to use in current query
        facts = self.memory_extractor.get_facts(session_id)
        
        initial_state = {
            "session_id": session_id,
            "original_question": query,
            "current_query": query,
            "chat_history": conversation_store.get_history(session_id),
            "documents": [],
            "needs_retrieval": True,
            "is_relevant": False,
            "reflection_feedback": "",
            "loop_count": 0,
            "answer": "",
            "citations": [],
            "tenant_id": tenant_id,
            "system_prompt": chosen_prompt + "\n\nKnowledge Graph Info: " + str(facts),
            "prompt_version": prompt_version,
            "facts": facts
        }
        
        final_state = self.agentic_graph.invoke(initial_state)
        answer = final_state.get("answer", "Lỗi xử lý.")
        
        # Post-process
        answer = self.rule_engine.post_process_answer(answer, self.name)
        
        # Save assistant message
        conversation_store.add_message(session_id, "assistant", answer)
        
        # Log prompt version for A/B testing analysis
        import logging
        logging.getLogger(__name__).info(f"Session {session_id} used prompt {prompt_version}")
        
        # Run LLM-as-a-judge evaluation (Asynchronously in background)
        context = "\n".join([c.text for c in final_state.get("documents", [])])
        if context:
            threading.Thread(
                target=self.evaluator.evaluate,
                args=(query, answer, context, tenant_id, session_id),
                daemon=True
            ).start()
        
        return answer

    def ask_stream(self, query: str, session_id: str = "default", tenant_id: str = "default"):
        """
        Processes a user query and yields state changes from LangGraph.
        Note: The actual LLM token streaming is replaced by Agentic state streaming for prototype.
        """
        # Pre-process
        try:
            query = self.rule_engine.pre_process_query(query)
        except ValueError as e:
            yield f"data: {json.dumps({'type': 'chunk', 'content': str(e)})}\n\n"
            yield "data: [DONE]\n\n"
            return
            
        conversation_store.add_message(session_id, "user", query)
        
        # A/B Testing: Pick prompt based on session_id
        prompt_version = "v1" if hash(session_id) % 2 == 0 else "v2"
        chosen_prompt = self.prompts[prompt_version]
        
        # Extract facts in background
        threading.Thread(
            target=self.memory_extractor.extract_and_store,
            args=(session_id, tenant_id, query)
        ).start()
        
        # Retrieve facts to use in current query
        facts = self.memory_extractor.get_facts(session_id)
        
        initial_state = {
            "session_id": session_id,
            "original_question": query,
            "current_query": query,
            "chat_history": conversation_store.get_history(session_id),
            "documents": [],
            "needs_retrieval": True,
            "is_relevant": False,
            "reflection_feedback": "",
            "loop_count": 0,
            "answer": "",
            "citations": [],
            "tenant_id": tenant_id,
            "system_prompt": chosen_prompt + "\n\nKnowledge Graph Info: " + str(facts),
            "prompt_version": prompt_version,
            "facts": facts
        }
        
        # Stream events from LangGraph
        node_state = initial_state
        for output in self.agentic_graph.stream(initial_state):
            for node_name, state_update in output.items():
                node_state = state_update
                if node_name == "planner":
                    action = "Đang tìm kiếm thông tin..." if node_state.get("needs_retrieval") else "Đang suy nghĩ..."
                    yield f"data: {json.dumps({'type': 'status', 'content': action})}\n\n"
                elif node_name == "retrieve":
                    num_docs = len(node_state.get("documents", []))
                    yield f"data: {json.dumps({'type': 'status', 'content': f'Đã tìm thấy {num_docs} tài liệu. Đang đánh giá...'})}\n\n"
                elif node_name == "reflect":
                    if not node_state.get("is_relevant"):
                        yield f"data: {json.dumps({'type': 'status', 'content': 'Tài liệu chưa sát, đang viết lại câu hỏi tìm kiếm...'})}\n\n"
                elif node_name == "generate":
                    yield f"data: {json.dumps({'type': 'status', 'content': 'Đang tổng hợp câu trả lời...'})}\n\n"
                    
                    # Yield the final answer with post processing
                    ans = node_state.get("answer", "")
                    ans = self.rule_engine.post_process_answer(ans, self.name)
                    yield f"data: {json.dumps({'type': 'chunk', 'content': ans})}\n\n"
                    
                    # Yield citations if any
                    citations = node_state.get("citations", [])
                    if citations:
                        cit_str = "\n\nNguồn:\n" + "\n".join(citations)
                        yield f"data: {json.dumps({'type': 'chunk', 'content': cit_str})}\n\n"
        
        final_state = node_state # Last state
        answer = final_state.get("answer", "")
        conversation_store.add_message(session_id, "assistant", answer)
        
        import logging
        logging.getLogger(__name__).info(f"Session {session_id} used prompt {prompt_version}")
        
        yield "data: [DONE]\n\n"

    async def run_workflow(self, workflow_name: str, input_data: dict) -> WorkflowExecution:
        """
        Executes a pre-built domain workflow using the AI Workflow Engine.
        """
        repo = JSONFileWorkflowRepository(data_dir="backend/workflow_data")
        engine = WorkflowEngine(
            registry=NodeRegistry,
            repository=repo,
            llm_provider=self.llm_provider,
            retriever=self.retriever
        )
        
        from registries.capability_registry import get_capability_registry
        
        registry = get_capability_registry()
        workflow_def = registry.get_workflow("agriculture", workflow_name)
        
        if not workflow_def:
            raise ValueError(f"Unknown workflow name: {workflow_name} or failed to load from registry")
            
        execution = await engine.execute(workflow_def, initial_input=input_data)
        return execution
