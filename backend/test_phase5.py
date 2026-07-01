import sys
import os

# Add backend directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from rag.embeddings.sentence_transformer import LocalEmbeddingProvider
from rag.vectorstores.chroma_store import ChromaVectorStore
from rag.retrievers.core_retriever import CoreRetriever
from rag.models import Chunk

def run_tests():
    print("--- Testing Phase 5: Retriever Pipeline ---")
    
    # Initialize dependencies
    embedder = LocalEmbeddingProvider()
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".chroma_db_test")
    vector_store = ChromaVectorStore(embedding_provider=embedder, persist_directory=db_path, collection_name="test_collection")
    
    # Add dummy data
    chunks = [
        Chunk(id="r1", document_id="d1", knowledge_item_id="ki1", text="Sử dụng phân bón hữu cơ cho lúa", metadata={"domain": "agriculture"}),
        Chunk(id="r2", document_id="d2", knowledge_item_id="ki2", text="Chăm sóc sức khỏe người già", metadata={"domain": "healthcare"}),
    ]
    vector_store.add_chunks(chunks)
    
    # 1. Initialize CoreRetriever (Dependency Injection)
    retriever = CoreRetriever(embedding_provider=embedder, vector_store=vector_store)
    print("✓ CoreRetriever initialized successfully with injected dependencies.")
    
    # 2. Test Retrieval
    query = "Cách bón phân cho cây lúa"
    
    results = retriever.retrieve(query=query, top_k=2)
    
    assert len(results) > 0
    # The first result should be the agriculture chunk due to semantic similarity
    assert results[0].id == "r1"
    print(f"✓ Retrieval successful! Top matched chunk: '{results[0].text}'")
    
    print("\nAll Phase 5 Retriever tests passed!")

if __name__ == "__main__":
    run_tests()
