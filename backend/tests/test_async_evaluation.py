import pytest
import time
from unittest.mock import MagicMock
from domain_packs.agriculture.agent import AgricultureAgent
from rag.interfaces.retriever import BaseRetriever
from rag.interfaces.llm import BaseLLMProvider
class DummyDoc:
    def __init__(self, text):
        self.text = text
        self.id = "1"
        self.metadata = {"document_type": "mock"}

class MockRetriever(BaseRetriever):
    def retrieve(self, query, top_k=3, **kwargs): 
        return [DummyDoc(text="mock context")]
    def store_document(self, doc): pass

class MockLLM(BaseLLMProvider):
    def generate(self, prompt, **kwargs): return "mock response"
    async def agenerate(self, prompt, **kwargs): return "mock response"
    def generate_stream(self, prompt, **kwargs): yield "mock response"

def test_async_evaluation_performance():
    """
    TDD Test:
    Ensures that calling evaluate() does not block the main execution.
    We mock the evaluator to sleep for 2 seconds.
    The total time of the ask() method should be less than 1 second.
    """
    agent = AgricultureAgent(retriever=MockRetriever(), llm_provider=MockLLM())
    
    # Mock the evaluate method to simulate a slow LLM judge
    def slow_evaluate(*args, **kwargs):
        time.sleep(2)
        
    agent.evaluator.evaluate = MagicMock(side_effect=slow_evaluate)
    
    start = time.time()
    # Call the agent
    response = agent.ask("test query")
    end = time.time()
    
    duration = end - start
    assert duration < 1.0, f"ask() took {duration}s. It should be async and take < 1s"
    
    # Wait a bit to ensure background thread was actually called
    time.sleep(2.5)
    agent.evaluator.evaluate.assert_called_once()
