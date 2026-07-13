import logging
import os
from functools import lru_cache

logger = logging.getLogger(__name__)

_PLACEHOLDER_VALUES = {
    "",
    "your_api_key_here",
    "your_deepseek_api_key_here",
    "your_gemini_api_key_here",
    "your_openai_api_key_here",
    "dummy-key",
}


def _configured(value: str | None) -> bool:
    if value is None:
        return False
    normalized = value.strip()
    if normalized.lower() in _PLACEHOLDER_VALUES:
        return False
    return not normalized.lower().startswith("your_")


def _provider_order(preferred: str, fallback_order: list[str]) -> list[str]:
    ordered = [preferred]
    for provider in fallback_order:
        if provider not in ordered:
            ordered.append(provider)
    return ordered


@lru_cache()
def get_llm_provider():
    """
    Return a singleton LLM provider.
    DeepSeek is preferred when configured, with Gemini/OpenAI fallback.
    """
    preferred = os.getenv("LLM_PROVIDER", "deepseek").strip().lower()
    providers = _provider_order(preferred, ["deepseek", "gemini", "openai"])
    errors: list[str] = []

    for provider in providers:
        if provider == "deepseek":
            api_key = os.getenv("DEEPSEEK_API_KEY")
            if not _configured(api_key):
                errors.append("DeepSeek API key is not configured.")
                continue
            try:
                from rag.providers.openai_llm import OpenAILLM

                return OpenAILLM(
                    model_name=os.getenv("DEEPSEEK_MODEL", "deepseek-chat"),
                    api_key=api_key,
                    base_url=os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
                    provider_name="deepseek",
                )
            except Exception as exc:
                logger.warning("DeepSeek provider unavailable: %s", exc)
                errors.append(f"DeepSeek unavailable: {exc}")

        if provider == "gemini":
            api_key = os.getenv("GEMINI_API_KEY")
            if not _configured(api_key):
                errors.append("Gemini API key is not configured.")
                continue
            try:
                from rag.providers.gemini_llm import GeminiLLM

                return GeminiLLM(api_key=api_key)
            except Exception as exc:
                logger.warning("Gemini provider unavailable: %s", exc)
                errors.append(f"Gemini unavailable: {exc}")

        if provider == "openai":
            api_key = os.getenv("OPENAI_API_KEY")
            if not _configured(api_key):
                errors.append("OpenAI API key is not configured.")
                continue
            try:
                from rag.providers.openai_llm import OpenAILLM

                return OpenAILLM(
                    model_name=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                    api_key=api_key,
                    base_url=os.getenv("OPENAI_BASE_URL"),
                    provider_name="openai",
                )
            except Exception as exc:
                logger.warning("OpenAI provider unavailable: %s", exc)
                errors.append(f"OpenAI unavailable: {exc}")

    from rag.providers.unavailable_llm import UnavailableLLMProvider

    return UnavailableLLMProvider("; ".join(errors))


@lru_cache()
def get_embedding_provider():
    """Return a singleton embedding provider with a deterministic fallback."""
    preferred = os.getenv("EMBEDDING_PROVIDER", "gemini").strip().lower()
    fallback_order = ["gemini", "deterministic"]
    if preferred == "local":
        fallback_order = ["local", "gemini", "deterministic"]
    providers = _provider_order(preferred, fallback_order)

    for provider in providers:
        if provider == "gemini":
            api_key = os.getenv("GEMINI_API_KEY")
            if not _configured(api_key):
                continue
            try:
                from rag.providers.gemini_embedding import GeminiEmbeddingProvider

                return GeminiEmbeddingProvider(api_key=api_key)
            except Exception as exc:
                logger.warning("Gemini embedding provider unavailable: %s", exc)

        if provider == "local":
            try:
                from rag.embeddings.sentence_transformer import LocalEmbeddingProvider

                return LocalEmbeddingProvider()
            except Exception as exc:
                logger.warning("Local embedding provider unavailable: %s", exc)

        if provider == "deterministic":
            from rag.embeddings.deterministic import DeterministicEmbeddingProvider

            return DeterministicEmbeddingProvider()

    from rag.embeddings.deterministic import DeterministicEmbeddingProvider

    return DeterministicEmbeddingProvider()


@lru_cache()
def get_vector_store():
    """Return a singleton vector store, falling back to in-memory storage."""
    embedding_provider = get_embedding_provider()
    persist_dir = os.getenv(
        "RAG_CHROMA_DIR",
        os.path.join(os.path.dirname(os.path.dirname(__file__)), ".chroma_db"),
    )
    collection_name = os.getenv("RAG_CHROMA_COLLECTION", "rag_core")

    try:
        from rag.vectorstores.chroma_store import ChromaVectorStore

        return ChromaVectorStore(
            embedding_provider=embedding_provider,
            persist_directory=persist_dir,
            collection_name=collection_name,
        )
    except Exception as exc:
        logger.warning("Chroma vector store unavailable, using in-memory fallback: %s", exc)
        from rag.vectorstores.in_memory_store import InMemoryVectorStore

        return InMemoryVectorStore(embedding_provider=embedding_provider)


@lru_cache()
def get_retriever():
    """Return a singleton CoreRetriever."""
    from rag.retrievers.core_retriever import CoreRetriever

    embedding_provider = get_embedding_provider()
    vector_store = get_vector_store()
    return CoreRetriever(embedding_provider=embedding_provider, vector_store=vector_store)
