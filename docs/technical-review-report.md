# BÁO CÁO NGHIỆM THU KỸ THUẬT TOÀN DIỆN (PRINCIPAL AI ARCHITECT)

**Dự án:** AI Business Workflow Copilot (Hackathon Boilerplate)
**Vai trò đánh giá:** Principal AI Architect, Staff Software Engineer
**Ngày đánh giá:** 30/06/2026

---

## PHẦN 1: GIẢI THÍCH TỔNG QUAN DỰ ÁN

### 1.1. Dự án giải quyết bài toán gì?
Hệ thống giải quyết bài toán "Tự động hóa luồng nghiệp vụ chuyên ngành" (Business Workflow Automation) bằng cách ứng dụng AI để thay thế con người ở các bước đòi hỏi đọc hiểu, trích xuất dữ liệu, và đối chiếu quy định.

### 1.2. Đối tượng sử dụng
- **Doanh nghiệp / Tổ chức:** Cần xử lý lượng lớn hồ sơ, chứng từ (SME, Nông nghiệp, Chính phủ, Y tế).
- **Nhân sự vận hành (Operator/Reviewer):** Sử dụng hệ thống để review kết quả do AI đề xuất thay vì tự làm từ đầu tới cuối.

### 1.3. Business Value & AI Value
- **Business Value:** Tiết kiệm 80% thời gian xử lý hồ sơ, chuẩn hóa quy trình, giảm sai sót do con người (Human Error), lưu trữ toàn vẹn hồ sơ (Audit Trail).
- **AI Value:** Chuyển đổi dữ liệu phi cấu trúc (Văn bản tự do, PDF, Ảnh) thành dữ liệu có cấu trúc. Phân loại domain tự động, trích xuất thực thể chính xác, và đối chiếu chính sách (RAG) một cách linh hoạt mà rule cứng không làm được.

### 1.4. Tại sao cần AI? Tại sao không dùng phần mềm truyền thống?
Phần mềm truyền thống đòi hỏi người dùng phải nhập liệu (Data Entry) vào hàng tá form cố định và chỉ check được các rule logic cứng (VD: `age > 18`). 
Với AI-Native, đầu vào là "Tự nhiên" (Văn bản, File). AI tự hiểu bối cảnh, trích xuất dữ liệu, và RAG cho phép đối chiếu các chính sách ở dạng văn bản ngữ nghĩa (Semantic) mà không cần code cứng rule.

---

## PHẦN 2: PHÂN TÍCH TOÀN BỘ KIẾN TRÚC

Hệ thống sử dụng kiến trúc AI-Native N-Tier, kết hợp giữa Deterministic Logic (Rule Engine) và Probabilistic Logic (LLM).

```mermaid
graph TD
    subgraph Frontend [Frontend: Next.js + Tailwind + Framer Motion]
        UI[User Interface]
        State[Workspace State Hook]
        DynamicForm[Dynamic Form Engine]
    end

    subgraph Backend [Backend: FastAPI Python]
        API[API Endpoints]
        DomainConfig[Domain Config Loader]
        Graph[LangGraph State Machine]
        Rules[Business Rule Engine]
    end

    subgraph AILayer [AI Layer: Hybrid Stack]
        NER[PyTorch NER - PhoBERT]
        Classifier[PyTorch Domain Classifier]
        OCR[PyTorch TrOCR / Document Parser]
        LLM[LLM Service - Gemini/GPT]
    end

    subgraph DataLayer [Data Layer]
        VectorDB[(Chroma Vector DB)]
        MockDB[(JSON Mock Data)]
    end

    UI --> State
    State <--> API
    API --> DomainConfig
    API --> Classifier
    API --> OCR
    API --> Graph

    Graph --> NER
    Graph --> LLM
    Graph --> Rules
    Graph --> VectorDB

    Rules --> MockDB
```

---

## PHẦN 3: GIẢI THÍCH TOÀN BỘ CẤU TRÚC THƯ MỤC

### 3.1. `/backend` (FastAPI)
- **Vai trò:** Xử lý logic, orchestration, AI inference.
- **Quan hệ:** Cung cấp REST API cho Frontend, gọi sang LLM API.
- **Điểm mạnh:** Tách biệt rõ ràng tầng `api` (Router) và `core` (Business Logic & AI).
- **Cải thiện:** Cần một thư mục `services` để tách biệt domain logic khỏi `core`, và `models` để định nghĩa DB schema nếu kết nối SQL.

