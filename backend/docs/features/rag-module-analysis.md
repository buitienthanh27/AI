# Module RAG — Phân Tích Kiến Trúc Chi Tiết

> **Ngày:** 2026-07-07
> **Module:** `rag/` (D:\AI\backend\rag\)
> **Phân tích bởi:** Claude Code — Senior Software Architect
> **Dựa trên:** Đọc toàn bộ 38 file .py trong module

---

## 1. Cấu trúc thư mục và files

### 1.1 Sơ đồ thư mục

```
rag/
├── __init__.py                  (~5 lines)  — Entry point: load env, export AppContext singleton
├── app_context.py               (~54 lines) — DI Container: Singleton khởi tạo tất cả providers
├── models.py                    (~55 lines) — Data models: SourceType, KnowledgeItem, Document, Chunk
│
├── interfaces/                  (6 files, ~130 lines) — Abstract contracts (Strategy pattern)
│   ├── __init__.py
│   ├── chunker.py               BaseChunker      — split(docs) → List[Chunk]
│   ├── embedding.py             BaseEmbeddingProvider — embed_query(), embed_documents()
│   ├── llm.py                   BaseLLMProvider  — generate(), generate_stream()
│   ├── retriever.py             BaseRetriever    — retrieve(query, top_k, filters) → List[Chunk]
│   ├── vectorstore.py           BaseVectorStore  — add_chunks(), similarity_search()
│   └── parser.py + domain_agent.py    BaseParser, BaseDomainAgent
│
├── providers/                   (3 files, ~260 lines) — Concrete implementations
│   ├── __init__.py
│   ├── gemini_llm.py            GeminiLLM        — Primary LLM, retry + telemetry
│   ├── gemini_embedding.py      GeminiEmbeddingProvider — Via raw HTTP (NOT SDK)
│   └── openai_llm.py            OpenAILLM        — Alternative, supports local LLMs
│
├── embeddings/
│   ├── __init__.py
│   └── sentence_transformer.py  LocalEmbeddingProvider — Vietnamese SBERT fallback (Singleton)
│
├── vectorstores/
│   ├── __init__.py
│   └── chroma_store.py          ChromaVectorStore — ChromaDB persistence, cosine/HNSW
│
├── retrievers/
│   ├── __init__.py
│   ├── core_retriever.py        CoreRetriever    — Orchestrator: HyDE → Embed → Search → Rerank
│   └── reranker.py               CrossEncoderReranker — Bi-encoder precision rerank
│
├── chunkers/
│   ├── __init__.py
│   └── langchain_chunker.py     LangchainChunker — RecursiveCharacterTextSplitter wrapper
│
├── parsers/
│   ├── __init__.py
│   ├── pdf_parser.py             PDFParser        — PyMuPDF page-by-page extractor
│   └── image_parser.py           ImageParser      — TrOCR OCR parser (Singleton)
│
├── ingestion/
│   ├── __init__.py
│   └── detector.py               FileDetector     — Factory/Router: ext → SourceType → Parser
│
├── pipelines/
│   ├── __init__.py
│   └── generator.py              RAGGenerator     — build_context() → build_prompt() → generate_answer()
│
├── agentic/                      — LangGraph cyclic state machine
│   ├── __init__.py
│   ├── state.py                  AgentState (TypedDict) — 14 fields
│   ├── nodes.py                  AgenticNodes      — 5 nodes: planner, retrieve, reflect, rewrite, generate
│   └── graph.py                  create_agentic_graph() — StateGraph topology
│
├── evaluation/
│   ├── __init__.py
│   └── llm_judge.py              LLMJudgeEvaluator — Faithfulness + Relevance, Jinja2 templates
│
├── utils/                        (8 files, ~280 lines)
│   ├── __init__.py
│   ├── cleaning.py               clean_text()      — NFC normalize, whitespace collapse
│   ├── text_splitter.py          split_text_into_chunks() — Standalone with LangChain fallback
│   ├── pdf_parser.py             PDFParser (bytes) — In-memory PDF parsing
│   ├── docx_parser.py             DocxParser        — Pure XML, no python-docx dep
│   ├── excel_parser.py           ExcelParser       — openpyxl-based
│   ├── rate_limiter.py           SimpleRateLimitMiddleware — In-memory, 15 req/min
│   ├── rule_engine.py            RuleEngine        — Keyword block + domain disclaimer injector
│   └── audit_logger.py           AuditLogger       — Singleton, logs to TelemetryDB
│
├── cache/                        (EMPTY — __init__.py only)
├── context/                      (EMPTY — __init__.py only)
├── metadata/                     (EMPTY — __init__.py only)
├── rerankers/                    (EMPTY — __init__.py only; reranker lives in retrievers/)
└── evaluators/                   (EMPTY — __init__.py only; evaluator lives in evaluation/)
```

