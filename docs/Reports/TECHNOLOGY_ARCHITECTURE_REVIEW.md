# BÁO CÁO ĐÁNH GIÁ KIẾN TRÚC CÔNG NGHỆ (TECHNOLOGY ARCHITECTURE REVIEW)

**Dự án:** AI Business Workflow Copilot
**Vị trí lưu trữ:** `docs/Reports/TECHNOLOGY_ARCHITECTURE_REVIEW.md`
**Mục tiêu:** Đánh giá toàn diện kiến trúc, công nghệ, module, và chất lượng mã nguồn dưới góc nhìn của một CTO/Principal Architect.

---

## PHẦN 1: EXECUTIVE SUMMARY

### Business Problem
Các doanh nghiệp hiện nay vận hành dựa trên các quy trình (workflow) và quy định (rules/policies) phức tạp, phân mảnh trong các tài liệu (Word, PDF, Excel). Việc xử lý hồ sơ, kiểm duyệt, và ra quyết định tốn nhiều thời gian và dễ xảy ra sai sót (human error).

### Business Value
Hệ thống AI Business Workflow Copilot cung cấp một nền tảng (Platform) cho phép số hoá và tự động hoá quy trình nghiệp vụ. Hệ thống tự động phân tích hồ sơ đầu vào, đối chiếu với luật lệ của doanh nghiệp (qua RAG) để đưa ra quyết định, giải thích lý do, và đề xuất hành động. Tính linh hoạt cao nhờ khả năng cấu hình theo Domain (Domain Packs).

### AI Value
- **Zero Hallucination (Zero Ảo giác):** Sử dụng RAG ép LLM bám sát tài liệu nội bộ.
- **Agentic Workflow:** Sử dụng LangGraph để xây dựng state machine có khả năng lập kế hoạch (Plan), truy xuất (Retrieve), tự suy ngẫm (Reflect), và sửa sai (Rewrite).
- **Human-in-the-Loop (HITL):** Đảm bảo an toàn bằng cách cho phép con người can thiệp vào các quyết định quan trọng.

### Kiến trúc tổng thể
Kiến trúc N-Tier kết hợp AI-Native:
- **Presentation Layer:** Next.js (React 19) cung cấp UI linh động, dynamic workspace.
- **API Layer:** FastAPI RESTful endpoints.
- **Orchestration Layer:** LangGraph State Machine điều phối AI Agents.
- **Knowledge/RAG Layer:** ChromaDB + SentenceTransformers/Gemini Embedding cho truy xuất ngữ cảnh.
- **Persistence Layer:** SQLite (Session Memory, Telemetry, Checkpoints).

---

## PHẦN 2: TOÀN BỘ CÔNG NGHỆ ĐANG SỬ DỤNG

### Frontend

| Công nghệ | Vai trò / Module | Đánh giá / Lý do chọn | Hackathon | Production | Thay thế đề xuất |
|-----------|------------------|-----------------------|-----------|------------|------------------|
| **Next.js (16.2.9)** | Framework chính, SSR/SSG | Hỗ trợ App Router, SEO tốt, server actions. | Phù hợp | Cần config thêm CDN/Caching | Giữ nguyên |
| **React 19** | UI Library | Bản mới nhất, hỗ trợ concurrent features. | Tốt | Tốt | Giữ nguyên |
| **Tailwind CSS v4** | Styling | Viết CSS nhanh, utility-first, dark mode. | Rất tốt | Tốt | Giữ nguyên |
| **Framer Motion** | Animation UI | Tạo micro-interactions (bento grid, loaders). | Rất tốt | Rất tốt | Giữ nguyên |
| **Phosphor Icons** | Icon set | Đồng bộ giao diện hiện đại. | Tốt | Tốt | Lucide React (đã có trong package.json) |

### Backend

| Công nghệ | Vai trò / Module | Đánh giá / Lý do chọn | Hackathon | Production | Thay thế đề xuất |
|-----------|------------------|-----------------------|-----------|------------|------------------|
| **FastAPI** | API Server | Async, OpenAPI tự động, hiệu năng cao. | Rất tốt | Tốt | Giữ nguyên |
| **Uvicorn** | ASGI Server | Chạy FastAPI. | Tốt | Chưa đủ (cần gunicorn) | Gunicorn + Uvicorn workers |
| **Pydantic** | Data Validation | Chuẩn hoá input/output, parse JSON. | Tốt | Rất tốt | Giữ nguyên |
| **SQLite** | Database | Lưu memory, telemetry, checkpoints. | Tốt (dễ setup) | Yếu (concurrent writes kém) | PostgreSQL |

