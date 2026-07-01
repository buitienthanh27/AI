# Data Prep Checklist

Checklist này dùng trước khi đi thi để bảo đảm mỗi chủ đề có đủ dữ liệu chạy demo.

## 1. Checklist chung cho mỗi domain

| Hạng mục | Bắt buộc | Đã có trong repo |
| --- | --- | --- |
| `domain.json` | Có | Có |
| `form-template.json` | Có | Có |
| `extraction-schema.json` | Có | Có |
| `business-rules.json` | Có | Có |
| `prompts.md` | Có | Có |
| `mock-data.json` | Có | Có |
| `demo-script.md` | Có | Có |
| `report-template.md` hoặc evidence template | Nên có | Có |

## 2. Việc cần làm ngay trước demo

1. Mở backend và frontend.
2. Gọi `GET /api/domains` để kiểm tra đủ 7 domain.
3. Chọn domain chính `07-agriculture-eudr`.
4. Nạp tài liệu chính sách bằng `POST /api/knowledge-base/upload`.
5. Tạo case từ mock data.
6. Kiểm tra các panel: extracted data, validation, risk flags, evidence/traceability, audit log.
7. Duyệt hoặc từ chối case để chứng minh human-in-the-loop.

## 3. Bộ dữ liệu nên mang theo khi thi

| File | Mục đích |
| --- | --- |
| `knowledge_base_rules.txt` | Tài liệu RAG mẫu |
| `domain-packs/07-agriculture-eudr/mock-data.json` | Demo chính EUDR |
| `domain-packs/07-agriculture-eudr/farm-plots.geojson` | Bản đồ vùng trồng |
| `domain-packs/07-agriculture-eudr/lot-traceability.json` | Chuỗi truy xuất |
| `demo-assets/pitch-3-min.md` | Pitch ngắn |
| `demo-assets/q-and-a.md` | Trả lời câu hỏi giám khảo |

## 4. Dấu hiệu demo đã sẵn sàng

- Backend không lỗi import.
- Frontend build được.
- Intake tạo được case.
- Validation trả về lỗi/cảnh báo có ý nghĩa.
- RAG reference có nội dung nếu đã nạp tài liệu.
- Audit log hiển thị đủ các bước extraction, validation, RAG, approval.
- Không có key thật trong `.env.example` hoặc README.
