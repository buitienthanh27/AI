import pytest

def test_singleton_providers():
    """
    TDD Test: Ensure that get_llm_provider and other core dependencies 
    return the EXACT SAME instance (Singleton) across multiple calls.
    This prevents OOM errors and multiple ChromaDB connections.
    """
    from core.dependencies import get_llm_provider, get_embedding_provider, get_vector_store
    
    llm_1 = get_llm_provider()
    llm_2 = get_llm_provider()
    
    assert llm_1 is llm_2, "get_llm_provider should return a Singleton instance"
    
    emb_1 = get_embedding_provider()
    emb_2 = get_embedding_provider()
    
    assert emb_1 is emb_2, "get_embedding_provider should return a Singleton instance"
    
    vs_1 = get_vector_store()
    vs_2 = get_vector_store()
    
    assert vs_1 is vs_2, "get_vector_store should return a Singleton instance"
