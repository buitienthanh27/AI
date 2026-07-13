"""Layer 3: RAG Knowledge Retrieval for crop diseases.

Uses backend components:
- rag.retrievers.CoreRetriever (HyDE query rewrite + retrieval)
- rag.vectorstores.ChromaVectorStore (persistent vector DB)
- rag.retrievers.CrossEncoderReranker (ms-marco-minilm cross-encoder)

Seed: Hardcoded 20 crop disease knowledge documents -> ChromaDB (once).
Query: HyDE rewrite -> embed -> Chroma search -> CrossEncoder rerank -> top-3 chunks.
"""
from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from rag.interfaces.embedding import BaseEmbeddingProvider
from rag.interfaces.llm import BaseLLMProvider
from rag.interfaces.retriever import BaseRetriever
from rag.interfaces.vectorstore import BaseVectorStore
from rag.models import Chunk
from rag.retrievers.core_retriever import CoreRetriever
from rag.retrievers.reranker import CrossEncoderReranker
from rag.vectorstores.chroma_store import ChromaVectorStore

logger = logging.getLogger(__name__)

_CROP_DB_DIR = os.environ.get("CROPDOCTOR_CHROMA_DIR", "cropdoctor_data/chroma_db")
_CROP_DB_DIR_ABS = os.path.abspath(_CROP_DB_DIR)
_COLLECTION = os.environ.get("CROPDOCTOR_CHROMA_COLLECTION", "crop_knowledge")