### 1.2 Thống kê

| Metric | Giá trị |
|--------|---------|
| Tổng file .py | 38 (bao gồm 14 `__init__.py` trống) |
| File có logic thực tế | 24 |
| Class chính | 18 (12 concrete + 6 abstract) |
| Interface/ABC | 6 |
| Tổng dòng code (ước) | ~1,800 dòng |
| Entry point | `rag/__init__.py` → `AppContext` |
| Folder rỗng (chưa dùng) | 5: `cache/`, `context/`, `metadata/`, `rerankers/`, `evaluators/` |

### 1.3 Entry point và DI

- **Entry point:** `rag/__init__.py` — load `.env` rồi tạo `AppContext()` singleton ngay tại module import time
- **DI Container:** `AppContext` quản lý 4 services: `embedding_provider`, `vector_store`, `retriever`, `llm_provider`
- **⚠️ Vấn đề:** `AppContext()` được tạo ở line 53 (module level) — nếu Gemini API key thiếu → import crash toàn module

---

## 2. Design patterns đang dùng

### 2.1 Patterns tìm thấy

| Pattern | Vị trí | Mức độ đúng chuẩn |
|---------|--------|--------------------|
| **Strategy** | Tất cả interfaces: `BaseParser`, `BaseChunker`, `BaseEmbeddingProvider`, `BaseVectorStore`, `BaseRetriever`, `BaseLLMProvider` | ✅ Đúng — swap implementation tại DI level |
| **Singleton** | `AppContext`, `SentenceTransformerSingleton`, `TrOCRSingleton` | ⚠️ Partial — `AppContext` dùng `__new__` nhưng không thread-safe |
| **Factory/Router** | `FileDetector` — maps extension → SourceType → Parser | ✅ Đúng — lazy instantiation + caching |
| **State Machine** | LangGraph `create_agentic_graph()` — planner → retrieve → reflect → rewrite → generate | ✅ Đúng — cyclic graph với max 2 loops |
| **Pipeline** | `CoreRetriever.retrieve()` — HyDE → Embed → Search → Rerank; `RAGGenerator` — context → prompt → answer | ✅ Đúng — chain of responsibility |
| **Dependency Injection** | `AppContext` làm DI container thủ công (không dùng framework) | ⚠️ Basic — chỉ inject 4 services, hardcoded |
| **Template Method** | `BaseParser.parse()`, `BaseChunker.split()` — abstract method + concrete subclasses | ✅ Đúng |
| **Graceful Degradation** | CrossEncoder fallback, HyDE fallback, parser import fallback | ✅ Đúng — tất cả đều có try/except + fallback |

### 2.2 Pattern nào đang dùng sai hoặc có thể improve

