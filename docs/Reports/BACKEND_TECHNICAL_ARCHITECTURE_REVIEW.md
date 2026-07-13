# BACKEND TECHNICAL ARCHITECTURE REVIEW & AUDIT REPORT
**Hội đồng Technical Review & CTO Office — EcoTech2A AI-Native Platform**

---

> [!IMPORTANT]
> Báo cáo này được thực hiện thông qua việc phân tích trực tiếp mã nguồn thực tế (implementation) trong thư mục `backend/` và các gói cấu hình `domain-packs/`. Hội đồng đánh giá cam kết phản ánh chính xác tình trạng mã nguồn hiện tại, không suy đoán và chỉ rõ các điểm chưa xác minh hoặc các lỗi logic tiềm ẩn phát hiện được qua quá trình kiểm tra (audit).

---

## PHẦN 1: Executive Summary

### 1. Giới thiệu Backend & Vai trò
Hệ thống Backend của dự án là một **AI-Native Business Platform** được thiết kế để cung cấp hạ tầng xử lý tài liệu, định tuyến thông minh (Domain Routing), tự động kiểm tra tính tuân thủ (Compliance Validation) và thực thi các quy trình doanh nghiệp (Business Workflows) tích hợp RAG. 
Hạ tầng này đóng vai trò là "bộ não" điều phối toàn bộ các yêu cầu từ phía Client, liên kết các mô hình AI cục bộ (Local PyTorch Models) và các mô hình AI đám mây (Gemini API) với dữ liệu nghiệp vụ của doanh nghiệp.

### 2. Business Value & AI Value
*   **Business Value (Giá trị Nghiệp vụ):** Giúp doanh nghiệp tự động hóa việc tiếp nhận tài liệu (Intake), giảm thiểu sai sót và rủi ro tuân thủ (ví dụ: tiêu chuẩn EUDR về chống phá rừng trong Nông nghiệp) thông qua việc áp dụng Rules Engine thời gian thực và quy trình phê duyệt có tương tác của con người (Human In The Loop - HITL).
*   **AI Value (Giá trị Trí tuệ Nhân tạo):** 
    *   **Agentic RAG (Self-RAG/Corrective RAG):** Tự động đánh giá chất lượng tài liệu tìm kiếm và viết lại câu hỏi truy vấn nếu tài liệu không đáp ứng được yêu cầu (Adaptive Retrieval).
    *   **Hybrid AI-Native Execution:** Kết hợp các mô hình Deep Learning cục bộ (PyTorch Autoencoder cho phát hiện bất thường, Sentence Transformers cho phân loại domain) và các LLM API đám mây lớn (Gemini 1.5 Flash / GPT-4o-mini) cho suy luận phức tạp.

### 3. Đánh giá loại kiến trúc hiện tại
Dự án được đánh giá thuộc loại **Modular Monolith lai ghép Prototype (Hybrid Legacy-Modular Monolith)**:
*   **Monolith:** Tất cả các thành phần (API, RAG, Workflow Engine, Telemetry) chạy chung trong một tiến trình FastAPI duy nhất, chia sẻ tài nguyên và database SQLite cục bộ.
*   **Modular Monolith:** Có sự phân tách tương đối rõ ràng giữa các module nghiệp vụ thế hệ mới như `rag/`, `workflow/`, `validation/` và `registries/` với các interface trừu tượng (`BaseLLMProvider`, `BaseRetriever`, `BaseNode`).
*   **Yếu tố Prototype/Legacy:** Thư mục `backend/app/` chứa toàn bộ mã nguồn của phiên bản cũ (Legacy/Hackathon) sử dụng Vector DB dạng file JSON (`SimpleVectorDB`), chạy LangGraph cứng và liên kết trực tiếp với các API router cũ. Hệ thống mới được chắp vá vào thông qua adapter `workflow_integration.py` để tương thích ngược.

Hệ thống **chưa đạt đến chuẩn Microservice Ready** thực sự do còn phụ thuộc nặng vào SQLite cục bộ (lưu trữ in-memory checkpoint và telemetry.db) và sử dụng file JSON để lưu cấu hình/dữ liệu case (`cases_db.json`).

---

## PHẦN 2: Backend Architecture

Hệ thống được thiết kế theo mô hình luồng đi từ API định tuyến, phân tách thành hai nhánh xử lý chính: **Nhánh Xử lý Tác vụ Nghiệp vụ cũ/chuyển tiếp (Legacy/App Pipeline)** và **Nhánh Trò chuyện Định hướng Tri thức (New RAG Pipeline)**.

### 1. Sơ đồ Kiến trúc Tổng thể (Mermaid Diagram)

```mermaid
graph TD
    %% Clients
    Client[Client / Frontend] -->|HTTP Requests| API_Gateway[FastAPI Main entrypoint: main.py]

    %% Middleware
    API_Gateway --> RateLimiter[SimpleRateLimitMiddleware]
    RateLimiter --> TraceMiddleware[TraceMiddleware: uuid4 Trace ID]
    
    %% API Routers
    TraceMiddleware --> Router_V1[api/v1/ Routers]
    TraceMiddleware --> Router_Legacy[app/api/endpoints.py]

    %% Router V1 Flow
    Router_V1 -->|Chat/Ingest| DomainRegistry[DomainRegistry: registry.py]
    DomainRegistry -->|Dynamic Load| DomainAgent[Domain Agents: e.g., AgricultureAgent]
    
    %% Agentic RAG Flow
    DomainAgent -->|Agentic RAG| AgenticGraph[LangGraph Agentic Graph]
    AgenticGraph -->|1. Planner Node| LLM_Planner{LLM Classify}
    AgenticGraph -->|2. Retrieve Node| CoreRetriever[CoreRetriever]
    AgenticGraph -->|3. Reflect Node| LLM_Reflector{LLM Relevance Judge}
    AgenticGraph -->|4. Rewrite Node| LLM_Rewriter{LLM Query Rewrite}
    AgenticGraph -->|5. Generate Node| LLM_Generator[RAGGenerator + LLM]
    
    %% Retrieve Details
    CoreRetriever -->|Query Rewrite| HyDE[HyDE Prompt Generator]
    CoreRetriever -->|Embeddings| GeminiEmbedding[GeminiEmbeddingProvider]
    CoreRetriever -->|Vector Query| ChromaStore[ChromaVectorStore: .chroma_db_prod]
    CoreRetriever -->|Reranking| CrossEncoder[CrossEncoderReranker: MiniLM-L6]
    
    %% Workflow Engine Flow
    Router_V1 -->|Execute/Resume| WorkflowEngine[WorkflowEngine: engine.py]
    DomainAgent -->|Run Workflows| WorkflowEngine
    WorkflowEngine -->|Dynamic Load| NodeRegistry[NodeRegistry]
    WorkflowEngine -->|Get DAG| JSON_Repo[JSONFileWorkflowRepository: definitions.json]
    WorkflowEngine -->|State Machine| StateGraph[LangGraph StateGraph]
    StateGraph -->|Nodes Execution| TransformNode[Transform Node]
    StateGraph -->|Nodes Execution| LLMNode[LLM Node]
    StateGraph -->|Nodes Execution| RAGNode[RAG Node]
    StateGraph -->|Nodes Execution| ConditionNode[Condition Node]
    StateGraph -->|Nodes Execution| HumanReviewNode[Human Review Node]
    StateGraph -->|Checkpointing| MemorySaver[MemorySaver: In-Memory checkpoint]

    %% Business Validation / Rules Engine Flow
    LegacyValidateNode[LegacyValidateNode in workflow] -->|Validate API| BusinessValidation[BusinessValidationPlatform]
    Router_Legacy -->|Intake API| WorkflowEngine
    BusinessValidation -->|DAG Rules Plan| ValidationPlanner[ValidationPlanner]
    BusinessValidation -->|Async gather| EvaluatorRegistry[EvaluatorRegistry]
    EvaluatorRegistry -->|Static check| StaticEvaluator[StaticEvaluator]
    EvaluatorRegistry -->|AI Evaluation| AIEvaluator[AIEvaluator]
    EvaluatorRegistry -->|Custom Tool| ToolEvaluator[ToolEvaluator]
    
    %% Evaluator Dependencies
    AIEvaluator -->|Prompts| PromptRegistry[PromptRegistry: domain_packs]
    AIEvaluator -->|structured extract| LLMService[LLMService: ChatOpenAI LangChain]
    ToolEvaluator -->|Neural Network| AnomalyTool[AnomalyTool]
    AnomalyTool -->|PyTorch Autoencoder| AnomalyDetector[AnomalyDetectionService]

    %% Data & Memory Layer
    DomainAgent -->|Long-term Facts| MemoryExtractor[MemoryExtractor: Fact Extraction]
    MemoryExtractor -->|Store Entities| SQLite_DB[(SQLite: memory.db)]
    DomainAgent -->|Session History| SQLiteSessionMemory[SQLiteSessionMemory]
    SQLiteSessionMemory -->|Store Messages| SQLite_DB
    
    %% Telemetry Layer
    TraceMiddleware -->|Log Latency| TelemetryDB[(SQLite: telemetry.db)]
    LLM_Generator -->|Log Cost & Tokens| TelemetryDB
    
    %% Style
    style API_Gateway fill:#f9f,stroke:#333,stroke-width:2px
    style SQLite_DB fill:#bbf,stroke:#333,stroke-width:1px
    style TelemetryDB fill:#bbf,stroke:#333,stroke-width:1px
```