### AI & Data Layer

| Công nghệ | Vai trò / Module | Đánh giá / Lý do chọn | Hackathon | Production | Thay thế đề xuất |
|-----------|------------------|-----------------------|-----------|------------|------------------|
| **LangGraph** | Workflow/Agent | State machine, memory, cyclic graphs. | Rất tốt | Tốt | Giữ nguyên |
| **LangChain Core** | Abstractions | Text splitters, interfaces cơ bản. | Tốt | Hơi nặng | Khấu hao dần (chuyển sang custom) |
| **ChromaDB** | Vector Store | Lưu vector local, HNSW index. | Tốt (local) | Yếu (scale khó) | Qdrant / Pinecone / Milvus |
| **Gemini API** | LLM & Embedding | Rẻ, context window lớn (1.5 Flash). | Rất tốt | Tốt (cần fallback) | Thêm fallback sang OpenAI |
| **SentenceTransformers** | Local Embedding | Embedding tiếng Việt (`keepitreal`). | Tốt | Yếu (cần GPU) | Giữ nguyên (nếu có GPU) |
| **PyMuPDF / Openpyxl** | Parsers | Trích xuất text từ PDF, Excel. | Tốt | Tốt | Azure Document Intelligence |

---

## PHẦN 3: PHÂN TÍCH KIẾN TRÚC

```mermaid
graph TD
    %% Frontend
    subgraph Frontend [Presentation Layer - Next.js]
        UI[Dynamic Workspace UI]
        Themes[Theme/Styling]
        Hooks[Custom Hooks / API Client]
    end

    %% API Layer
    subgraph API [API Layer - FastAPI]
        Router[Routers: /api/v1/*]
        Middleware[CORS, Rate Limiter, Telemetry]
    end

    %% Orchestration Layer
    subgraph Orchestration [Orchestration - LangGraph]
        AgentGraph[Agentic Graph]
        Planner[Planner Node]
        Reflector[Reflect Node]
        Generator[Generate Node]
    end

    %% Validation & Knowledge
    subgraph Intelligence [Intelligence & Validation]
        Validation[Rule Engine / AI Judge]
        RAG[Core Retriever / HyDE]
    end

    %% Data & Storage
    subgraph Storage [Persistence & Knowledge]
        Chroma[(ChromaDB - Vector)]
        SQLite_Mem[(SQLite - Memory)]
        SQLite_Tel[(SQLite - Telemetry)]
        DataFiles[Cases / Config JSON]
    end

    %% Flow
    Frontend -->|REST API / Form Data| API
    API --> Middleware
    Middleware --> AgentGraph
    AgentGraph --> Planner
    Planner -->|Needs Info| RAG
    RAG --> Chroma
    AgentGraph --> Reflector
    Reflector --> Validation
    AgentGraph --> Generator
    AgentGraph --> SQLite_Mem
    Middleware --> SQLite_Tel
```

**Luồng dữ liệu (Data Flow):**
1. **Frontend:** Người dùng nộp hồ sơ (Intake Step) qua Form động (dựa trên schema của Domain).
2. **API:** FastAPI nhận request, ghi nhận TraceID cho Telemetry.
3. **Workflow (Agentic):** LangGraph tạo ra một luồng (thread). Planner node đánh giá xem có cần truy xuất RAG không.
4. **RAG:** Nếu cần, CoreRetriever sử dụng HyDE để nhúng query, tìm kiếm trong ChromaDB, và dùng CrossEncoder để Rerank.
5. **Validation:** Reflector/Rule Engine đánh giá mức độ rủi ro, tuân thủ luật lệ.
6. **Generator:** LLM tổng hợp Context và tạo ra quyết định kèm trích dẫn (Citations).
7. **Storage:** Checkpoints, Chat history được lưu vào SQLite.

---

## PHẦN 4: PHÂN TÍCH TỪNG MODULE

### 4.1 Module Backend Core (`main.py`, `core/`, `api/`)
- **Vai trò:** Entry point, Middleware, Dependency Injection.
- **Điểm mạnh:** Sử dụng Middleware cho Telemetry tracking (Trace ID), cấu trúc routing rõ ràng (v1).
- **Điểm yếu (Technical Debt):** 
  - Rate limiter sử dụng in-memory (`SimpleRateLimitMiddleware`), khi scale nhiều instances sẽ mất đồng bộ.
  - Lỗi thiết kế file path: hard-code port 8000.
  - Phụ thuộc (Coupling) chặt chẽ vào SQLite local.