| Issue | Pattern | Chi tiết |
|-------|---------|----------|
| **Eager initialization** | Singleton | `AppContext.__new__` gọi `_initialize()` ngay → nếu Gemini API fail → import crash toàn app. Nên dùng lazy init hoặc circuit breaker |
| **Missing composite** | Pipeline | Không có `RAGPipeline` class tổng hợp `IngestPipeline` + `RetrievePipeline`. Hiện `CoreRetriever` và `FileDetector` chỉ là 2 thành phần rời rạc |
| **Inconsistent singleton** | Singleton | `SentenceTransformerSingleton` dùng module-level `_instance = None` + `get_instance()`, trong khi `AppContext` dùng `__new__`. Nên thống nhất |
| **DI thủ công vs framework** | DI | `AppContext` là DI thủ công — không có lifecycle management, không có scoped transient, không có interface binding. Với scale lớn nên chuyển `dependency-injector` hoặc `dishka` |

---

## 3. Data flow nội bộ

### 3.1 Ingestion Pipeline (Write Path)

```
Raw File (PDF/DOCX/XLSX/Image/CSV)
  │
  ▼
[FileDetector] — detect extension → SourceType → get_parser()
  │
  ▼
[Parser] — BaseParser.parse() → List[Document] (1 Document per page/sheet)
  │   ├── PDFParser: PyMuPDF, clean_text(), skip empty pages
  │   ├── ImageParser: TrOCR, singleton model
  │   ├── DocxParser: pure XML via zipfile
  │   └── ExcelParser: openpyxl, pipe-separated output
  │
  ▼
[LangchainChunker] — RecursiveCharacterTextSplitter
  │   chunk_size=1000, overlap=200
  │   separators: ["\n\n", "\n", ".", " ", ""]
  │
  ▼
[ChromaVectorStore.add_chunks()]
  │   ├── Check: chunk.embedding đã có?
  │   ├── Nếu chưa → embedding_provider.embed_documents(texts) [BATCH]
  │   ├── Inject metadata: knowledge_item_id, document_id, chunk_index
  │   └── collection.add(ids, embeddings, metadatas, documents)
  │
  ▼
ChromaDB Persistence (.chroma_db_prod/)
```

**Data lineage:** `KnowledgeItem (1) → Document (N pages) → Chunk (N chunks per doc)`

### 3.2 Retrieval Pipeline (Read Path)

```
User Query
  │
  ▼
[CoreRetriever.retrieve(query, top_k, filters)]
  │
  ├── [HyDE] — LLM.generate() → hypothetical_doc → search_query
  │   └── Fallback: nếu LLM fail → dùng query gốc
  │
  ├── [Embed] — embedding_provider.embed_query(search_query)
  │
  ├── [Vector Search] — ChromaDB similarity_search(top_k * 2, filters)
  │   └── filters: {"tenant_id": "..."}
  │
  ├── [Rerank] — CrossEncoderReranker.rerank(query, chunks, top_k)
  │   └── Fallback: nếu model fail → trả về top_k đầu tiên
  │
  ▼
List[Chunk] — top_k chunks đã rerank (có rerank_score trong metadata)
```

### 3.3 Agentic RAG Pipeline (LangGraph State Machine)

```
User Query
  │
  ▼
[planner_node] — LLM classify: needs_retrieval? (small talk vs expert question)
  │
  ├── needs_retrieval = false → [generate_node] → friendly chit-chat answer → END
  │
  └── needs_retrieval = true
      │
      ▼
      [retrieve_node] — CoreRetriever.retrieve() + tenant filter
      │
      ▼
      [reflect_node] — LLM judge: docs có relevant không?
      │
      ├── is_relevant = true → [generate_node] → answer with citations → END
      │
      └── is_relevant = false + loop_count < 2
          │
          ▼
          [rewrite_node] — LLM rewrite query dựa trên reflection_feedback
          │   loop_count += 1
          │
          └── → back to [retrieve_node] (loop, max 2 iterations)
```

**Max iterations:** 2 (prevent infinite loop)

### 3.4 Generation Pipeline (Basic)

