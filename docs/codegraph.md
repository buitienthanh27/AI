# Codegraph

Codegraph hiện nằm tại `backend/app/core/graph.py`. Graph xử lý một case theo 3 node chính: `extract`, `validate`, `human_review`.

## 1. Sơ đồ graph

```mermaid
flowchart TD
  Start["Start: intake request"] --> Extract["extract_node"]
  Extract --> Validate["validate_node"]
  Validate --> Human["human_review_node"]
  Human --> End["END"]
```

## 2. State được truyền trong graph

| Field | Vai trò |
| --- | --- |
| `domain_id` | Chọn domain pack cần dùng |
| `case_type` | Loại hồ sơ/case theo domain |
| `form_text` | Nội dung tự nhiên do người dùng nhập |
| `input_data` | Dữ liệu form có cấu trúc từ UI |
| `extracted_data` | JSON do AI trích xuất theo schema |
| `validation_results` | Kết quả rule engine và RAG reference |
| `risk_flags` | Danh sách rủi ro/cảnh báo |
| `recommendations` | Hành động đề xuất |
| `human_approval` | Trạng thái duyệt của người phụ trách |
| `status` | Trạng thái xử lý hiện tại |
| `audit_logs` | Log giải thích từng bước |

## 3. Node `extract`

Mục tiêu:

- Đọc domain config từ `domain-packs/{domain_id}`.
- Build Pydantic model động từ `extraction-schema.json`.
- Gọi LLM với prompt domain.
- Merge dữ liệu form đã có vào kết quả nếu AI chưa trích xuất được field đó.
- Ghi audit log.

Input chính:

- `form_text`
- `input_data`
- `domain_id`

Output chính:

- `extracted_data`
- `case_type`
- `status = validating`
- `audit_logs`

## 4. Node `validate`

Mục tiêu:

- Chạy rule engine theo `business-rules.json`.
- Sinh `errors`, `warnings`, `risk_flags`, `recommendations`.
- Tìm tài liệu liên quan trong RAG.
- Gắn `rag_reference` vào `validation_results`.
- Đưa case sang trạng thái chờ duyệt.

Output chính:

- `validation_results`
- `risk_flags`
- `recommendations`
- `status = pending_approval`

## 5. Node `human_review`

Mục tiêu:

- Nếu `human_approval = approved`, case hoàn tất.
- Nếu `human_approval = rejected`, case hoàn tất với trạng thái bị từ chối.
- Nếu chưa duyệt, giữ `pending_approval`.

Đây là điểm human-in-the-loop để chứng minh AI không tự quyết định cuối cùng.

## 6. Không hardcode domain

Graph không hardcode 7 chủ đề. Khi đổi domain, graph tự đọc:

- `domain.json`
- `form-template.json`
- `extraction-schema.json`
- `business-rules.json`
- `prompts.md`

Vì vậy một core có thể chạy nhiều vertical khác nhau.
