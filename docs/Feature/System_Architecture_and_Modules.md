# Tổng Quan Kiến Trúc & Các Module Hệ Thống (Phases 1-8)

Tài liệu này ghi nhận toàn bộ chức năng đã được triển khai trong hệ thống AI Business Operating System (AI OS), mô tả kỹ thuật sử dụng, giá trị mang lại cho doanh nghiệp, và cách luồng dữ liệu tương tác giữa các module.

---

## 1. Module RAG Core (Phase 1)
- **Chức năng:** Trích xuất, phân mảnh (chunking) và tìm kiếm tài liệu nghiệp vụ (PDF, DOCX, CSV).
- **Kỹ thuật sử dụng:**
  - `DocumentParser` (PDF, Excel, Docx) tích hợp `RecursiveCharacterTextSplitter`.
  - `ChromaDB` VectorStore lưu trữ embeddings sinh ra từ `GeminiEmbeddingProvider`.
  - API endpoint: `/api/rag/ingest/file` và `/api/rag/search`.
- **Luồng dữ liệu:** File upload -> Parser -> Text Splitter -> Embedder -> Vector DB. Khi search: Query -> Embedder -> Vector DB -> Top K chunks.
- **Giá trị doanh nghiệp:** Biến hàng ngàn trang tài liệu nội bộ, quy trình ISO, tài liệu truy xuất nguồn gốc thành dữ liệu số có thể truy vấn siêu tốc, giảm 90% thời gian tra cứu.

---

## 2. Module Workflow Engine (Phase 2 & 7)
- **Chức năng:** Orchestration các bước nghiệp vụ thành quy trình tự động có kiểm soát (DAG).
- **Kỹ thuật sử dụng:**
  - `WorkflowEngine` tuỳ biến thay thế LangGraph cũ, sử dụng `SqliteSaver` để checkpoint toàn bộ trạng thái tiến trình (persistent memory).
  - Khả năng **Resume** tiến trình khi có tương tác từ con người (Human In The Loop).
  - API endpoint: `/api/workflow/definitions` và `/api/workflow/execute`.
- **Luồng dữ liệu:** Workflow JSON Definition -> Engine chạy từng Node -> Lưu Snapshot vào SQLite -> Dừng chờ nếu gặp Node Review -> Tiếp tục chạy đến hết.
- **Giá trị doanh nghiệp:** Chuẩn hóa quy trình nghiệp vụ (vd: Thẩm định hồ sơ EUDR, Đánh giá rủi ro), tránh để AI trả lời tự do (hallucination) mà bắt buộc AI đi theo từng bước kiểm duyệt đã thiết kế.

---

## 3. Module Agentic RAG & Planner (Phase 3 & 4)
- **Chức năng:** Khả năng suy luận, lập kế hoạch, phản tỉnh (Reflect) để đảm bảo câu trả lời chất lượng cao nhất.
- **Kỹ thuật sử dụng:** 
  - Đồ thị (Graph) suy luận nội bộ: `Plan -> Retrieve -> Reflect -> Generate`.
  - Hệ thống A/B Testing Prompts tích hợp LLM-as-a-judge (`LLMJudgeEvaluator`).
- **Luồng dữ liệu:** User Query -> Rule Engine (Tiền xử lý) -> Planner (Phân rã) -> Retriever (Tìm tài liệu) -> Reflect (Đánh giá độ chuẩn) -> LLM (Sinh câu trả lời).
- **Giá trị doanh nghiệp:** Hệ thống tự "nghi ngờ" và sửa sai thông tin trước khi trả về cho khách hàng, tăng độ chính xác (Accuracy) lên mức enterprise-grade.

---

## 4. Module Memory System (Phase 5)
- **Chức năng:** Ghi nhớ vĩnh viễn ngữ cảnh hội thoại và trích xuất sự thật (Facts) về khách hàng.
- **Kỹ thuật sử dụng:**
  - `SessionMemory`: Lưu toàn bộ chat log xuống SQLite (`memory.db`).
  - `EntityMemory` (MemoryExtractor): Dùng Thread chạy ngầm (Background Task) để gọi LLM trích xuất JSON Facts từ tin nhắn của user (VD: "Nông trại 10ha", "Cây sầu riêng") và lưu vào SQLite.
- **Luồng dữ liệu:** Chat Input -> Background Thread trích xuất Facts -> Ghi DB. Ở câu hỏi tiếp theo: Đọc DB -> Nối Facts vào System Prompt của Agent -> LLM sinh câu trả lời cá nhân hoá.
- **Giá trị doanh nghiệp:** Đem lại trải nghiệm cá nhân hoá sâu sắc. Khách hàng không cần phải lặp lại thông tin khai báo, AI cư xử như một thư ký am hiểu toàn bộ lịch sử kinh doanh của khách hàng.

---

## 5. Domain Packs - Nông Nghiệp (Phase 6 & 7)
- **Chức năng:** Gói giải pháp chuyên ngành cho nông nghiệp, đặc biệt là tuân thủ EUDR (Quy định chống mất rừng).
- **Kỹ thuật sử dụng:**
  - Xây dựng `AgricultureAgent` kế thừa `BaseDomainAgent`.
  - Tiêm `RuleEngine` để tiền xử lý và hậu xử lý ngôn từ, đảm bảo AI nói đúng thuật ngữ chuyên ngành.
- **Giá trị doanh nghiệp:** Biến nền tảng AI OS từ công nghệ lõi thành một sản phẩm SaaS "Ready-to-sell" cho các doanh nghiệp xuất khẩu nông sản.

---

## 6. Visual Workflow Builder UI (Phase 8 - Admin)
- **Chức năng:** Giao diện trực quan cho phép Admin kéo thả thiết kế Workflow thay vì viết code.
- **Kỹ thuật sử dụng:**
  - Sử dụng `@xyflow/react` cho kiến trúc Node & Edge.
  - Tuân thủ bộ kỹ năng **Design Taste V1** (Phong cách Liquid Glass, Framer Motion Micro-interactions, Typography tinh tế).
- **Luồng kết nối:** Admin UI -> `POST /api/workflow/definitions` -> Backend lưu JSON Definition.
- **Giá trị doanh nghiệp:** Giúp người quản trị (không cần biết code) có thể tự do tạo, sửa đổi luồng nghiệp vụ trong 5 phút.

---

## 🔗 Sơ Đồ Liên Kết Mạng Lưới (Module Relationships)

```text
[Frontend UI]
    │ 
    ├─> (Visual Workflow Builder) ─────> POST /api/workflow/definitions
    │                                             │
    └─> (AI Chat Copilot) ───> POST /api/rag/chat/{domain}/stream
                                                  │
                                                  ▼
[Backend Agents - AgricultureAgent] ◄────── (Memory System - SQLite)
    │                 │
    ▼                 ▼
[Agentic RAG Graph]  [Workflow Engine (EUDR Workflow)]
    │                 │
    ▼                 ▼
[ChromaDB]       [SQLite Checkpoints]
```