```
List[Chunk] + Query
  │
  ▼
[RAGGenerator]
  ├── build_context(chunks) → "[Tài liệu 1]: text\n\n[Tài liệu 2]: text..."
  ├── build_prompt(query, context) → full prompt with anti-hallucination instruction
  └── generate_answer() → llm_provider.generate(prompt, system_prompt)
  │
  ▼
Answer string (có citations [Tài liệu X])
```

### 3.5 Dependencies với module khác

| Module | Từ module RAG | Loại |
|--------|---------------|------|
| `observability/` | `TelemetryDB`, `get_trace_id()`, `context` | Import direct trong `gemini_llm.py`, `audit_logger.py` |
| `memory/` | `get_connection()` (SQLite) | Import trong `evaluation/llm_judge.py` |
| `registries/` | `CapabilityRegistry` | Import trong `evaluation/llm_judge.py` |
| `domain_packs/` | File system scan: `domain_packs/*/agent.py`, `prompts/evaluator/*.md` | File system access trong `llm_judge.py` |
| API layer (`api/`) | FastAPI routes consume `app_context` | Indirect — routes import `rag.app_context` |

---

## 4. Kỹ thuật đặc thù của module

### 4.1 RAG Techniques

| Technique | Implementation | Chi tiết |
|-----------|---------------|----------|
| **HyDE (Hypothetical Document Embeddings)** | `CoreRetriever.retrieve()` line 53-69 | LLM tạo hypothetical answer → dùng đó làm search query thay vì query gốc. Prompt tiếng Việt: "viết đoạn văn ngắn trả lời câu hỏi..." |
| **CrossEncoder Reranking** | `CrossEncoderReranker` | `cross-encoder/ms-marco-MiniLM-L-6-v2`. Rerank top `max(10, top_k*2)` candidates → top_k. Score lưu vào `chunk.metadata["rerank_score"]` |
| **Chunking Strategy** | `LangchainChunker` | `RecursiveCharacterTextSplitter`, chunk_size=1000, overlap=200. Separators: `["\n\n", "\n", ".", " ", ""]` |
| **Vietnamese Text Cleaning** | `cleaning.py` | NFC Unicode normalize, remove non-printable chars, compress whitespace — critical cho tiếng Việt |
| **Retrieval Mode** | Dense vector only (ChromDB cosine) | KHÔNG có BM25/sparse hybrid — đây là gap đáng kể cho legal text |
| **Metadata Filtering** | ChromaDB `where` clause | `tenant_id`, `domain_id` filtering tại query time |
| **Dual-Parser Hierarchy** | `parsers/` vs `utils/` | `parsers/` nhận `file_path`, `utils/` nhận `bytes` — **overlap tiềm ẩn** |

### 4.2 Workflow (LangGraph)

| Component | Chi tiết |
|-----------|----------|
| **Graph topology** | planner → (conditional) → retrieve OR generate; retrieve → reflect → (conditional) → generate OR rewrite; rewrite → retrieve (loop) |
| **State** | `AgentState(TypedDict)` — 14 fields: session_id, original_question, current_query, documents, needs_retrieval, is_relevant, reflection_feedback, loop_count, answer, citations, tenant_id, system_prompt, prompt_version |
| **HITL mechanism** | KHÔNG có interrupt/resume — graph chạy tự động hoàn toàn. `interrupt_before` chưa được sử dụng |
| **Checkpoint persistence** | MemorySaver (in-memory) — **mất state khi restart**. SqliteSaver có import nhưng không dùng |

### 4.3 Validation

| Component | Chi tiết |
|-----------|----------|
| **Rule Engine** | `RuleEngine` — Pre-process: block queries by keyword; Post-process: inject domain disclaimers |
| **Concurrent execution** | KHÔNG có — tất cả async trừ `time.sleep()` trong GeminiLLM retry |
| **Evaluator types** | `LLMJudgeEvaluator` — Faithfulness + Answer Relevance, Jinja2 template, domain-specific prompt từ `domain_packs/` |