- **Đánh giá:** 7.5/10

### 4.2 Module RAG (`rag/`)
- **Vai trò:** Nền tảng cốt lõi cho Retrieval-Augmented Generation.
- **Mối quan hệ:** Gọi tới ChromaDB, Gemini API; được gọi bởi `workflow/nodes.py`.
- **Điểm mạnh:**
  - Kiến trúc interface (ABC) cực kỳ rõ ràng (`BaseChunker`, `BaseRetriever`, v.v.).
  - Áp dụng kỹ thuật Advanced RAG: **HyDE** (Hypothetical Document Embeddings), **Over-fetch**, và **CrossEncoder Reranking**.
  - Pydantic models chuẩn mực (`Chunk`, `Document`).
- **Điểm yếu:**
  - Code trùng lặp (Duplicate code): Tồn tại cả `rag/utils/pdf_parser.py` và `rag/parsers/pdf_parser.py`.
  - Thiếu Cache Mechanism.
  - Parsers cho DOCX, Excel, CSV trong Ingestion mới chỉ ở dạng sơ khai hoặc chưa implement hết.
  - Hard-code model reranker (chưa tối ưu tiếng Việt).
- **Đánh giá:** 8.5/10

### 4.3 Module Workflow (`workflow/`)
- **Vai trò:** Quản lý state, orchestrate các agents bằng LangGraph.
- **Điểm mạnh:** Stateful workflows (Checkpoints với SQLite), hỗ trợ Human-In-The-Loop (HITL) (pause, resume).
- **Điểm yếu:** Pickle error ở các bản build đầu, vòng lặp (loop max = 2) đang bị hard-code.
- **Đánh giá:** 8.5/10

### 4.4 Module Memory & Observability (`memory/`, `observability/`)
- **Vai trò:** Lưu trữ hội thoại, theo dõi telemetry (latency, cost).
- **Điểm mạnh:** Có tracking chi tiết từ Middleware xuống tới lớp cung cấp LLM (`GeminiLLM`), log được token cost (Cost USD).
- **Điểm yếu:** Cost calculation đang hard-code mức giá của Gemini Flash 1.5, cần chuyển ra file config. Database dùng SQLite không phù hợp cho telemetry cường độ cao.
- **Đánh giá:** 7.5/10

### 4.5 Module Frontend (`frontend/src/`)
- **Vai trò:** Giao diện tương tác người dùng.
- **Điểm mạnh:** Component hóa cao (`SpotlightCard`, `BentoGrid`, `DynamicFormRenderer`), hiệu ứng mượt mà (Framer Motion). State management qua custom hooks (`useWorkflowWorkspace`). Theme Provider xử lý Hydration tốt.
- **Điểm yếu:** Xử lý form đang tự làm (có thể dùng `react-hook-form` + `zod` để tốt hơn). Một số API calls gọi trực tiếp trong hook thay vì dùng React Query (SWR / Tanstack Query) dẫn đến khó kiểm soát cache và loading state.
- **Đánh giá:** 8/10

---

## PHẦN 5: PHÂN TÍCH AI LAYER

Hệ thống AI Layer được thiết kế rất có tính tư duy kiến trúc (Architectural Thinking):

1. **Planner:** Đóng vai trò là Não bộ định tuyến (Router). Không phải câu hỏi nào cũng chui vào RAG. Planner quyết định `needs_retrieval` = True/False.
2. **RAG Pipeline:**
   - **HyDE:** Tạo câu trả lời giả định để lấy semantic search chính xác hơn (đây là điểm cộng rất lớn).
   - **Embedding:** Gemini Embedding API (`text-embedding-004`).
   - **Reranker:** CrossEncoder giúp đánh giá lại độ liên quan giữa query và top_k chunks.
3. **Reflector (Evaluation):** Tự đánh giá xem tài liệu tìm được có đủ trả lời không. Nếu không, chuyển sang `Rewrite` (Viết lại query).
4. **Generator & Citation:** LLM tổng hợp và bắt buộc trích dẫn nguồn `[Tài liệu X]`. Tích hợp Rule Engine để chèn disclaimer.
5. **HITL (Human-in-the-Loop):** Hệ thống biết tự dừng (pause) tại những rule mang tính rủi ro cao để chờ con người phê duyệt.