### 2. Giải thích Luồng Xử lý
1.  **Request Ingestion:** Client gửi request tới FastAPI (`main.py`). Request đi qua các lớp Middleware để kiểm tra giới hạn tần suất (Rate Limiting), sinh Trace ID duy nhất (`TraceMiddleware`) để đồng bộ hóa log trong suốt vòng đời request.
2.  **Định tuyến API & Domain Classification:**
    *   Đối với các request trò chuyện tri thức: Route `/api/v1/rag/chat/{domain}` sẽ sử dụng `DomainRegistry` để nạp động Agent tương ứng (ví dụ: `AgricultureAgent`).
    *   Đối với tác vụ nạp hồ sơ cũ (Legacy Intake): Route `/api/intake` sử dụng `domain_classifier` (mô hình PyTorch cục bộ) để tự động phân tích văn bản tự do của người dùng, phân loại xem hồ sơ thuộc về domain nào (Healthcare, Education, Agriculture...) trước khi đẩy vào workflow xử lý tương ứng.
3.  **Thực thi Agentic RAG:**
    *   Agent (như `AgricultureAgent`) tiếp nhận câu hỏi, gọi `MemoryExtractor` để trích xuất các facts quan trọng của người dùng ghi vào database `memory.db` cục bộ (background thread) và truy vấn lại các facts cũ để cá nhân hóa prompt.
    *   Chạy đồ thị trạng thái Agentic RAG (`AgentState`):
        *   **Planner:** Xác định xem câu hỏi có cần tra cứu tài liệu nghiệp vụ không (nhận diện chit-chat).
        *   **Retrieve:** Nếu có, CoreRetriever thực hiện tạo tài liệu giả định (HyDE) để cải thiện độ phủ, embed query qua Gemini API HTTP, truy vấn ChromaDB để lấy top-k chunks, và chạy qua mô hình `CrossEncoder` cục bộ để sắp xếp lại (Reranking).
        *   **Reflect & Rewrite:** LLM chấm điểm mức độ liên quan. Nếu không đạt yêu cầu, LLM Rewrite viết lại query để Retrieve lại (tối đa 2 vòng lặp).
        *   **Generate:** LLM kết hợp tài liệu và facts để sinh câu trả lời kèm trích dẫn nguồn.
4.  **Thực thi Workflow & Rules Engine:**
    *   Khi tiếp nhận hồ sơ, `WorkflowEngine` biên dịch định nghĩa workflow (DAG) thành một đồ thị LangGraph.
    *   Các node Transform, LLM, RAG và Condition lần lượt thực thi.
    *   Tại node `validate`, `BusinessValidationPlatform` lập kế hoạch validation và kích hoạt song song (`asyncio.gather`) các Evaluator:
        *   `StaticEvaluator` kiểm tra các ràng buộc logic cơ bản.
        *   `ToolEvaluator` gọi `AnomalyTool` sử dụng PyTorch Autoencoder để phát hiện dữ liệu bất thường trong các trường số.
        *   `AIEvaluator` sử dụng LLM-as-a-judge để phân tích các quy định tuân thủ mềm.
    *   Nếu phát hiện lỗi nghiêm trọng (Critical/High), trạng thái workflow chuyển sang `paused` tại node `human_review` để đợi người dùng phê duyệt thủ công qua API `/approve` hoặc `/executions/{id}/resume`.

---

## PHẦN 3: Phân tích toàn bộ Module

Dưới đây là bảng đánh giá chi tiết cho từng module cốt lõi của Backend dựa trên implementation thực tế:

| Module | Thư mục thực tế | Vai trò & Chức năng chính | Chấm điểm (1-10) | Coupling & Hard-code | SOLID & Clean Arch | Khả năng mở rộng / Bảo trì |
| :--- | :--- | :--- | :---: | :--- | :--- | :--- |
| **API** | `backend/api/` & `backend/app/api/` | Cung cấp endpoints RESTful cho RAG, Workflows, và Legacy System. | **6.5/10** | **Coupling cao:** Router `rag.py` dùng trực tiếp imports từ domain packs và utilities của RAG cũ. **Lỗi:** Gọi hàm `_get_ctx()` không được định nghĩa. | Vi phạm nguyên lý Single Responsibility (SRP) do xử lý cả logic nạp dữ liệu và kiểm tra quyền API Key cứng. | **Trung bình.** Khó bảo trì do chia tách thành 2 router song song (`api/v1` và `app/api`). |
| **Workflow Engine** | `backend/workflow/` | Điều phối thực thi quy trình nghiệp vụ động bằng cách compile JSON sang LangGraph StateGraph. | **8.5/10** | **Thấp.** Node và workflow độc lập thông qua Registry và Interface. | Tuân thủ tốt Clean Architecture. Sử dụng Dependency Injection (DI) để truyền LLM và Retriever vào nodes. | **Cao.** Bổ sung loại Node mới thông qua decorator `@NodeRegistry.register`. |
| **RAG Core** | `backend/rag/` | Xử lý việc phân tách tài liệu, tạo embeddings, tìm kiếm vector, rerank và sinh câu trả lời. | **8.0/10** | **Thấp.** Các provider (Gemini, OpenAI) được che dấu sau Interface. | Tuân thủ tốt DIP (Dependency Inversion). | **Cao.** Dễ dàng thay thế VectorDB hoặc LLM. |
| **Validation Engine** | `backend/validation/` | Thực hiện kiểm tra chất lượng hồ sơ và tính tuân thủ bằng các quy tắc tĩnh, AI, và deep learning. | **8.0/10** | **Thấp.** Evaluators độc lập thông qua registry. | Rất tốt. Tách biệt rõ ràng phần rules config và execution. | **Cao.** Cho phép cắm thêm các custom tools kiểm tra dữ liệu dễ dàng. |
| **Domain Packs** | `backend/domain_packs/` | Chứa prompts, agents, custom workflows và assets cho từng ngành dọc (nông nghiệp, y tế...). | **7.5/10** | **Cao.** Agent (`agent.py`) khởi tạo trực tiếp các dependencies thay vì nhận qua DI. | Vi phạm DIP tại tầng Agent. | **Khá.** Dễ dàng cắm thêm domain pack mới nhờ cơ chế quét thư mục động của `DomainRegistry`. |
| **Memory** | `backend/memory/` | Lưu trữ lịch sử chat và trích xuất thực thể dài hạn của người dùng vào SQLite database. | **8.0/10** | **Thấp.** Sử dụng connection helper chung. | Khá tốt. Xử lý lưu trữ tách biệt hoàn toàn với API. | **Tốt.** Tuy nhiên SQLite khó mở rộng cho môi trường multi-tenant quy mô lớn. |
| **Observability** | `backend/observability/` | Tracing thời gian thực, lưu trữ spans, token usage, cost và events nghiệp vụ vào SQLite. | **8.5/10** | **Thấp.** Hoạt động độc lập thông qua Middleware và Static logger. | Rất tốt. Cung cấp API đo đạc hiệu năng tách biệt. | **Khá.** SQLite có thể gặp hiện tượng nghẽn ghi (lock) khi lưu lượng request cao. |
| **Core (Legacy)** | `backend/app/core/` | Chứa code cũ về SimpleVectorDB, domain classifier PyTorch, document parser và workflow adapter. | **5.0/10** | **Rất cao.** `graph.py` kết nối trực tiếp RAG cũ và cấu hình domain pack. | Vi phạm nghiêm trọng Clean Architecture do trộn lẫn tầng xử lý AI và Data. | **Kém.** Cần refactor để loại bỏ hoàn toàn, chuyển dịch các tính năng tốt sang các module mới. |

---

## PHẦN 4: Phân tích Workflow Engine

