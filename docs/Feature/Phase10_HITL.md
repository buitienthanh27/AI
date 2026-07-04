# Phase 10 - Human In The Loop (HITL)

## 1. Giới thiệu (Overview)
Phase 10 tập trung vào việc đưa cơ chế Human In The Loop từ mức kỹ thuật (Engine-level) lên mức nghiệp vụ (Business-level). Điều này cho phép con người tham gia vào giữa tiến trình thực thi của AI (đặc biệt trong các quyết định quan trọng như duyệt khoản vay, kiểm định chất lượng) một cách chuẩn chỉ, có kiểm soát và được lưu vết đầy đủ.

## 2. Các chức năng đã triển khai (Features Implemented)

### 2.1. Pending Tasks Inbox (Hộp thư đến cho người duyệt)
- **Endpoint**: `GET /api/workflow/pending`
- **Chức năng**: Lấy danh sách tất cả các Workflow Executions đang ở trạng thái `PAUSED` (do `human_review` node trigger).
- **Mục đích**: Cung cấp dữ liệu để Frontend vẽ danh sách công việc cần xử lý.

### 2.2. Validation & Typing cho API Resume
- **Endpoint**: `POST /api/workflow/executions/{execution_id}/resume`
- **Chức năng**: Ép kiểu chặt chẽ request body (`ResumeRequest`) bằng Pydantic. Người duyệt bắt buộc phải cung cấp:
  - `action`: Hành động quyết định (chỉ nhận "APPROVE", "REJECT", "EDIT").
  - `comment`: Lý do duyệt / từ chối.
  - `override_data` (Optional): Dữ liệu bổ sung nếu muốn chỉnh sửa.
- **Mục đích**: Đảm bảo node tiếp theo của LangGraph nhận được dữ liệu chuẩn xác, tránh lỗi crash do human-input rác.

### 2.3. Audit Trail (Lưu vết kiểm toán)
- **Tích hợp**: Sử dụng module `observability.database.TelemetryDB`.
- **Chức năng**: Trước khi gọi `engine.resume()`, hệ thống sẽ ghi log sự kiện `"HITL_DECISION"` lưu lại thông tin: `execution_id`, `action`, `comment` và `override_data`.
- **Mục đích**: Lưu trữ vĩnh viễn ai đã quyết định gì vào lúc nào, đảm bảo tính minh bạch trong các nghiệp vụ tài chính/quản lý.

### 2.4. Decoupled UI Schema cho Giao diện duyệt
- **Vị trí**: `domain_packs/agriculture/ui/human_review.json`
- **Tích hợp**: `CapabilityRegistry` tự động load schema json này lên qua API `/api/system/capabilities`.
- **Chức năng**: Gửi cấu trúc form (ví dụ: cần hiển thị form upload "Giấy chứng nhận" và nhập "Nhiệt độ") để Frontend (như React JSON Schema Form) tự động vẽ form.
- **Mục đích**: Giúp Frontend không bị phụ thuộc vào Backend khi nghiệp vụ thay đổi hoặc có thêm Domain Pack mới.

## 3. Mối quan hệ với các modules khác
- **Workflow Engine & Nodes**: `human_review_node` trả về `needs_human_review=True` để đẩy status sang `PAUSED`. Khi gọi `engine.resume()`, engine inject human_input vào context và chạy tiếp node đó.
- **FastAPI Router**: Lớp vỏ bọc validate dữ liệu đầu vào và điều phối giữa Database Repository và Engine.
- **Observability (TelemetryDB)**: Nhận nhiệm vụ nhận các telemetry events (audit logs) mà không làm chậm mạch chính của workflow.
- **Capability Registry**: Quét và cung cấp UI definition cho Frontend, tách bạch giữa Logic nghiệp vụ (Workflow) và Giao diện trình diễn (UI).
