# Observability (Phase 9)

## Mục tiêu
Thiết lập hệ thống Giám sát (Observability) chuẩn Enterprise cho nền tảng AI Business Workflow Copilot. Hệ thống theo dõi sâu vào các sự kiện, độ trễ và chi phí của LLM, phục vụ truy vết lỗi (Distributed Tracing), kiểm soát chi phí (Cost Tracking) và Dashboard hiển thị.

## Chức năng
1. **Telemetry Database (Database-first):** Lưu trữ toàn bộ metrics vào `telemetry.db` (SQLite) thay vì file log thô, giúp dễ dàng phân tích và truy vấn.
2. **Distributed Tracing:** Mỗi request được gán một `Trace_ID` (UUID). Các thành phần con như Vector Search, LLM Generation sẽ ghi lại các `Spans` để đo lường độ trễ chi tiết.
3. **Cost & Token Tracking:** Tự động bắt số lượng Input/Output Token từ Gemini API, tính toán thành USD và ghi nhận vào cơ sở dữ liệu.
4. **Audit Logging (Events):** Lưu trữ các sự kiện nghiệp vụ quan trọng (Chat, Ingest tài liệu) vào bảng `events`.
5. **Dashboard APIs:** Cung cấp API để frontend truy vấn tổng chi phí (costs) và chi tiết của một Trace (waterfall spans).

## Kỹ thuật sử dụng
- **FastAPI Middleware (`TraceMiddleware`):** Đánh chặn (intercept) mọi API call, sinh `Trace_ID` và tiêm (inject) vào Request. Đồng thời cập nhật tổng thời gian thực thi (Latency) vào cuối vòng đời request.
- **ContextVars (`contextvars` trong Python):** Quản lý trạng thái Context của từng Request một cách thread-safe / async-safe mà không cần phải truyền `trace_id` qua từng hàm thủ công.
- **SQLite Database (`sqlite3`):** Cấu trúc Schema chuyên dụng cho Observability:
  - Bảng `traces`: Quản lý Request tổng quan.
  - Bảng `spans`: Quản lý các bước con (Token, Cost, Latency).
  - Bảng `events`: Sự kiện nghiệp vụ.
- **API Integration (`google-generativeai`):** Đọc đối tượng `usage_metadata` trả về từ Google Gemini API để bóc tách Token và quy ra tỷ giá cố định ($0.075/1M Input, $0.30/1M Output cho model Flash).

## Mối liên kết với các module khác
- **`backend/main.py`**: Chứa Middleware để chặn request và API router `/api/observability`.
- **`backend/rag/providers/gemini_llm.py`**: Intercept hàm sinh ngôn ngữ (`generate`, `generate_stream`) để đo đạc và đẩy log Span tới DB.
- **`backend/rag/utils/audit_logger.py`**: Wrap API của Telemetry để giữ nguyên giao diện tương thích cho các module cũ vẫn gọi `audit_logger.log_chat(...)`.
- **`backend/api/observability_endpoints.py`**: Mở khóa khả năng kết nối tới các hệ thống giám sát bên thứ ba (như Grafana, Prometheus) thông qua các RESTful API.
