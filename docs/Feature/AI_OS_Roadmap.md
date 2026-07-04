# 🚀 Roadmap Phát Triển: AI Business Operating System

**Tầm nhìn:** Chuyển đổi từ "Một sản phẩm AI đơn lẻ" sang "AI Operating System cho Business" (Nền tảng AI-Native cốt lõi có thể tái sử dụng cho nhiều Domain Packs khác nhau).

Dựa trên sự kết hợp giữa đề xuất kiến trúc AI-Native và báo cáo phân tích hệ thống (`Bao_Cao.md`), dưới đây là lộ trình triển khai chi tiết 10 Sprints (Phases).

## 🌟 Kiến Trúc Tổng Thể Mục Tiêu

```text
                    Presentation Layer (UI/NextJS)
                            │
                            ▼
                    Workflow Layer (LangGraph)
                            │
                            ▼
                  AI Orchestration Layer
                            │
        ┌──────────┬──────────┬──────────┐
        ▼          ▼          ▼          ▼
      RAG      Tool Calling  Memory   Planner
        │          │          │          │
        └──────────┴──────────┴──────────┘
                            │
                            ▼
                 Business Rule Engine
                            │
                            ▼
                  Domain Knowledge Layer (VectorDB/Graph)
                            │
                            ▼
            Domain Packs (Agriculture, Healthcare, SME, etc.)
```

---

## 📅 Chi Tiết 10 Sprints / Giai Đoạn Triển Khai

### Phase 1: Enterprise RAG Platform (Đang hoàn thiện)
*Đưa hệ thống từ Naive RAG (L0) lên mức Advanced RAG (L2-L3).*
- **Mục tiêu:** Xây dựng nền móng Knowledge Base vững chắc.
- **Module chi tiết:**
  - `Document Parsers`: Hỗ trợ PDF, DOCX, CSV.
  - `Intelligent Chunking`: Semantic & Recursive text splitting.
  - `Rich Metadata`: Bổ sung document_id, version, owner, v.v.
  - `Retriever Upgrade`: Bổ sung Hybrid Search (Vector + BM25) & Reranking.
  - `VectorDB`: Tối ưu ChromaDB.

### Phase 2: AI Workflow Engine ⭐⭐⭐⭐⭐
*Biến AI từ chatbot tĩnh thành các quy trình nghiệp vụ (Workflow) động.*
- **Mục tiêu:** Xây dựng luồng thực thi có kiểm soát thay vì để LLM tự do.
- **Module chi tiết (`workflow/`):**
  - `states/`: Quản lý trạng thái luồng dữ liệu (State graph).
  - `nodes/`: Các bước xử lý (VD: OCR, Extraction, Rule Validation, RAG).
  - `edges/` & `transitions/`: Logic điều hướng, conditional branching.
  - `graph/`: Sử dụng framework (như LangGraph) để orchestration.
  - `execution/` & `history/`: Lưu vết tiến trình chạy.

### Phase 3: Tool System
*Trao cho AI khả năng tương tác với thế giới bên ngoài.*
- **Mục tiêu:** Cung cấp API và công cụ cho AI gọi trong quá trình xử lý.
- **Module chi tiết (`tool/`):**
  - `registry/`: Nơi đăng ký và quản lý các công cụ.
  - `weather/` & `geo/`: Phục vụ nông nghiệp / đánh giá rủi ro không gian.
  - `database/`: Truy xuất dữ liệu SQL/NoSQL.
  - `report/` & `qr/`: Tạo báo cáo và truy xuất nguồn gốc.

### Phase 4: Planner (Agentic RAG)
*Nâng cấp lên mức Agentic (L7) - AI biết lập kế hoạch trước khi hành động.*
- **Mục tiêu:** Phân tích câu hỏi phức tạp thành các bước nhỏ (Plan → Retrieve → Analyze → Validate → Generate).
- **Module chi tiết:**
  - `Query Analyzer`: Phân tích intent của user.
  - `Task Decomposition`: Chia nhỏ câu hỏi/yêu cầu.
  - `Execution Router`: Chọn Workflow hoặc Tool tương ứng.