### 4.4 Domain Packs

| Component | Chi tiết |
|-----------|----------|
| **Plugin discovery** | KHÔNG có auto-registration trong module RAG. `domain_packs/` được truy cập trực tiếp qua file system path bởi `llm_judge.py` |
| **Schema-driven config** | Mỗi pack có: `agent.py`, `workflows/`, `prompts/`, `rules/`, UI config |
| **Domain registry** | `CapabilityRegistry` (ngoài module RAG) — `llm_judge.py` import trực tiếp |

### 4.5 Memory

| Component | Chi tiết |
|-----------|----------|
| **SQLite schema** | `data/memory.db` — bảng: `messages`, `entities`, `evaluations`. `evaluations` được dùng bởi `llm_judge.py` |
| **Threading model** | `AuditLogger` chạy fire-and-forget (background thread). KHÔNG có async lock/queue |
| **Fact extraction** | `AgenticNodes.planner_node` đọc `facts` từ state — nhưng không thấy code extract facts từ messages |

### 4.6 Observability

| Component | Chi tiết |
|-----------|----------|
| **Trace propagation** | `contextvars.ContextVar` cho `trace_id` — `get_trace_id()` dùng trong `GeminiLLM` |
| **Span naming** | `LLM_Generation`, `LLM_Generation_Stream` trong `TelemetryDB.log_span()` |
| **Cost tracking** | Gemini pricing: input $0.075/M tokens, output $0.30/M tokens — logged mỗi LLM call |
| **TelemetryDB** | SQLite `data/telemetry.db` — WAL mode, bảng: `traces`, `spans`, `events` |

---

## 5. Điểm mạnh và điểm yếu

### 5.1 Điểm mạnh

| # | Điểm mạnh | Evidence |
|---|-----------|----------|
| 1 | **Interface segregation clean** — 6 ABC rõ ràng, mỗi interface 1 responsibility | `interfaces/*.py` — mỗi file 1 interface, method count minimal |
| 2 | **Graceful degradation xuyên suốt** — tất cả heavy dependencies đều có fallback | CrossEncoder, HyDE, ChromaDB, SentenceTransformer — tất cả có `try/except` + fallback behavior |
| 3 | **Telemetry tích hợp sẵn** — mọi LLM call đều log latency + tokens + cost | `gemini_llm.py` lines 70-91 — log span ngay sau mỗi response |
| 4 | **Dual retrieval path** — basic (CoreRetriever) + agentic (LangGraph) cho use case khác nhau | `pipelines/generator.py` (simple) vs `agentic/graph.py` (cyclic with reflection) |
| 5 | **Vietnamese-first** — text cleaning, Vietnamese SBERT, tiếng Việt prompts | `cleaning.py` NFC normalize, `sentence_transformer.py` keepitreal/vietnamese-sbert |
| 6 | **Anti-hallucination prompt** — system prompt yêu cầu LLM trả lời dựa trên context, không bịa | `generator.py` + `nodes.py` generate_node — "nếu không biết, hãy nói rõ" |
| 7 | **FileDetector lazy loading** — parsers chỉ instantiate khi cần, cached theo type | `detector.py` — `_parsers` dict, classmethod factory |
| 8 | **Jinja2 template cho evaluator** — domain-specific prompt templates load từ file, có fallback | `llm_judge.py` _get_prompt() — `domain_packs/*/prompts/evaluator/*.md` |

### 5.2 Điểm yếu

