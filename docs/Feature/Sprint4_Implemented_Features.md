# Sprint 4: Domain Pack Framework - Implemented Features

## 1. Domain Agent Interface (`rag/interfaces/domain_agent.py`)
- Định nghĩa abstract base class `BaseDomainAgent`.
- Quy định các phương thức bắt buộc:
  - `name`: Property trả về tên unique của domain (ví dụ: "agriculture", "healthcare").
  - `ask(query, session_id)`: Trả lời đồng bộ.
  - `ask_stream(query, session_id)`: Trả lời qua stream (SSE generator).

## 2. Auto-discovery Registry (`domain_packs/registry.py`)
- Xây dựng lớp `DomainRegistry`.
- Khi khởi tạo, tự động quét (scan) tất cả các thư mục con bên trong `domain_packs/` (ngoại trừ thư mục ẩn/hệ thống).
- Tự động nạp (dynamic import) file `agent.py` trong mỗi domain pack, tìm class kế thừa `BaseDomainAgent` và đăng ký agent vào bộ nhớ.

## 3. Externalized Prompts (Cấu hình YAML)
- Tách System Prompts từ việc hardcode trong mã nguồn Python ra thành các file cấu hình YAML.
- **Agriculture**: `domain_packs/agriculture/prompts/system_prompt.yaml`
- **Healthcare**: `domain_packs/healthcare/prompts/system_prompt.yaml`
- Giúp người dùng phi kỹ thuật dễ dàng thay đổi lời chào và bối cảnh (context) của AI Agent mà không cần lập trình.

## 4. Rule Engine (`rag/utils/rule_engine.py`)
- Cung cấp cơ chế xử lý quy tắc trước (Pre-processing) và sau (Post-processing).
- **Pre-processing**: Chặn (block) các truy vấn nhạy cảm (ví dụ: bạo lực, lừa đảo, hack). Nếu vi phạm, trả về lỗi ngay lập tức mà không gọi LLM.
- **Post-processing**: Tự động chèn các thông báo miễn trừ trách nhiệm pháp lý (Disclaimer) vào cuối câu trả lời tùy thuộc vào đặc thù của từng domain (ví dụ: Y tế có cảnh báo không thay thế bác sĩ).

## 5. Domain Pack: Healthcare (`domain_packs/healthcare/agent.py`)
- Bổ sung Domain Pack mới cho ngành Y Tế để chứng minh khả năng mở rộng của kiến trúc.
- Healthcare Agent sử dụng LangGraph tương tự như Agriculture Agent nhưng có prompt cấu hình riêng và disclaimer riêng thông qua Rule Engine.

## 6. Dynamic RAG Endpoints (`rag/api/rag_endpoints.py`)
- Nâng cấp API routing thay vì chỉ định cứng `/chat/agriculture` thành endpoint động:
  - `POST /api/rag/chat/{domain}`
  - `POST /api/rag/chat/{domain}/stream`
- Bổ sung `GET /api/rag/status` để trả về danh sách các domains đang được registry quản lý và hỗ trợ.

---
**Ghi chú**: Các tính năng này đã được triển khai đầy đủ. Mọi cấu hình domain pack mới trong tương lai chỉ cần đặt vào thư mục `domain_packs/<ten_domain>/` và đảm bảo tuân thủ `BaseDomainAgent`.
