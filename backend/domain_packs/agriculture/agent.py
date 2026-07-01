import os
from rag.interfaces.retriever import BaseRetriever
from rag.interfaces.llm import BaseLLMProvider
from rag.pipelines.generator import RAGGenerator

class AgricultureAgent:
    """
    AI Business Agent for the Agriculture Domain.
    Acts as a wrapper around the core RAG platform, injecting domain-specific
    system prompts and metadata filters.
    """
    
    def __init__(self, retriever: BaseRetriever, llm_provider: BaseLLMProvider):
        self.retriever = retriever
        self.generator = RAGGenerator(llm_provider)
        self.domain = "agriculture"
        
        self.system_prompt = (
            "Bạn là một Kỹ sư Nông nghiệp chuyên nghiệp, giàu kinh nghiệm và tận tâm. "
            "Nhiệm vụ của bạn là tư vấn kỹ thuật canh tác, phòng trừ sâu bệnh và các giải pháp "
            "nông nghiệp cho bà con nông dân. Hãy trả lời một cách thân thiện, dễ hiểu, thực tế, "
            "và luôn dựa sát vào ngữ cảnh được cung cấp. Nếu ngữ cảnh không có thông tin, hãy khuyên "
            "bà con tham khảo ý kiến của cán bộ khuyến nông địa phương."
        )

    def ask(self, query: str) -> str:
        """
        Processes a user query specifically for the agriculture domain.
        """
        # 1. Retrieve chunks with agriculture filter
        chunks = self.retriever.retrieve(
            query=query, 
            top_k=3, 
            filters={"domain": self.domain}
        )
        
        # 2. Build context
        context_str = self.generator.build_context(chunks)
        
        # 3. Build prompt
        final_prompt = self.generator.build_prompt(query, context_str)
        
        # 4. Generate answer
        answer = self.generator.llm_provider.generate(
            prompt=final_prompt,
            system_prompt=self.system_prompt
        )
        
        return answer