**Đánh giá chung AI Layer:** Thiết kế đạt tiêu chuẩn **Advanced RAG**, tuy nhiên implementation thực tế vẫn còn hard-code ở một số tham số (top_k, max loops).

---

## PHẦN 6: PHÂN TÍCH FRONTEND

- **Routing:** Sử dụng Next.js App Router (`src/app/`). Phân chia layout rõ ràng.
- **State Management:** Dựa chủ yếu vào Context API (`WorkspaceContext.tsx`) và Custom Hooks (`useWorkflowWorkspace.ts`).
- **Dynamic UI:** `DynamicFormRenderer` đọc schema từ JSON để render form (Rất phù hợp cho Domain Packs).
- **Performance:** Đã xử lý Hydration mismatch. Áp dụng Lazy loading cơ bản thông qua Next.js.
- **Reusability:** Các UI components (BentoGrid, ActionLoader) tái sử dụng tốt. Tuy nhiên các nghiệp vụ complex như `ReviewStep` (11000 bytes) đang hơi cồng kềnh (Coupling cao).

---

## PHẦN 7: PHÂN TÍCH BACKEND

- **API:** Xây dựng theo chuẩn REST, chia router `/api/v1/rag`, `/api/v1/workflow`.
- **Dependency Injection:** Sử dụng `AppContext` (Singleton) để bơm dependencies. Tuy nhiên, `AppContext` đang tạo tightly-coupled với các concrete implementation (VD: khởi tạo thẳng `ChromaVectorStore` thay vì đọc từ config provider).
- **Persistence:** Khởi tạo SQLite tại local folder. Chưa có Repository pattern rõ ràng cho Database (hiện đang dùng module level connection `get_connection`).

---

## PHẦN 8: PHÂN TÍCH RAG (Từ Source Code `rag/`)

*Phân tích chi tiết dựa trên báo cáo module RAG:*
- **Chunking:** Dùng `RecursiveCharacterTextSplitter` (1000 tokens, 200 overlap). Không có Semantic Chunking.
- **Embedding:** Dùng HTTP requests trực tiếp đến Google API cho Gemini, chưa tối ưu Batching.
- **Vector Database:** ChromaDB local (không phù hợp scale multi-tenant cloud).
- **Hybrid Search:** Chưa có (chỉ có Dense Vector Search).
- **Caching:** Placeholder `rag/cache/` đang rỗng, dẫn đến tốn API call lặp lại.

---

## PHẦN 9: PHÂN TÍCH BUSINESS VALIDATION PLATFORM

- **Rule Engine & Evaluator:** Đã được thiết kế qua `RuleEngine` (pre-process, post-process) và `LLMJudgeEvaluator`.
- **AI Judge:** Hỗ trợ chấm điểm (Faithfulness, Relevance).
- **Điểm mạnh:** Tư duy Platform (Tách bạch rule engine khỏi LLM generation). Dữ liệu được log xuống database.
- **Điểm yếu:** Khả năng định nghĩa Rules đang hard-code hoặc dựa hoàn toàn vào System Prompt. Chưa có một Rule Builder UI hoàn chỉnh hoặc rule engine evaluation độc lập ngoài LLM.

---

## PHẦN 10: PHÂN TÍCH DOMAIN PACKS

**Domain Architecture (`backend/domain_packs/`, `domain-packs/`):**
Có 7 domain: *Agriculture (EUDR), Healthcare, Education, Government, Innovation, SME, Disaster*.
- **Cách hoạt động:** `CapabilityRegistry` tự động quét các thư mục domain, load `manifest.json`, prompt templates, và schema.
- **Business Value:** Đây là "Killer Feature". Giúp nền tảng có thể bán theo dạng SaaS B2B đa ngành. Khách hàng nào mua gói nào thì unlock Domain Pack đó.
- **Khả năng mở rộng (Scalability):** Cực cao nhờ thiết kế Plugin-architecture (Capability Registry).

---

## PHẦN 11: PHÂN TÍCH DESIGN PATTERN

Các Design Patterns đang sử dụng:
1. **Singleton:** `AppContext`, `CapabilityRegistry`, `TrOCRSingleton`.
2. **Strategy / Abstract Factory:** Các Interface (`BaseLLMProvider`, `BaseRetriever`).
3. **State Machine:** LangGraph workflows.
4. **Pipeline:** CoreRetriever (HyDE -> Search -> Rerank).

