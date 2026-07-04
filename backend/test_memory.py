import sys
import os
import time

# Add backend directory to sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from memory.database import get_connection
from memory.session_memory import conversation_store
from memory.entity_memory import MemoryExtractor
from rag.providers.gemini_llm import GeminiLLM

def test_memory_system():
    print("=== Testing Phase 5 Memory System ===")
    
    session_id = "test_session_123"
    tenant_id = "default"
    
    # 1. Test Session Memory
    print("\n1. Testing Session Memory (SQLite)...")
    conversation_store.add_message(session_id, "user", "Nông trại của tôi trồng cà phê và sầu riêng, diện tích 10 hecta")
    conversation_store.add_message(session_id, "assistant", "Thật tuyệt vời. Tôi có thể giúp gì cho nông trại của bạn?")
    
    history = conversation_store.get_history(session_id)
    print(f"Retrieved {len(history)} messages from history:")
    for msg in history:
        print(f"- {msg['role']}: {msg['content']}")
        
    assert len(history) >= 2, "Failed to retrieve history"
    
    # 2. Test Entity Extractor
    print("\n2. Testing Entity Extractor (LLM)...")
    llm = GeminiLLM()
    extractor = MemoryExtractor(llm)
    
    # Simulate background extraction
    user_msg = "Nông trại của tôi trồng cà phê và sầu riêng, diện tích 10 hecta"
    print(f"Extracting facts from: '{user_msg}'...")
    extractor.extract_and_store(session_id, tenant_id, user_msg)
    
    facts = extractor.get_facts(session_id)
    print(f"Retrieved {len(facts)} facts for session {session_id}:")
    for fact in facts:
        print(f"- {fact}")
        
    if len(facts) > 0:
        print("\n✅ Memory system tests PASSED!")
    else:
        print("\n❌ Entity extractor failed to return facts (check LLM or prompts).")

if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    test_memory_system()
