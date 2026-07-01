import sys
import os

# Add backend directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from rag.models import Document
from rag.chunkers.langchain_chunker import LangchainChunker
from rag.embeddings.sentence_transformer import LocalEmbeddingProvider

def run_tests():
    print("--- Testing Phase 3: Chunking & Embedding ---")
    
    # 1. Test Chunker
    print("\n1. Testing LangchainChunker...")
    long_text = "Câu này là câu số một. " * 50  # Simulate long text
    doc = Document(id="doc-1", knowledge_item_id="ki-1", text_content=long_text)
    
    chunker = LangchainChunker(chunk_size=100, chunk_overlap=20)
    chunks = chunker.split([doc])
    
    print(f"Original text length: {len(long_text)} chars")
    print(f"Generated chunks: {len(chunks)}")
    assert len(chunks) > 1
    assert chunks[0].document_id == "doc-1"
    assert chunks[0].knowledge_item_id == "ki-1"
    print("✓ Chunker split text correctly and retained metadata.")

    # 2. Test Embedding
    print("\n2. Testing LocalEmbeddingProvider (Vietnamese SBERT)...")
    embedder = LocalEmbeddingProvider()
    
    query_vector = embedder.embed_query("Tìm kiếm thông tin")
    print(f"Query vector generated with {len(query_vector)} dimensions.")
    assert isinstance(query_vector, list)
    assert isinstance(query_vector[0], float)
    
    docs_vectors = embedder.embed_documents(["Đoạn văn một", "Đoạn văn hai"])
    print(f"Embedded {len(docs_vectors)} documents.")
    assert len(docs_vectors) == 2
    
    # Test Singleton
    embedder2 = LocalEmbeddingProvider()
    assert embedder.embedding_engine is embedder2.embedding_engine
    print("✓ Embedding Provider Singleton caching verified.")
    
    print("\nAll Phase 3 chunking and embedding tests passed!")

if __name__ == "__main__":
    run_tests()