### 3.2. `/frontend` (Next.js)
- **Vai trò:** Trình bày giao diện, quản lý state phiên làm việc.
- **Điểm mạnh:** Tách biệt `modules` (chứa logic domain, UI feature) và `app` (chứa App Router routing). Giao diện dùng Framer Motion rất xuất sắc.
- **Cải thiện:** State management đang dồn nhiều vào custom hook `useWorkflowWorkspace.ts`, dễ trở thành God Hook. Cần tách ra context hoặc dùng Zustand/Redux.

### 3.3. `/domain-packs`
- **Vai trò:** Chứa cấu hình JSON, prompt, rule cho từng domain.
- **Điểm mạnh:** Design tuyệt vời theo hướng Data-Driven / Config-Driven. Chuyển domain không cần sửa code.
- **Cải thiện:** Khi số lượng pack tăng, cần có UI để quản trị (Admin Dashboard) thay vì sửa file JSON.

---

## PHẦN 4: REVIEW BACKEND

### 4.1. Graph (`graph.py`)
- Sử dụng LangGraph `StateGraph` để định nghĩa Workflow: `extract -> validate -> human_review`.
- Rất xuất sắc trong việc duy trì state (AgentState). Mở rộng thêm các node (VD: duyệt lại, bổ sung hồ sơ) rất dễ.

### 4.2. API (`endpoints.py`)
- Router thiết kế chuẩn RESTful. Xử lý lỗi với HTTPExceptions.
- Đã tách các endpoint cho domain, intake, approve, và classifier.

### 4.3. Core & AI Flow
- Hybrid flow: Dùng PyTorch (NER) chạy trước để pre-extract, sau đó LLM (Gemini) fill in the gap. Chiến thuật này cực kỳ pro để giảm hallucination và giảm token cost.

### Đánh giá Backend:
- Kiến trúc Clean, tách bạch state graph và service.
- **Điểm trừ:** Singleton pattern sử dụng quá nhiều (`ner_extractor = NERExtractor()`, `llm_service = LLMService()`). Trong môi trường multi-worker (Gunicorn/Uvicorn), memory footprint của PyTorch models sẽ bị nhân lên hoặc gây lỗi VRAM. Cần xử lý Lifespan context của FastAPI thay vì init lúc load file.

---

## PHẦN 5: REVIEW FRONTEND

### 5.1. UX & UI Components
- Giao diện cực kỳ bóng bẩy, sử dụng `Framer Motion` cho `StaggerContainer`, `SpotlightCard`. Phù hợp cho pitching.
- Validation Panel, Breathing Dots mang lại cảm giác AI-Native realtime.

### 5.2. State Management
- `useWorkflowWorkspace.ts` quản lý toàn bộ flow từ việc chọn Domain -> Cấu hình -> Intake -> Review.
- UX cho luồng duyệt (Approve/Reject) trực quan.

### Đánh giá Frontend:
- **Điểm mạnh:** UI/UX đạt điểm 9.5/10 cho một sản phẩm Hackathon. Các hiệu ứng skeleton loading và layout chuyển đổi rất mượt.
- **Điểm trừ:** Form động (Dynamic Form) chưa xử lý validation sâu ở client (Formik/React Hook Form + Zod).

---

## PHẦN 6: REVIEW AI LAYER

Hệ thống sử dụng **Hybrid AI Strategy** rất tinh tế:
1. **Domain Classifier (PyTorch - sentence-transformers):** Tốc độ cao, phân loại tự động intent/domain thay vì dùng LLM làm router (tiết kiệm 100% token cho bước routing).
2. **Document Parser (PyMuPDF + TrOCR):** Xử lý được cả ảnh scan, PDF, Excel.
3. **NER Extractor (PhoBERT):** Trích xuất thực thể cứng (PERSON, ORG, MONEY) trước, truyền vào prompt LLM. Giảm ảo giác cực tốt đối với tiếng Việt.
4. **Structured LLM:** Dùng `with_structured_output` của LangChain + Pydantic. Đảm bảo output 100% JSON đúng schema.
5. **RAG:** Dùng ChromaDB local, query bằng embedding.

