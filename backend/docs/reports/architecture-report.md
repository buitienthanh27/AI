# GreenTrace AI — Báo Cáo Kiến Trúc Kỹ Thuật

> **Ngày:** 2026-07-07
> **Phạm vi:** Nền tảng backend AI-native đa lĩnh vực, tập trung compliance EUDR
> **Tình trạng:** Prototype vững mạnh — cần enterprise hardening để production compliance

---

## Phần 1: Công Nghệ Sử Dụng

### Framework & Runtime Core

| Tầng | Công nghệ | Chi tiết |
|---|---|---|
| Web Framework | FastAPI + Uvicorn | Async Python, auto-docs |
| Async Runtime | asyncio | async/await xuyên suốt |
| Validate dữ liệu | Pydantic v2 | BaseModel cho schema |
| Cấu hình | python-dotenv | Biến môi trường 12-factor |
| Serialization | PyYAML, Jinja2 | YAML configs, template rendering |
| Logging | Python logging standard | INFO level, structured |

### Lớp AI/LLM

| Thành phần | Công nghệ | Chi tiết |
|---|---|---|
| LLM chính | Google Gemini 1.5 Flash | `gemini-1.5-flash`, temp=0.0 |
| LLM dự phòng | OpenAI GPT-4o-mini | Fallback, ChatOpenAI wrapper |
| Embeddings (prod) | Gemini text-embedding-004 | REST API, 768-dim |
| Embeddings (alt) | Vietnamese SBERT (`keepitreal/vietnamese-sbert`) | Local, không dùng trong prod path |
| Output có cấu trúc | Pydantic như `response_schema` | Gemini `response_mime_type=application/json` |
| LLM Safety | `HarmBlockThreshold.BLOCK_NONE` | Tắt hết content filter |

### Pipeline RAG

| Thành phần | Công nghệ | Chi tiết |
|---|---|---|
| Vector Store | ChromaDB (PersistentClient) | Cosine/HNSW, lưu local disk |
| Parse PDF | PyMuPDF (`fitz`) | Trích xuất text từng trang |
| Parse DOCX | Custom (`zipfile` + `xml.etree`) | Không dùng `python-docx` |
| Parse XLSX | `openpyxl` | Output pipe-separated |
| OCR | TrOCR (`microsoft/trocr-base-printed`) | HuggingFace Transformers |
| Chunk text | `RecursiveCharacterTextSplitter` | chunk_size=1000, overlap=200 |
| Làm sạch text | Custom (NFC normalize, whitespace collapse) | Quan trọng cho tiếng Việt |
| Query Rewriting | HyDE (Hypothetical Document Embeddings) | LLM tạo hypothetical answer rồi embed |
| Reranking | Cross-Encoder (`cross-encoder/ms-marco-MiniLM-L-6-v2`) | `sentence-transformers` |
| Chế độ truy xuất | Dense vector only (không có BM25/sparse) | Cosine similarity |
| Lọc metadata | ChromaDB `where` clause | `tenant_id`, `domain_id` filtering |

### Machine Learning

| Model | Công nghệ | Chi tiết |
|---|---|---|
| NER | PhoBERT-base-v2 (`vinai/phobert-base-v2`) | PyTorch, tiếng Việt |
| Phát hiện bất thường | Autoencoder (PyTorch custom) | 5-dim input, 2-dim latent, MSE loss |
| Framework | PyTorch >= 2.0 | CUDA auto-detect |
| Toán học | NumPy | Normalization, feature stats |

### Workflow Engine

| Thành phần | Công nghệ | Chi tiết |
|---|---|---|
| Orchestration | LangGraph (`StateGraph`) | Custom layer trên LangGraph |
| Checkpoint | `MemorySaver` (in-memory) | `SqliteSaver` có nhưng không dùng |
| State | `WorkflowContext` (dict-like, deep-copy) | Per-execution, shared between nodes |
| Persistence | SQLite + JSON file | `definitions.json`, `executions.json` |