*Đề xuất bổ sung:*
- **Factory Method:** Khởi tạo VectorStore dựa trên biến môi trường (Ví dụ `VectorStoreFactory.get("chroma")` hoặc `VectorStoreFactory.get("pgvector")`) thay vì hard-code ChromaDB.
- **Repository Pattern:** Bọc SQLite queries lại thay vì viết SQL thô, để dễ migrate sang PostgreSQL.

---

## PHẦN 12: PHÂN TÍCH AI-NATIVE

Đánh giá các chuẩn mực AI-Native:
- **Workflow First:** 9/10 (Sử dụng LangGraph làm cốt lõi thay vì chat 1-1).
- **Config Driven:** 8/10 (Có Domain Packs, UI Schema config).
- **Human In The Loop:** 9/10 (Hỗ trợ Workflow pausing).
- **Explainability:** 8/10 (Có citations).
- **Observability:** 8.5/10 (Trace ID middleware, Telemetry DB, ghi nhận Cost).

**Tổng điểm AI-Native: 8.5/10** (Rất ấn tượng cho một hệ thống đang phát triển).

---

## PHẦN 13: PHÂN TÍCH BUSINESS

**Hệ thống này có đem bán được không?**
CÓ. Đây không phải là AI Demo. Đây là một **Enterprise AI Platform (Bản sơ khởi)**.
- **Sản phẩm:** Nền tảng tự động hoá quy trình (Robotic Process Automation - RPA) thế hệ mới kết hợp AI (Cognitive Automation).
- **Khách hàng nhận được:** Một cổng (Portal) nộp hồ sơ, tự động duyệt hoặc báo rủi ro dựa trên bộ luật riêng (SOPs) của công ty họ.
- **Cách dùng:** Công ty mua hệ thống, chọn Domain (vd Healthcare), tải quy định nội bộ lên mục RAG. Từ đó nhân viên nộp hồ sơ sẽ được AI duyệt theo quy định đó.

---

## PHẦN 14: TECHNICAL DEBT

1. **Security (Critical):** API keys (Gemini, OpenAI) đang hard-code trong các file test, URL string. Mặc dù có `.env`, nhiều code vẫn fallback về string thô. Safety settings của Gemini đang set là `BLOCK_NONE`.
2. **Architecture (High):** SQLite và ChromaDB local directory không thể scale theo chiều ngang (Horizontal Scaling / Kubernetes).
3. **Duplication (Medium):** 2 PDF Parsers (`rag/utils/pdf_parser.py` và `rag/parsers/pdf_parser.py`); 2 Chunker implementations.
4. **Hard-code (Medium):** Rất nhiều tham số bị hard-code (chunk size, loop_count, giá token Gemini, System prompt).
5. **Unimplemented (Low):** Module parser cho DOCX, Excel, CSV chỉ là placeholder hoặc implement quá đơn giản (naive).

---

## PHẦN 15: REFACTOR PROPOSAL

| Priority | Hạng mục | Đề xuất |
|----------|----------|---------|
| **Critical** | Database Migration | Thay thế SQLite bằng PostgreSQL; Chuyển ChromaDB sang Qdrant/Pinecone (hoặc PgVector). |
| **Critical** | Security Hardening | Xóa mọi API Key hard-code; cấu hình lại Safety Settings của LLM; Ẩn API Key khỏi URL request. |
| **High** | Cache Implementation | Implement Redis (hoặc In-memory cache) cho Rate Limiter, Embedding Cache, và LLM Response Cache. |
| **High** | DI & Factory | Xóa tightly-coupled trong `AppContext`, dùng Dependency Injector hoặc Factory Pattern chuẩn. |
| **Medium** | Clean up Duplicates | Xóa code thừa (Orphan code, Duplicate parsers, Text splitters trùng lặp). |
| **Low** | Batch API cho Embedding | Tối ưu hàm `embed_documents` để gọi batch thay vì loop tuần tự. |

---

## PHẦN 16: SO SÁNH VỚI ENTERPRISE

