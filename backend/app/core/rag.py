import datetime
import hashlib
import json
import os
import uuid
from typing import Any, Dict, List, Optional

import numpy as np
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings

load_dotenv()


def _stable_fallback_embedding(text: str, dimensions: int) -> List[float]:
    values: List[float] = []
    seed = text.encode("utf-8")
    counter = 0

    while len(values) < dimensions:
        digest = hashlib.sha256(seed + str(counter).encode("utf-8")).digest()
        values.extend([(byte / 127.5) - 1.0 for byte in digest])
        counter += 1

    return values[:dimensions]


class SimpleVectorDB:
    """
    Vector database JSON nhẹ cho hackathon.

    Mỗi chunk có metadata theo domain để tránh trộn tài liệu giữa các khách hàng hoặc lĩnh vực.
    Khi có API key embedding thật, hệ thống dùng embedding model. Khi thiếu key hoặc lỗi mạng,
    fallback deterministic giúp demo không bị crash.
    """

    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or os.getenv("KB_VECTOR_DB_PATH", "kb_vector_db.json")
        self.documents: List[Dict[str, Any]] = []
        self.embedding_dimensions = int(os.getenv("FALLBACK_EMBEDDING_DIMENSIONS", "768"))
        self.embeddings_model = self._build_embeddings_model()
        self.load()

    def _build_embeddings_model(self) -> Any:
        openai_key = os.getenv("OPENAI_API_KEY")
        gemini_key = os.getenv("GEMINI_API_KEY")

        if openai_key:
            return OpenAIEmbeddings(
                model=os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small"),
                api_key=openai_key,
            )

        if gemini_key:
            return OpenAIEmbeddings(
                model=os.getenv("GEMINI_EMBEDDING_MODEL", "text-embedding-004"),
                api_key=gemini_key,
                base_url=os.getenv(
                    "GEMINI_OPENAI_BASE_URL",
                    "https://generativelanguage.googleapis.com/v1beta/openai/",
                ),
            )

        # Fallback: PyTorch local embeddings
        try:
            from app.core.pytorch_embeddings import pytorch_embeddings
            print("[RAG] Using PyTorch local embeddings")
            return pytorch_embeddings
        except ImportError:
            print("[RAG] No embedding model available, using hash fallback")
            return None

    def load(self):
        if not os.path.exists(self.db_path):
            return

        try:
            with open(self.db_path, "r", encoding="utf-8") as f:
                self.documents = json.load(f)
        except Exception as e:
            print(f"Error loading Vector DB: {e}")
            self.documents = []

    def save(self):
        try:
            with open(self.db_path, "w", encoding="utf-8") as f:
                json.dump(self.documents, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Error saving Vector DB: {e}")

    def _embed_documents(self, texts: List[str]) -> List[List[float]]:
        if self.embeddings_model is None:
            return [_stable_fallback_embedding(text, self.embedding_dimensions) for text in texts]

        try:
            embeddings = self.embeddings_model.embed_documents(texts)
            if embeddings:
                self.embedding_dimensions = len(embeddings[0])
            return embeddings
        except Exception as e:
            print(f"Error generating embeddings, using deterministic fallback: {e}")
            return [_stable_fallback_embedding(text, self.embedding_dimensions) for text in texts]

    def _embed_query(self, query: str) -> List[float]:
        if self.embeddings_model is None:
            return _stable_fallback_embedding(query, self.embedding_dimensions)

        try:
            embedding = self.embeddings_model.embed_query(query)
            self.embedding_dimensions = len(embedding)
            return embedding
        except Exception as e:
            print(f"Error embedding query, using deterministic fallback: {e}")
            return _stable_fallback_embedding(query, self.embedding_dimensions)

    def add_documents(
        self,
        texts: List[str],
        metadatas: Optional[List[Dict[str, Any]]] = None,
        document_id: Optional[str] = None,
    ) -> str:
        if not texts:
            return document_id or str(uuid.uuid4())

        created_document_id = document_id or str(uuid.uuid4())
        created_at = datetime.datetime.now(datetime.timezone.utc).isoformat()
        embeddings = self._embed_documents(texts)

        for i, text in enumerate(texts):
            metadata = dict(metadatas[i] if metadatas else {})
            metadata.setdefault("chunk_index", i)
            metadata["document_id"] = created_document_id
            metadata["chunk_id"] = f"{created_document_id}:{metadata['chunk_index']}"
            metadata["created_at"] = created_at

            self.documents.append(
                {
                    "text": text,
                    "metadata": metadata,
                    "vector": embeddings[i],
                }
            )
        self.save()
        return created_document_id

    def list_documents(self, domain_id: Optional[str] = None) -> List[Dict[str, Any]]:
        grouped: Dict[str, Dict[str, Any]] = {}

        for doc in self.documents:
            metadata = doc.get("metadata", {})
            if domain_id and metadata.get("domain_id") != domain_id:
                continue

            document_id = metadata.get("document_id")
            if not document_id:
                continue

            entry = grouped.setdefault(
                document_id,
                {
                    "document_id": document_id,
                    "domain_id": metadata.get("domain_id"),
                    "source_name": metadata.get("source"),
                    "created_at": metadata.get("created_at"),
                    "chunks": 0,
                },
            )
            entry["chunks"] += 1

        return sorted(grouped.values(), key=lambda item: item.get("created_at") or "", reverse=True)

    def delete_document(self, document_id: str) -> int:
        before = len(self.documents)
        self.documents = [
            doc for doc in self.documents if doc.get("metadata", {}).get("document_id") != document_id
        ]
        deleted = before - len(self.documents)
        if deleted:
            self.save()
        return deleted

    def similarity_search(
        self,
        query: str,
        k: int = 3,
        metadata_filter: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        if not self.documents:
            return []

        query_vector = self._embed_query(query)
        scores = []
        q_vec = np.array(query_vector)
        q_norm = np.linalg.norm(q_vec)

        for doc in self.documents:
            metadata = doc.get("metadata", {})
            if metadata_filter and any(metadata.get(key) != value for key, value in metadata_filter.items()):
                continue

            d_vec = np.array(doc["vector"])
            if len(q_vec) != len(d_vec):
                continue

            d_norm = np.linalg.norm(d_vec)
            score = 0.0 if q_norm == 0 or d_norm == 0 else float(np.dot(q_vec, d_vec) / (q_norm * d_norm))
            scores.append((score, doc))

        scores.sort(key=lambda item: item[0], reverse=True)

        return [
            {
                "text": doc["text"],
                "metadata": doc["metadata"],
                "score": score,
            }
            for score, doc in scores[:k]
        ]


rag_db = SimpleVectorDB()