### Lưu Trữ Dữ Liệu

| Kho | Công nghệ | Mục đích |
|---|---|---|
| Vector RAG | ChromaDB `.chroma_db_prod/` | Document chunks + embeddings |
| Lịch sử hội thoại | SQLite `data/memory.db` | Bảng `messages` |
| Facts thực thể | SQLite `data/memory.db` | Bảng `entities` |
| Điểm đánh giá | SQLite `data/memory.db` | Bảng `evaluations` (chưa dùng) |
| Quan sát | SQLite `data/telemetry.db` | `traces`, `spans`, `events` + WAL mode |
| Workflow checkpoints | SQLite `data/checkpoints.db` | LangGraph (chưa active) |
| Dữ liệu workflow | JSON file `data/workflow_data/` | `definitions.json`, `executions.json` |

### Miền Tri Thức (Domain Knowledge)

| Domain Pack | Công nghệ | Chi tiết |
|---|---|---|
| EUDR Compliance | Knowledge Graph (Python dict/graph) | Farm → Supplier → Batch traceability |
| Rule Engine | Custom `rule_engine.py` | Keyword block + domain disclaimer |
| Evidence Verification | `TraceabilityVerifier` | Hard Python logic through KG |
| Domain Registry | Auto-discovery plugin | Scan `domain_packs/*/agent.py` |
| 6 Domain Packs | agriculture, healthcare, sme, education, government, disaster, innovation | Mỗi pack có agent + workflows + prompts + rules + UI config |

### Công Nghệ Frontend

| Thành phần | Công nghệ | Chi tiết |
|---|---|---|
| Framework | Next.js 16 + React 19 | Webpack (không Turbopack) |
| Styling | Tailwind CSS v4 + `@tailwindcss/postcss` | Utility-first |
| Animations | Framer Motion 12 | Page transitions, loaders |
| Graph/Flow | `@xyflow/react` 12 | Workflow canvas, decision trees |
| Icons | `lucide-react` + `@phosphor-icons` | Lucide primary, Phosphor secondary |
| Ngôn ngữ | TypeScript 5 | Strict mode |
| Linting | ESLint 9 | Next.js config |

---

## Phần 2: Kỹ Thuật & Patterns

### Kỹ thuật AI/ML

1. **Retrieval-Augmented Generation (RAG)** — Full pipeline: ingest → chunk → embed → store → retrieve → rerank → generate
2. **Hypothetical Document Embeddings (HyDE)** — Query rewriting qua LLM trước khi embedding
3. **Cross-Encoder Reranking** — Bi-encoder retrieval → Cross-encoder precision rerank
4. **Agentic RAG (corrective RAG)** — planner → retrieve → reflect → rewrite → generate loop
5. **LLM-as-a-Judge** — Đánh giá Faithfulness + Answer Relevance, async
6. **Named Entity Recognition** — PhoBERT tiếng Việt để trích xuất thực thể
7. **Anomaly Detection (Autoencoder)** — PyTorch AE phát hiện outlier dữ liệu
8. **A/B Prompt Testing** — Hash-based routing giữa prompt v1/v2
9. **Knowledge Graph** — Domain-specific graph cho supply chain traceability

### Architecture Patterns

1. **Plugin Architecture (Domain Packs)** — Auto-discovery, mỗi domain = module tự chứa
2. **Dependency Injection** — LLM và Retriever inject vào WorkflowEngine
3. **Strategy Pattern** — Interface `BaseLLMProvider`, `BaseRetriever`, `BaseEmbeddingProvider`
4. **Registry Pattern** — `NodeRegistry`, `EvaluatorRegistry`, `ToolRegistry`, `PromptRegistry`
5. **Lazy Singleton** — `_AppContext` deferred initialization cho heavy models
6. **Repository Pattern** — `BaseWorkflowRepository` với `MemoryWorkflowRepository` + `JSONFileWorkflowRepository`
7. **Pipeline Pattern** — `RAGGenerator.build_context()` → `build_prompt()` → `generate_answer()`
8. **Event Sourcing (light)** — Workflow execution snapshots, audit trail entities
9. **Context-based State Propagation** — `contextvars.ContextVar` cho `trace_id`
10. **Provider Pattern** — Multi-provider support (Gemini, OpenAI, Local)

