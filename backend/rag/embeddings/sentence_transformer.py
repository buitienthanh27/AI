from typing import List
# pyrefly: ignore [missing-import]
from rag.interfaces.embedding import BaseEmbeddingProvider

try:
    # pyrefly: ignore [missing-import]
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False


class SentenceTransformerSingleton:
    """
    Singleton pattern for SentenceTransformer model to load weights only once.
    Optimized for Vietnamese semantic search.
    """
    _instance = None
    
    def __new__(cls, model_name: str = "keepitreal/vietnamese-sbert"):
        if cls._instance is None:
            cls._instance = super(SentenceTransformerSingleton, cls).__new__(cls)
            cls._instance.model = None
            cls._instance.model_name = model_name
            cls._instance._load_model()
        return cls._instance
        
    def _load_model(self):
        if not SENTENCE_TRANSFORMERS_AVAILABLE:
            raise ImportError("sentence-transformers is not installed. Run `pip install sentence-transformers`")
            
        print(f"Loading Embedding model '{self.model_name}' into memory (Singleton)...")
        self.model = SentenceTransformer(self.model_name)
        print("Embedding model loaded successfully.")

    def encode(self, texts: List[str]) -> List[List[float]]:
        # Convert numpy arrays to lists of floats
        embeddings = self.model.encode(texts)
        return embeddings.tolist()


class LocalEmbeddingProvider(BaseEmbeddingProvider):
    """
    Embedding Provider using local huggingface models.
    Default model: 'keepitreal/vietnamese-sbert'
    """
    
    def __init__(self, model_name: str = "keepitreal/vietnamese-sbert"):
        self.embedding_engine = SentenceTransformerSingleton(model_name)
        
    def embed_query(self, text: str) -> List[float]:
        # Encode a single string as a list of 1 element, then extract the first result
        embeddings = self.embedding_engine.encode([text])
        return embeddings[0]

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return self.embedding_engine.encode(texts)