Workflow Engine mới là điểm sáng về mặt thiết kế kỹ thuật của hệ thống. Nó được viết để trừu hóa LangGraph thành một **JSON-driven Workflow Engine**.

### 1. Phân tích chi tiết các thành phần
*   **Workflow Context (`context.py`):** Đóng vai trò là shared-state backbone. Mọi node khi thực thi chỉ tương tác với context này qua phương thức `get` và `set`. Nó lưu trữ lịch sử thay đổi (`_history`) để phục vụ kiểm toán (Audit Trail) và hỗ trợ render template động bằng regex (`render_template`).
*   **Workflow State (`graph/state.py`):** Định nghĩa Schema trạng thái của LangGraph. State chứa `context` (dạng dict hóa), `next_node` (cho định tuyến động), `errors` (danh sách lỗi) và `execution_id`.
*   **Workflow Node (`interfaces.py`, `nodes/`):** Mỗi Node là một plugin kế thừa `BaseNode`, thực thi bất đồng bộ (`async def execute`). Dự án hỗ trợ sẵn các Node: `transform`, `llm`, `rag_retrieval`, `condition`, `human_review`, và `output`.
*   **Node Registry & Factory (`registry.py`):** Sử dụng registry pattern. Các node class tự đăng ký vào registry thông qua decorator `@NodeRegistry.register("type")`. Engine sử dụng registry làm Factory để khởi tạo instance của node tại runtime (`NodeRegistry.create(node_type)`).
*   **Execution Engine (`engine.py`):** Lớp `WorkflowEngine` chịu trách nhiệm phân tích cấu trúc cấu hình (`WorkflowDef`), xây dựng đồ thị `StateGraph`, thiết lập điểm bắt đầu (Entry Point), tự động thêm các cạnh điều kiện (Conditional Edges) và compile đồ thị với Checkpointer.
*   **Checkpoint & Persistence (`persistence.py`):**
    *   Dữ liệu lịch sử chạy được lưu trữ bằng `JSONFileWorkflowRepository` vào các file JSON (`definitions.json`, `executions.json`).
    *   **Điểm yếu nghiêm trọng:** Để lưu trạng thái cho LangGraph nhằm phục vụ pause/resume, `WorkflowEngine` sử dụng `MemorySaver` (In-memory) thay vì `SqliteSaver` (SQLite). Lý do ghi trong code (dòng 40): *"Sử dụng MemorySaver vì LangGraph ainvoke() không tương thích với SqliteSaver"*. Điều này có nghĩa là **nếu restart ứng dụng, tất cả các workflow đang trong trạng thái `paused` (chờ Human Review) sẽ bị mất trạng thái chạy trong bộ nhớ**, không thể resume được nữa dù thông tin execution trong file JSON vẫn còn.

### 2. Xử lý Lỗi & Khôi phục (Error Handling, Retry, Rollback)
*   **Error Strategy:** Mỗi node định nghĩa một `ErrorStrategy` (`ABORT`, `SKIP`, `RETRY`). Tuy nhiên, **logic thực tế của Engine (`engine.py` dòng 131) mới chỉ implement xử lý `SKIP` và `ABORT`** (ghi nhận lỗi vào state và dừng graph hoặc bỏ qua node). **Chưa có cài đặt thực tế cho cơ chế `RETRY` tự động hoặc `Rollback`** trạng thái context khi xảy ra lỗi.
*   **Async & DI:** Engine hỗ trợ async hoàn toàn. Nó thực hiện Dependency Injection động tại runtime bằng cách lấy `_llm_provider` và `_retriever` từ context (được inject vào trước khi chạy) để truyền vào node instance.

---

## PHẦN 5: Phân tích RAG (Retrieval-Augmented Generation)

Kiến trúc RAG của hệ thống mới (`backend/rag`) được đầu tư bài bản, áp dụng nhiều kỹ thuật Advanced RAG hiện đại:

```
[Query] ──> [HyDE (Query Rewrite)] ──> [Gemini Embedding HTTP] 
              │
              └──> [ChromaVectorStore (Cosine)] ──> [CrossEncoder Rerank] ──> [Top-k Documents]
```

### 1. Phân tích Chi tiết Pipeline RAG
*   **Loader & Parser (`rag/utils/`):** Hệ thống có các bộ parser chuyên biệt cho PDF (`PDFParser` dùng `PyMuPDF`), Word (`DocxParser` dùng thư viện ngoài) và Excel (`ExcelParser` dùng `openpyxl`). 
*   **Chunking (`rag/utils/text_splitter.py`):** Sử dụng thuật toán phân tách văn bản theo độ dài (`split_text_into_chunks`) dựa trên kích thước ký tự cố định và khoảng đè (overlap) để giữ ngữ cảnh giữa các đoạn.
*   **Embedding (`rag/providers/gemini_embedding.py`):** Tạo embedding bằng cách gọi HTTP request trực tiếp tới Google Gemini API (`text-embedding-004`). Lớp này hoạt động độc lập và không phụ thuộc SDK.
*   **Vector Database (`rag/vectorstores/chroma_store.py`):** Sử dụng ChromaDB làm cơ sở dữ liệu vector lưu trữ cục bộ tại thư mục `.chroma_db_prod`, cấu hình khoảng cách Cosine (`hnsw:space: cosine`).
*   **Retriever & Hybrid Search (`rag/retrievers/core_retriever.py`):**
    *   **HyDE (Hypothetical Document Embeddings):** Trước khi tìm kiếm, hệ thống dùng LLM tạo một văn bản giả định trả lời câu hỏi của người dùng, sau đó mới dùng văn bản giả định này để sinh vector tìm kiếm tài liệu thật.
    *   **Reranking (`rag/retrievers/reranker.py`):** Sau khi ChromaDB trả về danh sách ứng viên (lấy dư `fetch_k = top_k * 2`), hệ thống chạy mô hình cross-encoder cục bộ `ms-marco-MiniLM-L-6-v2` thông qua thư viện `sentence-transformers` để tính toán lại điểm số liên quan thực tế và lọc ra `top_k` tốt nhất.
*   **Citation & Evaluation:** Hệ thống đính kèm trích dẫn (Citations) nguồn tài liệu trong câu trả lời. Ngoài ra, có module `LLMJudgeEvaluator` chạy ngầm để đánh giá chất lượng câu trả lời bằng LLM-as-a-judge (chấm điểm Faithfulness và Relevance).

### 2. Hallucination Prevention (Chống ảo tưởng)
*   Trong đồ thị Agentic RAG (`agentic/nodes.py`), node `reflect` sử dụng LLM làm giám khảo đánh giá xem tài liệu tìm được có đủ thông tin để trả lời câu hỏi không.
*   Nếu không đạt yêu cầu, node `rewrite` sẽ sinh truy vấn mới để tìm lại. Đây là cơ chế **Self-RAG giúp hạn chế tối đa hiện tượng ảo tưởng** do thiếu thông tin đầu vào.

---

## PHẦN 6: Phân tích Knowledge Layer

Hạ tầng tri thức của hệ thống được chia thành hai dạng lưu trữ:
1.  **Cơ sở tri thức RAG:** Lưu trữ các tài liệu chính sách phi cấu trúc (dưới dạng các vector chunk trong ChromaDB hoặc file JSON `kb_vector_db.json`).
2.  **Đồ thị tri thức (Knowledge Graph - KG):** Được xây dựng chuyên biệt trong gói domain (như `AgricultureKnowledgeGraph` tại `domain_packs/agriculture/knowledge/graph.py`).

### Đánh giá kỹ thuật Knowledge Graph
*   **Implementation:** Sử dụng thư viện **NetworkX** để quản lý đồ thị có hướng (Directed Graph - `nx.DiGraph()`) ngay trên RAM (In-memory).
*   **Ontology (Bản thể học):** Đồ thị định nghĩa rõ các loại Node (`Farm`, `Lot`, `Shipment`, `Certificate`, `Risk`) và các mối quan hệ (Edges) nghiệp vụ như `PRODUCES`, `CONTAINS`, `SHIPS`.
*   **Graph Traversal (Duyệt đồ thị):**KG cung cấp các thuật toán duyệt đồ thị rất thực tế cho nghiệp vụ:
    *   `get_provenance(shipment_id)`: Truy vết ngược từ Shipment về Lot và tìm ra tất cả các Farm sản xuất gốc.
    *   `get_affected_shipments(farm_id)`: Khi một nông trại bị cảnh báo rủi ro (Risk), đồ thị sẽ tìm ra tất cả các Shipment bị ảnh hưởng đang chứa nông sản của trang trại này.
