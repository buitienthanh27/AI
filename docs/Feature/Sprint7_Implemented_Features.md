# 🚀 Sprint 7: Hoàn thiện Workflow Engine & Kiến trúc Agentic

## 1. Tổng quan
Sprint 7 tập trung vào việc hiện thực hoá mục tiêu cốt lõi: "Cho phép người dùng tạo các quy trình tự động hóa các tác vụ nghiệp vụ, thay vì chỉ là hỏi-đáp đơn thuần".
Hệ thống **Workflow Engine** đã được đập đi xây lại phần Lõi quản lý trạng thái, chuyển đổi từ một DAG tĩnh sang kiến trúc **LangGraph (StateGraph)** mạnh mẽ, mở đường cho kỷ nguyên Multi-Agent và Self-Correction (có thể lặp lại bước) ở các Phase sau.

## 2. Các Tính năng đã Triển khai (Implemented Features)

### 2.1. Nâng cấp cốt lõi (Core Engine Upgrade)
- **Tích hợp LangGraph**: Thay thế hoàn toàn cơ chế `NetworkX` thành `langgraph.graph.StateGraph` (tại `engine.py`).
  - Hỗ trợ xây dựng luồng nghiệp vụ phức tạp có **chu trình lặp (Cycles)**.
  - Tích hợp chuẩn hoá luồng dữ liệu (State) đi qua từng Node.
- **Persistent Checkpointer**: 
  - Khắc phục lỗi mất trạng thái (state loss) khi hệ thống bị sập (Server Restart) bằng cách tích hợp `SqliteSaver` của `langgraph-checkpoint-sqlite`.
  - Toàn bộ dữ liệu bộ nhớ của đồ thị đang tạm dừng (Human-in-the-loop) đều được ghi vĩnh viễn vào tệp `backend/workflow_data/checkpoints.db`.

### 2.2. Xây dựng thư viện Nodes đa dạng
Đã cài đặt chuẩn `BaseNode` thông qua Registry (`@NodeRegistry.register`), bao gồm các node phục vụ tự động hoá nghiệp vụ:
- **`LLMNode`**: Khởi chạy một LLM prompt.
- **`RAGNode`**: Truy vấn VectorDB lấy ngữ cảnh.
- **`TransformNode`**: Xử lý, biến đổi dữ liệu (Mapping, Extract, Filtering).
- **`ConditionNode`**: Kiểm tra các logic rẽ nhánh động bằng Evaluate expression.
- **`ValidationNode`**: Gọi API hoặc logic Business Validation Platform để kiểm tra tính hợp lệ của Rules.
- **`HumanReviewNode`**: Node trung gian kích hoạt trạng thái **PAUSED** chờ con người can thiệp/phê duyệt trước khi tiếp tục đồ thị.

### 2.3. APIs & Persistence
- **Endpoints (`/api/workflow`)**: 
  - Đăng ký và quản lý các `WorkflowDef` (Cấu trúc JSON).
  - API `execute` để kích hoạt một workflow.
  - API `resume` cho phép tiếp tục một workflow đang ở trạng thái `WAITING_HUMAN`.
- **JSON File Repository**: Dữ liệu lịch sử chạy (Executions) và định nghĩa (Definitions) được lưu trữ tại `backend/workflow_data/` dưới định dạng JSON phục vụ cho giai đoạn MVP.

## 3. Kiến trúc Luồng Dữ liệu (State Machine)
- `WorkflowContext` (TypedDict state) -> Gửi cho `WorkflowEngine` -> Engine gọi `_compiled_graphs[id].invoke(state, config)` -> Chạy qua các Nodes -> Trả về `WorkflowContext` mới.

## 4. Hạn chế và Bước tiếp theo (Next Steps)
- **Hạn chế**: Hiện tại chỉ hỗ trợ giao tiếp qua API hoặc JSON schema, chưa có Giao diện đồ hoạ (Visual Builder UI) cho người dùng cuối (Admin).
- **Tiếp theo**: Xây dựng UI kéo thả trong màn hình `/admin/workflows` tại frontend Next.js (Dự kiến Sprint 8 hoặc Phase 11).
