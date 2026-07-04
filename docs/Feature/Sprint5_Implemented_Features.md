# Sprint 5: Enterprise Features

## Tính năng đã triển khai

### 1. Multi-tenant Architecture
- Bổ sung trường `tenant_id` trong `ChatRequest` và `IngestRequest` của `/api/rag`.
- Truyền `tenant_id` từ API xuống `agent.ask()`, `agent.ask_stream()` và vào `initial_state` của LangGraph.
- Trong `AgenticNodes.retrieve`, trích xuất `tenant_id` từ state và tạo `filters={"tenant_id": tenant_id}` để query xuống `CoreRetriever`.
- `CoreRetriever` chuyển filter xuống `ChromaVectorStore.similarity_search()`.
- Metadata của chunk khi ingest luôn được lưu trữ với trường `"tenant_id": tenant_id`. Do đó, dữ liệu của khách hàng A sẽ được cô lập và không lọt sang khách hàng B.

### 2. Audit Trail Logging
- Tạo file `rag/utils/audit_logger.py` với class `AuditLogger`.
- Logger tự động ghi lại dưới định dạng JSONL (JSON Lines) tại thư mục `logs/audit.jsonl`.
- Các hành động được log:
  - **CHAT**: Lưu lại `tenant_id`, `session_id`, `domain`, `query`, `answer` và `processing_time_ms`.
  - **INGEST**: Lưu lại sự kiện nạp tài liệu với các thông số: `tenant_id`, `domain`, `source_name`, `document_id`, `chunks_count`.
- Tích hợp logger vào endpoints `/api/rag/chat/{domain}` và `/api/rag/ingest`, `/api/rag/ingest/file`.

### 3. Rate Limiting (Bảo vệ API)
- Tạo file `rag/utils/rate_limiter.py` triển khai class `SimpleRateLimitMiddleware`.
- Hỗ trợ rate limit in-memory cơ bản cho toàn bộ prefix `/api/`.
- Cấu hình giới hạn hiện tại: **30 requests / 60 seconds** cho mỗi IP (hoặc X-Forwarded-For). Vượt quá sẽ trả về mã `429 Too Many Requests`.
- Đã gắn middleware vào `main.py`.

### 4. Admin Dashboard UI (Next.js)
- Tạo thư mục `/admin` bên trong frontend `src/app/admin`.
- **Layout**: Sidebar điều hướng cơ bản gồm "Dashboard" và "Document Management".
- **Dashboard**: Trang tổng quan `/admin` với các chỉ số giả định (Total Tenants, Documents, API Requests) và System Status.
- **Document Management**: Trang `/admin/documents` cho phép form upload tài liệu:
  - Hỗ trợ chọn Domain, điền `Tenant ID` và chọn File.
  - Tích hợp trực tiếp gọi API Backend `/api/rag/ingest/file` với key cứng "my-secret-key-123" để test demo.
  - Hiển thị phản hồi từ Server (Upload thành công hoặc thất bại).