### Phase 5: Memory System
*AI phải có khả năng "nhớ" ngữ cảnh dài hạn và ngắn hạn.*
- **Mục tiêu:** Xóa bỏ sự rời rạc trong hội thoại và nghiệp vụ.
- **Module chi tiết:**
  - `Session Memory`: Nhớ hội thoại hiện tại.
  - `User Memory`: Nhớ sở thích, lịch sử của user.
  - `Case/Entity Memory`: Nhớ thông tin về 1 Farm, 1 Coffee Lot cụ thể qua nhiều phiên.
  - `Workflow Memory`: Lưu trạng thái của quy trình đang chạy dở.

### Phase 6: Domain Knowledge (Business Logic)
*Đưa kiến thức chuyên môn vào hệ thống, không chỉ là tài liệu text.*
- **Mục tiêu:** Số hóa các quy trình và ràng buộc (Constraints) chuyên ngành.
- **Module chi tiết:**
  - `Business Rules`: Các quy định pháp lý (VD: EUDR rules, định nghĩa rủi ro).
  - `Entity Relationships`: Knowledge Graph kết nối Farm → Lot → Shipment → Risk.
  - `Evidence Verification`: Đối chiếu tính hợp lệ của tài liệu (DDS, Shipment docs).

### Phase 7: Domain Packs (Kiến trúc mở rộng)
*Lắp ráp các module trên thành các gói giải pháp riêng biệt.*
- **Mục tiêu:** Dễ dàng pivot hoặc scale sang toàn bộ các chủ đề của Vietnam AI Challenge.
- **Module chi tiết (`domain_packs/`):**
  - `agriculture/`: EUDR, truy xuất nguồn gốc nông sản.
  - `healthcare/`, `government/`, `sme/`...
  - Mỗi pack chứa: Prompt riêng, Rule riêng, Metadata schema riêng, Workflow đặc thù, Report templates.

### Phase 8: AI Evaluation
*Đo lường chất lượng hệ thống AI (Rất quan trọng để thắng giải).*
- **Mục tiêu:** Đảm bảo AI không hallucinate, có công cụ đo lường và chứng minh hiệu quả.
- **Module chi tiết:**
  - `Metrics Calculation`: Đo lường Faithfulness, Answer Relevance, Context Precision.
  - `Ground Truth Testing`: Chạy test tự động với tập dữ liệu chuẩn.
  - `Evaluation Dashboard`: Báo cáo điểm số tự động để show cho BGK.

### Phase 9: Observability (Giám sát hệ thống)
*Theo dõi sức khỏe và chi phí của AI OS.*
- **Mục tiêu:** Sẵn sàng cho môi trường Enterprise Production, tối ưu hóa chi phí.
- **Module chi tiết:**
  - `Latency Tracking`: Theo dõi thời gian Embedding, Generation, Retrieval.
  - `Token & Cost Monitoring`: Đo lường chi phí LLM.
  - `Hallucination Alerts`: Cảnh báo tự động khi confidence của Agent thấp.

### Phase 10: Human In The Loop (HITL) & Multi-Agent
*Kiểm soát rủi ro cuối cùng và mở rộng sức mạnh phân tán.*
- **Mục tiêu:** Đưa con người vào những quyết định then chốt và phân chia công việc cho nhiều Agent.
- **Module chi tiết:**
  - `Approval Gates`: Các node yêu cầu phê duyệt từ con người (vd: Duyệt Report, Risk Alert).
  - `Multi-Agent Swarm`: Khi Workflow engine đã vững, phân rã công việc cho các Agent chuyên biệt (Reviewer Agent, Generator Agent, Auditor Agent) phối hợp làm việc.

---
**Quy ước Phát triển (Development Convention):**
Sau khi mỗi Sprint/Phase hoàn thành, các tính năng cốt lõi sẽ được viết docs chi tiết thành các file `.md` tại thư mục `docs/Feature/` nhằm mục đích:
1. Ghi nhận tiến độ cho team.
2. Trở thành Knowledge Base nội bộ để AI Agents có thể đọc hiểu (Agent Memory/Context) và hỗ trợ phát triển các Phase tiếp theo một cách nhất quán.