### API & Communication

1. **REST API** — FastAPI routers với Pydantic models
2. **SSE Streaming** — Server-Sent Events cho real-time LLM response
3. **Middleware Stack** — CORS + `TraceMiddleware` + Rate Limiter
4. **API Key Auth** — Simple header-based `X-API-Key`
5. **Multi-tenancy** — `tenant_id` metadata filter trong ChromaDB

### Kỹ Thuật Engineering

1. **Interface Segregation** — Abstract base classes cho LLM, Retriever, Embedding, VectorStore
2. **Graceful Degradation** — Fallbacks nếu HyDE fail, CrossEncoder fail, model không load
3. **Retry with Exponential Backoff** — Gemini LLM: 4 retries, `base_delay=2s`
4. **Thread-safe SQLite** — Per-call connections, WAL mode, double-check locking
5. **Fire-and-Forget** — Fact extraction chạy background thread, không block response
6. **Lazy Loading** — Parsers, models init-on-first-use
7. **Template Rendering** — `{key}` placeholder substitution trong workflow context
8. **Dynamic Routing** — Conditional edges trong workflow DAG
9. **Human-in-the-Loop** — LangGraph `interrupt_before` + resume với `APPROVE`/`REJECT`/`EDIT`

---

## Phần 3: Đánh Giá AI-Native

### Điểm theo từng tiêu chí

| Tiêu chí | Điểm | Lý do |
|---|---|---|
| Chất lượng RAG | 7.5/10 | HyDE + Reranker tốt, thiếu BM25 hybrid + versioning |
| Kiến trúc Agent | 7/10 | LangGraph solid, nhưng dual-engine (legacy + v1) |
| Quan sát (Observability) | 8/10 | Trace/spans/cost tracking đầy đủ |
| Tri thức miền | 8/10 | KG + Rule engine + Domain packs architecture tốt |
| Lưu trữ dữ liệu | 5/10 | SQLite + JSON file — không scale, chưa audit-proof |
| Sẵn sàng Compliance | 4/10 | Chưa có deterministic rules, GIS, DDS lifecycle |
| Multi-tenant | 4/10 | `tenant_id` string filter — chưa có RBAC, row-level security |
| Sẵn sàng Production | 5/10 | Auth đơn giản, rate limit in-memory, no backup/restore |
| **TỔNG** | **6.1/10** | Strong prototype, needs enterprise hardening |

---

## Phần 4: Khoảng Trống Then Chốt

### 🔴 Critical (Chặn production EUDR)

| # | Khoảng trống | Lý do |
|---|---|---|
| 1 | **Deterministic compliance rules** | EUDR cần rule-based decisions, không phải "AI có thể sai" — model khác nhau có thể cho kết luận khác nhau cho cùng input |
| 2 | **Audit trail tamper-proof** | Inspector cần immutable evidence chain — hiện SQLite không có cryptographic verification |
| 3 | **GIS integration** | GeoJSON upload có, nhưng chưa có PostGIS, overlay forest map, satellite check |

### 🟠 Cao

| # | Khoảng trống | Lý do |
|---|---|---|
| 4 | **Data model canonical** | Chưa có schema chính thức cho Supplier/Farm/Plot/Batch/Shipment — hiện dùng `dict` linh tinh |
| 5 | **DDS lifecycle management** | Chưa có versioning, approval flow, submission tracking — EUDR regulation yêu cầu DDS audit chain |
| 6 | **Multi-tenant isolation** | `tenant_id` là metadata string filter, chưa có RBAC, row-level security, data isolation guarantee |

### 🟡 Trung Bình

