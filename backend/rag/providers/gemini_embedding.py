import os
from typing import List
# pyrefly: ignore [missing-import]
from rag.interfaces.embedding import BaseEmbeddingProvider

try:
    # pyrefly: ignore [missing-import]
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False


class GeminiEmbeddingProvider(BaseEmbeddingProvider):
    """
    Embedding Provider using Google Gemini API.
    Reads GEMINI_API_KEY from environment.
    """
    
    def __init__(self, model_name: str = None, api_key: str = None):
        if not GEMINI_AVAILABLE:
            raise ImportError("google-generativeai is not installed. Run `pip install google-generativeai`")
            
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            print("WARNING: GEMINI_API_KEY is not set.")
            
        genai.configure(api_key=self.api_key)
        
        # Read from env or fallback to default
        self.model_name = model_name or os.getenv("GEMINI_EMBEDDING_MODEL", "models/text-embedding-004")
        
        # Format model name correctly if it doesn't have models/ prefix
        if not self.model_name.startswith("models/"):
            self.model_name = f"models/{self.model_name}"

    def embed_query(self, text: str) -> List[float]:
        try:
            result = genai.embed_content(
                model=self.model_name,
                content=text,
                task_type="retrieval_query"
            )
            return result['embedding']
        except Exception as e:
            print(f"Error embedding query with Gemini: {e}")
            # Return empty embedding (or handle differently)
            return []

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        try:
            result = genai.embed_content(
                model=self.model_name,
                content=texts,
                task_type="retrieval_document"
            )
            # Depending on how many texts, result['embedding'] could be a list of lists or just list.
            # If texts is a list, result['embedding'] is a list of lists.
            return result['embedding']
        except Exception as e:
            print(f"Error embedding documents with Gemini: {e}")
            return [[] for _ in texts]
