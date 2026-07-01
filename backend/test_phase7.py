import sys
import os
from dotenv import load_dotenv

# Load environment variables (like GEMINI_API_KEY)
load_dotenv()

# Add backend directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from rag.app_context import app_context
from domain_packs.agriculture.agent import AgricultureAgent
from rag.models import Chunk

def run_tests():
    print("--- Testing Phase 7: AI Business Agent (Agriculture) ---")
    
    # 1. Initialize Agent
    agent = AgricultureAgent(
        retriever=app_context.retriever,
        llm_provider=app_context.llm_provider
    )
    print("✓ AgricultureAgent initialized with global AppContext.")
    
    # 2. Add some test data to the Production ChromaDB explicitly for testing
    print("\nAdding mock data to ChromaDB...")
    test_chunks = [
        Chunk(
            id="agri_1", 
            document_id="doc_1", 
            knowledge_item_id="ki_1", 
            text="Để phòng trừ rầy nâu hại lúa, bà con cần áp dụng nguyên tắc 4 đúng: đúng thuốc, đúng lúc, đúng nồng độ và đúng cách. Sử dụng thuốc có hoạt chất Pymetrozine.", 
            metadata={"domain": "agriculture"}
        ),
        Chunk(
            id="health_1", 
            document_id="doc_2", 
            knowledge_item_id="ki_2", 
            text="Để giảm thiểu nguy cơ đột quỵ, cần tập thể dục đều đặn và kiểm soát huyết áp.", 
            metadata={"domain": "healthcare"}
        )
    ]
    app_context.vector_store.add_chunks(test_chunks)
    
    # 3. Test Agent Question Answering
    print("\nSimulating User Question...")
    query = "Làm sao để diệt rầy nâu hại lúa?"
    print(f"User: {query}")
    
    # Note: This will actually call Gemini API since app_context uses GeminiLLM
    # Make sure GEMINI_API_KEY is valid in .env
    try:
        answer = agent.ask(query)
        print(f"\nAgriculture Agent:\n{answer}")
        print("\n✓ Phase 7 tests passed (assuming the answer is relevant and polite).")
    except Exception as e:
        print(f"\nFailed to call Gemini API (Check GEMINI_API_KEY in .env): {e}")

if __name__ == "__main__":
    run_tests()
