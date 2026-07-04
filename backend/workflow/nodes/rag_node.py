from typing import Dict, Any, List
from ..interfaces import BaseNode, NodeResult
from ..context import WorkflowContext
from ..registry import NodeRegistry

@NodeRegistry.register("rag_retrieval")
class RAGNode(BaseNode):
    """Tích hợp RAG retriever hiện có."""
    
    async def execute(self, context: WorkflowContext, config: Dict[str, Any]) -> NodeResult:
        retriever = context.get("_retriever")
        if not retriever:
            return NodeResult(success=False, error="BaseRetriever not found in context (was it injected?)")
            
        query_template = config.get("query_template", "")
        query = context.render_template(query_template)
        
        if not query:
            return NodeResult(success=False, error="Empty query after template rendering")
            
        top_k = config.get("top_k", 5)
        domain_filter = config.get("domain_filter")
        output_key = config.get("output_key", "retrieved_documents")
        
        filters = {"domain": domain_filter} if domain_filter else None
        
        try:
            import asyncio
            
            if asyncio.iscoroutinefunction(retriever.retrieve):
                chunks = await retriever.retrieve(query=query, top_k=top_k, filters=filters)
            else:
                chunks = await asyncio.to_thread(retriever.retrieve, query=query, top_k=top_k, filters=filters)
                
            # Format chunks to string context like RAGGenerator does
            context_str = "\n".join([f"[Tài liệu {i+1}]: {chunk.text}" for i, chunk in enumerate(chunks)])
            
            return NodeResult(
                success=True,
                output={
                    output_key: context_str,
                    f"{output_key}_raw": [c.model_dump() for c in chunks] # optionally save raw chunks
                }
            )
        except Exception as e:
            return NodeResult(success=False, error=str(e))
            
    def validate_config(self, config: Dict[str, Any]) -> List[str]:
        errors = []
        if "query_template" not in config:
            errors.append("RAGNode requires 'query_template' config")
        return errors