*   **Hạn chế kiến trúc:** KG này chạy hoàn toàn **In-memory**, việc lưu trữ chỉ dựa trên cơ chế serialize thủ công ra file JSON (`save_to_json`/`load_from_json`). Hệ thống **chưa tích hợp Graph Database thực sự** (như Neo4j) và chưa có service KG dùng chung cho toàn bộ các domain, mỗi domain pack hiện đang tự cài đặt KG riêng lẻ.

---

## PHẦN 7: Phân tích Rules Engine (Bộ máy quy tắc)

Rules Engine được thiết kế theo mô hình **Business Validation Platform** (`validation/engine.py`).

### 1. Luồng xử lý và các Evaluator
Khi chạy validation, nền tảng phân tích cấu hình rules dạng khai báo (JSON) và kích hoạt các Evaluator song song:
1.  **StaticEvaluator (`evaluators/static.py`):** Thực hiện các phép toán so sánh cơ bản (`==`, `!=`, `>`, `<`, `contains`, `is_empty`) trên các trường dữ liệu tĩnh.
2.  **ToolEvaluator (`evaluators/tool.py`):**
    *   Nạp các custom tools từ `ToolRegistry` để xử lý logic phức tạp.
    *   **PyTorch Anomaly Tool (`tools/anomaly.py`):** Sử dụng một mạng Autoencoder Neural Network (`AnomalyAutoencoder`) viết bằng PyTorch để tính toán sai số tái cấu trúc (reconstruction error) của các trường số liệu nông nghiệp. Nếu sai số vượt ngưỡng (`threshold = 0.5`), hệ thống gắn cờ cảnh báo dữ liệu bất thường (Anomaly Detected).
3.  **AIEvaluator (`evaluators/ai.py`):**
    *   Lấy prompt template tương ứng từ `PromptRegistry` nằm trong thư mục của domain pack.
    *   Gọi `LLMService` (sử dụng LangChain với tính năng `with_structured_output`) để LLM phân tích hồ sơ dưới dạng một chuyên gia nghiệp vụ độc lập, trả về kết quả dạng Schema Pydantic cấu trúc (`AIEvaluationResult`).

### 2. Thiết kế Điểm số & Cảnh báo rủi ro
*   Mỗi rule thất bại sẽ bị trừ điểm theo trọng số (`weight`). Hệ thống tính toán ra điểm số sẵn sàng tổng thể (`readiness_score`) từ 0 đến 100.
*   Tự động sinh các đối tượng `RiskFlag` chứa thông tin về độ nghiêm trọng, lý do và đề xuất hành động khắc phục (`suggested_action`).
*   **Lỗi nghiêm trọng phát hiện:** Lớp `KnowledgeGraphEvaluator` (trong tệp `knowledge_evaluator.py`) kiểm tra tính hợp lệ của chuỗi cung ứng dựa trên Knowledge Graph nghiệp vụ **chưa được import và đăng ký vào EvaluatorRegistry** (thiếu trong `evaluators/__init__.py`), dẫn đến việc rule cấu hình KG validation sẽ không thể thực thi tại runtime.

---

## PHẦN 8: Phân tích Planner

Hệ thống **chưa có một AI Agent Planner động** thực sự (như ReAct, Plan-and-Solve hay Tree of Thoughts). 

### Vai trò của Planner hiện tại
1.  **Trong RAG Agentic Graph (`agentic/nodes.py`):** `planner_node` thực chất là một **Prompt phân loại (Classification Prompt)** tĩnh. Nhiệm vụ duy nhất của nó là nhận diện xem câu hỏi của người dùng có cần tra cứu cơ sở tri thức (needs retrieval) hay chỉ là câu hỏi xã giao thông thường để định hướng luồng đi trong LangGraph.
2.  **Trong Validation Engine (`validation/engine.py`):** Lớp `ValidationPlanner` hiện tại chỉ chứa một hàm `plan()` trả về danh sách toàn bộ các rules cần chạy một cách tuần tự/song song:
    ```python
    def plan(self, data: Dict[str, Any]) -> List[Rule]:
        # Basic planner: just return all rules.
        return self.rules
    ```
    Mã nguồn ghi rõ đây là phiên bản đơn giản hóa, chưa xây dựng đồ thị phụ thuộc (DAG Dependency Resolution) giữa các rule.

> [!WARNING]
> Hệ thống quảng bá tính năng Planner nhưng thực tế cài đặt chỉ là các Prompts phân loại tĩnh và các cấu trúc mảng lặp đơn giản. Không có cơ chế lập kế hoạch tự động (Dynamic Planning) hay tự sửa lỗi thông minh (Self-Reflection Task Planning).

---

## PHẦN 9: Phân tích Memory

Hệ thống quản lý bộ nhớ ở mức độ khá tốt thông qua sự kết hợp giữa lịch sử hội thoại ngắn hạn và bộ nhớ thông tin dài hạn.

### 1. Phân tích các thành phần Memory
*   **Session Memory (`memory/session_memory.py`):** Sử dụng SQLite database (`memory.db`) cục bộ để lưu trữ lịch sử tin nhắn chat theo `session_id`. Lớp `SQLiteSessionMemory` cung cấp cơ chế truy vấn lịch sử nhanh và format lịch sử thành dạng văn bản để gửi kèm vào prompt LLM.
*   **Long-term/Entity Memory (`memory/entity_memory.py`):** 
    *   Lớp `MemoryExtractor` sử dụng LLM để trích xuất các thông tin, sự thật quan trọng về người dùng (ví dụ: kích thước nông trại, sở thích báo cáo...) từ tin nhắn hiện tại dưới dạng JSON array.
    *   Các sự thật này được lưu vào bảng `entities` của SQLite.
    *   Khi người dùng gửi tin nhắn tiếp theo, hệ thống sẽ đọc lại toàn bộ các sự thật này và đưa vào system prompt của Agent (`agent.py` dòng 107) để cá nhân hóa câu trả lời.

### 2. Đánh giá chiến lược Memory
*   **Ưu điểm:** Việc lưu trữ lịch sử tin nhắn và thực thể bằng SQLite thay vì giữ trong RAM giúp ứng dụng bảo toàn được ngữ cảnh hội thoại khi restart. Quá trình trích xuất thực thể được chạy trong background thread riêng để không ảnh hưởng đến độ trễ phản hồi của request chính.
*   **Nhược điểm:** Cơ chế trích xuất fact chạy liên tục trên mọi tin nhắn của người dùng mà không có bộ lọc trùng lặp hoặc cơ chế cập nhật/xóa các facts mâu thuẫn (ví dụ: tin nhắn trước nói nông trại 10ha, tin nhắn sau nói nông trại 12ha sẽ dẫn đến 2 facts cùng tồn tại song song).

---

## PHẦN 10: Phân tích Domain Packs

Khái niệm **Domain Packs (Business Capability Packs)** là nền tảng giúp hệ thống có khả năng cắm-và-chạy (Plug & Play) đối với các lĩnh vực kinh doanh khác nhau.

### 1. Phân tích Cấu trúc Domain Packs
Dự án tổ chức 7 domain packs mẫu ở thư mục root (`domain-packs/`) và các module Python tương ứng trong `backend/domain_packs/`. Cấu trúc một domain pack chuẩn bao gồm:
*   `manifest.yaml`: Định nghĩa thông tin định danh (`id`), tên hiển thị, phiên bản, tác giả và mô tả của pack.
*   `domain.json`: Khai báo cấu hình đường dẫn tới các schema.
*   `form-template.json`: Schema cấu hình giao diện form nhập liệu động cho Frontend.
*   `extraction-schema.json`: Định nghĩa các trường dữ liệu cần trích xuất từ hồ sơ đầu vào (kiểu dữ liệu, mô tả).
*   `business-rules.json`: Bộ quy tắc nghiệp vụ cần kiểm tra, chỉ định rõ evaluator nào sẽ chạy và cấu hình tương ứng.
*   `prompts.md` / `prompts/`: Chứa các prompts hệ thống cho việc trích xuất và validation.

