# Sprint 1-3 Implemented Features (RAG & Agentic Workflow)

Tài liệu này ghi nhận lại các tính năng đã được thêm vào dự án trong suốt quá trình phát triển từ Sprint 1 đến Sprint 3 để các agent trong tương lai dễ dàng nắm bắt ngữ cảnh.

## 1. Sprint 1: Foundation Fixes
- **Structured Logging**: Thay thế các hàm `print()` trong `ChromaVectorStore` bằng module `logging` chuẩn của Python.
- **CORS & Security**: Bổ sung `APIKeyHeader` authentication cho các RAG API (secret key mặc định là "my-secret-key-123").
- **Robust LLM Error Handling**: Bổ sung try-catch và retry/fallback logic cơ bản trong `GeminiLLM`.
- **Text Splitter**: Triển khai `RecursiveCharacterTextSplitter` thay thế cho naive split bằng `\n\n` trong pipeline nạp dữ liệu (ingestion).

## 2. Sprint 2: Advanced RAG (L2)
- **Document Parsers**: Tích hợp `PyMuPDF` (`fitz`) để phân tích file PDF. Thêm mới endpoint `POST /api/rag/ingest/file`.
- **Full Metadata Pipeline**: Metadata của các chunk hiện tại đã có thêm các trường: `created_at`, `document_type`, `owner`, `source`.
- **Query Rewrite (HyDE - Hypothetical Document Embeddings)**: Cập nhật `CoreRetriever` để sử dụng LLM tạo ra các câu trả lời giả định (hypothetical document) trước khi thực hiện search, giúp tăng cường ngữ nghĩa tìm kiếm.
- **Streaming Response**: 
  - Bổ sung hàm `generate_stream` vào `BaseLLMProvider` và `GeminiLLM`.
  - Bổ sung hàm `ask_stream` vào `AgricultureAgent`.
  - Tạo endpoint `/api/rag/chat/agriculture/stream` sử dụng Server-Sent Events (SSE).

## 3. Sprint 3: Agentic RAG (L7)
- Hệ thống đã được nâng cấp lên mô hình **State Machine** của LangGraph, nằm ở thư mục `backend/rag/agentic`.
- **AgentState**: Defined in `state.py`, chứa `session_id`, `chat_history`, `documents`, `is_relevant`, `loop_count`, `answer`, v.v.
- **Nodes**:
  - `planner_node`: Phân loại câu hỏi xem có cần gọi công cụ tìm kiếm không.
  - `retrieve_node`: Thực hiện tìm kiếm thông tin bằng `CoreRetriever`.
  - `reflect_node`: Đánh giá mức độ liên quan của tài liệu tìm được.
  - `rewrite_node`: Viết lại câu hỏi nếu tài liệu tìm được không tốt (Reflection Loop).
  - `generate_node`: Tạo câu trả lời cuối cùng và trích dẫn (Citations).
- **Conversation Memory**: In-memory dict trong `rag/memory/conversation_store.py` để lưu lại `chat_history` theo `session_id`.
- **AgricultureAgent Integration**: Được cập nhật để gọi trực tiếp mạng lưới StateGraph này thay vì xử lý RAG tuyến tính như trước. Endpoint SSE nay trả về các event status (e.g. "Đang suy nghĩ...", "Đang tìm kiếm...") trước khi trả về câu trả lời.
