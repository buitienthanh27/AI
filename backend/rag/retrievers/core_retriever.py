from typing import List, Dict, Any, Optional
from rag.interfaces.retriever import BaseRetriever
from rag.interfaces.vectorstore import BaseVectorStore
from rag.interfaces.embedding import BaseEmbeddingProvider
from rag.models import Chunk


class CoreRetriever(BaseRetriever):
    """
    The Core Retriever orchestrates the retrieval process.
    It takes a text query, embeds it using the provided EmbeddingProvider,
    and searches the VectorStore for the most relevant Chunks.
    """
    
    def __init__(
        self, 
        embedding_provider: BaseEmbeddingProvider, 
        vector_store: BaseVectorStore
    ):
        self.embedding_provider = embedding_provider
        self.vector_store = vector_store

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
            
        # 1. Encode the query into a vector
        query_embedding = self.embedding_provider.embed_query(query)
        
        # 2. Search the vector store
        chunks = self.vector_store.similarity_search(
            query_embedding=query_embedding,
            top_k=top_k,
            filters=filters
        )
        
        # 3. (Optional) Re-ranking Phase
        # In a future phase, we can inject a Re-ranker here to re-score the chunks.
        # e.g., chunks = self.reranker.rerank(query, chunks)
        
        return chunks
