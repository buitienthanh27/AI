import sys
import os

# Add backend directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from rag.models import Chunk
from rag.embeddings.sentence_transformer import LocalEmbeddingProvider
from rag.vectorstores.chroma_store import ChromaVectorStore

def run_tests():
    print("--- Testing Phase 4: Vector Storage Pipeline ---")
    
    embedder = LocalEmbeddingProvider()
    
    # Ensure local DB folder exists or will be created
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".chroma_db_test")
    vector_store = ChromaVectorStore(embedding_provider=embedder, persist_directory=db_path, collection_name="test_collection")
    print("✓ ChromaVectorStore initialized locally.")
    
    # 1. Create dummy chunks
    chunks = [
        Chunk(id="c1", document_id="d1", knowledge_item_id="ki1", text="Kỹ thuật trồng lúa nước vùng đồng bằng Sông Cửu Long", metadata={"domain": "agriculture"}),
        Chunk(id="c2", document_id="d2", knowledge_item_id="ki2", text="Bệnh cao huyết áp và các phương pháp phòng ngừa", metadata={"domain": "healthcare"}),
    ]
    
    # 2. Add to vector store
    success = vector_store.add_chunks(chunks)
    assert success
    print("✓ Chunks successfully embedded and added to ChromaDB.")
    
    # 3. Query vector store with filter
    query_text = "Cách phòng chống tăng huyết áp"
    query_vector = embedder.embed_query(query_text)
    
    # Query ONLY healthcare domain
    results = vector_store.similarity_search(query_vector, top_k=1, filters={"domain": "healthcare"})
    
    assert len(results) == 1
    assert results[0].id == "c2"
    assert "similarity_distance" in results[0].metadata
    print(f"✓ Similarity search passed! Found matching chunk: '{results[0].text}'")
    print(f"  Distance score: {results[0].metadata['similarity_distance']}")
    
    print("\nAll Phase 4 Vector Storage tests passed!")

if __name__ == "__main__":
    run_tests()