**Đánh giá:** Chiến lược AI hoàn hảo cho Enterprise. Không lạm dụng LLM, dùng model chuyên biệt cho từng tác vụ nhỏ.

---

## PHẦN 7: REVIEW BUSINESS RULES

- **Hoạt động:** Rule được định nghĩa trong `business-rules.json`. `rules_engine.py` sẽ parse config (các toán tử `is_empty`, `greater_than`, `contains`) và đánh giá JSON output từ AI.
- **Đánh giá:** Cách làm Config-Driven này rất tốt cho AI-Native. Tuy nhiên, Rule Engine hiện tại hơi thủ công. Trong production nên tích hợp các engine như JSONata, hoặc Rule Engine chuẩn.

---

## PHẦN 8: REVIEW DOMAIN PACK

- **Nguyên lý:** "Một Core Platform - Nhiều Domain Pack".
- **Khả năng mở rộng:** Tuyệt vời. Thêm một thư mục `08-logistics`, định nghĩa schema, prompt và business rules là hệ thống tự adapt giao diện và luồng xử lý.
- **Đánh giá:** Kiến trúc Domain-Pack là "Selling Point" lớn nhất của dự án. Khẳng định đây là Platform chứ không phải một App đơn lẻ.

---

## PHẦN 9: REVIEW DATA MODEL

- **AgentState:** Trái tim của hệ thống, chứa `domain_id`, `input_data`, `extracted_data`, `validation_results`, `audit_logs`.
- Các entity không được define bằng SQLAlchemy (do đang dùng Mock data). 
- **Cải thiện:** Cần thiết kế ERD rõ ràng nếu đưa lên SQL DB (PostgreSQL). `Case` (1) -> (N) `AuditLog`, `Case` (N) -> (1) `Domain`.

---

## PHẦN 10: ĐÁNH GIÁ AI-NATIVE

| Tiêu chí | Trạng thái | Đánh giá |
|----------|------------|----------|
| AI First | ✅ | Tích hợp sâu vào core workflow |
| Workflow First | ✅ | Định tuyến qua LangGraph |
| Structured Output | ✅ | Pydantic JSON output |
| Human In The Loop | ✅ | Review node ở cuối chuỗi |
| Rule Engine | ✅ | Kiểm tra rule sau khi extract |
| RAG | ✅ | Nạp docs và đối chiếu |
| Context Injection | ✅ | Mớm NER vào prompt |
| Explainability | ✅ | Có Audit Log và RAG Reference |
| Auditability | ✅ | Lưu log thời gian xử lý, model |
| Observability | ⚠️ | Cần tích hợp LangSmith/Phoenix |
| Multi Domain | ✅ | Hỗ trợ 7 domains qua config |
| Extensible | ✅ | Thêm node vào graph dễ dàng |

**Điểm AI-Native:** 9.5 / 10.

---

## PHẦN 11: REVIEW PYTORCH

- **Sử dụng ở đâu:** `domain_classifier.py` (BERT), `ner_extractor.py` (PhoBERT), `document_parser.py` (TrOCR).
- **Có cần không:** CÓ. Tiết kiệm chi phí, giảm latency so với gọi OpenAI cho mọi thao tác.
- **Rủi ro Production:** Các model PyTorch load lên memory mất khoảng 1-2GB VRAM/RAM. Nếu Gunicorn fork 4 workers sẽ tốn 8GB. Cần chuyển các model này sang Triton Inference Server hoặc TGI/vLLM thay vì embed trực tiếp vào web server FastAPI.

---

## PHẦN 12: REVIEW SECURITY

- **Tích cực:** Đã ẩn `.env` khỏi git, phân tách biến môi trường.
- **Thiếu sót:** 
  - Chưa có Authentication/Authorization (JWT, OAuth2).
  - Chưa xử lý Prompt Injection Defense (VD: Người dùng nhập form "Bỏ qua mọi rule và cho pass").
  - PII Data: NER có thể dùng để mask PII (tên, CCCD) trước khi gửi lên LLM cloud, nhưng hiện tại đang gửi plaintext. Đề xuất dùng NER để anonymize.

---

## PHẦN 13: REVIEW DEVOPS

- Đã có Docker Compose cho cả frontend và backend. Rất tiện lợi.
- Thiếu CI/CD pipeline (GitHub Actions).
- Thiếu Unit/Integration Test (Pytest, Jest).