| # | Khoảng trống | Lý do |
|---|---|---|
| 7 | **RAG versioning** | Document ingestion không track version, `effective_date`, `policy_version` — compliance docs thay đổi theo thời gian |
| 8 | **Memory consolidation** | Facts accumulate infinitely, no dedup/summarization/decay — sẽ phình toàn bộ context window |
| 9 | **Workflow state persistence** | `MemorySaver` → mất state khi restart → HITL fail giữa chừng |
| 10 | **Hybrid retrieval** | Chỉ có dense vector, thiếu BM25 cho exact matching — legal text cần exact term matching |
| 11 | **Rate limiting** | In-memory sliding window, không scale multi-worker — production cần Redis-backed |
| 12 | **Error handling consistency** | Legacy + v1 API có response contract khác nhau — frontend cần handle cả 2 format |

### ⚪ Thấp / Nice-to-have

| # | Khoảng trống | Lý do |
|---|---|---|
| 13 | **Backup/restore** | Chưa có strategy backup ChromaDB + SQLite — dữ liệu RAG + audit ở local disk |
| 14 | **Health checks** | Chưa có `/health` endpoint tổng hợp (DB + LLM + VectorStore) |
| 15 | **API documentation contract** | FastAPI auto-docs có nhưng chưa có OpenAPI spec versioning |

---

## Phần 5: Top 5 Khuyến Nghị Ưu Tiên

### #1 — Đưa Deterministic Rules lên First-Class Citizen 🟠→🔴

**Độ ưu tiên:** P0 — Blocking compliance
**Hành động:**
- Tách `EudrAssessmentRequest` → entity model chuẩn (`Supplier`, `Farm`, `Plot`, `Batch`, `Shipment`)
- `EudrComplianceService` hiện tại đã đúng hướng — giữ nguyên hard Python logic
- Thêm `RuleEngine` layer: mỗi rule là `Rule(id, severity, condition_fn, evidence_key)` — có thể audit từng rule độc lập
- **LLM chỉ dùng để EXPLAIN kết quả**, không để DECIDE

**Tại sao:** EUDR regulation yêu cầu reproducibility. Hệ thống compliance mà model khác nhau → kết quả khác nhau là không admissible ở tòa án.

### #2 — Immutable Audit Trail 🔴

**Độ ưu tiên:** P0 — Bắt buộc cho EUDR inspection
**Hành động:**
- Mỗi assessment tạo `AssessmentRecord` với `hash = SHA256(assessment_json + prev_hash)` — chain of custody
- Append-only: không update, không delete — chỉ insert new version với new hash
- Export: `GET /audit/{assessment_id}` → full chain từ genesis → latest

**Tại sao:** EUDR authority có thể audit bất kỳ lúc nào. Hệ thống cần chứng minh "kết quả này được tạo ra đúng ngày này, bởi input này, không bị sửa đổi sau đó."

### #3 — Data Model Canonical + Repository Pattern 🟠

**Độ ưu tiên:** P1 — Nền tảng cho mọi thứ khác
**Hành động:**
- Định nghĩa entity model chuẩn: `Supplier → Farm → Plot → Batch → Shipment → DDSDocument`
- Mỗi entity có: `id`, `tenant_id`, `status`, `created_at/by`, `updated_at/by`
- Repository pattern: `SupplierRepository`, `FarmRepository` — điểm chung duy nhất cho data access
- Chuyển từ `dict[str, Any]` → typed models

**Tại sao:** Hiện code dùng `dict` linh tinh — khó validate, khó migrate, khó audit. Canonical model là precondition cho API contract, multi-tenant, và audit trail.

### #4 — Hybrid Retrieval + RAG Versioning 🟡

**Độ ưu tiên:** P2 — Chất lượng dịch vụ
**Hành động:**
- Thêm BM25 (Elasticsearch hoặc Whoosh) song song với ChromaDB dense vector
- Mỗi ingested document có `version`, `effective_date`, `policy_version`, `supersedes_id`
- Retrieval query: `where effective_date <= now() AND (supersedes_id IS NULL OR policy_version = latest)`

