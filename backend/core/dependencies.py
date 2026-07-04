from functools import lru_cache
import os
from rag.providers.gemini_llm import GeminiLLM
from rag.providers.gemini_embedding import GeminiEmbeddingProvider
from rag.vectorstores.chroma_store import ChromaVectorStore
from rag.retrievers.core_retriever import CoreRetriever

@lru_cache()
def get_llm_provider():
    """Returns a Singleton instance of the Gemini LLM provider"""
    return GeminiLLM()

@lru_cache()
def get_embedding_provider():
    """Returns a Singleton instance of the Gemini Embedding provider"""
    return GeminiEmbeddingProvider()

@lru_cache()
def get_vector_store():
    """Returns a Singleton instance of the Chroma Vector Store"""
    embedding_provider = get_embedding_provider()
    # In a real setup, persist_directory might be configured via env
    persist_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".chroma_db")
    return ChromaVectorStore(
        embedding_provider=embedding_provider, 
        persist_directory=persist_dir, 
        collection_name="rag_core"
    )

@lru_cache()
def get_retriever():
    """Returns a Singleton instance of the Core Retriever"""
    embedding_provider = get_embedding_provider()
    vector_store = get_vector_store()
    return CoreRetriever(embedding_provider=embedding_provider, vector_store=vector_store)