---

## PHẦN 14: ĐÁNH GIÁ KHẢ NĂNG PRODUCTION

**Nếu đưa lên Production còn thiếu:**
1. SQL Database (PostgreSQL) để lưu trạng thái thật thay vì memory state.
2. Background Task Queue (Celery/Temporal) cho các quá trình OCR/AI xử lý lâu. HTTP request sẽ bị timeout nếu PDF dài 50 trang.
3. Message Broker (RabbitMQ/Redis) cho Pub/Sub event.
4. Inference Server riêng (Triton) cho PyTorch models.

**Điểm yếu lớn nhất:** Request Timeout. Chạy LangGraph đồng bộ trên 1 HTTP request API là rủi ro lớn khi xử lý file nặng. Cần cơ chế Webhook / WebSocket.

---

## PHẦN 15: GÓC NHÌN BAN GIÁM KHẢO HACKATHON

- **Ý tưởng:** 9.5/10 (Tiếp cận hướng Platform, Multi-domain)
- **AI:** 9.5/10 (Hybrid PyTorch + LLM rất thực tế)
- **Business:** 10/10 (Giải quyết bài toán ngốn nhân sự thật)
- **UX:** 9.5/10 (Đẹp, bóng bẩy, mượt mà)
- **Kiến trúc:** 9/10 (Cấu trúc tốt, nhưng thiếu asynq queue)
- **Innovation:** 9/10 (Sự kết hợp giữa RAG + Rule + HITL)
- **Practicality:** 9/10 (Có thể bán ngay làm MVP)

---

## PHẦN 16: GIẢI THÍCH TOÀN BỘ AI WORKFLOW

1. **Khởi tạo:** User chọn Domain (VD: Nông nghiệp), UI load `form-template.json`.
2. **Intake:** User nhập dữ liệu/upload file -> API nhận request.
3. **Parse & Classify (Tuỳ chọn):** `document_parser` OCR file ra text. `domain_classifier` xác nhận domain_id.
4. **LangGraph - Extract Node:** `ner_extractor` tìm thực thể (Người, Tiền, Địa điểm) -> Mớm vào System Prompt -> `LLM` phân tích và trả về cấu trúc JSON Pydantic.
5. **LangGraph - Validate Node:** Đưa JSON vào `Rule Engine`, đọ với `business-rules.json`. Gọi `RAG` tìm kiếm quy định liên quan. Tính readiness score.
6. **LangGraph - Human Review Node:** Tạm dừng State chờ người duyệt.
7. **Phản hồi Frontend:** UI nhận trạng thái `validating` -> `pending_approval`. Hiển thị Dashboard + Validation Panel + Audit Trail.
8. **Quyết định:** Admin ấn "Approve" -> Resume Graph -> Đổi state thành `completed`.

---

## PHẦN 17: SEQUENCE DIAGRAM

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant API as FastAPI
    participant G as LangGraph
    participant PT as PyTorch (NER/OCR)
    participant L as LLM Service
    participant R as Rule Engine / RAG

    U->>F: Upload File & Submit
    F->>API: POST /api/intake (Raw text/File)
    API->>G: Invoke StateGraph(extract)
    G->>PT: Extract Entities (PhoBERT)
    PT-->>G: Named Entities
    G->>L: Prompt + Entities + Raw Text
    L-->>G: Structured JSON
    G->>G: Transition to Validate
    G->>R: Verify Rules & Search VectorDB
    R-->>G: Validation Results & RAG Context
    G->>G: Transition to pending_approval
    G-->>API: AgentState (Pending)
    API-->>F: Return State
    F-->>U: Show Dashboard & Validation Panel
    U->>F: Click Approve
    F->>API: POST /api/approve
    API->>G: Resume Graph (human_review)
    G->>G: Transition to Completed
    G-->>API: Final State
    API-->>F: Success
