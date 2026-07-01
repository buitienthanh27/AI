import torch
import numpy as np
from typing import List, Optional

class PyTorchEmbeddingService:
    """
    Local embedding service dùng sentence-transformers (PyTorch).
    Không cần API key, chạy offline, hỗ trợ tiếng Việt.
    """

    def __init__(
        self,
        model_name: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        device: Optional[str] = None,
        batch_size: int = 32,
    ):
        self.model_name = model_name
        self.batch_size = batch_size

        # Auto-detect device: CUDA > MPS (Mac) > CPU
        if device:
            self.device = device
        elif torch.cuda.is_available():
            self.device = "cuda"
        elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
            self.device = "mps"
        else:
            self.device = "cpu"

        self._model = None

    def _load_model(self):
        """Lazy load model — chỉ load khi cần lần đầu."""
        if self._model is not None:
            return

        from sentence_transformers import SentenceTransformer

        print(f"[PyTorch] Loading embedding model: {self.model_name} on {self.device}")
        self._model = SentenceTransformer(self.model_name, device=self.device)
        print(f"[PyTorch] Model loaded. Embedding dim: {self._model.get_sentence_embedding_dimension()}")

    @property
    def dimensions(self) -> int:
        self._load_model()
        return self._model.get_sentence_embedding_dimension()

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Embed nhiều documents cùng lúc (batched)."""
        self._load_model()
        with torch.no_grad():
            embeddings = self._model.encode(
                texts,
                batch_size=self.batch_size,
                show_progress_bar=False,
                convert_to_numpy=True,
                normalize_embeddings=True,  # L2 normalize → cosine = dot product
            )
        return embeddings.tolist()

    def embed_query(self, query: str) -> List[float]:
        """Embed single query."""
        self._load_model()
        with torch.no_grad():
            embedding = self._model.encode(
                query,
                show_progress_bar=False,
                convert_to_numpy=True,
                normalize_embeddings=True,
            )
        return embedding.tolist()


# Singleton instance
pytorch_embeddings = PyTorchEmbeddingService()
