import importlib
import sys
import types

import pytest


def _reload_dependencies():
    sys.modules.pop("core.dependencies", None)
    return importlib.import_module("core.dependencies")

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


def test_dependencies_fallback_without_optional_provider_dependencies(monkeypatch):
    """
    RAG dependencies should import and start without optional provider packages
    or cloud keys. This protects FastAPI startup from RAG import-time crashes.
    """
    for key in [
        "LLM_PROVIDER",
        "DEEPSEEK_API_KEY",
        "OPENAI_API_KEY",
        "GEMINI_API_KEY",
        "EMBEDDING_PROVIDER",
    ]:
        monkeypatch.delenv(key, raising=False)

    dependencies = _reload_dependencies()
    dependencies.get_llm_provider.cache_clear()
    dependencies.get_embedding_provider.cache_clear()
    dependencies.get_vector_store.cache_clear()

    llm = dependencies.get_llm_provider()
    embedding = dependencies.get_embedding_provider()
    vector_store = dependencies.get_vector_store()

    assert llm.__class__.__name__ == "UnavailableLLMProvider"
    assert embedding.__class__.__name__ == "DeterministicEmbeddingProvider"
    assert vector_store.__class__.__name__ == "InMemoryVectorStore"


def test_get_llm_provider_prefers_deepseek_when_configured(monkeypatch):
    """
    The RAG LLM provider should use the DeepSeek OpenAI-compatible endpoint
    when DeepSeek credentials are configured.
    """

    class FakeCompletions:
        def create(self, **kwargs):
            return types.SimpleNamespace(
                choices=[types.SimpleNamespace(message=types.SimpleNamespace(content="ok"))]
            )

    class FakeOpenAI:
        def __init__(self, **kwargs):
            self.kwargs = kwargs
            self.chat = types.SimpleNamespace(completions=FakeCompletions())

    monkeypatch.setitem(sys.modules, "openai", types.SimpleNamespace(OpenAI=FakeOpenAI))
    sys.modules.pop("rag.providers.openai_llm", None)

    monkeypatch.setenv("LLM_PROVIDER", "deepseek")
    monkeypatch.setenv("DEEPSEEK_API_KEY", "deepseek-test-key")
    monkeypatch.setenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
    monkeypatch.setenv("DEEPSEEK_MODEL", "deepseek-test-model")

    dependencies = _reload_dependencies()
    dependencies.get_llm_provider.cache_clear()

    llm = dependencies.get_llm_provider()

    assert llm.__class__.__name__ == "OpenAILLM"
    assert llm.provider_name == "deepseek"
    assert llm.model_name == "deepseek-test-model"
    assert llm.base_url == "https://api.deepseek.com"
    assert llm.client.kwargs["api_key"] == "deepseek-test-key"


def test_rag_app_context_import_is_lazy(monkeypatch):
    """
    Importing rag.app_context should not initialize external providers.
    Providers are resolved lazily through properties when a route needs them.
    """
    for key in ["DEEPSEEK_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY"]:
        monkeypatch.delenv(key, raising=False)

    sys.modules.pop("rag.app_context", None)
    module = importlib.import_module("rag.app_context")

    assert module.app_context.__class__.__name__ == "AppContext"
    assert module.app_context.is_initialized is False


def test_llm_judge_uses_dependency_provider_by_default(monkeypatch):
    """
    LLMJudgeEvaluator should use the shared dependency provider instead of
    instantiating Gemini directly.
    """

    class FakeLLM:
        def generate(self, prompt: str, system_prompt: str = "") -> str:
            return '{"score": 10, "reason": "ok"}'

        def generate_stream(self, prompt: str, system_prompt: str = ""):
            yield self.generate(prompt, system_prompt)

    fake_llm = FakeLLM()

    import core.dependencies as dependencies

    monkeypatch.setattr(dependencies, "get_llm_provider", lambda: fake_llm)
    sys.modules.pop("rag.evaluation.llm_judge", None)

    module = importlib.import_module("rag.evaluation.llm_judge")
    evaluator = module.LLMJudgeEvaluator(registry=object())

    assert evaluator.llm is fake_llm


def test_llm_judge_uses_shared_capability_registry_by_default(monkeypatch):
    class FakeLLM:
        def generate(self, prompt: str, system_prompt: str = "") -> str:
            return '{"score": 10, "reason": "ok"}'

    fake_registry = object()

    import registries.capability_registry as capability_registry

    monkeypatch.setattr(
        capability_registry,
        "get_capability_registry",
        lambda: fake_registry,
    )
    sys.modules.pop("rag.evaluation.llm_judge", None)

    module = importlib.import_module("rag.evaluation.llm_judge")
    evaluator = module.LLMJudgeEvaluator(llm=FakeLLM())

    assert evaluator.registry is fake_registry


def test_llm_judge_prompt_falls_back_when_registry_errors():
    class FakeLLM:
        def generate(self, prompt: str, system_prompt: str = "") -> str:
            return '{"score": 10, "reason": "ok"}'

    class BrokenRegistry:
        def get_capability(self, domain):
            raise RuntimeError("registry unavailable")

    from rag.evaluation.llm_judge import LLMJudgeEvaluator

    evaluator = LLMJudgeEvaluator(llm=FakeLLM(), registry=BrokenRegistry())

    assert evaluator._get_prompt("agriculture", "faithfulness", "fallback") == "fallback"
