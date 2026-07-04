# Hệ thống Bộ nhớ (Memory System) - Phase 5

## 1. Mục tiêu
Hệ thống Memory System (thuộc Phase 5) được thiết kế nhằm mục đích:
- **Lưu trữ lịch sử hội thoại (Session Memory)** vĩnh viễn bằng SQLite để đảm bảo khi khởi động lại server AI không bị "quên" cuộc trò chuyện trước đó.
- **Trích xuất và Ghi nhớ Đặc điểm người dùng (Entity Memory)** bằng AI, giúp hệ thống tự động ghi nhớ các "sự thật" (facts) về người dùng (ví dụ: diện tích nông trại, sở thích, loại cây trồng) từ tin nhắn của họ.

---

## 2. Các Modules Thành Phần

### 2.1. Module Database (`backend/memory/database.py`)
- **Chức năng:** Quản lý kết nối tới file cơ sở dữ liệu `memory.db` bằng thư viện `sqlite3` mặc định của Python, giúp hệ thống nhẹ nhàng không phụ thuộc bên thứ 3.
- **Kỹ thuật sử dụng:** 
  - Khởi tạo tự động (Auto-initialization): Script sẽ tự tạo bảng khi import.
  - Indexing: Thiết lập Index trên `session_id` để tăng tốc độ truy xuất hội thoại nhanh chóng.

### 2.2. Module Session Memory (`backend/memory/session_memory.py`)
- **Chức năng:** Thay thế cho bộ nhớ RAM cũ (`conversation_store.py`).
- **Kỹ thuật sử dụng:**
  - Class `SQLiteSessionMemory` cung cấp 2 hàm cốt lõi `add_message()` và `get_history()`.
  - Giữ lại mô hình Singleton (`conversation_store` global instance) giúp tất cả Agent có thể lưu và tải hội thoại đồng nhất ở mọi module.

### 2.3. Module Entity Memory (`backend/memory/entity_memory.py`)
- **Chức năng:** Trích xuất các sự kiện, sự thật về người dùng từ luồng chat và ghi vào CSDL.
- **Kỹ thuật sử dụng:**
  - **LLM Fact Extraction (Prompt Engineering):** Sử dụng prompt được tối ưu hoá để buộc mô hình ngôn ngữ (Gemini LLM) trả về chuẩn mảng chuỗi `JSON`.
  - **Background Task Processing:** Trình phân tích này được gọi ngầm (dùng `threading.Thread`) ở tầng `agent.py` để không làm chậm luồng phản hồi trực tiếp của người dùng. Mỗi khi người dùng chat, hệ thống âm thầm dịch và lưu fact vào bảng `entities`.

---

## 3. Quá trình tích hợp (Agentic Integration)

- Khi `agent.py` (Agriculture Agent / Healthcare Agent) xử lý câu hỏi:
  1. Trích xuất Fact thông qua luồng chạy ngầm (Thread).
  2. Truy xuất các facts đã được lưu từ CSDL.
  3. Tiêm (inject) facts vào biến `initial_state['facts']`.
- Bên trong Agentic Workflow (`rag/agentic/nodes.py`):
  - **Planner Node:** Nhận diện context cá nhân hoá.
  - **Generate Node:** Nối trực tiếp các thông tin đã biết vào **System Prompt** của LLM để yêu cầu mô hình AI sinh ra câu trả lời dựa trên những gì đã ghi nhớ (Ví dụ: "Người dùng có 10 hecta trồng cà phê, hãy trả lời phù hợp").

## 4. Kiểm thử
Module đã được tự động kiểm thử tại `test_memory.py` và pass toàn bộ quy trình:
1. Lưu trữ hội thoại, đọc ra chính xác lịch sử.
2. Từ tin nhắn "Nông trại của tôi trồng cà phê và sầu riêng, diện tích 10 hecta" => LLM tự động tách thành 2 Entities độc lập và lưu vào Database thành công.
