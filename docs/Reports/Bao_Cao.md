# 📋 RAG ARCHITECTURE REVIEW — AI Business Workflow Copilot

> **Dự án**: AI Business Workflow Copilot (hackathon-boilerplate)  
> **Reviewer**: Principal AI Architect / Enterprise Solution Architect  
> **Ngày review**: 2026-07-01 (Rev.2 — Cập nhật sau CTO Feedback)  
> **Phiên bản source code**: 2.0.0 (theo `main.py`)  
> **Tổng số file source code đã đọc**: 32 files (100% codebase)  
> **Phương pháp đánh giá**: Dual-Lens — Hackathon Boilerplate + Enterprise Production  
> **Lưu ý quan trọng**: Báo cáo này đánh giá dự án qua **hai góc nhìn**: (1) Là hackathon boilerplate — đánh giá tiềm năng và quyết định kiến trúc, (2) Là enterprise system — đánh giá production readiness. Điểm số được phân tách rõ ràng.

---

## 📑 MỤC LỤC

- [Nghiên cứu Agentic RAG — Cơ sở đánh giá](#nghiên-cứu-agentic-rag--cơ-sở-đánh-giá)
- [PHẦN 1 — Tổng quan dự án](#phần-1--tổng-quan-dự-án)
- [PHẦN 2 — Kiến trúc tổng thể](#phần-2--kiến-trúc-tổng-thể)
- [PHẦN 3 — Cấu trúc thư mục](#phần-3--cấu-trúc-thư-mục)
- [PHẦN 4 — AI Layer](#phần-4--ai-layer)
- [PHẦN 5 — Phân tích toàn bộ hệ thống RAG](#phần-5--phân-tích-toàn-bộ-hệ-thống-rag)
- [PHẦN 6 — Công nghệ sử dụng](#phần-6--công-nghệ-sử-dụng)
- [PHẦN 7 — Đánh giá Business](#phần-7--đánh-giá-business)
- [PHẦN 8 — Đã hoàn thiện](#phần-8--đã-hoàn-thiện)
- [PHẦN 9 — Đang làm](#phần-9--đang-làm)
- [PHẦN 10 — Chưa triển khai](#phần-10--chưa-triển-khai)
- [PHẦN 11 — Technical Debt](#phần-11--technical-debt)
- [PHẦN 12 — Roadmap nâng cấp Enterprise](#phần-12--roadmap-nâng-cấp-enterprise)
- [PHẦN 13 — Kết luận CTO](#phần-13--kết-luận-cto)
- [PHẦN 14 — Business Architecture (EUDR/Agriculture)](#phần-14--business-architecture)
- [PHẦN 15 — Knowledge Engineering](#phần-15--knowledge-engineering)
- [PHẦN 16 — AI Evolution Roadmap (L0 → L7)](#phần-16--ai-evolution-roadmap)
- [PHẦN 17 — Cost Analysis](#phần-17--cost-analysis)
- [PHẦN 18 — Judge Perspective (Vietnam AI Challenge)](#phần-18--judge-perspective)

---

## Nghiên cứu Agentic RAG — Cơ sở đánh giá

### Phân loại các cấp độ RAG hiện đại

Trước khi đánh giá dự án, cần xác lập rõ các cấp độ kiến trúc RAG (từ thấp đến cao):

| Cấp độ | Kiến trúc | Đặc điểm chính |
|--------|-----------|-----------------|
| L0 | **Naive RAG** | Query → Embed → Retrieve → Generate. Không rewrite, không filter |
| L1 | **Traditional RAG** | Có chunking cơ bản, metadata filter, top-k retrieval |
| L2 | **Advanced RAG** | Pre-retrieval optimization (query rewrite), post-retrieval reranking, hybrid search |
| L3 | **Modular RAG** | Pipeline có thể plug-in/unplug từng module: parser, chunker, reranker, generator |
| L4 | **Corrective RAG (CRAG)** | Có self-verification: kiểm tra relevance của context, fallback nếu context không đủ |
| L5 | **Self-RAG** | LLM tự quyết định có cần retrieve hay không, tự đánh giá output |
| L6 | **Adaptive RAG** | Routing thông minh: phân loại query → chọn strategy (direct answer / retrieve / multi-hop) |
| L7 | **Agentic RAG** | Agent tự lên kế hoạch, tự quyết định tool nào cần gọi, multi-step retrieval, reflection, planning |
| L8 | **Graph RAG** | Knowledge Graph + Vector DB, entity-relation reasoning |

### Đánh giá: Dự án hiện tại thuộc cấp độ nào?

**Kết luận: Dự án hiện tại ở cấp L0–L1 (Naive RAG → Traditional RAG sơ khai)**

**Lý do (dựa trên source code):**

1. **Pipeline hiện tại**: Query → ChromaDB similarity search → Inject context vào prompt → Gemini generate
   - Đây chính xác là Naive RAG pattern
2. **Chunking**: Chỉ dùng `split("\n\n")` — chia theo đoạn trống. Không phải Recursive, Semantic, hay bất kỳ chiến lược nào có cấu trúc
3. **Không có Query Rewrite**: Query gốc đi thẳng vào ChromaDB, không qua bất kỳ xử lý nào
4. **Không có Reranking**: Kết quả từ ChromaDB trả về theo distance score, không có cross-encoder reranking
5. **Không có Agent Planning**: `AgricultureAgent.ask()` là hàm tuần tự cứng (retrieve → build context → generate), không có reflection, không có tool calling
6. **Không có Corrective/Self mechanism**: Không kiểm tra relevance, không fallback, không retry
7. **Không có LangGraph workflow**: Mặc dù `langgraph` có trong `requirements.txt`, nhưng **không có bất kỳ file nào import hoặc sử dụng langgraph**
8. **Không có PyTorch inference**: Mặc dù `torch`, `sentence-transformers`, `transformers` có trong `requirements.txt`, nhưng **không có bất kỳ file nào import hoặc sử dụng chúng**

> ⚠️ **Cảnh báo nghiêm trọng**: `requirements.txt` liệt kê nhiều dependency (LangGraph, PyTorch, SentenceTransformers) nhưng source code **không sử dụng bất kỳ dependency nào trong số đó**. Đây là ghost dependencies.

---

## PHẦN 1 — Tổng quan dự án

### Mục tiêu dự án
Theo source code (`main.py` title: "AI Business Workflow Copilot API"), dự án hướng đến xây dựng một **RAG-powered AI Business Agent Platform** hỗ trợ trả lời câu hỏi chuyên ngành dựa trên tài liệu nội bộ, với kiến trúc "domain pack" cho phép mở rộng theo từng lĩnh vực kinh doanh.

### Kiến trúc
- **Monolithic Backend** (FastAPI) kết nối trực tiếp với ChromaDB
- **SPA Frontend** (Next.js 15 + React 19) giao tiếp qua REST API
- **Không có microservice, không có queue, không có cache layer**

### Business Value
- Chatbot AI nông nghiệp cơ bản: hỏi đáp dựa trên tài liệu đã nạp
- Hỗ trợ ingest text thủ công qua API
- **Chưa có giá trị enterprise**: Không multi-tenant, không auth, không audit trail

### AI Value
- RAG pipeline đơn giản nhất (Naive RAG)
- Embedding: Gemini text-embedding-004
- Generation: Gemini 2.0 Flash
- **Chưa có AI workflow phức tạp**: Không agent planning, không tool calling, không reflection

### Domain
- Hiện tại: **Agriculture** (duy nhất)
- Domain Pack pattern đã thiết kế nhưng chỉ có 1 domain

### AI Workflow
```
User Query → API Endpoint → CoreRetriever.retrieve() → ChromaDB.query() → AgricultureAgent.ask() → GeminiLLM.generate() → Response
```
- Workflow tuần tự, cứng, không có branching hay conditional logic

### Core Platform
| Component | File | Status |
|-----------|------|--------|
| FastAPI Server | `main.py` | ✅ Hoạt động |
| RAG Endpoint | `rag/api/rag_endpoints.py` | ✅ Hoạt động |
| Embedding Provider | `rag/providers/gemini_embedding.py` | ✅ Hoạt động |
| LLM Provider | `rag/providers/gemini_llm.py` | ✅ Hoạt động |
| Vector Store | `rag/vectorstores/chroma_store.py` | ✅ Hoạt động |
| Retriever | `rag/retrievers/core_retriever.py` | ✅ Hoạt động |
| Data Models | `rag/models.py` | ✅ Hoạt động |

### Domain Pack
| Pack | Agent File | Status |
|------|-----------|--------|
| Agriculture | `domain_packs/agriculture/agent.py` | ✅ Cơ bản hoạt động |
| Healthcare | — | ❌ Chưa triển khai |
| Education | — | ❌ Chưa triển khai |
| Government | — | ❌ Chưa triển khai |

---

## PHẦN 2 — Kiến trúc tổng thể

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Frontend - Next.js 15"
        FE_PAGE["page.tsx - Chat UI"]
        FE_MOTION["modules/ui/motion/ - 6 Animation Components"]
        FE_CSS["globals.css - Dark Premium Theme"]
    end

    subgraph "Backend - FastAPI"
        MAIN["main.py - FastAPI Entry Point"]
        RAG_API["rag/api/rag_endpoints.py - 3 Endpoints: status, chat, ingest"]
        
        subgraph "RAG Core"
            RETRIEVER["retrievers/core_retriever.py - CoreRetriever"]
            MODELS["models.py - Chunk, RetrievalResult"]
        end

        subgraph "Providers"
            EMBED["providers/gemini_embedding.py - GeminiEmbeddingProvider"]
            LLM["providers/gemini_llm.py - GeminiLLM"]
        end

        subgraph "Vector Store"
            CHROMA["vectorstores/chroma_store.py - ChromaVectorStore"]
        end

        subgraph "Domain Packs"
            AGRI["agriculture/agent.py - AgricultureAgent"]
        end
    end

    subgraph "External Services"
        GEMINI_API["Google Gemini API - text-embedding-004, gemini-2.0-flash"]
    end

    subgraph "Storage"
        CHROMA_DB[("ChromaDB Persistent - .chroma_db/")]
    end

    FE_PAGE -->|"POST /api/rag/chat/agriculture"| RAG_API
    FE_PAGE -->|"POST /api/rag/ingest"| RAG_API
    
    RAG_API --> AGRI
    AGRI --> RETRIEVER
    RETRIEVER --> CHROMA
    CHROMA --> CHROMA_DB
    CHROMA --> EMBED
    EMBED --> GEMINI_API
    AGRI --> LLM
    LLM --> GEMINI_API
```

### RAG Data Flow Diagram

```mermaid
sequenceDiagram
    participant U as User Browser
    participant FE as Next.js Frontend
    participant API as FastAPI /api/rag
    participant AGENT as AgricultureAgent
    participant RET as CoreRetriever
    participant VS as ChromaVectorStore
    participant EMBED as GeminiEmbedding
    participant LLM as GeminiLLM
    participant GEMINI as Google Gemini API
    participant DB as ChromaDB Disk

    U->>FE: Nhập câu hỏi
    FE->>API: POST /chat/agriculture query
    API->>AGENT: agent.ask query
    AGENT->>RET: retriever.retrieve query top_k=3
    RET->>VS: vector_store.query query_text top_k
    VS->>EMBED: embed_query query_text
    EMBED->>GEMINI: embed_content task=retrieval_query
    GEMINI-->>EMBED: embedding vector
    VS->>DB: collection.query query_texts n_results
    DB-->>VS: documents distances metadatas
    VS-->>RET: RetrievalResult list
    RET-->>AGENT: ranked results
    AGENT->>AGENT: Build context from chunks
    AGENT->>LLM: generate full_prompt
    LLM->>GEMINI: generate_content prompt
    GEMINI-->>LLM: response text
    LLM-->>AGENT: answer
    AGENT-->>API: answer string
    API-->>FE: query answer domain
    FE-->>U: Hiển thị câu trả lời
```

### Không có các layer sau (xác minh từ source code):
- ❌ **PyTorch Layer**: Không có file nào import `torch`
- ❌ **LangGraph Layer**: Không có file nào import `langgraph`
- ❌ **Rule Engine**: Không có file nào chứa rule engine logic
- ❌ **Audit Layer**: Không có logging/audit system
- ❌ **Database SQL/NoSQL**: Chỉ có ChromaDB (vector store)
- ❌ **Queue System**: Không có
- ❌ **External API Integration**: Chỉ có Google Gemini API

---

## PHẦN 3 — Cấu trúc thư mục

```
hackathon-boilerplate/
├── .gitignore                          # Git ignore config
├── backend/
│   ├── .env                            # Environment variables (GEMINI_API_KEY)
│   ├── .env.example                    # Template cho .env
│   ├── main.py                         # FastAPI entry point, CORS, router mount
│   ├── requirements.txt                # Python dependencies (có ghost deps)
│   ├── domain_packs/
│   │   ├── __init__.py                 # Package marker
│   │   └── agriculture/
│   │       ├── __init__.py             # Package marker
│   │       └── agent.py               # AgricultureAgent class
│   └── rag/
│       ├── __init__.py                 # Package marker
│       ├── models.py                   # Pydantic: Chunk, RetrievalResult
│       ├── api/
│       │   ├── __init__.py             # Package marker
│       │   └── rag_endpoints.py        # FastAPI router: /status, /chat, /ingest
│       ├── providers/
│       │   ├── __init__.py             # Package marker
│       │   ├── gemini_embedding.py     # GeminiEmbeddingProvider class
│       │   └── gemini_llm.py           # GeminiLLM class
│       ├── retrievers/
│       │   ├── __init__.py             # Package marker
│       │   └── core_retriever.py       # CoreRetriever class
│       └── vectorstores/
│           ├── __init__.py             # Package marker
│           └── chroma_store.py         # ChromaVectorStore class
└── frontend/
    ├── next.config.mjs                 # Next.js config (minimal)
    ├── package.json                    # Frontend deps: next, react, framer-motion
    ├── tsconfig.json                   # TypeScript config
    └── src/
        ├── app/
        │   ├── globals.css             # 401 lines CSS - Dark premium theme
        │   ├── layout.tsx              # Root layout
        │   └── page.tsx                # Main chat page (208 lines)
        └── modules/
            └── ui/
                └── motion/
                    ├── AnimatedCounter.tsx
                    ├── BreathingDot.tsx
                    ├── MagneticButton.tsx
                    ├── SpotlightCard.tsx
                    ├── StaggerContainer.tsx
                    └── TextScramble.tsx
```

### Phân tích từng thư mục

| Thư mục | Vai trò | Quan hệ | Clean Architecture? | AI-Native? |
|---------|---------|---------|---------------------|------------|
| `backend/` | Entry point, API server | Chứa toàn bộ backend | ⚠️ Tạm chấp nhận cho prototype | ❌ Không |
| `backend/rag/` | RAG core package | Được mount bởi `main.py` | ⚠️ Modular nhưng thiếu abstraction layer | ⚠️ Sơ khai |
| `backend/rag/api/` | REST endpoints | Gọi `providers`, `retrievers`, `vectorstores` | ⚠️ Endpoint trực tiếp khởi tạo objects | ❌ Không có DI |
| `backend/rag/providers/` | LLM và Embedding | Được dùng bởi `api/` và `vectorstores/` | ❌ Không có interface/protocol | ❌ Không |
| `backend/rag/retrievers/` | Orchestrate retrieval | Gọi `vectorstores/` | ⚠️ Đơn giản, thiếu strategy pattern | ❌ Không |
| `backend/rag/vectorstores/` | ChromaDB wrapper | Gọi `providers/embedding` | ⚠️ Tight coupling với ChromaDB | ❌ Không |
| `backend/domain_packs/` | Domain agents | Gọi `retriever` + `llm` | ✅ Ý tưởng tốt, pattern mở rộng | ⚠️ Sơ khai |
| `frontend/src/app/` | Next.js pages | Gọi Backend API | ✅ Chuẩn Next.js App Router | N/A |
| `frontend/src/modules/ui/motion/` | Animation components | **Chưa được sử dụng** trong page.tsx | ✅ Code sạch | N/A |

### Đánh giá Clean Architecture
- **Điểm mạnh**: Separation of concerns cơ bản (providers / retrievers / vectorstores / domain_packs)
- **Điểm yếu nghiêm trọng**: 
  - Không có interface/protocol/abstract class → tight coupling
  - `rag_endpoints.py` trực tiếp khởi tạo tất cả objects trong `_get_ctx()` → vi phạm Dependency Inversion
  - Không có Dependency Injection container
  - Không có configuration management layer

### Đánh giá AI-Native
- **KHÔNG phải AI-Native architecture**. Đây là một web app truyền thống có thêm API gọi LLM
- AI-Native yêu cầu: Agent orchestration, tool registry, memory management, feedback loop, evaluation pipeline → **Tất cả đều chưa có**

---

## PHẦN 4 — AI Layer

### 4.1 LLM

| Thuộc tính | Giá trị | Source |
|-----------|---------|--------|
| Model | `gemini-2.0-flash` | `gemini_llm.py:16` |
| Provider | Google Generative AI SDK | `google-generativeai` package |
| API Key | `GOOGLE_API_KEY` env var | `gemini_llm.py:18` |
| Fallback model | Không có | — |
| Streaming | ❌ Không | `generate_content()` trả về full response |
| Temperature control | ❌ Không | Không có parameter |
| Token limit management | ❌ Không | Không có |
| Rate limiting | ❌ Không | Không có |
| Error handling | Cơ bản | Bắt Exception chung, trả string lỗi |

**Lưu ý quan trọng**: `.env` dùng key `GEMINI_API_KEY` nhưng code đọc `GOOGLE_API_KEY` → **Bug tiềm tàng** (nếu user set theo `.env` template sẽ không hoạt động).

### 4.2 Prompt

Có 2 prompt template trong source code:

**Prompt 1 — AgricultureAgent.SYSTEM_PROMPT** (`agent.py:11-17`):
```
Bạn là chuyên gia tư vấn nông nghiệp AI với kiến thức sâu rộng. 
Hãy trả lời câu hỏi dựa trên ngữ cảnh tài liệu được cung cấp. 
Nếu ngữ cảnh không chứa đủ thông tin, hãy trả lời dựa trên kiến thức 
chung về nông nghiệp và ghi chú rõ rằng thông tin không đến từ tài liệu nội bộ. 
Trả lời bằng tiếng Việt, rõ ràng, có cấu trúc, và thực tiễn.
```

**Prompt 2 — GeminiLLM.generate()** (`gemini_llm.py:31-36`):
```
Dựa trên ngữ cảnh sau đây, hãy trả lời câu hỏi:
--- NGỮ CẢNH ---
{context}
--- CÂU HỎI ---
{prompt}
--- TRẢ LỜI ---
```

**Đánh giá Prompt Engineering:**
- ❌ Prompt hardcoded, không externalize
- ❌ Không có few-shot examples
- ❌ Không có output format specification
- ❌ Không có guardrails (anti-hallucination instructions)
- ❌ Không có citation instruction
- ⚠️ Agent prompt cho phép LLM "trả lời dựa trên kiến thức chung" → **rủi ro hallucination cao**

### 4.3 LangGraph
- **KHÔNG ĐƯỢC SỬ DỤNG**
- `langgraph` có trong `requirements.txt` nhưng không có file nào import hoặc sử dụng
- Không có state graph, không có node, không có edge definition

### 4.4 Agent
- **AgricultureAgent** (`domain_packs/agriculture/agent.py`): 54 dòng
- Pattern: Procedural (không phải agentic)
  - Bước 1: Retrieve
  - Bước 2: Build context
  - Bước 3: Build prompt
  - Bước 4: Call LLM
- **Không có**: Tool calling, reflection, planning, multi-step reasoning, memory, state management

### 4.5 Tool
- ❌ Không có tool system
- ❌ Không có tool registry
- ❌ Không có function calling

### 4.6 PyTorch
- **KHÔNG ĐƯỢC SỬ DỤNG**
- `torch>=2.0.0`, `sentence-transformers>=2.2.0`, `transformers>=4.30.0` có trong `requirements.txt`
- Không có file nào import hoặc sử dụng các package này
- **Ghost dependency**: Tăng install time và disk space vô ích

### 4.7 OCR
- ❌ Không có OCR implementation
- `Pillow>=10.0.0` trong requirements nhưng không được sử dụng
- `PyMuPDF>=1.23.0` trong requirements nhưng không được sử dụng

### 4.8 Structured Extraction
- ❌ Không có structured data extraction
- Không có JSON schema enforcement trên LLM output

### 4.9 Rule Engine
- ❌ Không có rule engine
- Không có business rule validation
- Không có conditional logic ngoài simple if-else

### 4.10 HITL (Human-in-the-Loop)
- ❌ Không có HITL mechanism
- Không có approval workflow
- Không có feedback collection

### 4.11 Audit
- ❌ Không có audit logging
- Không có request/response logging (chỉ có print statements)
- Không có traceability

---

## PHẦN 5 — Phân tích toàn bộ hệ thống RAG

### 5.1 Kiến trúc RAG

**Phân loại: NAIVE RAG (L0)**

| Đặc điểm | Naive RAG | Dự án hiện tại | Kết luận |
|-----------|-----------|----------------|----------|
| Query → Embed → Retrieve → Generate | ✅ | ✅ | Match |
| Query rewrite | ❌ | ❌ | Match |
| Reranking | ❌ | ❌ | Match |
| Hybrid search | ❌ | ❌ | Match |
| Self-verification | ❌ | ❌ | Match |
| Agent planning | ❌ | ❌ | Match |
| Tool calling | ❌ | ❌ | Match |
| Multi-step retrieval | ❌ | ❌ | Match |

**Kết luận**: 100% match Naive RAG pattern. Không có bất kỳ đặc điểm nào của Advanced, Modular, Corrective, Adaptive, hay Agentic RAG.

### 5.2 Ingestion Pipeline

**Hiện tại chỉ có text ingestion qua API endpoint:**

```mermaid
graph TD
    A["POST /api/rag/ingest - text, domain, source_name"] --> B["Split by paragraph double newline"]
    B --> C["Create Chunk objects with UUID + metadata"]
    C --> D["ChromaVectorStore.add_chunks"]
    D --> E["ChromaDB auto-embed via GeminiEmbeddingProvider"]
    E --> F["Persistent storage .chroma_db/"]
```

**Chi tiết từng bước:**

| Bước | Có/Không | Implementation | File:Line |
|------|----------|---------------|-----------|
| Upload | ⚠️ Text only via API | POST body JSON | `rag_endpoints.py:94-130` |
| Parser (PDF/DOCX/Excel) | ❌ | Không có | — |
| OCR | ❌ | Không có | — |
| Cleaning | ❌ | Chỉ `strip()` | `rag_endpoints.py:101` |
| Chunking | ⚠️ Naive split | `text.split("\n\n")` | `rag_endpoints.py:101` |
| Embedding | ✅ | Gemini text-embedding-004 | Via ChromaDB embedding function |
| Vector Store | ✅ | ChromaDB PersistentClient | `chroma_store.py:32` |
| Metadata | ⚠️ Minimal | `{domain, source}` only | `rag_endpoints.py:113` |
| Index | ✅ | ChromaDB auto-index | Implicit |
| Search | ✅ | ChromaDB similarity search | `chroma_store.py:59-89` |

### 5.3 Parser

| Format | Parser | Status | Source |
|--------|--------|--------|--------|
| Plain Text | `str.split()` | ✅ Cơ bản | `rag_endpoints.py:101` |
| PDF | — | ❌ Không có (PyMuPDF in requirements but unused) | — |
| DOCX | — | ❌ Không có | — |
| Excel/CSV | — | ❌ Không có (openpyxl in requirements but unused) | — |
| Image | — | ❌ Không có (Pillow in requirements but unused) | — |
| Website/HTML | — | ❌ Không có (beautifulsoup4 in requirements but unused) | — |
| GeoJSON | — | ❌ Không có | — |
| API | — | ❌ Không có | — |
| Email | — | ❌ Không có | — |
| Markdown | — | ❌ Không có | — |

**Kết luận**: Chỉ hỗ trợ plain text qua API. Tất cả parser library trong requirements.txt là ghost dependencies.

### 5.4 Chunking

| Thuộc tính | Giá trị | Source |
|-----------|---------|--------|
| Chiến lược | **Paragraph split** (`split("\n\n")`) | `rag_endpoints.py:101` |
| Chunk Size | Không kiểm soát | Phụ thuộc vào input |
| Overlap | ❌ Không có | — |
| Recursive | ❌ | — |
| Semantic | ❌ | — |
| Sliding Window | ❌ | — |
| Header-based | ❌ | — |
| Markdown-aware | ❌ | — |
| Parent-Child | ❌ | — |
| Table-aware | ❌ | — |
| Configurable | ❌ | Hardcoded logic |

**Đánh giá**: Chunking hiện tại là mức thấp nhất có thể. Không kiểm soát kích thước chunk, không overlap, không có chiến lược phân đoạn thông minh.

### 5.5 Metadata

**Metadata hiện đang lưu trữ:**

| Field | Có | Source |
|-------|-----|--------|
| `domain` | ✅ | `rag_endpoints.py:113` |
| `source` (source_name) | ✅ | `rag_endpoints.py:113` |

**Metadata THIẾU (quan trọng cho enterprise):**

| Field | Cần thiết | Mức độ |
|-------|-----------|--------|
| `document_id` | ✅ | P0 — Có trong Chunk model nhưng không lưu vào metadata |
| `version` | ✅ | P0 |
| `created_at` | ✅ | P0 |
| `updated_at` | ✅ | P0 |
| `owner` / `uploaded_by` | ✅ | P1 |
| `country` | ✅ | P1 |
| `business_unit` | ✅ | P1 |
| `document_type` | ✅ | P1 |
| `language` | ✅ | P1 |
| `chunk_index` | ✅ | P1 — Có trong Chunk model nhưng không lưu vào ChromaDB metadata |
| `total_chunks` | ✅ | P2 |
| `page_number` | ✅ | P2 |
| `confidence_score` | ✅ | P2 |
| `tags` | ✅ | P2 |
| `farm` / `supplier` / `coffee_lot` | Domain-specific | P2 |
| `risk_level` | Domain-specific | P2 |
| `QR_code` | Domain-specific | P3 |

**Vấn đề**: Chunk model có các field `document_id`, `knowledge_item_id`, `chunk_index` nhưng chúng **không được lưu vào ChromaDB metadata**. Khi retrieve, các field này bị mất (`document_id=""`, `knowledge_item_id=""`, `chunk_index=0` — xem `chroma_store.py:71-76`).

### 5.6 Embedding

| Thuộc tính | Giá trị | Source |
|-----------|---------|--------|
| Model | `models/text-embedding-004` (Google Gemini) | `gemini_embedding.py:17` |
| Dimension | 768 (mặc định của text-embedding-004) | Implicit |
| Task type (document) | `retrieval_document` | `gemini_embedding.py:33` |
| Task type (query) | `retrieval_query` | `gemini_embedding.py:42` |
| Batch support | ✅ (sequential loop) | `gemini_embedding.py:46-48` |
| Local model (PyTorch) | ❌ Không dùng | `torch`, `sentence-transformers` là ghost deps |

**Đánh giá**: Embedding sử dụng cloud API (Google Gemini) — phụ thuộc hoàn toàn vào internet và API key. Batch embedding là sequential loop (chậm, không async, không parallel).

### 5.7 Vector Database

| Thuộc tính | Giá trị | Source |
|-----------|---------|--------|
| Database | **ChromaDB** | `chroma_store.py:7` |
| Client type | `PersistentClient` | `chroma_store.py:32` |
| Storage path | `.chroma_db/` (relative) | `rag_endpoints.py:51` |
| Collection name | `rag_core` | `rag_endpoints.py:55` |
| Embedding function | Custom bridge → GeminiEmbeddingProvider | `chroma_store.py:11-18` |

**Operations:**

| Operation | Method | Có | Source |
|-----------|--------|-----|--------|
| Add/Upsert | `add_chunks()` | ✅ | `chroma_store.py:42-57` |
| Query (similarity) | `query()` | ✅ | `chroma_store.py:59-89` |
| Delete collection | `delete_collection()` | ✅ | `chroma_store.py:91-94` |
| Count | `count` property | ✅ | `chroma_store.py:96-99` |
| Update individual | — | ❌ | Không có |
| Delete individual | — | ❌ | Không có |
| Metadata filter | — | ❌ | `filters` parameter in CoreRetriever nhưng **không truyền vào ChromaDB query** |

**Bug xác định**: `CoreRetriever.retrieve()` nhận `filters` parameter (`core_retriever.py:20`) nhưng `ChromaVectorStore.query()` **KHÔNG có** `filters` parameter (`chroma_store.py:59`). Filter bị bỏ qua hoàn toàn.

### 5.8 Retrieval

| Chiến lược | Có | Source |
|-----------|-----|--------|
| Similarity Search (cosine) | ✅ | ChromaDB default |
| Hybrid Search (BM25 + vector) | ❌ | — |
| Metadata Filter | ❌ (parameter exists but not passed) | Bug |
| Keyword Search | ❌ | — |
| BM25 | ❌ | — |
| Top-K | ✅ (default=3) | `core_retriever.py:19` |
| Threshold/Score filtering | ❌ | — |
| Re-ranking | ❌ | — |
| MMR (Maximum Marginal Relevance) | ❌ | — |

**Scoring**: `score = 1.0 - distance` (`core_retriever.py:37`) — basic inverse distance scoring, không có normalization.

### 5.9 Context Builder

| Thuộc tính | Có | Source |
|-----------|-----|--------|
| Context from chunks | ✅ | `agent.py:30-37` |
| Source attribution | ✅ | `[Nguồn {i} — {source}]` format |
| Business context injection | ❌ | — |
| Metadata injection | ⚠️ Chỉ source name | — |
| History/Memory | ❌ | — |
| Rule injection | ❌ | — |
| Evidence tracking | ❌ | — |
| Context window management | ❌ | Không kiểm soát context length |
| Dynamic context | ❌ | — |

### 5.10 Agentic RAG

| Capability | Có | Source |
|-----------|-----|--------|
| Agent Planner | ❌ | — |
| Reflection | ❌ | — |
| Tool Calling | ❌ | — |
| Query Rewrite | ❌ | — |
| Multi-step Retrieval | ❌ | — |
| Self Verification | ❌ | — |
| Citation | ❌ | — |
| Adaptive Retrieval | ❌ | — |
| Dynamic Context | ❌ | — |
| Routing Agent | ❌ | — |
| Memory/State | ❌ | — |
| Feedback Loop | ❌ | — |

**Kết luận**: **KHÔNG CÓ BẤT KỲ tính năng Agentic nào.** Mặc dù class tên là "Agent", pattern thực tế là procedural function call, không phải agent architecture.

### 5.11 Knowledge Base

| Thuộc tính | Giá trị |
|-----------|---------|
| Storage | ChromaDB PersistentClient (local disk) |
| Format | Vector embeddings + raw text |
| Location | `.chroma_db/` directory |
| Pre-loaded knowledge | ❌ Không có — empty database |
| Knowledge files (MD/JSON/CSV) | ❌ Không có |
| Knowledge graph | ❌ Không có |
| Structured KB | ❌ Không có |

**Đánh giá**: Knowledge base hoàn toàn trống. Dữ liệu chỉ có khi user ingest qua API. Không có pre-loaded domain knowledge.

### 5.12 Data Flow — Sequence Diagram

```mermaid
sequenceDiagram
    participant USER as User
    participant FE as Frontend
    participant INGEST as /api/rag/ingest
    participant CHAT as /api/rag/chat
    participant VS as ChromaVectorStore
    participant EMBED as GeminiEmbedding
    participant LLM as GeminiLLM

    Note over USER,LLM: INGESTION FLOW
    USER->>FE: Paste text
    FE->>INGEST: POST text domain
    INGEST->>INGEST: Split by double newline
    INGEST->>INGEST: Create Chunk objects
    INGEST->>VS: add_chunks
    VS->>EMBED: embed_batch texts
    EMBED->>EMBED: Call Gemini API per text
    VS->>VS: Store in ChromaDB

    Note over USER,LLM: QUERY FLOW
    USER->>FE: Ask question
    FE->>CHAT: POST query top_k
    CHAT->>VS: query query_text top_k=3
    VS->>VS: ChromaDB similarity search
    VS-->>CHAT: RetrievalResult list
    CHAT->>CHAT: Build context from results
    CHAT->>LLM: generate system_prompt + context + query
    LLM->>LLM: Call Gemini API
    LLM-->>CHAT: answer text
    CHAT-->>FE: query answer domain
    FE-->>USER: Display answer
```

### 5.13 RAG Evaluation

| Metric | Có | Source |
|--------|-----|--------|
| Ground Truth dataset | ❌ | — |
| Recall@K | ❌ | — |
| Precision@K | ❌ | — |
| Faithfulness | ❌ | — |
| Hallucination detection | ❌ | — |
| Latency tracking | ❌ | — |
| MRR (Mean Reciprocal Rank) | ❌ | — |
| Hit Rate | ❌ | — |
| RAGAS framework | ❌ | — |
| Custom eval pipeline | ❌ | — |

**Kết luận**: **KHÔNG CÓ BẤT KỲ RAG evaluation nào.** Không thể đo lường chất lượng retrieval hay generation.

### 5.14 Khả năng mở rộng

**Nếu thêm domain mới (Healthcare, Education, Government, Agriculture mở rộng, SME):**

| Hạng mục | Cần sửa code? | Chi tiết |
|----------|---------------|----------|
| Thêm Domain Agent mới | ✅ Phải viết code mới | Tạo thư mục + agent file mới |
| Mount endpoint mới | ✅ Phải sửa `rag_endpoints.py` | Thêm route + lazy init |
| Thêm collection ChromaDB mới | ⚠️ Tùy chọn | Hiện tất cả dùng chung 1 collection |
| Thay đổi prompt | ✅ Phải sửa code | Prompt hardcoded trong agent |
| Thêm parser mới | ✅ Phải viết code mới | Chưa có parser framework |

**Đánh giá**: Pattern "Domain Pack" là ý tưởng tốt nhưng **CHƯA THỰC SỰ PLUGGABLE**:
- Không có Domain Pack registry
- Không có auto-discovery
- Phải hardcode import + mount trong `rag_endpoints.py`
- Không có shared base class với interface chuẩn

### 5.15 Đánh giá tổng hợp RAG

| Hạng mục | Điểm (0-10) | Ghi chú |
|----------|-------------|---------|
| Architecture | 2/10 | Naive RAG, không modular, không pluggable |
| Knowledge Engineering | 1/10 | Không có pre-loaded KB, không có knowledge graph |
| Parser | 1/10 | Chỉ plain text split |
| Chunking | 1/10 | `split("\n\n")` — primitive nhất |
| Metadata | 1/10 | Chỉ 2 fields, mất data khi retrieve |
| Embedding | 5/10 | Google Gemini API hoạt động tốt, nhưng no fallback |
| Retriever | 2/10 | Similarity search only, bug filter |
| VectorDB | 4/10 | ChromaDB hoạt động, có persistence |
| Context Builder | 3/10 | Có source attribution, thiếu mọi thứ khác |
| Agentic | 0/10 | Không có bất kỳ tính năng agentic nào |
| Evaluation | 0/10 | Không có |
| Scalability | 2/10 | Domain pack pattern nhưng not pluggable |
| Maintainability | 3/10 | Code sạch nhưng thiếu tests, no CI/CD |
| Production Ready | 1/10 | Thiếu auth, logging, error handling, rate limiting |
| Hackathon Ready | 3/10 | Demo được nhưng chức năng quá cơ bản |

**TỔNG ĐIỂM RAG: 29/150 (19.3%)**

---

## PHẦN 6 — Công nghệ sử dụng

### Đang sử dụng thực tế (xác minh từ import statements)

| Layer | Technology | Version | Sử dụng thực tế |
|-------|-----------|---------|-----------------|
| **Frontend** | Next.js | 15.3.4 | ✅ |
| | React | 19.1.0 | ✅ |
| | TypeScript | 5.8.3 | ✅ |
| | Framer Motion | 12.12.2 | ⚠️ Import nhưng motion components chưa dùng trong page |
| | react-markdown | 10.1.0 | ❌ Không import trong source |
| **Backend** | FastAPI | latest | ✅ |
| | Uvicorn | latest | ✅ |
| | Pydantic | latest | ✅ |
| | python-dotenv | latest | ✅ |
| | python-multipart | latest | ❌ Không import |
| **AI/LLM** | Google Generative AI SDK | latest | ✅ |
| | Gemini 2.0 Flash | — | ✅ (generation) |
| | Gemini text-embedding-004 | — | ✅ (embedding) |
| **VectorDB** | ChromaDB | latest | ✅ |
| **Ghost Dependencies** | | | |
| | LangGraph | latest | ❌ Không sử dụng |
| | LangChain Core | latest | ❌ Không sử dụng |
| | LangChain OpenAI | latest | ❌ Không sử dụng |
| | PyTorch | >=2.0.0 | ❌ Không sử dụng |
| | SentenceTransformers | >=2.2.0 | ❌ Không sử dụng |
| | Transformers HuggingFace | >=4.30.0 | ❌ Không sử dụng |
| | PyMuPDF | >=1.23.0 | ❌ Không sử dụng |
| | openpyxl | >=3.1.0 | ❌ Không sử dụng |
| | beautifulsoup4 | >=4.12.0 | ❌ Không sử dụng |
| | Pillow | >=10.0.0 | ❌ Không sử dụng |
| | NumPy | latest | ❌ Không sử dụng |
| | colorama | latest | ❌ Không sử dụng |
| | pytest | latest | ❌ Không sử dụng (no test files) |

### KHÔNG CÓ (xác minh từ source code):

| Category | Missing |
|----------|---------|
| Database (SQL) | Không có PostgreSQL, MySQL, SQLite |
| Queue | Không có Redis, RabbitMQ, Celery |
| Cache | Không có Redis, Memcached |
| Storage (Object) | Không có S3, GCS, Azure Blob |
| DevOps | Không có Dockerfile, docker-compose, CI/CD |
| Testing | Không có test files (pytest in requirements nhưng 0 test files) |
| Monitoring | Không có Prometheus, Grafana, Sentry |
| Logging | Không có structured logging (chỉ print statements) |
| Authentication | Không có JWT, OAuth, API key auth |

---

## PHẦN 7 — Đánh giá Business

| Domain | Sẵn sàng? | Lý do |
|--------|-----------|-------|
| **Agriculture** | ⚠️ Demo only | Chatbot cơ bản, không có pre-loaded knowledge, không structured data, không EUDR compliance |
| **EUDR** | ❌ Chưa | Không có supply chain tracking, không có traceability, không có compliance rules |
| **SME** | ❌ Chưa | Không có multi-tenant, không auth, không billing |
| **Government** | ❌ Chưa | Không có security compliance, không audit, không data sovereignty |
| **Healthcare** | ❌ Chưa | Không có domain pack, không HIPAA compliance, không medical knowledge |
| **Education** | ❌ Chưa | Không có domain pack, không curriculum knowledge |

**Thiếu gì cho Enterprise:**
1. Authentication and Authorization
2. Multi-tenant architecture
3. Audit trail and compliance logging
4. Data encryption at rest and in transit
5. Rate limiting and quota management
6. Pre-loaded domain knowledge
7. Document management system
8. Structured business rules
9. Report/export functionality
10. Admin dashboard

---

## PHẦN 8 — Đã hoàn thiện

Dựa trên source code, các phần sau **ĐÃ HOẠT ĐỘNG** (không suy đoán):

- [x] FastAPI server với CORS, health check endpoint
- [x] REST API endpoints: `/api/rag/status`, `/api/rag/chat/agriculture`, `/api/rag/ingest`
- [x] GeminiEmbeddingProvider với `embed_text()`, `embed_query()`, `embed_batch()`
- [x] GeminiLLM với `generate()` có context injection
- [x] ChromaVectorStore với `add_chunks()`, `query()`, `delete_collection()`, `count`
- [x] CoreRetriever với `retrieve()` method
- [x] Chunk và RetrievalResult Pydantic models
- [x] AgricultureAgent với system prompt và RAG-based answering
- [x] Next.js 15 chat UI với dark premium theme
- [x] Chat interface: message history, input, suggestions, loading indicator, error handling
- [x] Frontend animation components (AnimatedCounter, BreathingDot, MagneticButton, SpotlightCard, StaggerContainer, TextScramble) — **viết xong nhưng chưa tích hợp vào page**

---

## PHẦN 9 — Đang làm

Dựa trên source code (code skeleton có nhưng chưa hoàn thiện):

- [ ] Domain Pack pattern — Có architecture nhưng chỉ 1 domain
- [ ] Metadata system — Chunk model có fields nhưng metadata bị mất khi roundtrip qua ChromaDB
- [ ] Filter-based retrieval — CoreRetriever nhận `filters` param nhưng không truyền xuống ChromaDB
- [ ] Frontend motion components — Viết xong nhưng chưa integrate vào UI chính

---

## PHẦN 10 — Chưa triển khai

| Hạng mục | Chi tiết |
|----------|----------|
| LangGraph State Machine | Có trong requirements, không có code |
| PyTorch / Local Models | Có trong requirements, không có code |
| Document Parsers (PDF, DOCX, Excel, Image) | Có libraries trong requirements, không có parser code |
| OCR Pipeline | Không có code |
| Chunking Strategies | Chỉ có naive split |
| Query Rewrite / HyDE | Không có code |
| Reranking (Cross-encoder) | Không có code |
| Hybrid Search (BM25 + Vector) | Không có code |
| Agent Planning and Reflection | Không có code |
| Tool Calling / Function Calling | Không có code |
| Memory / Conversation History | Không có code |
| Multi-step Retrieval | Không có code |
| Citation Generation | Không có code |
| Knowledge Graph | Không có code |
| Rule Engine | Không có code |
| HITL Workflow | Không có code |
| Audit Logging | Không có code |
| Authentication and Authorization | Không có code |
| Multi-tenant Architecture | Không có code |
| Admin Dashboard | Không có code |
| RAG Evaluation Pipeline | Không có code |
| Streaming Response | Không có code |
| Rate Limiting | Không có code |
| Error Recovery / Retry | Không có code |
| Caching Layer | Không có code |
| Batch Processing | Không có code |
| Webhook / Event System | Không có code |
| Testing (Unit / Integration / E2E) | Không có test files |
| CI/CD Pipeline | Không có config |
| Docker / Container | Không có Dockerfile |
| Monitoring / Observability | Không có code |
| API Documentation (beyond auto Swagger) | Không có |
| Data Backup / Recovery | Không có |

---

## PHẦN 11 — Technical Debt

### P0 — CRITICAL (Phải fix trước khi demo)

| # | Issue | File | Chi tiết |
|---|-------|------|----------|
| 1 | **ENV var mismatch** | `.env` vs `gemini_llm.py` | `.env` template dùng `GEMINI_API_KEY`, code đọc `GOOGLE_API_KEY` |
| 2 | **Ghost dependencies** | `requirements.txt` | 10+ packages unused: torch, langgraph, langchain, sentence-transformers, etc. Tăng ~5GB install size |
| 3 | **Filter bug** | `core_retriever.py:20` | `filters` parameter accepted nhưng never passed to `chroma_store.query()` |
| 4 | **No authentication** | Toàn bộ API | Ai cũng có thể gọi API, ingest/delete data |

### P1 — HIGH (Phải fix trước production)

| # | Issue | File | Chi tiết |
|---|-------|------|----------|
| 5 | **Metadata loss** | `chroma_store.py:69-76` | `document_id`, `knowledge_item_id`, `chunk_index` mất khi retrieve |
| 6 | **No error recovery** | `gemini_llm.py:40-44` | Exception chung, không retry, không fallback |
| 7 | **No input validation** | `rag_endpoints.py` | Không kiểm tra max length, injection |
| 8 | **CORS wildcard** | `main.py:23-28` | `allow_origins=["*"]` — security risk |
| 9 | **Hallucination risk** | `agent.py:14-16` | Prompt cho phép LLM trả lời ngoài KB |
| 10 | **No rate limiting** | `main.py` | API có thể bị abuse |

### P2 — MEDIUM (Nên fix trong sprint tiếp theo)

| # | Issue | File | Chi tiết |
|---|-------|------|----------|
| 11 | **No structured logging** | Toàn bộ | Chỉ dùng `print()` |
| 12 | **No tests** | — | pytest in requirements, 0 test files |
| 13 | **Singleton pattern issue** | `rag_endpoints.py:45-64` | Dict-based singleton, not thread-safe |
| 14 | **Sequential embedding** | `gemini_embedding.py:46-48` | `embed_batch` chỉ loop sequential |
| 15 | **Unused frontend components** | `modules/ui/motion/` | 6 components viết xong, chưa dùng |
| 16 | **No context length management** | `agent.py` | Context có thể vượt token limit |

### P3 — LOW (Backlog)

| # | Issue | File | Chi tiết |
|---|-------|------|----------|
| 17 | **No API versioning** | `main.py` | `/api/rag` không có version prefix |
| 18 | **Hardcoded prompts** | `agent.py`, `gemini_llm.py` | Prompts nên externalize |
| 19 | **react-markdown unused** | `package.json` | In dependencies but not imported |
| 20 | **No health check for ChromaDB** | `rag_endpoints.py` | `/status` chỉ check init, không check DB health |

### P4 — COSMETIC

| # | Issue | File | Chi tiết |
|---|-------|------|----------|
| 21 | **`__pycache__` in repo** | Multiple | Nên thêm vào gitignore (đã có nhưng có thể đã commit trước) |
| 22 | **`llm_provider` vs `llm` naming** | `agent.py:19` vs `rag_endpoints.py:62` | Constructor param `llm_provider` nhưng truyền `llm` |

---

## PHẦN 12 — Roadmap nâng cấp Enterprise AI Platform

### Sprint 1 (1-2 tuần): Foundation Fix
- [ ] Fix ENV var mismatch (P0)
- [ ] Clean ghost dependencies (P0)
- [ ] Fix filter bug (P0)
- [ ] Fix metadata roundtrip loss (P1)
- [ ] Add basic authentication (API key)
- [ ] Add structured logging (Python `logging` module)
- [ ] Restrict CORS
- [ ] Write unit tests cho core RAG components
- [ ] Add Dockerfile + docker-compose

### Sprint 2 (2-3 tuần): RAG Upgrade to Advanced RAG (L2)
- [ ] Implement document parsers: PDF (PyMuPDF), DOCX, Excel, CSV
- [ ] Implement proper chunking strategies: RecursiveCharacterTextSplitter, semantic chunking
- [ ] Implement full metadata pipeline (document_id, version, created_at, etc.)
- [ ] Implement metadata filter in ChromaDB query
- [ ] Add query rewrite (HyDE or LLM-based)
- [ ] Add cross-encoder reranking
- [ ] Add hybrid search (BM25 + vector)
- [ ] Add context length management
- [ ] Add streaming response (SSE)

### Sprint 3 (2-3 tuần): Agentic RAG (L7)
- [ ] Implement LangGraph state machine
- [ ] Build Agent Planner (query classification to routing)
- [ ] Implement Tool Calling framework
- [ ] Add reflection loop (verify retrieval quality)
- [ ] Add multi-step retrieval
- [ ] Add citation generation
- [ ] Add conversation memory
- [ ] Add HITL workflow (human approval for critical decisions)

### Sprint 4 (2 tuần): Domain Pack Framework
- [ ] Build Domain Pack registry (auto-discovery)
- [ ] Define Domain Pack interface/protocol
- [ ] Externalize prompts to YAML/JSON config
- [ ] Build rule engine for domain-specific business logic
- [ ] Pre-load agriculture knowledge base
- [ ] Add 2nd domain pack (e.g., EUDR compliance)

### Sprint 5 (2 tuần): Enterprise Features
- [ ] JWT-based authentication
- [ ] Multi-tenant architecture
- [ ] Audit trail logging
- [ ] Rate limiting and quota management
- [ ] Admin dashboard (Next.js)
- [ ] Document management UI
- [ ] User management

### Sprint 6 (2 tuần): Evaluation and Production
- [ ] RAG evaluation pipeline (RAGAS)
- [ ] Ground truth dataset creation
- [ ] Latency monitoring
- [ ] Error rate tracking
- [ ] A/B testing framework for prompts
- [ ] Load testing
- [ ] CI/CD pipeline (GitHub Actions)
- [ ] Staging environment

### Sprint 7 (2 tuần): Scale and Monitor
- [ ] PostgreSQL for metadata store
- [ ] Redis for caching
- [ ] Async embedding pipeline
- [ ] Kubernetes deployment config
- [ ] Prometheus + Grafana monitoring
- [ ] Sentry error tracking
- [ ] Backup and recovery procedures

---

## PHẦN 13 — Kết luận CTO

### Nếu tôi là CTO, tôi có nghiệm thu hệ thống này không?

### ⚠️ CHƯA NGHIỆM THU CHO PRODUCTION — NHƯNG CHẤP NHẬN LÀM NỀN TẢNG PHÁT TRIỂN

**Đánh giá theo hai góc nhìn:**

#### Góc nhìn 1: Hackathon Boilerplate — ✅ NỀN MÓNG TỐT

Nếu đánh giá như một prototype nền tảng:

1. **Quyết định kiến trúc Domain Pack là đúng đắn**: Việc tách `domain_packs/` ngay từ giai đoạn đầu cho thấy tư duy kiến trúc tốt. Đây là quyết định thiết kế quan trọng nhất của dự án — nó cho phép mở rộng sang nhiều ngành (EUDR, Healthcare, Education) mà không cần refactor toàn bộ.
2. **Module hóa RAG pipeline hợp lý**: Tách riêng `providers/`, `retrievers/`, `vectorstores/` tạo nền tảng để plug-in các strategy khác nhau mà không phá vỡ cấu trúc hiện tại.
3. **Frontend design system chất lượng cao**: Dark premium theme, animation components (dù chưa integrate), cho thấy sự đầu tư vào UX.
4. **Tech stack phù hợp**: FastAPI + Next.js 15 + Gemini API là lựa chọn hợp lý cho hackathon — nhanh, hiện đại, dễ demo.

#### Góc nhìn 2: Enterprise Production — ❌ CHƯA ĐẠT

1. **Không authentication** → ai cũng truy cập được
2. **Không audit logging** → không traceability
3. **RAG Pipeline quá sơ khai** (L0) trong khi hướng đến "AI Business Agent Platform"
4. **Ghost Dependencies** gây misleading về capabilities thực tế
5. **Bug xác định chưa fix**: ENV var mismatch, filter bug, metadata loss

### Điều kiện để nghiệm thu

**Tối thiểu cho Hackathon Demo (1 tuần):**
- [ ] Fix P0 bugs (env var, ghost deps, filter)
- [ ] Thêm ít nhất 1 document parser (PDF)
- [ ] Implement proper chunking (RecursiveCharacterTextSplitter)
- [ ] Pre-load agriculture knowledge base (~50 tài liệu mẫu)
- [ ] Add basic auth (API key)
- [ ] Add streaming response (SSE)
- [ ] Integrate motion components vào UI
- [ ] Thêm react-markdown để render AI response đẹp hơn

**Tối thiểu cho Production (2-3 tháng):**
- [ ] Hoàn thành Sprint 1-5 trong roadmap
- [ ] RAG score >= 80/150
- [ ] Test coverage >= 70%
- [ ] Zero P0/P1 technical debt
- [ ] Security audit passed
- [ ] Load test passed (100 concurrent users)
- [ ] RAG evaluation metrics đạt ngưỡng (Faithfulness >= 0.8, Recall@5 >= 0.7)

---

## PHẦN 14 — Business Architecture

### Agriculture / EUDR Domain Model

Để dự án phục vụ thực tế cho domain Agriculture/EUDR, cần xây dựng business architecture theo mô hình sau:

```mermaid
graph TD
    subgraph "Supply Chain Entity Model"
        FARM["🌾 Farm\nID, Name, GPS, Boundary"]
        PRODUCER["👤 Producer\nID, Name, Certification"]
        PLOT["📍 Plot\nID, Area, GeoJSON Boundary"]
        LOT["☕ Coffee Lot\nID, Harvest Date, Grade"]
        SHIPMENT["🚢 Shipment\nID, Origin, Destination"]
        DDS["📋 Due Diligence Statement\nEUDR Article 4"]
        EVIDENCE["📁 Evidence Pack\nDocuments, Photos, GPS"]
        RISK["⚠️ Risk Assessment\nDeforestation, Legality"]
    end

    FARM --> PRODUCER
    FARM --> PLOT
    PLOT --> LOT
    LOT --> SHIPMENT
    SHIPMENT --> DDS
    DDS --> EVIDENCE
    DDS --> RISK
    PLOT -.->|GeoJSON| RISK
```

### Kiến thức domain cần cho RAG

| Entity | Knowledge Type | Format | Nguồn |
|--------|---------------|--------|-------|
| Farm | Farm profiles, GPS coordinates, boundaries | GeoJSON, CSV | Field survey |
| Producer | Certification records, compliance history | PDF, JSON | Certification bodies |
| Plot | Satellite imagery, land use history | GeoJSON, Image | Global Forest Watch |
| Coffee Lot | Quality grades, traceability records | Excel, CSV | QC lab |
| Shipment | Bill of lading, phytosanitary cert | PDF | Logistics |
| DDS | EUDR regulation text, compliance templates | PDF, Markdown | EU legislation |
| Evidence Pack | Photos, GPS logs, signed declarations | Image, PDF, JSON | Field operators |
| Risk Assessment | Deforestation analysis, legal compliance | JSON, PDF | Risk engine |

### Entities chưa có trong source code

Hiện tại source code **không có** bất kỳ entity nào ở trên. Chunk model chỉ có `metadata: Dict[str, Any]` — chưa có structured domain entities. Đây là khoảng trống lớn nhất giữa aspiration và implementation.

### Khuyến nghị

1. Tạo Pydantic models cho từng entity trong `domain_packs/agriculture/models/`
2. Xây dựng knowledge base dạng Markdown/JSON cho EUDR regulation
3. Pre-load ít nhất 50 tài liệu mẫu về nông nghiệp VN
4. Implement GeoJSON parser cho farm boundary analysis

---

## PHẦN 15 — Knowledge Engineering

### Kiến trúc Knowledge hiện tại vs Kỳ vọng

```mermaid
graph LR
    subgraph "Hiện tại (L0)"
        A1["Raw Text"] --> A2["split by newline"]
        A2 --> A3["Chunk"]
        A3 --> A4["2 metadata fields"]
        A4 --> A5["ChromaDB"]
    end

    subgraph "Kỳ vọng (L4+)"
        B1["Multi-format Documents"] --> B2["Intelligent Parser"]
        B2 --> B3["Semantic Chunking"]
        B3 --> B4["Rich Metadata 15+ fields"]
        B4 --> B5["Hybrid Index"]
        B5 --> B6["VectorDB + BM25"]
        B6 --> B7["Knowledge Graph"]
    end
```

### Knowledge Pipeline — Thiết kế mục tiêu

| Bước | Hiện tại | Mục tiêu | Gap |
|------|----------|----------|-----|
| **Ingestion** | Text API only | Multi-format upload UI | ❌ Lớn |
| **Parsing** | Không có | PDF, DOCX, Excel, Image, GeoJSON | ❌ Lớn |
| **Cleaning** | `strip()` | Noise removal, dedup, normalization | ❌ Trung bình |
| **Chunking** | `split("\n\n")` | Recursive + Semantic + Table-aware | ❌ Lớn |
| **Metadata** | 2 fields | 15+ fields với domain context | ❌ Lớn |
| **Embedding** | Gemini API (cloud) | Gemini API + local fallback (SentenceTransformers) | ⚠️ Nhỏ |
| **Indexing** | ChromaDB single collection | Multi-collection + metadata index | ⚠️ Trung bình |
| **Retrieval** | Similarity only | Hybrid (vector + BM25) + reranking | ❌ Lớn |
| **Evaluation** | Không có | RAGAS + custom metrics | ❌ Lớn |

### Knowledge Taxonomy cho Agriculture

```
agricultural_knowledge/
├── crop_management/
│   ├── rice/                    # Kỹ thuật trồng lúa
│   ├── coffee/                  # Kỹ thuật trồng cà phê
│   ├── vegetables/              # Rau màu
│   └── fruits/                  # Cây ăn quả
├── pest_disease/
│   ├── identification/          # Nhận diện sâu bệnh
│   ├── treatment/               # Phương pháp phòng trị
│   └── prevention/              # Biện pháp phòng ngừa
├── eudr_compliance/
│   ├── regulation_text/         # Văn bản quy định EU
│   ├── dds_templates/           # Mẫu Due Diligence Statement
│   ├── risk_assessment/         # Hướng dẫn đánh giá rủi ro
│   └── geospatial/              # GeoJSON farm boundaries
├── market_data/
│   ├── prices/                  # Giá cả thị trường
│   └── supply_chain/            # Chuỗi cung ứng
└── government_policy/
    ├── subsidies/               # Chính sách hỗ trợ
    └── regulations/             # Quy định pháp luật VN
```

### Định lượng Knowledge cần thiết

| Loại | Số lượng tối thiểu | Format | Ước tính chunks |
|------|-------------------|--------|----------------|
| Tài liệu kỹ thuật nông nghiệp | 100 docs | PDF/MD | ~2,000 chunks |
| Quy định EUDR | 20 docs | PDF/MD | ~500 chunks |
| DDS Templates | 10 templates | JSON/MD | ~100 chunks |
| GeoJSON farm boundaries | 50 farms | GeoJSON | ~50 records |
| Bảng giá/market data | 30 records | CSV/JSON | ~200 chunks |
| **Tổng** | **~210 sources** | — | **~2,850 chunks** |

Hiện tại: **0 chunks** trong knowledge base.

---

## PHẦN 16 — AI Evolution Roadmap

### Lộ trình tiến hóa RAG: L0 → L7 với timeline cụ thể

```mermaid
graph TD
    L0["🔴 L0: Naive RAG\n⏱️ HIỆN TẠI\nQuery → Embed → Retrieve → Generate"]
    L1["🟠 L1: Traditional RAG\n⏱️ +1 tuần\nProper chunking + Metadata filter"]
    L2["🟡 L2: Advanced RAG\n⏱️ +2 tuần (tổng 3 tuần)\nQuery rewrite + Reranking + Hybrid search"]
    L3["🟡 L3: Modular RAG\n⏱️ +1 tuần (tổng 4 tuần)\nPluggable parser + chunker + retriever"]
    L4["🟢 L4: Corrective RAG\n⏱️ +2 tuần (tổng 6 tuần)\nSelf-verification + Relevance check"]
    L5["🟢 L5: Self-RAG\n⏱️ +1 tuần (tổng 7 tuần)\nLLM decides when to retrieve"]
    L7["🔵 L7: Agentic RAG\n⏱️ +4 tuần (tổng 11 tuần)\nPlanning + Tool calling + Reflection"]

    L0 --> L1
    L1 --> L2
    L2 --> L3
    L3 --> L4
    L4 --> L5
    L5 --> L7

    style L0 fill:#e74c3c,color:#fff
    style L1 fill:#e67e22,color:#fff
    style L2 fill:#f1c40f,color:#000
    style L3 fill:#f1c40f,color:#000
    style L4 fill:#2ecc71,color:#fff
    style L5 fill:#2ecc71,color:#fff
    style L7 fill:#3498db,color:#fff
```

### Chi tiết từng bước chuyển đổi

| Transition | Effort | Deliverables | Dependencies |
|-----------|--------|-------------|-------------|
| **L0 → L1** (1 tuần) | Thấp | RecursiveCharacterTextSplitter, metadata pipeline (10+ fields), metadata filter in ChromaDB | Không có |
| **L1 → L2** (2 tuần) | Trung bình | HyDE query rewrite, cross-encoder reranking (ms-marco-MiniLM), BM25 + vector hybrid search | sentence-transformers |
| **L2 → L3** (1 tuần) | Trung bình | Parser registry (PDF/DOCX/Excel), chunker strategy pattern, retriever factory | PyMuPDF, openpyxl |
| **L3 → L4** (2 tuần) | Cao | Relevance scorer, context quality check, web search fallback, corrective loop | LangGraph |
| **L4 → L5** (1 tuần) | Cao | LLM-gated retrieval, output self-evaluation, confidence scoring | LangGraph |
| **L5 → L7** (4 tuần) | Rất cao | Agent planner, tool calling framework, reflection loop, multi-step retrieval, HITL, memory | LangGraph, LangChain |

### AI-Native Evolution Path

```mermaid
graph LR
    subgraph "Hiện tại: Traditional Backend + LLM API"
        T1["FastAPI"] --> T2["Gemini API Call"]
    end

    subgraph "Bước 2: RAG-Enhanced Backend"
        R1["Business Workflow"] --> R2["RAG Pipeline"]
        R2 --> R3["Contextual LLM"]
    end

    subgraph "Bước 3: AI-Native Platform"
        A1["Business Workflow"] --> A2["State Graph / LangGraph"]
        A2 --> A3["Planner Agent"]
        A3 --> A4["Retriever Tool"]
        A3 --> A5["Calculator Tool"]
        A3 --> A6["API Tool"]
        A4 --> A7["Business Rules"]
        A7 --> A8["Reflection"]
        A8 --> A9["HITL Gate"]
        A9 --> A10["Response"]
    end
```

### Mốc quan trọng cho Vietnam AI Challenge

| Mốc | Yêu cầu tối thiểu | Timeline |
|-----|-------------------|----------|
| **Demo MVP** | L2 + pre-loaded KB + streaming UI | 3 tuần |
| **Competitive Entry** | L4 + Domain Pack (EUDR) + evaluation metrics | 6 tuần |
| **Top Contender** | L7 + LangGraph + multi-tool + HITL | 11 tuần |

---

## PHẦN 17 — Cost Analysis

### Chi phí vận hành hiện tại (Google Gemini API)

| Service | Model | Pricing | Ước tính/1K queries |
|---------|-------|---------|--------------------|
| **Embedding** | text-embedding-004 | Free tier: 1,500 req/min | $0 (free tier) |
| **Generation** | gemini-2.0-flash | Free tier: 15 req/min, 1M tokens/day | $0 (free tier) |
| **ChromaDB** | Local | Free (self-hosted) | $0 |
| **Hosting** | Local dev | Free | $0 |

### Chi phí khi scale lên Production

| Service | Usage Estimate | Monthly Cost |
|---------|---------------|-------------|
| Gemini Embedding (1M docs) | ~1M embed calls | ~$0.00 (text-embedding-004 miễn phí) |
| Gemini Flash Generation (10K queries/day) | ~300K queries/month | ~$0.075/1K input tokens × ~500 tokens avg = ~$11.25/month |
| ChromaDB (Cloud managed) | 1M vectors | ~$25/month |
| VPS/Cloud Run | 2 vCPU, 4GB RAM | ~$30-50/month |
| **Total estimate** | — | **~$65-85/month** |

### So sánh chi phí với alternatives

| Provider | Embedding Cost/1M tokens | Generation Cost/1M tokens | Ghi chú |
|----------|------------------------|--------------------------|--------|
| **Google Gemini (hiện tại)** | Free | $0.075 input / $0.30 output (Flash) | Tốt nhất cho prototype |
| OpenAI | $0.02 (text-embedding-3-small) | $0.15 input / $0.60 output (GPT-4o-mini) | 2x đắt hơn |
| Local (SentenceTransformers) | $0 (GPU cost only) | N/A | Cần GPU, latency cao hơn |
| VoyageAI | $0.02/1M tokens | N/A (chỉ embedding) | Chất lượng cao cho domain-specific |

### Latency Profile (ước tính dựa trên architecture)

| Step | Latency (est.) | Bottleneck? |
|------|---------------|-------------|
| Frontend → Backend | ~10ms | ❌ |
| Embedding query | ~200-400ms | ⚠️ API call |
| ChromaDB search | ~50-100ms | ❌ |
| Context building | ~5ms | ❌ |
| Gemini generation | ~1-3s | ✅ **Bottleneck chính** |
| Backend → Frontend | ~10ms | ❌ |
| **Total** | **~1.5-4s** | — |

### Khuyến nghị chi phí

1. **Giai đoạn hiện tại**: Gemini Free Tier là lựa chọn tối ưu — $0/month
2. **Scale lên 1K users**: Vẫn dùng Gemini, chuyển sang paid tier — ~$65-85/month
3. **Scale lên 10K users**: Cân nhắc local embedding (SentenceTransformers) + Gemini generation — giảm latency embedding
4. **Enterprise**: Hybrid approach — local embedding + cloud LLM + Redis cache — giảm API calls 60-70%

---

## PHẦN 18 — Judge Perspective (Vietnam AI Challenge)

### Câu hỏi giám khảo dự kiến và cách chuẩn bị trả lời

#### Q1: "Tại sao dùng Gemini thay vì OpenAI hoặc Claude?"

**Trả lời đề xuất:**
- Free tier generous (1M tokens/day) — phù hợp hackathon
- `text-embedding-004` hỗ trợ task_type (`retrieval_document` vs `retrieval_query`) — tối ưu cho RAG
- Gemini 2.0 Flash có latency thấp (~1-2s) — tốt cho real-time chat
- Google ecosystem integration tốt nếu mở rộng sang Maps, Earth Engine cho GeoJSON

**Điểm yếu cần thừa nhận:**
- Phụ thuộc hoàn toàn vào cloud API — không có local fallback
- Không kiểm soát được model behavior như fine-tuning

#### Q2: "Tại sao ChromaDB thay vì Qdrant hoặc Weaviate?"

**Trả lời đề xuất:**
- Zero-config setup — `pip install chromadb` là chạy được
- PersistentClient — data survive restart mà không cần external service
- Python-native — tích hợp trực tiếp, không cần Docker
- Phù hợp cho prototype; production có thể migrate sang Qdrant

**Điểm yếu cần thừa nhận:**
- Không có built-in hybrid search (BM25)
- Không có native metadata indexing hiệu quả
- Scale giới hạn so với Qdrant/Milvus

#### Q3: "Domain Pack tốt hơn Multi-Agent ở điểm nào?"

**Trả lời đề xuất:**
- Domain Pack = **vertical specialization** (mỗi domain có knowledge riêng, prompt riêng, rules riêng)
- Multi-Agent = **horizontal orchestration** (nhiều agent cùng giải quyết 1 task)
- Hai khái niệm **bổ sung** chứ không thay thế nhau
- Domain Pack giải quyết "một platform phục vụ nhiều ngành"
- Multi-Agent giải quyết "một task cần nhiều bước phức tạp"
- Kiến trúc lý tưởng: **Domain Pack + Agentic RAG bên trong mỗi pack**

#### Q4: "RAG của bạn khác chatbot thường ở đâu?"

**Trả lời đề xuất (nếu đã implement đến L4+):**
- Chatbot thường: LLM trả lời từ pretrained knowledge → hallucination cao
- RAG: LLM trả lời dựa trên tài liệu nội bộ đã verify → factual, traceable
- Agentic RAG: Agent tự quyết định có cần search không, search ở đâu, verify kết quả → intelligent

**Thực tế hiện tại**: Hệ thống chưa đạt mức này — cần implement ít nhất đến L2 trước khi claim.

#### Q5: "EUDR xử lý GeoJSON thế nào?"

**Trả lời đề xuất (nếu đã implement):**
- Parse GeoJSON farm boundaries → extract polygon coordinates
- Cross-reference với Global Forest Watch deforestation data
- Calculate risk score dựa trên proximity to protected areas
- Generate Evidence Pack tự động cho Due Diligence Statement

**Thực tế hiện tại**: **Chưa có implementation**. GeoJSON parser, spatial analysis, và risk scoring đều chưa triển khai.

#### Q6: "Làm sao đảm bảo AI không hallucinate trong tư vấn nông nghiệp?"

**Trả lời đề xuất:**
- Retrieval verification: Kiểm tra relevance score > threshold
- Citation enforcement: Mỗi câu trả lời phải gắn nguồn `[Nguồn X]`
- Confidence scoring: Score < 0.5 → trả lời "Không đủ thông tin"
- HITL gate: Tư vấn quan trọng cần human expert review

**Thực tế hiện tại**: **Chưa có implementation**. Prompt hiện tại cho phép LLM trả lời từ kiến thức chung → rủi ro hallucination cao.

### Checklist chuẩn bị Hackathon

| Hạng mục | Priority | Status |
|----------|----------|--------|
| Fix P0 bugs | Must have | ❌ |
| Pre-load Agriculture KB (50+ docs) | Must have | ❌ |
| Implement PDF parser | Must have | ❌ |
| Proper chunking (RecursiveCharacterTextSplitter) | Must have | ❌ |
| Streaming response (SSE) | Must have | ❌ |
| Integrate motion components vào UI | Should have | ❌ |
| Add react-markdown rendering | Should have | ❌ |
| Query rewrite (HyDE) | Nice to have | ❌ |
| Cross-encoder reranking | Nice to have | ❌ |
| LangGraph basic workflow | Nice to have | ❌ |
| EUDR domain pack demo | Nice to have | ❌ |
| RAG evaluation metrics | Nice to have | ❌ |
| Live demo with real agriculture data | Must have | ❌ |
| 3-minute pitch deck | Must have | ❌ |

---

## Bảng điểm tổng hợp (Dual-Lens)

### Góc nhìn 1: Hackathon Boilerplate (Đánh giá tiềm năng + nền tảng)

| Hạng mục | Điểm | Max | Ghi chú |
|----------|------|-----|--------|
| Frontend UI/UX | 7.5 | 10 | Dark premium theme tốt, motion components viết sẵn |
| Backend Architecture | 6.5 | 10 | Module hóa tốt, Domain Pack pattern đúng hướng |
| RAG Pipeline | 4.5 | 10 | Hoạt động end-to-end, nhưng quá sơ khai |
| AI/Agent Layer | 3.5 | 10 | Có RAG flow, chưa có orchestration/evaluation |
| Knowledge Engineering | 2 | 10 | Chunk model tốt, nhưng chưa có KB thực tế |
| Kiến trúc mở rộng (Scalability) | 9 | 10 | Domain Pack + modular RAG = tiềm năng rất lớn |
| Tech Stack Selection | 8 | 10 | FastAPI + Next.js 15 + Gemini = hiện đại, phù hợp |
| **TỔNG (Hackathon)** | **41** | **70** | **58.6%** |

### Góc nhìn 2: Enterprise Production (Đánh giá production readiness)

| Hạng mục | Điểm | Max | Ghi chú |
|----------|------|-----|--------|
| Security | 0 | 10 | Không auth, CORS wildcard |
| Testing | 0 | 10 | 0 test files |
| DevOps/Deployment | 0 | 10 | Không Docker, CI/CD |
| Documentation | 1 | 10 | Chỉ có auto Swagger |
| Production Readiness | 3 | 10 | Có thể demo, chưa thể serve users |
| Error Handling | 1 | 10 | Basic try-catch, no retry |
| **TỔNG (Enterprise)** | **5** | **60** | **8.3%** |

### Điểm tổng hợp có trọng số

| Context | Trọng số | Điểm quy đổi |
|---------|----------|---------------|
| Hackathon Boilerplate | 60% | 58.6% × 0.6 = **35.2** |
| Enterprise Production | 40% | 8.3% × 0.4 = **3.3** |
| **TỔNG WEIGHTED** | — | **38.5/100** |

> **Diễn giải**: Dự án hoàn thành khoảng **25-30% lộ trình AI-Native Platform**. Đây là một nền móng tốt, không phải một hệ thống thất bại. Khoảng cách còn lại chủ yếu nằm ở RAG pipeline depth (L0→L4+), knowledge engineering, và production hardening.

---

### Nhận xét cuối cùng

Dự án hiện tại là một **hackathon boilerplate với nền móng kiến trúc tốt**, đặc biệt là:

1. **Quyết định kiến trúc Domain Pack** — đây là điểm mạnh lớn nhất, cho phép mở rộng sang nhiều ngành mà không cần refactor
2. **Module hóa RAG** — tách providers/retrievers/vectorstores tạo cơ sở để plug-in các strategy
3. **Tech stack hiện đại** — FastAPI + Next.js 15 + Gemini phù hợp cho cả hackathon và production

Tuy nhiên, cần thẳng thắn rằng:

1. **RAG pipeline hiện tại ở mức L0** (Naive RAG) — cần nâng lên ít nhất L2 trong 3 tuần tới
2. **Ghost dependencies cần xử lý** — hoặc loại bỏ, hoặc implement
3. **Knowledge base trống** — cần pre-load ít nhất 50 tài liệu domain-specific

> **Khuyến nghị**: Nếu tham gia Vietnam AI Challenge, cần **ít nhất nâng RAG lên L2 + pre-load KB + fix P0 bugs** (3 tuần). Để trở thành top contender, cần **đạt L4+ với LangGraph workflow** (6-8 tuần). Kiến trúc Domain Pack nếu được hoàn thiện sẽ là **lợi thế cạnh tranh độc đáo** so với các dự án chỉ tập trung vào 1 domain.

---

*Báo cáo Rev.2 — Cập nhật sau CTO Feedback. Bổ sung 5 phần mới: Business Architecture, Knowledge Engineering, AI Evolution Roadmap, Cost Analysis, Judge Perspective. Điều chỉnh phương pháp đánh giá sang Dual-Lens (Hackathon + Enterprise). Tất cả nhận xét dựa trên 100% source code đã đọc.*