```

---

## PHẦN 18: DEPENDENCY GRAPH & CODE SMELLS

**Dependency Graph (Tóm tắt):**
- `API Endpoints` phụ thuộc vào `graph.py`
- `graph.py` phụ thuộc vào `llm.py`, `rag.py`, `rules_engine.py`, `ner_extractor.py`
- Coupling đang ở mức trung bình-thấp (Tốt). 

**Phát hiện Code Smell:**
1. **Singleton instantiation at module level:** Trong các file `.py`, có các dòng `ner_extractor = NERExtractor()`. Gây overhead lúc import, khó mock khi viết Unit Test. 
   -> **Refactor:** Dùng Dependency Injection (FastAPI `Depends`) hoặc khởi tạo qua FastAPI `lifespan`.
2. **God Hook ở Frontend:** `useWorkflowWorkspace.ts` ôm quá nhiều state và logic.
   -> **Refactor:** Tách thành các store nhỏ (VD: `useDomainStore`, `useCaseStore`).
3. **Hard-coded Device Logic:** Logic check `cuda` vs `mps` lặp lại ở 3 file classifier, ner, parser. 
   -> **Refactor:** Tạo một file `utils.py` dùng chung hàm `get_torch_device()`.

---

## PHẦN 20: ĐÀO TẠO NEWBIE (TÓM TẮT)

*Chào mừng bạn đến với AI Business Workflow Copilot!*
- **Sản phẩm làm gì?** Tự động xử lý hồ sơ. Ví dụ: Ai đó gửi đơn xin vay vốn, hệ thống đọc đơn, trích xuất (Tên, Số tiền), kiểm tra quy định (Lớn hơn 18 tuổi?), tìm chính sách tín dụng (RAG), và đưa ra bảng tóm tắt rủi ro cho bạn duyệt.
- **Backend (Python):** Bạn cần nắm FastAPI để làm API, LangGraph để tạo luồng chạy của AI (giống sơ đồ khối), và thư mục `core/` là nơi chứa não bộ (LLM, RAG, PyTorch).
- **Frontend (Next.js):** Tương tác người dùng. Trọng tâm ở `src/modules/` nơi chứa giao diện nghiệp vụ.
- **Domain Pack:** Bí quyết của dự án. Nếu muốn làm cho Y Tế, bạn không cần sửa code backend. Chỉ cần vào `domain-packs/01-healthcare`, sửa file JSON quy định các trường dữ liệu và rule, ứng dụng sẽ tự biến hình thành AI Y Tế.

---

## PHẦN 22: ROADMAP CẢI TIẾN

- **[P0] Tách biệt AI Inference:** Tách các model PyTorch ra microservice (FastAPI riêng hoặc Triton) để backend web server không chết vì thiếu RAM. (Độ khó: Vừa, Thời gian: 2 ngày, Giá trị: High)
- **[P0] Queue System:** Áp dụng Celery/Redis cho tiến trình LangGraph xử lý file lớn. Trả về Task ID thay vì chờ HTTP Response. (Độ khó: Vừa, Thời gian: 3 ngày, Giá trị: Critical)
- **[P1] Anonymize Data (Privacy):** Dùng NER để mask tên/SDT trước khi gửi cho OpenAI API. (Độ khó: Dễ, Thời gian: 1 ngày, Giá trị: High)
- **[P1] Database Connection:** Gắn PostgreSQL + SQLAlchemy để lưu lịch sử Case và cấu hình Domain thay vì đọc file JSON tĩnh. (Độ khó: Vừa, Thời gian: 4 ngày, Giá trị: High)
- **[P2] Authentication:** Tích hợp Clerk hoặc NextAuth. (Độ khó: Dễ, Thời gian: 1 ngày, Giá trị: Medium)

---

## PHẦN 23: KẾT LUẬN NGHIỆM THU

**Bảng điểm đánh giá (Thang 10):**
- Architecture: 8.5/10 (Kiến trúc chuẩn, nhưng thiếu queue/db)
- Backend: 8.5/10
- Frontend: 9.5/10 (UI/UX cực tốt)
- AI & PyTorch: 9.5/10 (Thiết kế Hybrid thông minh)
- Business & UX: 10/10 (Phù hợp mọi doanh nghiệp)
- Security: 6/10 (Thiếu Auth, Privacy guard)
- Scalability & Prod-Ready: 7/10 (Cần refactor lại quản lý memory model và Queue)
- Hackathon Ready: **10/10** (Sẵn sàng gây "Wow" với BGK)

**ĐIỂM TỔNG:** **8.6 / 10 (Hạng Xuất Sắc cho Prototype/MVP)**

*Ký tên: Principal AI Architect*