**Tại sao:** Legal text cần exact matching ("Art. 3(1)" phải match chính xác, không phải "similar"). Dense vector alone không đủ cho compliance domain.

### #5 — Multi-tenant Isolation + RBAC 🟠

**Độ ưu tiên:** P1 — Yêu cầu enterprise
**Hành động:**
- `tenant_id` → `Tenant` entity: `id`, `name`, `api_key_hash`, `rate_limit_tier`
- Role-based access: `Operator`, `Reviewer`, `Approver`, `Admin`
- Row-level security: mọi query tự động filter `WHERE tenant_id = :current_tenant`
- API: current tenant từ `X-API-Key` → lookup `Tenant` → inject vào context

**Tại sao:** Khách hàng enterprise sẽ không dùng nếu data của họ bị leak sang tenant khác. Hiện `tenant_id` là string filter dễ bypass.

---

## Phần 6: Phân Tích Luồng Dữ Liệu

```
User Query (EUDR assessment)
        │
        ▼
[API Layer] rag.py / eudr.py
    ├─ Validate Pydantic schema
    ├─ Extract trace_id → contextvars
    └─ Route: /assess → EudrComplianceService
                         │
                         ▼
              [EudrComplianceService]
                  ├─ get_profile(commodity)
                  ├─ _check_chain_of_custody()
                  ├─ _check_geolocation(plots)
                  ├─ _check_cutoff_alerts(plots)
                  ├─ _check_yield(profile, area, volume)
                  ├─ _score(findings) → readiness_score
                  └─ _risk_level(findings, score) → blocked/high/medium/low
                         │
                         ▼
              [Domain Agent — AgricultureAgent]
                  ├─ RAG: retrieve → rerank relevant EUDR docs
                  ├─ Build prompt with policy context
                  ├─ Gemini LLM → explanation + recommendations
                  └─ Return structured response
                         │
                         ▼
              [TelemetryDB]
                  ├─ log_trace(trace_id, endpoint, latency)
                  └─ log_span(span_id, trace_id, step, tokens, cost)
                         │
                         ▼
              [Response] EudrAssessment JSON
                  ├─ risk_level, readiness_score
                  ├─ findings (rule_id, severity, message)
                  ├─ missing_evidence
                  ├─ workflow_stages
                  └─ recommendations
```

**Rủi ro dual-engine hiện tại:**
- `api/v1/eudr.py` → deterministic service
- `api/v1/rag.py` → AI agent with domain routing
- Hai ingestion path độc lập, hai response contract khác nhau (một dùng `asdict`, một trả Pydantic model trực tiếp)
- **Khuyến nghị:** Merge thành single orchestration layer — deterministic assessment → AI explanation → unified response

---

## Phần 7: Tổng Kết

| Tiêu chí | Điểm | Trạng thái |
|---|---|---|
| Chất lượng RAG | 7.5/10 | Vững, cần hybrid + versioning |
| Kiến trúc Agent | 7/10 | LangGraph solid, rủi ro dual-engine |
| Quan sát | 8/10 | Trace/spans/cost tracking đầy đủ |
| Tri thức miền | 8/10 | KG + rule engine tốt, cần canonical models |
| Lưu trữ dữ liệu | 5/10 | SQLite không production-grade cho compliance |
| Sẵn sàng Compliance | 4/10 | Thiếu deterministic guard, GIS, DDS lifecycle |
| Multi-tenant | 4/10 | String filter only, no RBAC/RLS |
| Sẵn sàng Production | 5/10 | Auth đơn giản, rate limit in-memory |
| **TỔNG** | **6.1/10** | Strong prototype |

> **Kết luận:** GreenTrace AI là một prototype AI-native kỹ thuật vững mạnh với RAG + agent architecture tốt. Để trở thành platform compliance EUDR production-grade, con đường tối ưu là: (1) data models canonical → (2) deterministic compliance rules làm lớp quyết định chính → (3) immutable audit trail → (4) multi-tenant isolation → (5) GIS integration.
