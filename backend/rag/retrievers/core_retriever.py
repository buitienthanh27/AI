import logging
from typing import List, Dict, Any, Optional
from rag.interfaces.retriever import BaseRetriever
from rag.interfaces.vectorstore import BaseVectorStore
from rag.interfaces.embedding import BaseEmbeddingProvider
from rag.interfaces.llm import BaseLLMProvider
from rag.models import Chunk
from rag.retrievers.reranker import CrossEncoderReranker

logger = logging.getLogger(__name__)


class CoreRetriever(BaseRetriever):
    """
    The Core Retriever orchestrates the retrieval process.
    It takes a text query, embeds it using the provided EmbeddingProvider,
    and searches the VectorStore for the most relevant Chunks.
    """
    
    def __init__(
        self, 
        embedding_provider: BaseEmbeddingProvider, 
        vector_store: BaseVectorStore,
        llm_provider: Optional[BaseLLMProvider] = None
    ):
        self.embedding_provider = embedding_provider
        self.vector_store = vector_store
        self.llm_provider = llm_provider
        self.reranker = CrossEncoderReranker()

    def retrieve(
        self, 
        query: str, 
        top_k: int = 5, 
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Chunk]:
        """
        Executes the retrieval pipeline.
        
        Args:
            query: The user's text query.
            top_k: The number of results to return.
            filters: Optional metadata filters for the VectorStore.
            
        Returns:
            List[Chunk]: The most relevant chunks.
        """
        if not query or query.strip() == "":
            return []
            
        search_query = query
        # 1. Query Rewrite (HyDE)
        if self.llm_provider:
            hyde_prompt = (
                "Vui lòng viết một đoạn văn bản ngắn trả lời hoặc cung cấp thông tin "
                "chi tiết cho câu hỏi sau đây. Văn bản này sẽ được dùng để tìm kiếm "
                "tài liệu liên quan.\n"
                f"Câu hỏi: {query}"
            )
            try:
                hypothetical_doc = self.llm_provider.generate(
                    prompt=hyde_prompt,
                    system_prompt="Bạn là một trợ lý ảo chuyên tạo ra các câu trả lời giả định để hỗ trợ tìm kiếm tài liệu (HyDE)."
                )
                if hypothetical_doc:
                    search_query = hypothetical_doc
                    logger.info(f"[HyDE] Rewrote query to: {search_query[:100]}...")
            except Exception as e:
                logger.warning(f"HyDE failed, falling back to original query: {e}")
            
        # 2. Encode the query into a vector
        query_embedding = self.embedding_provider.embed_query(search_query)
        
        # 2. Search the vector store
        # Fetch more candidates for reranking
        fetch_k = max(10, top_k * 2)
        chunks = self.vector_store.similarity_search(
            query_embedding=query_embedding,
            top_k=fetch_k,
            filters=filters
        )
        
        # 3. Re-ranking Phase
        if chunks:
            chunks = self.reranker.rerank(query=search_query, chunks=chunks, top_k=top_k)
        
        return chunks
