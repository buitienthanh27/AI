# AI-Native Readiness

Tài liệu này mô tả những phần đã chuẩn bị để dự án đủ chất AI-native khi tham gia AI-Native Challenge VN 2026. Trọng tâm không phải là chatbot, mà là một core workflow có dữ liệu, agent graph, RAG, rule engine, human approval và audit log.

## 1. Các năng lực đã có

| Năng lực | Trạng thái | Vị trí |
| --- | --- | --- |
| Domain pack cho 7 chủ đề | Đã có | `domain-packs/*` |
| Form cấu hình theo domain | Đã có | `form-template.json` |
| Extraction schema theo domain | Đã có | `extraction-schema.json` |
| Prompt theo domain | Đã có | `prompts.md` |
| Rule engine deterministic | Đã có | `backend/app/core/rules_engine.py` |
| Codegraph xử lý case | Đã có | `backend/app/core/graph.py` |
| RAG policy reference | Đã có | `backend/app/core/rag.py`, `POST /api/knowledge-base/upload` |
| Human-in-the-loop approval | Đã có | `POST /api/approve` |
| Audit log | Đã có | `audit_logs` trong case record |
| UI dynamic theo domain | Đã có | `frontend/src/modules/*` |
| Demo assets/pitch/Q&A | Đã có | `demo-assets/*` |

## 2. Kiến trúc AI-native

```mermaid
flowchart LR
  User["Người dùng / đội thi"] --> UI["Next.js Dynamic Workspace"]
  UI --> API["FastAPI API"]
  API --> Config["DomainConfig Loader"]
  Config --> Packs["domain-packs/*"]
  API --> Graph["LangGraph-style Case Graph"]
  Graph --> Extract["AI Extraction"]
  Extract --> Schema["extraction-schema.json"]
  Graph --> Rules["Deterministic Rule Engine"]
  Rules --> RuleJson["business-rules.json"]
  Graph --> RAG["RAG Policy Search"]
  RAG --> KB["kb_vector_db.json / uploaded docs"]
  Graph --> HITL["Human Approval"]
  HITL --> Store["cases_db.json"]
  Store --> Audit["Audit Log + Evidence Preview"]
```

## 3. Vì sao đúng hướng AI-native

- AI được dùng đúng chỗ: hiểu ngôn ngữ tự nhiên và trích xuất dữ liệu có cấu trúc.
- Code deterministic xử lý phần cần ổn định: rule, validation, trạng thái, audit, API.
- RAG giúp đối chiếu với tài liệu/chính sách đã nạp, thay vì bắt model tự nhớ.
- Mỗi domain là một data pack, không hardcode workflow theo từng chủ đề.
- Có human approval để tránh quyết định nghiệp vụ tự động hoàn toàn.
- Có audit log để giải thích từng bước xử lý.

## 4. Checklist nạp dữ liệu khi đi thi

Trước khi demo một chủ đề, chuẩn bị:

| Loại dữ liệu | File/API | Mục đích |
| --- | --- | --- |
| Mô tả domain | `domain.json` | Tên, mô tả, đường dẫn config |
| Form nhập liệu | `form-template.json` | Render UI động |
| Schema trích xuất | `extraction-schema.json` | Ép output AI thành JSON |
| Rule nghiệp vụ | `business-rules.json` | Kiểm tra lỗi/cảnh báo bằng code |
| Prompt domain | `prompts.md` | Hướng dẫn AI theo ngữ cảnh |
| Mock case | `mock-data.json` | Chạy demo nhanh |
| Chính sách/tài liệu | `POST /api/knowledge-base/upload` | Nạp vào RAG |
| Script demo | `demo-script.md` | Thuyết trình theo luồng |

## 5. Điểm còn nên nâng cấp nếu còn thời gian

| Hạng mục | Lý do | Mức ưu tiên |
| --- | --- | --- |
| Persistent database thật thay cho JSON file | Tốt hơn cho demo nhiều máy/người dùng | Trung bình |
| Test tự động cho từng domain pack | Bảo đảm schema/rule không lỗi trước khi thi | Cao |
| RAG chunking theo metadata domain | Retrieval chính xác hơn khi nạp nhiều tài liệu | Cao |
| Endpoint export report PDF | Tăng tính sản phẩm khi pitch | Trung bình |
| Auth/admin role | Cần cho production, chưa cần cho demo | Thấp |

## 6. Cách nói ngắn gọn với ban giám khảo

"Dự án của em không chỉ gọi LLM để trả lời chat. Em xây một AI-native workflow core: domain pack định nghĩa dữ liệu, AI trích xuất theo schema, rule engine kiểm tra bằng code, RAG đối chiếu tài liệu nội bộ, người phụ trách duyệt kết quả, và toàn bộ quá trình có audit log. Vì vậy cùng một core có thể chạy cho 7 chủ đề khác nhau mà không hardcode từng use case."