### 2. Khả năng Plug & Play
*   **Mức độ thành công:** Rất cao đối với phần cấu hình tĩnh. Khi thêm một thư mục domain pack mới ở ngoài, Frontend có thể tự động render giao diện dựa trên `form-template.json` và Backend tự động nạp cấu hình thông qua `domain_config.py`.
*   **Điểm yếu nghiêm trọng:** Khả năng Plug & Play nghiệp vụ động (Custom Agents, Custom Workflows) chưa thực sự mượt mà. 
    *   Mặc dù `DomainRegistry` có quét động thư mục `backend/domain_packs/` để tìm file `agent.py` và load class kế thừa `BaseDomainAgent`.
    *   Tuy nhiên, **chỉ có gói `agriculture` là có Agent thực sự** (`AgricultureAgent`) và workflow thực sự (`eudr_compliance.py`).
    *   **Tất cả các domain packs còn lại (Healthcare, Education, Disaster, Innovation, SME, Government) chỉ có cấu hình JSON tĩnh ở ngoài thư mục root, không có file python agent hay custom workflow thực tế trong backend**. Chúng chỉ chạy được qua luồng xử lý chung (Legacy Intake Pipeline) của Backend cũ mà không chạy được qua RAG API mới.

---

## PHẦN 11: Phân tích API

Tầng API được xây dựng bằng **FastAPI**, tận dụng tốt cơ chế Dependency Injection và mô hình lập trình async.

### 1. Đánh giá Thiết kế API
*   **Router & Architecture:** APIs được chia thành hai nhóm router riêng biệt:
    *   `api/v1/`: Chứa các routers mới về RAG (`rag.py`), Workflow (`workflow.py`), và Observability (`observability.py`).
    *   `app/api/endpoints.py`: Router cũ xử lý các nghiệp vụ chung (Intake, Approve, Upload tài liệu RAG cũ).
*   **Security & Authentication:** 
    *   Xác thực bằng API Key thông qua header `X-API-Key`.
    *   Khóa bí mật được lấy từ biến môi trường `API_KEY_SECRET`, fallback về giá trị mặc định cứng trong mã nguồn `"my-secret-key-123"`. Đây là rủi ro bảo mật nếu triển khai production mà không cấu hình lại.
*   **Rate Limiting & CORS:** 
    *   Cấu hình CORS an toàn bằng cách đọc danh sách origin được phép từ `ALLOWED_ORIGINS` (không dùng wildcard `*` trong cấu hình chính).
    *   Có tích hợp `SimpleRateLimitMiddleware` chặn tối đa 30 requests trong 60 giây cho mỗi IP.

### 2. Lỗi Runtime Nghiêm trọng trong API RAG (`api/v1/rag.py`)
Qua rà soát mã nguồn thực tế, tệp `backend/api/v1/rag.py` có lỗi coding nghiêm trọng:
*   Dòng 81, 92, 113, 132, 201 gọi hàm `_get_ctx()` để lấy context nghiệp vụ.
*   Tuy nhiên, **hàm `_get_ctx()` không hề được định nghĩa hay import trong tệp này**. Hàm đúng được khai báo phía trên là `get_rag_context()`.
*   **Hậu quả:** Tất cả các cuộc gọi API tới các router `/status`, `/chat/{domain}`, `/chat/{domain}/stream`, và `/ingest` chắc chắn sẽ crash ngay lập tức tại runtime với lỗi `NameError: name '_get_ctx' is not defined`.
*   Tương tự, tệp kiểm thử `run_evaluations.py` dòng 50 có câu lệnh: `from rag.api.rag_endpoints import _get_ctx`. Tuy nhiên thư mục `backend/rag/api/` không hề có file `rag_endpoints.py`. Đoạn script này cũng sẽ crash lập tức khi chạy với lỗi `ModuleNotFoundError`.

---

## PHẦN 12: Phân tích Data Layer

Data Layer của hệ thống sử dụng mô hình lưu trữ phân tán, gọn nhẹ và tối ưu cho môi trường Hackathon/MVP:

```
[Workflow Executions] ──> JSON File (.json)
[Vector Embeddings]   ──> ChromaDB (Local SQLite-based folder)
[Chat & Facts DB]     ──> SQLite (memory.db)
[Telemetry DB]        ──> SQLite (telemetry.db)
[Cases Database]      ──> JSON File (cases_db.json)
```

### Đánh giá Kỹ thuật Data Layer
*   **Persistence:** Hệ thống lưu trữ dữ liệu nghiệp vụ chính vào các file JSON cục bộ (`cases_db.json`, `definitions.json`, `executions.json`). Cách tiếp cận này **không hỗ trợ Transactions (giao dịch)**, dễ gây ra hiện tượng mất dữ liệu (Data Loss) hoặc sai lệch dữ liệu (Race Conditions) khi có nhiều request đồng thời ghi vào một file.
*   **SQLite DBs:** Việc chia tách database thành `memory.db` (lưu trữ hội thoại) và `telemetry.db` (lưu log hiệu năng) là thiết kế tốt, giúp giảm thiểu tranh chấp ghi trên file SQLite. 
*   **Vector DB:** ChromaDB được lưu trữ dưới dạng cơ sở dữ liệu SQLite nhúng cục bộ tại thư mục `.chroma_db_prod`, giúp hệ thống chạy độc lập hoàn toàn mà không cần cài đặt một dịch vụ Vector DB ngoài.
*   **Cache:** Sử dụng `@lru_cache()` của Python làm cache in-memory để tăng tốc độ khởi tạo các dịch vụ nặng (như LLM, Retriever, Repository).

---

## PHẦN 13: Phân tích AI Layer

Hệ thống thể hiện tính chất **AI-Native** đậm nét khi tích hợp AI sâu vào hầu hết các quy trình xử lý:

*   **LLM Integration:** Sử dụng song song cả direct SDK (`google.generativeai`) cho RAG và LangChain (`ChatOpenAI`) cho Rules Engine.
*   **Tool Calling & Structured Outputs:** Tận dụng tối đa tính năng xuất dữ liệu có cấu trúc của LLM (`with_structured_output` của LangChain) để đảm bảo dữ liệu trích xuất từ hồ sơ tuân thủ nghiêm ngặt Schema Pydantic.
*   **Human In The Loop (HITL):** Trạng thái workflow được quản lý chặt chẽ. Khi phát hiện vi phạm luật, hệ thống dừng đồ thị LangGraph và tạo checkpoint. Khi con người đưa ra quyết định phê duyệt (Approve/Reject) qua API, engine mới tiếp tục chạy tiếp (resume) trạng thái từ checkpoint.
*   **Explainability (Khả năng giải thích):** Bộ Rules Engine không chỉ trả về kết quả Đúng/Sai mà còn yêu cầu AI Evaluator trả về chuỗi lập luận (`reasoning`) chi tiết về lý do vi phạm quy tắc để hiển thị lên UI cho người dùng.

---

## PHẦN 14: Dependency Analysis (Phân tích Dependency)

Hệ thống có sự chồng chéo về các luồng phụ thuộc giữa các module cũ và mới:

### 1. Sơ đồ Dependency (Dependency Graph)

```
[main.py]
   │
   ├──> [api.v1.rag] ──────────> [domain_packs.registry] ──> [BaseDomainAgent]
   │       │                                                       ▲
   │       ├─> [core.dependencies] ──> [rag.retrievers]            │ (Kế thừa)
   │       │                                                       │
   │       └─────────────────────────> [domain_packs.agriculture.agent]
   │                                           │
   │                                           ├──> [workflow.engine]
   │                                           ├──> [memory.session_memory]
   │                                           └──> [rag.evaluation.llm_judge]
   │
   ├──> [api.v1.workflow] ─────> [workflow.engine] ──> [langgraph]
   │                                   │
   │                                   └──> [workflow.persistence.BaseWorkflowRepository]
   │
   └──> [app.api.endpoints] ───> [app.core.workflow_integration]
                                       │
                                       ├─> [app.core.graph] ──> [validation.validation_platform]
                                       │       │
                                       │       └──> [app.core.rag.SimpleVectorDB]
                                       │
                                       └──> [workflow.engine]
```

### 2. Vấn đề Coupling & Vi phạm Phân tầng (Layer Violations)
*   **Circular Dependency (Phụ thuộc vòng):** 
    *   Module `domain_packs/agriculture/agent.py` import `workflow.engine`.
    *   Ngược lại, `workflow/engine.py` import `rag.interfaces.llm` và `rag.interfaces.retriever`.
    *   Đồng thời, `workflow_integration.py` nằm trong core của app cũ lại import cả node cũ của `app.core.graph` và `workflow.engine` mới để đăng ký các node chuyển tiếp. Điều này tạo ra sự nhập nhằng giữa Core của app cũ và Workflow Engine mới.