| # | Điểm yếu | Risk | Chi tiết |
|---|---------|------|----------|
| 1 | **AppContext eager init crash** | 🔴 High — import toàn module fail nếu Gemini API key thiếu | `rag/__init__.py` line 53: `app_context = AppContext()` chạy ngay tại import time. Nếu `GEMINI_API_KEY` không có → `GeminiEmbeddingProvider()` crash |
| 2 | **2 parser hierarchies trùng overlap** | 🟠 Medium — developer confusion | `rag/parsers/` nhận `file_path`, `rag/utils/` nhận `bytes`. Cùng capability (PDF, DOCX, XLSX) nhưng signature khác nhau |
| 3 | **GeminiEmbeddingProvider sequential embed** | 🟠 Medium — performance | `gemini_embedding.py` embed_documents() loop từng text, không gửi batch. `ChromaVectorStore.add_chunks()` đã gọi batch nhưng provider chỉ xử lý 1-by-1 |
| 4 | **MemorySaver mất state on restart** | 🟠 Medium — HITL fail | LangGraph compile với `MemorySaver` — mọi execution state mất khi process restart. `SqliteSaver` có import nhưng không active |
| 5 | **KHÔNG có caching layer** | 🟠 Medium — cost waste | `rag/cache/` folder empty. Common agricultural queries (EUDR definition, cutoff date) → trả về cùng context → tốn API call |
| 6 | **Rate limiter in-memory** | 🟠 Medium — không scale | `SimpleRateLimitMiddleware` dùng `defaultdict(list)` — multi-worker/container → mỗi worker có state riêng |
| 7 | **LLMJudgeEvaluator tight coupling** | 🟡 Low — hidden dependency | Import `registries.capability_registry`, `memory.database`, `observability.*` — khó test unit, khó mock |
| 8 | **Chroma metadata assume primitives** | 🟡 Low — data loss risk | `chroma_store.py` line 73-78: complex metadata types → `str(v)`. Metadata phụ có thể mất type information |
| 9 | **KHÔNG có pipeline orchestrator class** | 🟡 Low — discoverability | Không có `RAGPipeline.run()` hay `IngestionPipeline.run()` — developer phải biết tự nối `FileDetector → Chunker → VectorStore` |
| 10 | **Fire-and-forget audit logger** | 🟡 Low — silent drop | `audit_logger.py` chạy background thread — nếu thread crash, log mất mà không có retry |

### 5.3 Rủi ro production

| Risk | Severity | Mô tả |
|------|----------|-------|
| **Import-time crash** | 🔴 Critical | `AppContext` eager init + Gemini API key required → nếu key thiếu → module không load được |
| **Memory leak (facts)** | 🟠 High | `AgentState.facts` accumulate infinitely — không có dedup, summarization, decay |
| **No circuit breaker** | 🟠 High | Gemini API down → retry 4 lần × delay exponential → request chặn 30s+ mới fail |
| **SQLite contention** | 🟠 Medium | TelemetryDB + memory.db + evaluations — 3 SQLite files, WAL mode nhưng concurrent writes có thể lock |
| **ChromaDB single collection** | 🟠 Medium | Chỉ 1 collection `rag_core_collection` — nếu cần multi-tenant isolation thật sự → cần collection per tenant |
| **No backup/restore** | 🟠 Medium | ChromaDB + SQLite local disk → server crash = data loss nếu không backup |

---

## 6. Metrics

### 6.1 Đếm được

| Metric | Giá trị |
|--------|---------|
| Interface/ABC | 6 (`BaseParser`, `BaseChunker`, `BaseEmbeddingProvider`, `BaseVectorStore`, `BaseRetriever`, `BaseLLMProvider`) |
| Concrete class | 12 |
| Function/method public | ~45 |
| External dependencies (PyPI) | 14: `fastapi`, `uvicorn`, `chromadb`, `google-generativeai`, `openai`, `sentence-transformers`, `langchain`, `langchain-text-splitters`, `fitz` (PyMuPDF), `transformers` (TrOCR), `openpyxl`, `jinja2`, `pydantic`, `python-dotenv` |
| Empty folder (chưa dùng) | 5 (`cache/`, `context/`, `metadata/`, `rerankers/`, `evaluators/`) |
| Folder rỗng | 5 | 14 | ABC + concrete | Một số method không có logic thực tế (planner_node, reflect_node phụ thuộc LLM) | 4-6 if/for layers | embed_documents() loop, similarity_search() nested loops |
| **Test coverage** | 0% | Không có test file nào trong module. `docs/testing.md` chưa có, `API_Sample.Tests` chưa setup |