# Hardcoded seed knowledge (20 docs) -- lightweight KB for demo/competition.
_SEED_DOCS: List[Dict[str, Any]] = [
  {
    "id": "tomato-early-blight",
    "crop": "tomato",
    "disease": "Tomato___Early_blight",
    "source": "FAO/IPM",
    "text": (
      "Early blight (Alternaria solani) on tomato: dark-brown spots with concentric rings "
      "on older leaves. Spreads in warm humid conditions. IPM: remove infected leaves, "
      "mulch, avoid overhead irrigation. Fungicides (mancozeb, copper) if severe. "
      "Resistant varieties help."
    ),
  },
  {
    "id": "tomato-late-blight",
    "crop": "tomato",
    "disease": "Tomato___Late_blight",
    "source": "FAO/IPM",
    "text": (
      "Late blight (Phytophthora infestans) on tomato: water-soaked lesions turning "
      "brown-black, white mold on leaf undersides in humidity. Destroy infected plants; "
      "use resistant varieties. IPM: monitor weather, apply fungicides preventatively "
      "when conditions favor disease."
    ),
  },
  {
    "id": "apple-scab",
    "crop": "apple",
    "disease": "Apple___Apple_scab",
    "source": "FAO/IPM",
    "text": (
      "Apple scab (Venturia inaequalis): olive-green to dark spots on leaves and fruit "
      "causing cracking. Sanitation + resistant varieties + fungicides (captan, mancozeb). "
      "Rake fallen leaves in autumn to reduce inoculum."
    ),
  },
  {
    "id": "grape-black-rot",
    "crop": "grape",
    "disease": "Grape___Black_rot",
    "source": "FAO/IPM",
    "text": (
      "Grape black rot (Guignardia bidwellii): tan circular lesions on leaves; black "
      "mummified berries. Sanitation (remove mummies + canes) + fungicide sprays at "
      "bloom and veraisson."
    ),
  },
  {
    "id": "corn-leaf-blight",
    "crop": "corn",
    "disease": "Corn___Northern_leaf_blight",
    "source": "FAO/IPM",
    "text": (
      "Northern corn leaf blight (Exserohilum turcicum): long cigar-shaped gray lesions "
      "on leaves. Resistant hybrids + crop rotation + balanced N fertilization. "
      "Fungicide if severe."
    ),
  },
  {
    "id": "potato-early-blight",
    "crop": "potato",
    "disease": "Potato___Early_blight",
    "source": "FAO/IPM",
    "text": (
      "Potato early blight (Alternaria solani): small dark spots enlarging to target-like "
      "lesions. Remove lower leaves, ensure good airflow, apply protectant fungicides."
    ),
  },
  {
    "id": "pepper-bacterial-spot",
    "crop": "pepper",
    "disease": "Pepper___Bacterial_spot",
    "source": "FAO/IPM",
    "text": (
      "Pepper bacterial spot (Xanthomonas): small water-soaked lesions turning brown. "
      "Use certified seed, copper-based bactericides, avoid working when plants wet."
    ),
  },
  {
    "id": "strawberry-leaf-scorch",
    "crop": "strawberry",
    "disease": "Strawberry___Leaf_scorch",
    "source": "FAO/IPM",
    "text": (
      "Strawberry leaf scorch (Diplocarpon earlianum): purple to brown spots on upper "
      "leaf surface with white centers. Renovate beds, remove old leaves, ensure good spacing."
    ),
  },
  {
    "id": "peach-bacterial-spot",
    "crop": "peach",
    "disease": "Peach___Bacterial_spot",
    "source": "FAO/IPM",
    "text": (
      "Peach bacterial spot (Xanthomonas campestris): small angular lesions on leaves "
      "and fruit, shot-hole symptoms. Copper bactericides, prune for airflow, "
      "avoid overhead irrigation."
    ),
  },
  {
    "id": "wheat-stripe-rust",
    "crop": "wheat",
    "disease": "Wheat___Stripe_rust",
    "source": "FAO/IPM",
    "text": (
      "Wheat stripe rust (Puccinia striiformis): yellow-orange pustules arranged in stripes. "
      "Monitor varieties, use fungicides (triazoles) when severity threshold reached."
    ),
  },
  {
    "id": "rice-blast",
    "crop": "rice",
    "disease": "Rice___Blast",
    "source": "FAO/IPM",
    "text": (
      "Rice blast (Magnaporthe oryzae): diamond-shaped lesions on leaves, neck blast "
      "causes white or grayish brown heads. Resistant varieties + balanced N + "
      "avoid dense planting."
    ),
  },
  {
    "id": "soybean-downy-mildew",
    "crop": "soybean",
    "disease": "Soybean___Downy_mildew",
    "source": "FAO/IPM",
    "text": (
      "Soybean downy mildew (Peronospora manshurica): yellow to pale green spots on "
      "upper leaf surface, gray mold on underside. Resistant varieties + "
      "crop rotation + fungicide if severe."
    ),
  },
  {
    "id": "cotton-bacterial-blight",
    "crop": "cotton",
    "disease": "Cotton___Bacterial_blight",
    "source": "FAO/IPM",
    "text": (
      "Cotton bacterial blight (Xanthomonas citri): angular water-soaked spots on leaves, "
      "black arm on stems, boll rot. Use certified clean seed, resistant varieties, "
      "avoid mechanical spread when plants wet."
    ),
  },
  {
    "id": "citrus-greening",
    "crop": "citrus",
    "disease": "Citrus___Greening",
    "source": "FAO/IPM",
    "text": (
      "Citrus greening (HLB, Candidatus Liberibacter): yellowing shoots, lopsided fruit "
      "with bitter taste. Vector: Asian citrus psyllid. Remove infected trees, "
      "control psyllid, use certified disease-free nursery stock."
    ),
  },
  {
    "id": "banana-panama",
    "crop": "banana",
    "disease": "Banana___Panama_wilt",
    "source": "FAO/IPM",
    "text": (
      "Banana Panama wilt (Fusarium oxysporum f.sp. cubense): yellowing and wilting "
      "starting from older leaves. Use resistant cultivars, avoid moving infested soil, "
      "sanitize tools."
    ),
  },
  {
    "id": "coffee-rust",
    "crop": "coffee",
    "disease": "Coffee___Rust",
    "source": "FAO/IPM",
    "text": (
      "Coffee leaf rust (Hemileia vastatrix): orange-yellow powdery pustules on leaf "
      "underside, premature defoliation. Shade management + resistant varieties + "
      "fungicides (copper, triazoles) at threshold."
    ),
  },
  {
    "id": "cacao-witchbroom",
    "crop": "cacao",
    "disease": "Cacao___Witch_broom",
    "source": "FAO/IPM",
    "text": (
      "Cacao witch broom (Moniliophthora perniciosa): abnormal growth (brooms) on branches, "
      "pods malformed. Sanitation (remove brooms), resistant varieties, "
      "biological control with Trichoderma."
    ),
  },
  {
    "id": "general-ipm",
    "crop": "any",
    "disease": "general",
    "source": "FAO/IPM",
    "text": (
      "General IPM principles: 1) Monitor regularly using a fixed transect. "
      "2) Identify pest/disease correctly. 3) Use resistant varieties and clean seed. "
      "4) Sanitation: remove infested debris. 5) Cultural controls: spacing, pruning, "
      "drainage. 6) Biological controls: conserve natural enemies. "
      "7) Chemical controls as last resort, rotate modes of action, follow label."
    ),
  },
]