| Tính năng | Dự án này | Microsoft Copilot | LangGraph Platform | ServiceNow AI |
|-----------|-----------|-------------------|--------------------|---------------|
| **Hướng tiếp cận** | Domain-Specific, Workflow | General Purpose | Generic Workflow | IT/Service Desk |
| **RAG** | Tích hợp sâu, HyDE | Tích hợp O365 | Phải tự xây | Tích hợp nội bộ |
| **Giá thành** | Tự quản lý (Rẻ) | Rất đắt ($30/user/mo) | Theo usage | Enterprise pricing |
| **Điểm khác biệt** | Hỗ trợ Domain Packs (Plug & Play) | Nằm trong hệ sinh thái Office | Framework dành cho Dev | Cồng kềnh |

**Điểm cần học hỏi:** Hệ thống cần bổ sung Authentication/Authorization (Oauth2, RBAC) và Single Sign-On (SSO) để đạt chuẩn Enterprise.

---

## PHẦN 17: CHẤM ĐIỂM (1 - 10)

| Module | Điểm | Lý do |
|--------|------|-------|
| Frontend | 8.0 | Đẹp, mượt, component hóa tốt nhưng quản lý state/API calls còn hơi rườm rà. |
| Backend Core | 7.5 | Dùng Middleware tốt, nhưng Coupling cao với DB local. |
| Workflow (LangGraph) | 8.5 | Áp dụng Agentic state machine cực kỳ bài bản. |
| RAG | 8.5 | Kiến trúc interface xuất sắc, kỹ thuật Advanced RAG (HyDE, Rerank) xịn, nhưng implementation còn hard-code. |
| Validation & Memory | 8.0 | Có Telemetry, LLM Judge hay, nhưng cách lưu trữ chưa tối ưu. |
| Platform / Domain | 9.0 | Ý tưởng Capability Registry plugin quá tốt cho mở rộng kinh doanh. |
| **Hackathon Readiness** | **10** | Demo mượt, concept sắc bén, dễ thuyết phục giám khảo. |
| **Production Readiness**| **6.5** | Cần giải quyết Tech Debt (Auth, DB, Security) trước khi live. |

---

## PHẦN 18: ROADMAP (SPRINT TIẾP THEO)

**Sprint 1: Technical Foundation (Dọn nợ kỹ thuật)**
1. Tích hợp PostgreSQL và SQLAlchemy thay cho SQLite.
2. Thiết lập Authentication (JWT / OAuth2).
3. Gỡ bỏ hard-code API Keys và cấu hình qua `.env` toàn diện.

**Sprint 2: RAG & Parser Enhancement**
1. Triển khai Async hoàn toàn cho các tác vụ I/O (File parsing, API gọi LLM).
2. Viết parser hoàn chỉnh cho DOCX và Excel (có support Tables).
3. Triển khai Semantic Caching với Redis.

**Sprint 3: Enterprise Features**
1. Giao diện Admin quản trị Domain Packs, Rules, và Users.
2. Dashboard Monitoring chuyên sâu từ dữ liệu Telemetry.
3. Multi-tenant support.

---

## PHẦN 19: KẾT LUẬN

**Câu hỏi: Nếu tôi là CTO, tôi có nghiệm thu hệ thống này không?**
**Trả lời: NGHIỆM THU (Với điều kiện)**

**Vì sao?**
Hệ thống chứng minh được tư duy thiết kế xuất sắc của đội ngũ phát triển. Từ góc độ **Architecture**, đội ngũ hiểu rất rõ sự khác biệt giữa "Làm một cái Chatbot" và "Làm một AI-Native Workflow Platform". Việc ứng dụng **LangGraph** (State Machine), **HyDE**, **Cross-Encoder Reranking**, và đặc biệt là kiến trúc plugin **Domain Packs** cho thấy tầm nhìn sản phẩm rất xa.

**Những điểm còn thiếu (Điều kiện nghiệm thu Production):**
Dự án mang đậm "vết tích" của một sản phẩm Hackathon: chạy nhanh, hard-code nhiều, bỏ qua Security (Auth) và Scalability (Local DB). Để đưa vào sử dụng thực tế (Production) cho doanh nghiệp, bắt buộc phải refactor lớp Data Persistence (sang PostgreSQL/Qdrant) và áp dụng các cơ chế xác thực, bảo mật tiêu chuẩn.

**Tổng kết:** Dự án là một bộ khung (Framework) cực kỳ tiềm năng. Nếu được đầu tư chuẩn hoá, đây hoàn toàn có thể trở thành một sản phẩm SaaS B2B sinh lời cao trong lĩnh vực Tự động hoá Quy trình Doanh nghiệp (AI-Powered BPA).
