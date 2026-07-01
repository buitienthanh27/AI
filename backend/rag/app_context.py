import os
from dotenv import load_dotenv

# Tải biến môi trường từ .env ngay khi file này được load
load_dotenv(dotenv_path=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env'))

from rag.providers.gemini_embedding import GeminiEmbeddingProvider
from rag.vectorstores.chroma_store import ChromaVectorStore
from rag.retrievers.core_retriever import CoreRetriever
from rag.providers.gemini_llm import GeminiLLM

class AppContext:
    """
    Singleton wrapper to manage global application state and dependency injection.
    Ensures that heavy models (like embeddings) and DB connections are only loaded once.
    """
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(AppContext, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance
        
    def _initialize(self):
        print("Initializing Global Application Context...")
        
        # 1. Initialize Embedding Provider (Gemini)
        # Sẽ tự động đọc GEMINI_EMBEDDING_MODEL và GEMINI_API_KEY từ .env
        self.embedding_provider = GeminiEmbeddingProvider()
        
        # 2. Initialize Vector Store
        db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".chroma_db_prod")
        self.vector_store = ChromaVectorStore(
            embedding_provider=self.embedding_provider,
            persist_directory=db_path,
            collection_name="rag_core_collection"
        )
        
        # 3. Initialize Core Retriever
        self.retriever = CoreRetriever(
            embedding_provider=self.embedding_provider,
            vector_store=self.vector_store
        )
        
        # 4. Initialize LLM Provider (Gemini)
        # Sẽ tự động đọc GEMINI_MODEL và GEMINI_API_KEY từ .env
        self.llm_provider = GeminiLLM()
        
        print("Global Application Context Initialized Successfully.")

# Global instance to be imported by FastAPI routes
app_context = AppContext()
