# RAG Workflow

RAG hiện được dùng như lớp tham chiếu chính sách/tài liệu nội bộ cho quá trình validation. Mục tiêu là giúp kết quả AI có căn cứ từ tài liệu đã nạp, không chỉ dựa vào kiến thức sẵn có của model.

## 1. Sơ đồ RAG

```mermaid
flowchart LR
  Admin["Người chuẩn bị dữ liệu"] --> Upload["POST /api/knowledge-base/upload"]
  Upload --> Chunk["Tách đoạn theo paragraph"]
  Chunk --> Embed["Embedding"]
  Embed --> Store["kb_vector_db.json"]

  Case["Case đang validate"] --> Query["Tạo search query từ domain + title"]
  Query --> Search["Cosine similarity search"]
  Store --> Search
  Search --> Ref["rag_reference"]
  Ref --> Result["validation_results"]
```

## 2. File/API liên quan

| Thành phần | Vị trí |
| --- | --- |
| Vector DB nhẹ | `backend/app/core/rag.py` |
| Upload tài liệu | `POST /api/knowledge-base/upload` |
| Dùng RAG trong graph | `backend/app/core/graph.py` |
| File lưu vector | `KB_VECTOR_DB_PATH`, mặc định `kb_vector_db.json` |
| Tài liệu mẫu | `knowledge_base_rules.txt` |

## 3. Cấu hình model embedding

Trong `backend/.env`:

```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash
GEMINI_EMBEDDING_MODEL=text-embedding-004
KB_VECTOR_DB_PATH=kb_vector_db.json
```

Nếu dùng OpenAI:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
```

## 4. Cách nạp tài liệu vào RAG

Chạy backend rồi mở Swagger:

```text
http://localhost:8000/docs
```

Gọi:

```text
POST /api/knowledge-base/upload
```

Form fields:

| Field | Ví dụ |
| --- | --- |
| `source_name` | `SME HR Policy Q2/2026` |
| `text` | Nội dung policy, guideline, quy chế, tiêu chuẩn, checklist |

## 5. Dữ liệu nên nạp cho 7 chủ đề

| Chủ đề | Tài liệu nên nạp |
| --- | --- |
| Y tế & Sức khỏe | Quy trình tiếp nhận, phân luồng ưu tiên, checklist hồ sơ |
| Giáo dục & Đào tạo | Khung năng lực, rubric đánh giá, quy định chương trình học |
| Phòng chống thiên tai | Quy trình ứng phó, cấp độ cảnh báo, danh mục nguồn lực |
| Đổi mới sáng tạo | Tiêu chí chấm ý tưởng, scoring impact/feasibility |
| SME productivity | Quy chế nhân sự, ngân sách, SLA vận hành |
| Chính phủ thông minh | Thủ tục hành chính, checklist hồ sơ, SLA xử lý |
| Nông nghiệp/EUDR | Checklist truy xuất nguồn gốc, tiêu chí vùng trồng, hồ sơ lô hàng |

## 6. Điểm kỹ thuật đáng nói khi pitch

- Vector DB hiện là JSON file nhẹ để giảm rủi ro cài đặt trong hackathon.
- Nếu API embedding lỗi hoặc thiếu key, hệ thống dùng fallback deterministic để demo không crash.
- Fallback deterministic không thay thế semantic embedding thật, nhưng giúp pipeline vẫn chạy được trong môi trường thi.
- Khi có key Gemini/OpenAI, hệ thống dùng embedding thật qua cấu hình env.
