import sys
import os

# Add backend directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from rag.models import Chunk
from rag.pipelines.generator import RAGGenerator

# Create a Dummy LLM for testing without API keys
from rag.interfaces.llm import BaseLLMProvider

class DummyLLM(BaseLLMProvider):
    def generate(self, prompt: str, system_prompt: str = "") -> str:
        print(f"\n[DUMMY LLM] Received System Prompt:\n{system_prompt}")
        print(f"\n[DUMMY LLM] Received User Prompt:\n{prompt}")
        return "Đây là câu trả lời giả lập từ Dummy LLM."

def run_tests():
    print("--- Testing Phase 6: LLM Generation Pipeline ---")
    
    # 1. Initialize Generator with Dummy LLM
    llm = DummyLLM()
    generator = RAGGenerator(llm_provider=llm)
    print("✓ RAGGenerator initialized with DummyLLM.")
    
    # 2. Prepare dummy chunks
    chunks = [
        Chunk(id="r1", document_id="d1", knowledge_item_id="ki1", text="Thời vụ trồng lúa vụ Hè Thu bắt đầu từ tháng 4 đến tháng 5.", metadata={}),
        Chunk(id="r2", document_id="d1", knowledge_item_id="ki1", text="Phân bón NPK được khuyến cáo sử dụng cho lúa vào giai đoạn đẻ nhánh.", metadata={}),
    ]
    
    # 3. Test Context Builder
    context = generator.build_context(chunks)
    assert "Thời vụ trồng lúa" in context
    assert "Phân bón NPK" in context
    print("✓ Context Builder successfully combined chunks.")
    
    # 4. Test Generation
    query = "Lúa vụ Hè Thu nên trồng vào tháng mấy và bón phân gì?"
    answer = generator.generate_answer(query, chunks)
    
    assert answer == "Đây là câu trả lời giả lập từ Dummy LLM."
    print("✓ Generator Pipeline successfully built prompt and called LLM.")
    
    print("\nAll Phase 6 Generation tests passed!")

if __name__ == "__main__":
    run_tests()