### 6.2 Cyclomatic Complexity (ước)

| File | Method | Cyclomatic (ước) | Lý do |
|------|--------|-----------------|-------|
| `core_retriever.py` | `retrieve()` | 4 | 1 if (query empty) + 1 try/except (HyDE) + 1 if (chunks for rerank) |
| `reranker.py` | `rerank()` | 5 | 1 if (no chunks) + 1 if (no model) + 1 try/except + fallback |
| `gemini_llm.py` | `generate()` | 6 | 1 for loop (retry) + 3 if (429/Quota/ResourceExhausted) + telemetry block |
| `llm_judge.py` | `evaluate()` | 8 | Jinja2 render + 2 LLM calls + json.parse x2 + DB insert + multiple try/except |
| `chroma_store.py` | `add_chunks()` | 5 | 1 if (no chunks) + 1 for loop + 1 if (no embedding) + try/except |
| `agentic/nodes.py` | `generate_node()` | 5 | 2 if (needs_retrieval check) + 1 if (no documents) + 1 try/except |
| `detector.py` | `detect_and_parse()` | 4 | 1 if (extension check) + lazy init + try/except |

**Trung bình cyclomatic:** ~5.2 — code tương đối flat, không có deep nesting.

---

## 7. Recommendations

### 7.1 Top 3 Improvements có impact lớn nhất

#### #1 — Lazy Init + Circuit Breaker cho AppContext 🟠→🔴

**Impact:** High — fix import-time crash, improve resilience
**Hành động:**
- Chuyển `AppContext` từ eager init (`__new__` gọi `_initialize()`) sang lazy init — chỉ tạo providers khi `.get()` được gọi lần đầu
- Thêm circuit breaker: nếu Gemini API fail 3 lần liên tiếp → mark circuit open → trả về error graceful thay vì crash import
- Thêm `health_check()` method kiểm tra từng provider có alive không

```python
# Concept — lazy init pattern
class AppContext:
    _instance = None
    _initialized = False
    _circuit_breaker = {}  # provider → {failures, last_fail, is_open}

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def _initialize(self):
        if self._initialized:
            return
        # Lazy: chỉ init khi gọi lần đầu
        self._initialized = True
        # ...
```

**Tại sao:** Hiện tại nếu `.env` thiếu `GEMINI_API_KEY` → import `rag` module → crash toàn app. Lazy init + circuit breaker → app vẫn start được, return meaningful error khi API thất bại.

#### #2 — Redis Cache + Metadata Harmonization 🟠→🟡

**Impact:** Medium-High — giảm 30-50% API cost, fix parser hierarchy
**Hành động:**
- Thêm caching layer cho query results: common queries → cache 5-10 phút → giảm ChromaDB search + LLM call
- Xóa `rag/cache/__init__.py` placeholder → replace với `RedisCache` hoặc `InMemoryCache` (fallback)
- Gộp 2 parser hierarchies: convert `utils/` parsers thành wrapper của `parsers/` parsers — single interface, 2 input modes

**Tại sao:** EUDR compliance queries thường repeat ("cutoff date là gì?", "geolocation requirement") — caching giảm API cost đáng kể. 2 parser hierarchies hiện tại gây confusion cho developer mới.

#### #3 — Pydantic Schema cho AgentState + Metrics Dashboard Ready 🟡

**Impact:** Medium — type safety, debugging easier, ready cho monitoring
**Hành động:**
- Convert `AgentState` từ `TypedDict` sang `Pydantic BaseModel` — tự validate, serialization, default values
- Thêm 3 fields vào `AgentState`: `start_time`, `total_tokens`, `estimated_cost` — track mỗi execution
- Đảm bảo `evaluations` table schema match với `LLMJudgeEvaluator` output

