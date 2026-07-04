# Sprint 6: RAG L2 + Evaluation & Production - Implemented Features

## 1. Advanced RAG L2: Cross-Encoder Reranking
- **File:** `rag/retrievers/reranker.py`, `rag/retrievers/core_retriever.py`
- **Chức năng:** Tích hợp mô hình Cross-Encoder (`ms-marco-MiniLM-L-6-v2` thông qua huggingface) để thực hiện reranking các kết quả trả về từ ChromaDB (Bi-encoder).
- **Mục đích:** Giúp kết quả trả về chính xác hơn, chọn lọc Top K tài liệu phù hợp nhất với truy vấn của người dùng, loại bỏ các kết quả không liên quan.

## 2. Knowledge Engineering & Parsers
- **File:** `rag/utils/docx_parser.py`, `rag/utils/excel_parser.py`, `rag/api/rag_endpoints.py`, `scripts/preload_kb.py`
- **Chức năng:** 
  - Khả năng phân tích file DOCX (sử dụng `zipfile` và `xml` không phụ thuộc thư viện nặng).
  - Khả năng phân tích file EXCEL (sử dụng thư viện `openpyxl`).
  - Hỗ trợ endpoint `/ingest/file` cho phép tải lên và xử lý trực tiếp PDF, DOCX, EXCEL, TXT.
  - Script `preload_kb.py` giúp nạp tự động dữ liệu kiến thức chuyên môn từ thư mục vào hệ thống.

## 3. A/B Testing Framework cho System Prompts
- **File:** `domain_packs/agriculture/agent.py`, `domain_packs/agriculture/prompts/prompt_v1.yaml`, `domain_packs/agriculture/prompts/prompt_v2.yaml`
- **Chức năng:** Load linh hoạt các phiên bản system_prompt bằng YAML thay vì hardcode. Sử dụng hàm băm (hash) của `session_id` để phân bổ ngẫu nhiên người dùng vào nhóm V1 hoặc V2.
- **Mục đích:** Thử nghiệm nhiều phong cách trả lời khác nhau (như "Chuyên gia" vs "Người bạn đồng hành thân thiện") để đo lường mức độ tương tác, chất lượng câu trả lời. Log lại vào `AuditLogger` để phân tích sau.

## 4. Evaluation Pipeline (LLM-as-a-Judge)
- **File:** `rag/evaluation/llm_judge.py`
- **Chức năng:** Tích hợp Gemini LLM để tự động đánh giá câu trả lời của AI dựa trên 2 tiêu chí:
  - **Faithfulness (Độ trung thực):** Đảm bảo câu trả lời không bịa đặt, bám sát context được cung cấp.
  - **Answer Relevance (Độ liên quan):** Đảm bảo câu trả lời giải quyết đúng và trúng câu hỏi của người dùng.
- **Mục đích:** Ghi nhận tự động các điểm số này vào `logs/evaluation.jsonl` sau mỗi truy vấn, hỗ trợ A/B testing và cải thiện hệ thống mà không cần người dùng đánh giá thủ công.

---
**Lưu ý kỹ thuật cho các Agent sau:** 
- Embedding Model được dùng là `gemini-embedding-2` thông qua API HTTP (để tránh lỗi của SDK Google bị deprecated).
- Mọi truy vấn Chat được đẩy qua LangGraph.
- System Prompt nay được tiêm trực tiếp vào `AgentState` thay vì hardcode trong `nodes.py`.
