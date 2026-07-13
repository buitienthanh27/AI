# RAG DeepSeek Provider Hardening

> **Cap nhat lan cuoi:** 2026-07-08
> **Nguoi thuc hien:** Codex
> **Trang thai:** Review

## 1. Tong Quan

### Muc Dich
Feature nay harden module RAG de backend uu tien DeepSeek cho LLM, khong crash khi import neu optional SDK/key bi thieu, va van co degraded mode de API route khoi dong duoc.

### Pham Vi
- Chon LLM provider qua `LLM_PROVIDER`, mac dinh `deepseek`.
- Dung DeepSeek qua OpenAI-compatible client voi `DEEPSEEK_API_KEY`, `DEEPSEEK_BASE_URL`, `DEEPSEEK_MODEL`.
- Lazy resolve providers trong `rag.app_context` va `core.dependencies`.
- Fallback an toan cho LLM, embedding, vector store, reranker, anomaly validation khi dependency nang bi thieu.
- Sua RAG ingest context de co `vector_store`.

### Khong Lam
- Khong goi API DeepSeek trong test tu dong.
- Khong thay doi retrieval ranking logic chinh.
- Khong cai Torch/ChromaDB bat buoc cho moi moi truong.

---

## 2. Business Rules

| STT | Quy tac | Mo ta | Vi du |
|-----|---------|-------|-------|
| BR-01 | DeepSeek first | Neu `DEEPSEEK_API_KEY` hop le, RAG LLM provider phai la DeepSeek. | `LLM_PROVIDER=deepseek` + key hop le -> `OpenAILLM(provider_name="deepseek")` |
| BR-02 | Gemini fallback | Gemini chi la fallback LLM hoac embedding provider khi duoc cau hinh. | Thieu DeepSeek key nhung co Gemini key -> Gemini LLM co the duoc dung. |
| BR-03 | Import safe | Import `rag.app_context` va `core.dependencies` khong duoc khoi tao SDK nang ngay lap tuc. | Thieu `requests` khong lam import dependencies fail. |
| BR-04 | Degraded startup | Thieu ChromaDB hoac embedding cloud SDK thi backend van co fallback deterministic/in-memory. | Local test dung `InMemoryVectorStore`. |
| BR-05 | Optional Torch | Validation anomaly tool khong duoc lam crash workflow khi `torch` chua cai. | `/api/v1/workflow/node-types` van tra 200. |

---

## 3. Flow Xu Ly

```text
Route/API can provider
    ↓
core.dependencies.get_llm_provider()
    ↓
Check LLM_PROVIDER and configured keys
    ↓
DeepSeek OpenAI-compatible provider
    ↓
Fallback Gemini/OpenAI/UnavailableLLMProvider
```

```text
RAG ingest
    ↓
get_rag_context()
    ↓
get_vector_store()
    ↓
ChromaVectorStore if available
    ↓
InMemoryVectorStore fallback
    ↓
add_chunks()
```

---

## 4. Cau Truc Code

| File | Vai tro | Ghi chu |
|------|---------|---------|
| `backend/core/dependencies.py` | Provider factory | Chon DeepSeek, Gemini, OpenAI, embedding, vector store. |
| `backend/rag/app_context.py` | Lazy facade | Import-safe AppContext, resolve provider khi property duoc truy cap. |
| `backend/rag/providers/openai_llm.py` | OpenAI-compatible LLM | Dung cho DeepSeek/OpenAI/local gateway. |
| `backend/rag/providers/unavailable_llm.py` | Safe fallback LLM | Tra message ro rang khi khong co provider. |
| `backend/rag/embeddings/deterministic.py` | Embedding fallback | Deterministic vector cho test/degraded mode. |
| `backend/rag/vectorstores/in_memory_store.py` | Vector store fallback | Chay RAG ingest/retrieve local khi chua co ChromaDB. |
| `backend/api/v1/rag.py` | RAG API | `get_rag_context()` tra them `vector_store`. |
| `backend/rag/evaluation/llm_judge.py` | Evaluator | Dung shared `get_llm_provider()` thay vi tao Gemini truc tiep. |
| `backend/validation/tools/anomaly.py` | Validation tool | Torch optional fallback. |

---

## 5. Cau Hinh

| Parameter | Gia tri goi y | Mo ta |
|-----------|---------------|-------|
| `LLM_PROVIDER` | `deepseek` | Provider uu tien cho RAG LLM. |
| `DEEPSEEK_API_KEY` | secret | Key DeepSeek, khong commit. |
| `DEEPSEEK_BASE_URL` | `https://api.deepseek.com` | OpenAI-compatible base URL. |
| `DEEPSEEK_MODEL` | `deepseek-v4-pro` | Model hien tai theo DeepSeek API docs. |
| `EMBEDDING_PROVIDER` | `gemini` | Embedding provider uu tien. |
| `RAG_CHROMA_DIR` | `.chroma_db` | Chroma persistence directory. |
| `RAG_CHROMA_COLLECTION` | `rag_core` | Chroma collection name. |

---

## 6. Validation & Error Handling

| Case | Xu ly |
|------|-------|
| Thieu DeepSeek key | Thu fallback Gemini/OpenAI, sau do `UnavailableLLMProvider`. |
| Thieu `openai` package | Provider factory log warning va fallback, app khong crash. |
| Thieu Gemini/requests | Embedding factory fallback deterministic neu khong cau hinh duoc. |
| Thieu ChromaDB | Dung `InMemoryVectorStore`. |
| Thieu Torch | `AnomalyTool` tra ket qua non-anomaly voi message disabled. |

---

## 7. Test Cases

| Test Case | Expected | Status |
|-----------|----------|--------|
| `test_dependencies_fallback_without_optional_provider_dependencies` | Import/factory khong crash khi thieu key | Pass |
| `test_get_llm_provider_prefers_deepseek_when_configured` | Provider la `OpenAILLM`, `provider_name=deepseek` | Pass |
| `test_rag_app_context_import_is_lazy` | Import `rag.app_context` khong init provider | Pass |
| `test_llm_judge_uses_dependency_provider_by_default` | Evaluator dung provider chung | Pass |
| `test_validation_platform_*` | Validation platform import/chay khi thieu Torch | Pass |
| TestClient `/api/v1/rag/status` | HTTP 200 | Pass |
| TestClient `/api/v1/rag/ingest` deterministic | HTTP 200, co `document_id` va `chunks_count` | Pass |
| TestClient `/api/v1/workflow/node-types` | HTTP 200 | Pass |

---

## 8. Notes & TODOs

### Luu Y
- Test automation khong goi API DeepSeek that de tranh ton chi phi va phu thuoc network.
- `deepseek-v4-pro` duoc giu theo cau hinh local hien tai va DeepSeek API docs ngay 2026-07-08.
- ChromaDB va sentence-transformers van nen cai trong production neu can retrieval persistent/semantic day du.

### TODOs
- [ ] Them health endpoint chi tiet cho tung provider: LLM, embedding, vector store.
- [ ] Them circuit breaker co state cho loi LLM lien tiep.
- [ ] Them cache layer cho RAG queries lap lai.
- [ ] Them hybrid retrieval BM25 + dense cho legal/compliance docs.
