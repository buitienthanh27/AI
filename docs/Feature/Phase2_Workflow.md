# ⚙️ Phase 2: AI Workflow Engine (Review & Documentation)

## 1. Tình trạng hiện tại (Current State)
Các Agents đã hoàn thiện việc thiết kế và code module `workflow/` tại `backend/workflow/`. Cấu trúc hiện tại rất tốt về mặt tổ chức code (Clean Architecture):
- **Models (`models.py`)**: Định nghĩa `WorkflowDef`, `NodeDef`, `EdgeDef`, `WorkflowExecution` rõ ràng.
- **Context (`context.py`)**: Đã có `WorkflowContext` đóng vai trò quản lý state và lưu vết (audit log) giữa các node.
- **Registry (`registry.py`)**: Sử dụng Factory pattern để đăng ký và tạo instance các Node (`@NodeRegistry.register`).
- **Nodes (`nodes/`)**: Đã phân tách rõ ràng các nghiệp vụ thành các file node riêng biệt: `llm_node`, `rag_node`, `human_review_node`, `transform_node`, v.v.

## 2. Đánh giá kiến trúc (Architectural Review)

### Ưu điểm (The Good):
- **Tách biệt mối quan tâm (Separation of Concerns)**: Việc thiết kế Registry và BaseNode giúp hệ thống cực kỳ dễ mở rộng. Khi làm Domain Pack ở Phase 7, ta chỉ cần viết thêm Node mới và đăng ký vào Registry.
- **Có cơ chế Context & Persistence**: State được truyền qua context và có định dạng lưu trữ history.
- **Có Human-in-the-loop (HITL) cơ bản**: `human_review_node.py` và status `WAITING_HUMAN` trong engine đã đặt nền móng cho Phase 10.

### Khuyết điểm nghiêm trọng (The Critical Flaw):
- **Reinventing the wheel với NetworkX DAG**: Các agents đã tự build một engine quản lý luồng bằng `networkx.DiGraph` (trong `graph/dag.py`) thay vì dùng **LangGraph** như Roadmap đã thống nhất.
- **Mất khả năng Agentic (Blocker cho Phase 4 & 10)**: Việc dùng DAG (Directed Acyclic Graph) ép buộc luồng chạy **không được có vòng lặp** (hàm `nx.is_directed_acyclic_graph` sẽ bắn lỗi). Nhưng để làm Agentic AI (như tự đánh giá kết quả, nếu sai thì quay lại query LLM tiếp - Reflection Loop), chúng ta **BẮT BUỘC PHẢI CÓ VÒNG LẶP (Cycles)**.

## 3. Hướng cải thiện (Action Plan)
Để liên kết Phase 2 với Phase 4 (Planner) và Phase 10 (Multi-Agent), chúng ta cần refactor module `graph/` và `engine.py`:
- **Chuyển đổi sang LangGraph (`StateGraph`)**: Thay thế hoàn toàn `NetworkX`. LangGraph sinh ra chính xác để giải quyết bài toán State Machine có vòng lặp cho Agentic RAG.
- **Giữ nguyên các Nodes**: Core logic của các node (LLM, RAG, Transform) vẫn giữ nguyên, chỉ cần wrap chúng thành các node function tương thích với LangGraph.
- **Giữ nguyên Context**: Map `WorkflowContext` trở thành class `State` trong LangGraph (sử dụng TypedDict hoặc Pydantic).

> [!WARNING]
> Nếu không chuyển đổi sang LangGraph ngay bây giờ, khi bước sang Phase 4, toàn bộ Engine này sẽ không thể chạy được các kịch bản Reflection và Self-Correction của Agent.