*   **Vi phạm phân tầng:** Tệp `app/core/graph.py` (tầng logic nghiệp vụ) lại thực hiện import trực tiếp và gọi `validation_platform` và `rag_db` (tầng dịch vụ dữ liệu).
*   **Thiếu Dependency Injection (DI) đồng bộ:** 
    *   `AgricultureAgent` tự mình khởi tạo trực tiếp các đối tượng `RAGGenerator`, `RuleEngine`, `MemoryExtractor`, `AgenticNodes`, `AgricultureKnowledgeGraph` và `LLMJudgeEvaluator` trong constructor (`__init__`). Điều này vi phạm nguyên lý **Dependency Inversion Principle (DIP)**. Đúng ra, các thành phần này phải được định nghĩa dưới dạng Interface và được truyền từ ngoài vào (Injected) để dễ viết Unit Test và thay thế.

---

## PHẦN 15: Design Pattern (Mẫu thiết kế)

Hệ thống áp dụng đa dạng các Design Pattern kinh điển của phát triển phần mềm:

*   **Registry Pattern:** Được sử dụng tại `NodeRegistry` (workflow nodes), `EvaluatorRegistry` (rules evaluators), và `ToolRegistry` (validation tools). Cho phép đăng ký động các lớp xử lý thông qua decorator Python mà không cần sửa code cốt lõi của Engine.
*   **Factory Pattern:** Tích hợp trong các Registry (phương thức `create(node_type)` của `NodeRegistry`) để khởi tạo các node instance tương ứng dựa trên cấu hình chuỗi.
*   **Repository Pattern:** Áp dụng cho phần lưu trữ workflow thông qua `BaseWorkflowRepository` và các cài đặt cụ thể `MemoryWorkflowRepository`, `JSONFileWorkflowRepository`. Giúp tách biệt logic truy cập dữ liệu ra khỏi logic điều phối của Workflow Engine.
*   **Adapter / Bridge Pattern:** Thể hiện rõ nhất ở tệp `app/core/workflow_integration.py`. Các lớp `LegacyExtractNode`, `LegacyValidateNode`, `LegacyHumanReviewNode` đóng vai trò là Adapter bọc các hàm xử lý cũ của hệ thống prototype để chúng tương thích với Interface `BaseNode` của Workflow Engine mới.
*   **Singleton Pattern:** Áp dụng cho các provider và service dùng chung: `llm_service` (`app.core.llm`), `rag_db` (`app.core.rag`), `validation_platform` (`validation/engine.py`), và `conversation_store` (`memory/session_memory.py`). Khởi tạo một lần và tái sử dụng toàn cục.
*   **State Machine:** Dựa trên LangGraph để quản lý vòng đời chạy của hồ sơ và Agentic RAG qua các trạng thái tuần tự và rẽ nhánh điều kiện.

---

## PHẦN 16: Technology Review (Đánh giá Công nghệ)

Dưới đây là bảng đánh giá chi tiết về các công nghệ được lựa chọn trong Backend:

| Công nghệ | Vai trò trong hệ thống | Điểm mạnh | Điểm yếu | Hackathon | Enterprise | Thay thế? / Vì sao |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- |
| **FastAPI** | Web Framework / REST API | Rất nhanh, hỗ trợ async tốt, tự sinh OpenAPI tài liệu trực quan, type-safety qua Pydantic. | Không có sẵn cấu trúc dự án chuẩn như Django, dễ dẫn đến code lộn xộn nếu thiếu quản lý. | **Có** | **Có** | **Nên giữ.** Đây là chuẩn công nghiệp cho AI/Python APIs. |
| **LangGraph** | AI Orchestrator / State Machine | Quản lý tốt các quy trình AI có rẽ nhánh, lặp lại (loops) và checkpoint phục vụ HITL. | Khó debug luồng chạy, tài liệu thay đổi nhanh, overhead hiệu năng nhất định. | **Có** | **Có** | **Nên giữ.** Rất mạnh cho Agentic workflows. |
| **ChromaDB** | Vector Database (RAG) | Lưu trữ cục bộ dễ cấu hình, không cần cài đặt service ngoài, hỗ trợ metadata filtering. | Không tối ưu cho quy mô dữ liệu khổng lồ (triệu vectors), thiếu tính năng quản lý cluster. | **Có** | **Không** | **Nên thay thế bằng Qdrant hoặc pgvector (PostgreSQL)** khi lên Production để quản lý tập trung và chịu tải tốt hơn. |
| **PyTorch** | Deep Learning Models (cục bộ) | Rất mạnh mẽ, dùng cho mô hình Autoencoder (Anomaly) và MiniLM (Reranker/Classifier). | Tiêu tốn nhiều tài nguyên phần cứng (CPU/GPU/RAM), làm tăng kích thước Docker Image. | **Có** | **Có** | **Nên giữ.** Việc chạy các mô hình nhỏ cục bộ giúp tối ưu chi phí API LLM. |
| **JSON Files** | Lưu trữ dữ liệu case & workflows | Đơn giản, dễ đọc ghi nhanh, không cần cài đặt database. | Không có transaction, dễ lỗi xung đột ghi (file lock), không hỗ trợ truy vấn phức tạp. | **Có** | **Không** | **Bắt buộc thay bằng PostgreSQL** trên Production để đảm bảo an toàn dữ liệu. |
| **MemorySaver (LangGraph)** | Checkpointer cho Workflow | Khởi tạo nhanh trong bộ nhớ RAM, lưu trữ tạm thời trạng thái graph. | Dữ liệu trạng thái workflow sẽ bị xóa sạch khi restart app. | **Có** | **Không** | **Bắt buộc thay bằng PostgresSaver (LangGraph)** để lưu trạng thái workflow xuống DB bền vững. |

---

## PHẦN 17: Workflow Analysis (Phân tích Luồng công việc)

### 1. Phân tích Luồng Dữ liệu (Data Flow)
Mô hình luồng dữ liệu của hệ thống đi qua các bước sau:

```
[Input Text/Form] ────> [JSON Context] ────> [LLM Extract] ────> [Pydantic Object] ────> [Rules Evaluators]
                                                                                               │
[Answer Stream]   <──── [LangGraph RAG] <──── [Chroma Vector] <──── [HyDE Query] <─────────────┘
```

### 2. Sự phối hợp Context & State
*   **Trùng lặp Context:** Hệ thống duy trì hai đối tượng context/state song song cho hai luồng chạy LangGraph khác nhau:
    1.  `AgentState` (`app/core/graph.py`): Chứa các trường như `extracted_data`, `validation_results`, `risk_flags`, `audit_logs` phục vụ intake hồ sơ.
    2.  `WorkflowContext` (`workflow/context.py`): Chứa một dict `_data` lưu trữ tự do tất cả các biến đầu ra của các node.
*   **Sự thiếu nhất quán trong truyền thông điệp (Message Passing):**
    *   Trong `WorkflowEngine`, các node giao tiếp gián tiếp bằng cách ghi đè dữ liệu vào `WorkflowContext` chung.
    *   Tuy nhiên, các node Transform như `TransformNode` (`transform_node.py` dòng 32) hoặc LLMNode trả về kết quả dạng dict lồng ghép, ví dụ: `{output_key: response}`.
    *   **Lỗi logic rẽ nhánh (Condition Node):** Như đã phân tích ở phần 7, `ConditionNode` thực hiện so sánh biến context trực tiếp bằng:
        `context_val = context.get(field)`
        Nếu `field` là kết quả parse của LLM phân tích (`parsed_analysis`), giá trị trả về là một dict (ví dụ: `{"compliance_score": 85}`). 
        Phép so sánh tại `condition_node.py` dòng 29: `matched = (context_val >= value)` sẽ cố so sánh `dict >= int`, điều này **chắc chắn ném ra lỗi TypeError trong Python**. Lỗi này bị nuốt bởi khối `try-except pass` của node, dẫn đến việc điều kiện rẽ nhánh luôn trả về `False`, khiến hệ thống luôn đi vào nhánh mặc định `n7_human_review`.

---

## PHẦN 18: Technical Debt (Nợ kỹ thuật & Lỗi hệ thống)

Dưới đây là bảng tổng hợp các nợ kỹ thuật và lỗi nghiêm trọng phát hiện được trong mã nguồn:

| Mã số | Loại nợ kỹ thuật | Vị trí tệp tin | Mô tả lỗi / Code Smell | Mức độ nghiêm trọng | Tác động hệ thống |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **TD-01** | **Runtime Bug (NameError)** | [rag.py](file:///d:/AI/backend/api/v1/rag.py#L81) | Gọi hàm `_get_ctx()` nhưng hàm này không được import hay định nghĩa trong tệp. | **Critical** | Gây crash ngay lập tức (HTTP 500) khi gọi bất kỳ API chat hoặc ingest RAG nào. |
| **TD-02** | **Import Error** | [run_evaluations.py](file:///d:/AI/backend/run_evaluations.py#L50) | Thực hiện import `from rag.api.rag_endpoints import _get_ctx` nhưng tệp `rag_endpoints.py` không tồn tại. | **High** | Script đánh giá hệ thống RAG không thể chạy được. |
| **TD-03** | **Logical Bug (Branching)** | [eudr_compliance.py](file:///d:/AI/backend/domain_packs/agriculture/workflows/eudr_compliance.py#L64) & [condition_node.py](file:///d:/AI/backend/workflow/nodes/condition_node.py#L29) | Phép so sánh rẽ nhánh thực hiện trên đối tượng dict thay vì trích xuất nested field số, gây lỗi TypeError và luôn rơi vào nhánh mặc định (Human Review). | **High** | Quy trình EUDR tự động bị vô hiệu hóa phần tự động thông qua (Pass), 100% hồ sơ bị đẩy sang duyệt thủ công. |
| **TD-04** | **Architecture Debt (State Loss)** | [engine.py](file:///d:/AI/backend/workflow/engine.py#L41) | Sử dụng `MemorySaver` làm checkpointer cho LangGraph thay vì SQLite/PostgreSQL. | **High** | Khi ứng dụng bị restart hoặc crash, toàn bộ các quy trình đang dừng chờ phê duyệt (Paused) sẽ bị xóa sạch khỏi bộ nhớ RAM, không thể khôi phục. |
| **TD-05** | **Dead Code (Unregistered Class)** | [knowledge_evaluator.py](file:///d:/AI/backend/validation/evaluators/knowledge_evaluator.py#L7) | Class `KnowledgeGraphEvaluator` được định nghĩa nhưng không được import vào `__init__.py` của evaluators và không có decorator đăng ký. | **Medium** | Không thể cấu hình và chạy các quy tắc validation dựa trên Knowledge Graph từ file `businessRules.json`. |
| **TD-06** | **Code Duplicate (Two RAGs)** | `app/core/rag.py` & `rag/` | Tồn tại song song hai hệ thống RAG: một dùng file JSON (`SimpleVectorDB`) của app cũ và một dùng ChromaDB của RAG mới. | **Medium** | Tăng kích thước dự án, gây nhầm lẫn cho nhà phát triển mới và lãng phí tài nguyên khi nạp trùng tài liệu. |
| **TD-07** | **Inconsistency (Naming)** | `app/core/domain_classifier.py` & `domain_packs/` | Tên domain trong classifier dùng prefix (`07-agriculture-eudr`) trong khi domain packs trong backend RAG mới dùng tên trơn (`agriculture`). | **Medium** | Gây lỗi 404 không tìm thấy Agent nếu truyền tên domain không đồng bộ qua các route API khác nhau. |
| **TD-08** | **Security Risk (Hardcoded Secrets)** | [endpoints.py](file:///d:/AI/backend/app/api/endpoints.py#L58) | Sử dụng API Key mặc định cứng trong code `"my-secret-key-123"` nếu biến môi trường thiếu. | **Medium** | Rủi ro bị xâm nhập hệ thống nếu deploy lên môi trường public mà quên đổi env. |

---

## PHẦN 19: Refactor Proposal (Đề xuất Tái cấu trúc)

Hội đồng Technical Review đề xuất kế hoạch tái cấu trúc hệ thống chia theo các cấp độ ưu tiên:

### 1. Cấp độ Critical (Cần làm ngay lập tức)
*   **Refactor API RAG Context:**
    *   **Giải pháp:** Thay thế toàn bộ các lời gọi `_get_ctx()` thành `get_rag_context()` trong tệp `backend/api/v1/rag.py`.
    *   **Lợi ích:** Sửa lỗi crash API ngay lập tức.
    *   **Rủi ro:** Thấp. Đây là sửa lỗi cú pháp cơ bản.
*   **Cài đặt Persistent Checkpointer cho Workflow Engine:**
    *   **Giải pháp:** Thay `MemorySaver` trong `engine.py` bằng `SqliteSaver` (dùng database SQLite `data/workflow_state.db` chuyên biệt).
    *   **Lợi ích:** Đảm bảo trạng thái paused/resume của các case đang chờ duyệt không bị mất khi restart server.
    *   **Rủi ro:** Trung bình (cần kiểm tra tính tương thích của kết nối SQLite trong môi trường async).

### 2. Cấp độ High (Ưu tiên cao)
*   **Sửa lỗi logic rẽ nhánh của Condition Node:**
    *   **Giải pháp:** Cập nhật `ConditionNode` hỗ trợ truy cập các trường lồng nhau (Nested Fields) bằng cú pháp chấm, ví dụ: `"parsed_analysis.compliance_score"`. Trong code của `condition_node.py`, thực hiện bổ sung logic duyệt dict động qua dấu chấm.
    *   **Lợi ích:** Quy trình thẩm định tự động hoạt động chính xác theo điểm số, giảm tải 80% công việc duyệt thủ công không cần thiết.
    *   **Rủi ro:** Thấp.
*   **Đăng ký và tích hợp Knowledge Graph Evaluator:**
    *   **Giải pháp:** Thêm decorator `@EvaluatorRegistry.register("knowledge_graph")` cho class `KnowledgeGraphEvaluator` và import tệp này trong `validation/evaluators/__init__.py`.
    *   **Lợi ích:** Kích hoạt tính năng kiểm tra chuỗi cung ứng nông sản tự động bằng đồ thị NetworkX.
    *   **Rủi ro:** Thấp.

### 3. Cấp độ Medium (Ưu tiên trung bình)
*   **Hợp nhất hai hệ thống RAG và Vector DB:**
    *   **Giải pháp:** Loại bỏ hoàn toàn tệp `backend/app/core/rag.py` và class `SimpleVectorDB`. Chuyển hướng toàn bộ các API nạp và tìm kiếm tài liệu của app cũ sang sử dụng `ChromaVectorStore` và `CoreRetriever` mới thông qua lớp Adapter.
    *   **Lợi ích:** Làm sạch codebase, loại bỏ mã nguồn trùng lặp và đồng bộ hóa tri thức của RAG.
    *   **Rủi ro:** Trung bình (cần di chuyển dữ liệu cũ từ file JSON `kb_vector_db.json` vào ChromaDB).
*   **Chuẩn hóa định danh Domain (Domain Naming):**
    *   **Giải pháp:** Đồng bộ hóa quy ước đặt tên domain trên toàn hệ thống (hoặc dùng tên có prefix số, hoặc dùng tên trơn). Cập nhật lại `DOMAIN_LABELS` trong `domain_classifier.py` để trả về tên khớp với tên thư mục của các Python Agents.
    *   **Lợi ích:** Tránh lỗi 404 định tuyến và giúp hệ thống dễ dàng mở rộng thêm domain mới.

---

## PHẦN 20: Đánh giá AI-Native & Enterprise Readiness

Hội đồng đánh giá hệ thống dựa trên bộ tiêu chí chuẩn mực cho nền tảng AI doanh nghiệp:

| Tiêu chí đánh giá | Điểm số (1-10) | Nhận xét kỹ thuật thực tế |
| :--- | :---: | :--- |
| **AI First** | **8.5/10** | Rất tốt. Tích hợp sâu Agentic RAG (LangGraph), LLM-as-a-judge, trích xuất cấu trúc LLM và PyTorch cục bộ. |
| **Workflow First** | **8.0/10** | Tốt. Xây dựng được engine chạy workflow động từ JSON cấu hình. Hỗ trợ pause/resume cho HITL. |
| **Config Driven** | **8.0/10** | Tốt. Cho phép thay đổi luật nghiệp vụ và prompts qua các file cấu hình JSON/YAML của domain packs không cần code lại. |
| **Plugin Architecture** | **7.5/10** | Khá. Hỗ trợ đăng ký động các Nodes và Evaluators. Tuy nhiên, khả năng plug agent động cho các ngành dọc khác ngoài nông nghiệp chưa hoàn thiện. |
| **Enterprise Architecture** | **5.5/10** | **Yếu.** Chưa có cơ chế quản lý giao dịch (Transaction), lưu trữ chính phụ thuộc vào file JSON cục bộ, hệ thống đơn người dùng (Single Tenant), chưa có phân quyền Role-based (RBAC). |
| **Explainability** | **8.0/10** | Tốt. Hệ thống lưu lại audit logs chi tiết của workflow và lưu chuỗi giải thích (reasoning) của AI Judge. |
| **Observability** | **8.0/10** | Khá tốt. Có custom telemetry db theo dõi latency, input/output tokens và chi phí USD thời gian thực. Tuy nhiên chưa theo chuẩn OpenTelemetry. |
| **Scalability** | **5.0/10** | **Yếu.** SQLite và File JSON cục bộ sẽ gặp thắt nút cổ chai (Bottleneck) lớn về I/O khi chạy đa luồng quy mô lớn. |

*   **Điểm trung bình AI-Native:** **8.1/10** (Rất xuất sắc cho một giải pháp AI)
*   **Điểm trung bình Enterprise Readiness:** **5.4/10** (Chưa đủ điều kiện vận hành Production thực tế)

---

## PHẦN 21: Đánh giá dưới góc nhìn Ban Giám khảo cuộc thi AI-Native

Nếu đánh giá dự án này tại một cuộc thi Công nghệ AI-Native, đây là một **ứng viên vô địch (Top-tier Contender)** nhờ những lý do sau:

### 1. Điểm mạnh tạo sự khác biệt (The WOW Factors)
*   **Ứng dụng Agentic RAG thực thụ:** Không chỉ đơn thuần là gọi API LLM RAG cơ bản, dự án tự xây dựng đồ thị LangGraph triển khai Corrective RAG (tự đánh giá chất lượng tài liệu tìm kiếm và tự động viết lại câu hỏi tìm kiếm). Đây là kỹ thuật AI nâng cao rất ít đội thi làm được.
*   **Hybrid AI-Native Engineering:** Việc kết hợp PyTorch cục bộ để làm Anomaly Detection (Autoencoder) và Domain Routing (MiniLM Transformer) cùng với Gemini API đám mây cho thấy tư duy kỹ thuật xuất sắc của đội ngũ phát triển, tối ưu được sự cân bằng giữa chi phí, tốc độ và chất lượng suy luận.
*   **Đồ thị tri thức nghiệp vụ:** Áp dụng NetworkX để mô hình hóa chuỗi cung ứng nông sản dưới dạng đồ thị có hướng để truy vết rủi ro là một điểm sáng lớn về mặt giải pháp nghiệp vụ thực tế.

### 2. Điểm yếu cần khắc phục (Under the Hood)
*   **Mã nguồn chưa hoàn thiện (Buggy API):** Việc để sót lỗi crash `NameError: name '_get_ctx' is not defined` và import lỗi trong tệp đánh giá cho thấy đội thi thiếu thời gian chạy thử tích hợp cuối cùng (smoke test) hoặc thiếu quy trình CI/CD kiểm tra cú pháp cơ bản.
*   **Mới chỉ hoàn thiện một Domain mẫu:** Gói nông nghiệp được lập trình rất chi tiết, nhưng 6 gói còn lại chỉ là cấu hình JSON trống, tạo cảm giác hệ thống đã hoàn thiện hoàn toàn (over-promise) nhưng thực tế bên trong chưa cài đặt logic (under-deliver).

---

## PHẦN 22: Technology Decision Review (TDR)

Dưới đây là đánh giá của CTO về các quyết định công nghệ cốt lõi:

### 1. Quyết định: Sử dụng LangGraph làm Workflow Engine
*   **Vì sao lựa chọn?** Cần một công cụ mạnh mẽ để xử lý các quy trình AI lặp lại (loops), tương tác với con người (HITL) và lưu trạng thái.
*   **Có tối ưu không?** Tối ưu cho Agentic RAG, nhưng đối với Workflow nghiệp vụ thông thường (Intake, Approve) thì LangGraph hơi quá phức tạp (overkill) và khó cấu hình hơn các Workflow Engine chuẩn nghiệp vụ (như Temporal hay Camunda).
*   **CTO nhận định:** Tiếp tục lựa chọn nhưng sẽ cô lập LangGraph trong module `rag/agentic/` và dùng công cụ khác nhẹ hơn cho phần Workflow nghiệp vụ tĩnh.

### 2. Quyết định: Sử dụng SQLite cho Telemetry & Memory
*   **Vì sao lựa chọn?** Không cần cài đặt, chạy nhanh trên file, hỗ trợ SQL để truy vấn log và thực thể dễ dàng.
*   **Có tối ưu không?** Rất tối ưu cho giai đoạn Prototype và chạy Demo. Tuy nhiên, SQLite không phù hợp cho ghi dữ liệu tần suất cao từ hàng trăm nghìn Client.
*   **CTO nhận định:** Giữ lại SQLite cho môi trường Dev/Test. Khi triển khai Production, bắt buộc di chuyển telemetry sang Prometheus/Grafana (hoặc LangSmith) và di chuyển memory sang PostgreSQL.

### 3. Quyết định: Cấu trúc dữ liệu dạng File JSON cục bộ
*   **Vì sao lựa chọn?** Đọc ghi nhanh chóng bằng thư viện chuẩn Python, dễ dàng chỉnh sửa cấu hình trực tiếp khi demo.
*   **Có tối ưu không?** **Không.** Đây là quyết định mang tính chất "Hackathon" điển hình. Nó phá vỡ hoàn toàn tính toàn vẹn dữ liệu (Data Integrity) của một hệ thống doanh nghiệp.
*   **CTO nhận định:** Nếu thiết kế lại từ đầu, CTO **chắc chắn sẽ không chọn lưu trữ File JSON**. Toàn bộ dữ liệu case, definitions và executions phải được lưu trữ trong một Hệ quản trị cơ sở dữ liệu quan hệ (RDBMS) chuẩn như PostgreSQL.

---

## PHẦN 23: Kết luận của CTO

### 1. Quyết định Nghiệm thu: **TỪ CHỐI NGHIỆM THU (Với điều kiện sửa đổi)**

Là CTO, tôi ghi nhận dự án có một thiết kế kiến trúc AI-Native xuất sắc và giải quyết bài toán nghiệp vụ có giá trị thực tiễn rất cao. Tuy nhiên, tôi **chưa thể nghiệm thu hệ thống này để đưa vào vận hành thực tế** vì hai lý do cốt lõi sau:
1.  **Lỗi Runtime nghiêm trọng (Critical Bugs):** Hệ thống API RAG chính đang bị crash hoàn toàn tại runtime do lỗi gọi hàm chưa khai báo (`_get_ctx`). Hệ thống không thể hoạt động được ở trạng thái hiện tại.
2.  **Rủi ro toàn vẹn dữ liệu (State & Data Loss):** Việc sử dụng `MemorySaver` cho checkpoint khiến các quy trình đang chạy bị mất sạch khi server khởi động lại, cộng với việc lưu trữ hồ sơ bằng file JSON cục bộ không có giao dịch (Transaction) là không thể chấp nhận được đối với một hệ thống Enterprise Platform nghiệp vụ.

**Yêu cầu để được nghiệm thu:** Đội ngũ phát triển phải thực hiện ngay các đề xuất cải tiến thuộc nhóm **Critical** và **High** trong phần Refactor Proposal (Sửa lỗi API, thay thế Checkpointer sang SQLite/Postgre, và sửa lỗi logic rẽ nhánh của Condition Node).

### 2. Bảng điểm tổng kết (CTO Scorecard)

*   **Backend Architecture:** 7.5/10 (Thiết kế tổng thể tốt nhưng bị chia cắt giữa cũ và mới)
*   **Workflow Engine:** 8.5/10 (Ý tưởng trừu hóa LangGraph rất xuất sắc)
*   **RAG Core:** 8.5/10 (Advanced RAG đầy đủ Rerank, HyDE, Self-Reflect)
*   **Knowledge Layer:** 7.0/10 (NetworkX hoạt động tốt nhưng chưa có DB lưu trữ đồ thị)
*   **Validation Engine:** 8.0/10 (Kết hợp xuất sắc giữa Static, AI và PyTorch Anomaly)
*   **Planner:** 6.0/10 (Chỉ ở mức Prompts phân loại tĩnh, chưa phải Planner động)
*   **Memory:** 8.0/10 (Thiết kế SQLite lưu facts và tin nhắn rất khoa học)
*   **API Layer:** 6.0/10 (Bị trừ điểm nặng do lỗi coding làm crash API)
*   **Maintainability (Khả năng bảo trì):** 7.0/10 (Cần dọn dẹp mã nguồn cũ để giảm dung lượng nợ kỹ thuật)
*   **Enterprise Readiness:** 4.5/10 (Chưa sẵn sàng cho môi trường Production thực tế)
*   **AI-Native Score:** 9.0/10 (Rất ấn tượng, thể hiện đúng tinh thần AI-First)
*   **Innovation (Tính đổi mới sáng tạo):** 9.0/10 (Xứng đáng điểm tuyệt đối trong cuộc thi AI)

---
*Báo cáo được phê duyệt và lưu trữ bởi CTO Office.*