class CropKnowledgeBase:
  """Seed + retrieve crop disease knowledge.

  On first instantiation (or when chroma dir is missing), seeds ChromaDB
  from the hardcoded knowledge base. Subsequent runs reuse the persisted DB.
  """

  def __init__(
    self,
    embedding: BaseEmbeddingProvider | None = None,
    persist_dir: str = _CROP_DB_DIR_ABS,
    collection_name: str = _COLLECTION,
  ) -> None:
    self.persist_dir = persist_dir
    self.collection_name = collection_name

    # Try init Chroma. If it fails (missing package), fallback to no-op.
    try:
      self.vector_store: BaseVectorStore | None = ChromaVectorStore(
        embedding_provider=embedding,
        persist_directory=persist_dir,
        collection_name=collection_name,
      )
    except Exception as exc:
      logger.warning("Chroma unavailable, skip crop KB seeding: %s", exc)
      self.vector_store = None

    self.reranker = CrossEncoderReranker()
    self.retriever: BaseRetriever | None = None

  def seed(self, llm: BaseLLMProvider | None = None) -> int:
    """Seed Chroma from hardcoded docs if collection is new/empty."""
    if self.vector_store is None:
      return 0

    # Quick existence check
    try:
      existing = getattr(self.vector_store, "collection", None)
      if existing is not None:
        try:
          count = existing.count()
          if count > 0:
            logger.debug("Crop KB already has %d docs.", count)
            return 0
        except Exception:
          pass
    except Exception:
      pass

    chunks: List[Chunk] = []
    for doc in _SEED_DOCS:
      doc_id = doc["id"]
      chunks.append(
        Chunk(
          id=doc_id,
          document_id=doc_id,
          knowledge_item_id=doc_id,
          text=doc["text"],
          metadata={
            "doc_id": doc_id,
            "crop": doc.get("crop", ""),
            "disease": doc.get("disease", ""),
            "source": doc.get("source", ""),
          },
        )
      )

    if not chunks:
      return 0

    try:
      ok = self.vector_store.add_chunks(chunks)
      if ok:
        logger.info("Seeded %d crop KB docs into Chroma.", len(chunks))
        return len(chunks)
    except Exception as exc:
      logger.error("Failed to seed crop KB: %s", exc)

    return 0

  def build_retriever(self, llm: BaseLLMProvider | None = None) -> BaseRetriever | None:
    """Build CoreRetriever (HyDE + embed + search + rerank)."""
    if self.vector_store is None:
      return None

    embedding = getattr(self.vector_store, "embedding_provider", None)
    if embedding is None:
      logger.warning("Crop KB retriever needs an embedding provider.")
      return None

    retriever = CoreRetriever(
      embedding_provider=embedding,
      vector_store=self.vector_store,
      llm_provider=llm,
    )
    self.reranker = CrossEncoderReranker()
    self.retriever = retriever
    return retriever

  def retrieve(self, query: str, crop_type: str, disease_label: str, location: str, top_k: int = 3) -> List[Any]:
    if self.retriever is None:
      return []

    focused = f"{crop_type} {disease_label} nong dan {location} xu ly"

    try:
      chunks = self.retriever.retrieve(query=focused, top_k=max(2 * top_k, 5))
      matches = [
        c for c in chunks
        if crop_type in (c.metadata or {}).get("crop", "").lower()
        or (c.metadata or {}).get("disease", "").lower()
      ]
      ordered = matches if matches else chunks
      return ordered[:top_k]
    except Exception as exc:
      logger.error("Crop KB retrieval failed: %s", exc)
      return []


_crop_kb_instance: CropKnowledgeBase | None = None


def get_crop_kb(embedding: BaseEmbeddingProvider | None = None, llm: BaseLLMProvider | None = None) -> CropKnowledgeBase | None:
  global _crop_kb_instance
  if _crop_kb_instance is None:
    _crop_kb_instance = CropKnowledgeBase(embedding=embedding)
    _crop_kb_instance.seed(llm=llm)
    _crop_kb_instance.build_retriever(llm=llm)
  return _crop_kb_instance