**Tại sao:** `TypedDict` không có runtime validation — nếu node quên set field → KeyError lúc runtime. Pydantic BaseModel → catch lỗi sớm + auto-serialize. Metrics fields → có data cho dashboard (prompt engineering, cost tracking).

### 7.2 Nên refactor hay giữ nguyên

| Component | Quyết định | Lý do |
|-----------|-------------|-------|
| **AppContext singleton** | **Giữ nguyên pattern, refactor implementation** | Singleton pattern đúng cho DI container — chỉ cần lazy init + circuit breaker |
| **6 ABC interfaces** | **Giữ nguyên** | Interface segregation excellent — mỗi interface 1 responsibility, dễ test, dễ extend |
| **LangGraph state machine** | **Giữ nguyên** | Cyclic graph (planner → retrieve → reflect → rewrite) là best practice cho corrective RAG |
| **FileDetector factory** | **Giữ nguyên + clean up** | Factory pattern tốt — chỉ cần gộp 2 parser hierarchies |
| **GeminiLLM với retry** | **Giữ nguyên + upgrade** | Retry logic tốt — nên thêm circuit breaker thay vì blind retry |
| **ChromaVectorStore** | **Giữ nguyên + add batch optimization** | Implementation tốt — chỉ cần fix `embed_documents()` sequential issue |
| **CrossEncoderReranker** | **Giữ nguyên** | Graceful fallback tốt — nên configurable model_name qua env |
| **RAGGenerator** | **Giữ nguyên** | Simple và clean — không cần thay đổi |

### 7.3 Cần thêm gì để production-ready

| # | Cần thêm | Priority | Lý do |
|---|----------|----------|-------|
| 1 | **Tests** | 🔴 P0 | 0% coverage — mọi method cần ít nhất 1 unit test + 1 integration test |
| 2 | **Circuit breaker** cho Gemini API | 🔴 P0 | Retry 4 lần = 30s+ block — cần fail-fast pattern |
| 3 | **Migration script** ChromaDB → production vector store | 🟠 P1 | ChromaDB local disk không scale — cần Qdrant/Milvus plan |
| 4 | **Hybrid retrieval** (BM25 + Dense) | 🟠 P1 | Legal text cần exact matching — dense vector alone không đủ |
| 5 | **RAG versioning** | 🟠 P1 | Compliance docs thay đổi theo thời gian — cần `effective_date`, `policy_version` |
| 6 | **Redis rate limiter** + **Redis cache** | 🟠 P1 | In-memory không scale multi-worker |
| 7 | **LangGraph SqliteSaver** activation | 🟡 P2 | HITL fail giữa chừng khi restart — cần persistent checkpoint |
| 8 | **Memory consolidation** | 🟡 P2 | Facts accumulate infinitely — cần dedup, summarization |
| 9 | **Health check endpoint** | 🟡 P2 | `/health` kiểm tra DB + LLM + VectorStore status |
| 10 | **Backup/restore strategy** | 🟡 P2 | ChromaDB + SQLite local disk — cần automated backup |

---

## Tổng kết

| Tiêu chí | Đánh giá |
|----------|----------|
| **Chất lượng code** | 8/10 — Interface segregation tốt, graceful degradation tốt, nhưng thiếu test + type safety ở AgentState |
| **RAG Pipeline** | 7.5/10 — HyDE + Reranker tốt, thiếu BM25 hybrid + caching |
| **Architecture** | 7/10 — Strategy + State Machine solid, nhưng AppContext eager init + DI thủ công hạn chế |
| **Observability** | 8/10 — Trace/spans/cost tracking đầy đủ, nhưng thiếu dashboard |
| **Production readiness** | 4/10 — Thiếu test, circuit breaker, persistent checkpoint, multi-worker safe |
| **TỔNG** | **6.9/10** | Strong prototype, solid RAG fundamentals, cần enterprise hardening |
