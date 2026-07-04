import os
import json
import yaml
from typing import Generator
from rag.interfaces.retriever import BaseRetriever
from rag.interfaces.llm import BaseLLMProvider
from rag.interfaces.domain_agent import BaseDomainAgent
from rag.agentic.nodes import AgenticNodes
from rag.agentic.graph import create_agentic_graph
from memory.session_memory import conversation_store
from memory.entity_memory import MemoryExtractor
import threading
from rag.utils.rule_engine import RuleEngine

class HealthcareAgent(BaseDomainAgent):
    """
    AI Agent for Healthcare domain.
    """
    
    @property
    def name(self) -> str:
        return "healthcare"
        
    def __init__(self, retriever: BaseRetriever, llm_provider: BaseLLMProvider):
        self.retriever = retriever
        self.llm_provider = llm_provider
        self.rule_engine = RuleEngine()
        self.memory_extractor = MemoryExtractor(llm_provider)
        
        # Init LangGraph
        self.agentic_nodes = AgenticNodes(llm=llm_provider, retriever=retriever)
        self.agentic_graph = create_agentic_graph(self.agentic_nodes)
        
        # Load system prompt
        prompt_path = os.path.join(os.path.dirname(__file__), "prompts", "system_prompt.yaml")
        try:
            with open(prompt_path, "r", encoding="utf-8") as f:
                config = yaml.safe_load(f)
                self.system_prompt = config.get("system_prompt", "Bạn là Trợ lý Y tế AI.")
        except Exception:
            self.system_prompt = "Bạn là Trợ lý Y tế AI."

    def ask(self, query: str, session_id: str = "default", tenant_id: str = "default") -> str:
        # Pre-process
        query = self.rule_engine.pre_process_query(query)
        
        conversation_store.add_message(session_id, "user", query)
        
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
            "facts": facts
        }
        
        final_state = self.agentic_graph.invoke(initial_state)
        answer = final_state.get("answer", "Lỗi xử lý.")
        
        # Post-process
        answer = self.rule_engine.post_process_answer(answer, self.name)
        
        conversation_store.add_message(session_id, "assistant", answer)
        return answer

    def ask_stream(self, query: str, session_id: str = "default", tenant_id: str = "default") -> Generator[str, None, None]:
        # Pre-process
        try:
            query = self.rule_engine.pre_process_query(query)
        except ValueError as e:
            yield f"data: {json.dumps({'type': 'chunk', 'content': str(e)})}\n\n"
            yield "data: [DONE]\n\n"
            return
            
        conversation_store.add_message(session_id, "user", query)
        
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
            "facts": facts
        }
        
        node_state = initial_state
        for output in self.agentic_graph.stream(initial_state):
            for node_name, state_update in output.items():
                node_state = state_update
                if node_name == "planner":
                    action = "Đang tìm kiếm thông tin y tế..." if state_update.get("needs_retrieval") else "Đang phân tích..."
                    yield f"data: {json.dumps({'type': 'status', 'content': action})}\n\n"
                elif node_name == "retrieve":
                    num_docs = len(state_update.get("documents", []))
                    yield f"data: {json.dumps({'type': 'status', 'content': f'Đã tìm thấy {num_docs} tài liệu.'})}\n\n"
                elif node_name == "generate":
                    yield f"data: {json.dumps({'type': 'status', 'content': 'Đang tổng hợp tư vấn y tế...'})}\n\n"
                    
                    ans = state_update.get("answer", "")
                    ans = self.rule_engine.post_process_answer(ans, self.name)
                    yield f"data: {json.dumps({'type': 'chunk', 'content': ans})}\n\n"
                    
                    citations = state_update.get("citations", [])
                    if citations:
                        cit_str = "\n\nNguồn tham khảo:\n" + "\n".join(citations)
                        yield f"data: {json.dumps({'type': 'chunk', 'content': cit_str})}\n\n"
        
        conversation_store.add_message(session_id, "assistant", node_state.get("answer", ""))
        yield "data: [DONE]\n\n"
