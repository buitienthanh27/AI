# AI-Native Implementation Roadmap

Tài liệu này là kế hoạch triển khai dài hơi để đưa `hackathon-boilerplate` từ một AI workflow demo thành một sản phẩm AI-native có thể vận hành như core platform.

Mục tiêu không phải là thêm chatbot vào phần mềm, mà là thiết kế workflow để AI tham gia xuyên suốt: hiểu dữ liệu thô, trích xuất dữ liệu có cấu trúc, đối chiếu tri thức, chạy rule, gắn rủi ro, đề xuất hành động, phối hợp human approval, tạo output và lưu audit trail.

## 1. Định Vị Sản Phẩm

### Không pitch theo hướng này

```text
Một chatbot AI cho 7 lĩnh vực.
```

### Pitch nên dùng

```text
Một AI-native workflow platform cho phép doanh nghiệp tự cấu hình domain, prompt,
rule, knowledge base và quy trình duyệt.

AI đọc dữ liệu thô, trích xuất JSON, đối chiếu RAG, chạy rule engine, gắn risk flag,
đề xuất hành động, tạo output và lưu audit trail.
```

### Chiến lược demo

- Pitch chính: `07-agriculture-eudr`.
- Demo phụ: đổi sang `05-sme-productivity` hoặc `06-smart-government`.
- Thông điệp: 1 core platform + nhiều domain pack, không phải 7 app riêng biệt.

## 2. Trạng Thái Hiện Tại

| Thành phần | Trạng thái | Ghi chú |
| --- | --- | --- |
| Domain packs | Đã có | 7 domain pack |
| Dynamic form | Đã có | Đọc từ `form-template.json` |
| AI structured extraction | Đã có | Đọc schema theo domain |
| Rule engine | Đã có | Đọc `business-rules.json` và customer override |
| RAG cơ bản | Đã có | Vector JSON nhẹ, gắn domain metadata |
| Human approval | Đã có | Approve/reject case |
| Audit log | Đã có | Lưu theo case |
| Customer config UI | Đã có nền | Cần polish và validation tốt hơn |
| Report/evidence output | Có một phần | EUDR có evidence/QR preview |
| File upload thật | Còn thiếu | Hiện chủ yếu text/mock data |
| Evaluation layer | Còn thiếu | Chưa có bộ test AI output |
| Monitoring/observability | Còn thiếu | Chưa đo latency/cost/model trace đầy đủ |
| Production data layer | Còn thiếu | Hiện dùng JSON file |
| Security/governance | Còn mỏng | Cần RBAC, masking, policy |

## 3. Kiến Trúc Đích

```text
Business Input
  -> Intake / Upload
  -> AI Understanding / Extraction
  -> Knowledge Retrieval / RAG
  -> Agent Orchestration
  -> Rule Validation / Guardrails
  -> Risk Scoring
  -> Human Review
  -> Report / Evidence / QR / Task Output
  -> Audit + Evaluation + Monitoring
```

## 3.1. Nguyên Tắc Agent Chuyên Môn Hóa

Không dùng một agent đa kiến thức để xử lý tất cả domain. Mỗi agent phải có phạm vi tri thức và nhiệm vụ hẹp, rõ ràng, có input/output contract cụ thể.

### Lý do

- Giảm sai sót do trộn ngữ cảnh giữa các domain.
- Dễ kiểm thử từng agent.
- Dễ audit vì biết agent nào đã đưa ra nhận định nào.
- Dễ thay thế hoặc nâng cấp từng agent mà không ảnh hưởng toàn hệ thống.
- Phù hợp với nguyên tắc AI-native: AI phối hợp với rule, data, tool và human approval thay vì tự quyết toàn bộ.

### Không nên làm

```text
One Big Agent
  -> biết HR
  -> biết EUDR
  -> biết y tế
  -> biết giáo dục
  -> biết chính phủ
  -> tự extraction
  -> tự validation
  -> tự recommendation
  -> tự quyết định output
```

Cách này rủi ro vì agent dễ dùng sai rule, sai prompt, sai knowledge base hoặc lẫn dữ liệu domain này sang domain khác.

### Nên làm

```text
Orchestrator Agent
  -> chọn domain
  -> gọi đúng specialist agent
  -> tổng hợp kết quả
  -> không tự ôm kiến thức domain

Domain Specialist Agent
  -> chỉ hiểu một domain hoặc một nhóm nghiệp vụ rất hẹp
  -> dùng đúng prompt/schema/rule/RAG của domain đó

Extraction Agent
  -> chỉ trích xuất dữ liệu có cấu trúc

RAG Agent
  -> chỉ tìm và trả về nguồn tri thức liên quan

Validation Agent
  -> chỉ chạy rule engine và giải thích lỗi/rủi ro

Recommendation Agent
  -> chỉ đề xuất hành động tiếp theo dựa trên extracted data + validation result

Human Review Agent
  -> chuẩn bị thông tin cho người duyệt, không tự approve case rủi ro cao
```

### Mô hình đề xuất cho repo này

```text
Case Orchestrator
  -> Domain Router
  -> Extraction Agent
  -> Knowledge Retrieval Agent
  -> Rule Validation Agent
  -> Risk & Recommendation Agent
  -> Report/Evidence Agent
  -> Human Approval Gate
  -> Audit Logger
```

Trong đó:

| Agent | Phạm vi | Không được làm |
| --- | --- | --- |
| Case Orchestrator | Điều phối workflow | Không tự đưa kết luận nghiệp vụ |
| Domain Router | Chọn domain pack đúng | Không tự sửa rule/prompt |
| Extraction Agent | Trích xuất structured JSON | Không tự bịa field thiếu |
| Knowledge Retrieval Agent | Tìm tài liệu RAG theo domain | Không lấy tài liệu domain khác |
| Rule Validation Agent | Chạy rule deterministic | Không để LLM quyết pass/fail |
| Risk & Recommendation Agent | Giải thích rủi ro và next actions | Không tự approve |
| Report/Evidence Agent | Tạo report/evidence preview | Không public dữ liệu nhạy cảm |
| Human Approval Gate | Chuẩn bị quyết định cho người duyệt | Không thay người duyệt |

### Mapping theo domain

Mỗi domain có thể có specialist agent riêng:

| Domain | Specialist Agent |
| --- | --- |
| `01-healthcare` | Healthcare Intake Specialist |
| `02-education` | Learning Path Specialist |
| `03-disaster-response` | Disaster Response Specialist |
| `04-innovation` | Innovation Portfolio Specialist |
| `05-sme-productivity` | SME Operations Specialist |
| `06-smart-government` | Public Service Specialist |
| `07-agriculture-eudr` | EUDR Traceability Specialist |

Các specialist này không nên chứa hardcode trong Python. Chúng nên được sinh/cấu hình từ:

- `domain.json`
- `extraction-schema.json`
- `business-rules.json`
- `prompts.md`
- customer system prompt override
- domain RAG documents

### Acceptance Criteria

- Mỗi agent có nhiệm vụ hẹp và output rõ ràng.
- Orchestrator chỉ điều phối, không chứa kiến thức domain.
- RAG query luôn filter theo `domain_id`.
- Rule validation luôn dùng rule của domain hiện tại.
- Audit log ghi rõ node/agent nào tạo ra kết quả.
- Test có thể chạy riêng extraction, RAG, rule validation và recommendation.

## 4. Product Modules Cần Có

```text
1. Domain
   Chọn lĩnh vực và workflow.

2. Config
   Cấu hình prompt, extraction schema, business rules.

3. Knowledge
   Nạp SOP, policy, checklist, PDF, Excel, GeoJSON.

4. Run
   Tạo case từ dữ liệu thô.

5. Review
   Xem extracted data, validation, RAG reference, risk flags.

6. Output
   Tạo report, evidence pack, QR public view, task/action.

7. Monitor
   Xem audit log, model used, latency, error, human correction.
```

## 5. Phase 1 - Customer Configuration Layer

### Mục tiêu

Khách hàng tự cấu hình workflow theo domain mà không sửa code hoặc sửa file JSON thủ công.

### Việc cần làm

- Hoàn thiện UI `Config` theo module riêng.
- Cho phép nhập system prompt bổ sung.
- Cho phép chỉnh business rule JSON.
- Validate rule JSON trước khi lưu.
- Hiển thị trạng thái đang dùng default config hay customer override.
- Cho phép reset về domain pack mặc định.
- Cho phép import/export config JSON.
- Lưu version của config theo thời gian.

### Backend cần có

- `GET /api/domains/{domain_id}/customer-config`
- `PUT /api/domains/{domain_id}/customer-config`
- `POST /api/domains/{domain_id}/customer-config/reset`
- `POST /api/domains/{domain_id}/customer-config/validate`
- Audit log khi config thay đổi.

### Acceptance Criteria

- Người dùng chọn domain và chỉnh prompt/rule trên UI.
- Tạo case mới dùng đúng config vừa lưu.
- Rule sai format bị chặn trước khi lưu.
- Không cần sửa code để đổi rule.

## 6. Phase 2 - Data Intake & Document Upload

### Mục tiêu

AI-native phải nhận dữ liệu thô, thiếu, sai format, không chỉ textarea.

### Việc cần làm

- Upload `.txt`, `.md`.
- Upload `.json`, `.geojson`.
- Upload `.csv`.
- Upload `.xlsx`.
- Upload PDF text extraction nếu còn thời gian.
- Gắn file vào case.
- Cho AI extraction đọc cả input text và uploaded documents.
- Hiển thị file list trong case workspace.

### Backend cần có

- `POST /api/files/upload`
- `GET /api/cases/{case_id}/files`
- File metadata: `case_id`, `domain_id`, `source_name`, `file_type`, `uploaded_at`.
- Parser service theo loại file.

### Acceptance Criteria

- Tạo EUDR case từ text + GeoJSON.
- Tạo SME case từ text + CSV/XLSX.
- File upload được lưu metadata và xuất hiện trong audit log.

## 7. Phase 3 - RAG Knowledge Layer

### Mục tiêu

RAG không chỉ "có cho đủ", mà phải có source citation và domain isolation.

### Việc cần làm

- RAG document gắn `domain_id`.
- Chunk có metadata: `source_name`, `domain_id`, `chunk_index`.
- Khi validate trả về:
  - `rag_reference`
  - `sources`
  - `score`
  - `chunk_id`
- UI hiển thị tài liệu nào được dùng làm căn cứ.
- Thêm nút nạp policy mẫu cho demo.
- Thêm search preview để kiểm tra retrieval trước khi chạy case.

### Backend cần có

- `POST /api/knowledge-base/upload`
- `GET /api/knowledge-base/documents?domain_id=...`
- `POST /api/knowledge-base/search`
- `DELETE /api/knowledge-base/documents/{document_id}`

### Acceptance Criteria

- Tài liệu nạp ở domain A không xuất hiện trong retrieval domain B.
- Validation panel hiển thị source name và similarity score.
- Có thể demo: "AI đối chiếu với checklist này".

## 8. Phase 4 - Readiness Score & Risk Model

### Mục tiêu

Output không chỉ pass/fail mà có điểm sẵn sàng và mức rủi ro để ra quyết định.

### Việc cần làm

- Rule engine tính `readiness_score`.
- Severity ảnh hưởng điểm:
  - critical: trừ mạnh
  - high: trừ vừa
  - medium: trừ nhẹ
  - low: trừ rất nhẹ
- Hiển thị breakdown:
  - số critical/high/medium
  - điểm còn lại
  - action cần làm để tăng điểm
- Với EUDR: `evidence_readiness_score`.
- Với SME: `operational_readiness_score`.

### Acceptance Criteria

- Case thiếu dữ liệu hiển thị điểm thấp hơn.
- Case bổ sung dữ liệu và chạy lại có điểm tăng.
- UI thể hiện rõ lý do điểm bị trừ.

## 9. Phase 5 - Output / Action Layer

### Mục tiêu

AI-native phải tạo đầu ra có thể sử dụng, không chỉ phân tích.

### Việc cần làm

- Report preview theo domain.
- Evidence pack preview cho EUDR.
- QR public view polish.
- Export JSON report.
- Export Markdown report.
- Nếu còn thời gian: PDF export.
- Tạo recommended tasks từ risk flags.

### Backend cần có

- `GET /api/cases/{case_id}/report`
- `POST /api/cases/{case_id}/report/export`
- `GET /api/public-trace/{case_id}`
- `POST /api/cases/{case_id}/tasks/generate`

### Acceptance Criteria

- Một case sau khi review có thể tạo report.
- EUDR case có evidence pack và public QR view.
- Report không public dữ liệu nhạy cảm.

## 10. Phase 6 - Evaluation Layer

### Mục tiêu

Chứng minh AI làm đúng bằng số liệu, không chỉ bằng cảm giác.

### Việc cần làm

- Tạo thư mục `evaluation-cases/`.
- Mỗi domain có 3-5 test cases.
- Mỗi test case có expected:
  - extracted fields
  - expected rule failures
  - expected risk flags
  - expected readiness range
- Script chạy evaluation.
- Dashboard nhỏ hiển thị kết quả.

### Metrics cần đo

- Extraction completeness.
- Rule accuracy.
- Hallucination rate.
- Human correction rate.
- Average latency.
- Cost per case nếu lấy được usage.

### Acceptance Criteria

- Chạy được một lệnh evaluation.
- Có báo cáo tổng hợp theo domain.
- Pitch được câu dạng: "Trong bộ 30 hồ sơ demo, hệ thống phát hiện 100% case thiếu tọa độ vùng trồng."

## 11. Phase 7 - Observability & AI Execution Log

### Mục tiêu

Thể hiện tư duy production: biết AI đã chạy ra sao, tốn bao lâu, lỗi ở đâu.

### Cần lưu

- Provider.
- Model.
- Duration.
- Input length.
- Output field count.
- RAG chunks used.
- Rule count executed.
- Error nếu có.
- User correction.
- Approval/rejection reason.

### UI cần có

- Monitor tab.
- AI execution timeline.
- Model/cost/latency summary.
- Error log.
- Approval rate.

### Acceptance Criteria

- Mỗi case có trace rõ model nào chạy.
- Lỗi AI/RAG/rule được hiển thị có kiểm soát, không lộ stack trace cho user.

## 12. Phase 8 - Security, Privacy, Governance

### Mục tiêu

Sản phẩm dùng được với dữ liệu nhạy cảm trong y tế, chính phủ, nông nghiệp và doanh nghiệp.

### Việc cần làm

- Không commit `.env`, `.venv`, key thật.
- Data masking cho public QR.
- Role đơn giản:
  - admin
  - operator
  - reviewer
  - viewer
- Policy: AI không tự approve case rủi ro cao.
- Public view chỉ hiển thị dữ liệu đã được phép.
- Audit mọi hành động quan trọng.

### Acceptance Criteria

- QR public view không lộ PII.
- Approval bắt buộc với high/critical risk.
- Config thay đổi được ghi audit.

## 13. Phase 9 - Enterprise Integration Layer

### Mục tiêu

Phần mềm không vận hành như một app tách rời. Về lâu dài, sản phẩm phải tích hợp được với hệ thống hiện có của doanh nghiệp trong từng domain: ERP, CRM, HRM, GIS, email, document storage, data warehouse hoặc core banking/public service system nếu có.

Nguyên tắc chính:

```text
AI-native platform không thay thế toàn bộ hệ thống doanh nghiệp.
Nó nằm như một workflow intelligence layer, đọc dữ liệu từ hệ thống hiện có,
xử lý bằng AI + rule + RAG + human approval, rồi ghi kết quả hoặc tạo action ngược lại hệ thống nguồn.
```

### Không nên làm

- Hardcode API của từng khách hàng vào graph.
- Để agent gọi trực tiếp database production.
- Trộn logic domain với logic tích hợp.
- Dùng một connector chung cho mọi loại hệ thống.
- Cho AI tự ý ghi dữ liệu ngược về ERP/CRM/HRM khi chưa qua approval.

### Nên làm

Tạo lớp adapter/connector tách biệt:

```text
Domain Workflow
  -> Integration Service
  -> Connector Registry
  -> Domain-specific Adapter
  -> Customer System
```

Trong đó:

| Layer | Vai trò |
| --- | --- |
| Workflow/Graph | Điều phối nghiệp vụ |
| Integration Service | Nhận yêu cầu đọc/ghi dữ liệu |
| Connector Registry | Chọn connector theo domain/customer |
| Adapter | Chuyển đổi API/schema của khách hàng |
| Customer System | ERP/CRM/HRM/GIS/email/database hiện có |

### Connector Registry

Cần có registry để khai báo connector bằng config thay vì hardcode:

```json
{
  "customerId": "demo-coffee-exporter",
  "domainId": "07-agriculture-eudr",
  "connectors": [
    {
      "type": "rest_api",
      "name": "traceability_erp",
      "baseUrl": "https://erp.example.com/api",
      "authType": "api_key",
      "enabledActions": ["read_lot", "read_supplier", "create_review_task"]
    },
    {
      "type": "file_storage",
      "name": "evidence_drive",
      "enabledActions": ["read_document", "write_report"]
    }
  ]
}
```

### Integration contract

Mỗi connector nên có contract rõ ràng:

```text
Input:
  - customer_id
  - domain_id
  - action
  - payload
  - requested_by
  - approval_status

Output:
  - success
  - normalized_data
  - source_reference
  - error
  - audit_metadata
```

### Các loại connector nên hỗ trợ

| Connector | Mục đích |
| --- | --- |
| REST API Connector | Gọi API ERP/CRM/HRM |
| Database Read Connector | Đọc dữ liệu được cấp quyền |
| Webhook Connector | Nhận event từ hệ thống ngoài |
| File Storage Connector | Đọc/ghi file từ Drive/S3/SharePoint |
| Email Connector | Tạo/gửi email nháp sau approval |
| Google Sheets/Excel Connector | Đồng bộ dữ liệu vận hành nhỏ |
| GIS Connector | Kiểm tra bản đồ, vùng trồng, tọa độ |
| Ticket/Task Connector | Tạo task trên Jira/Trello/Asana/internal task |

### Mapping theo domain

| Domain | Hệ thống thường cần tích hợp | Ví dụ action |
| --- | --- | --- |
| Healthcare | HIS, LIS, CRM, appointment system | Đọc lịch hẹn, tạo yêu cầu bổ sung hồ sơ |
| Education | LMS, SIS, CRM tuyển sinh | Đọc điểm học viên, tạo learning plan |
| Disaster Response | GIS, incident system, SMS/email | Đọc vùng rủi ro, tạo incident task |
| Innovation | Idea portal, project management, finance | Tạo idea review, cập nhật scoring |
| SME Productivity | HRM, CRM, ERP, accounting | Tạo recruitment request, tạo task approval |
| Smart Government | DMS, public service portal, citizen CRM | Kiểm tra hồ sơ, tạo phiếu xử lý |
| Agriculture/EUDR | ERP thu mua, GIS, traceability system, document storage | Đọc lot, kiểm tra farm plot, tạo evidence pack |

### Data mapping

Cần có lớp mapping để chuyển dữ liệu khách hàng thành schema chuẩn của domain.

Ví dụ EUDR:

```text
Customer ERP field          -> Domain canonical field
lot_no                      -> lotCode
supplier                    -> supplierName
gross_weight                -> totalWeightKg
farm_polygon_file           -> farmPlotGeojson
purchase_invoice_refs       -> purchaseReceiptIds
```

Ví dụ SME:

```text
HRM field                   -> Domain canonical field
job_title                   -> position
team                        -> department
requested_people_count      -> headcount
salary_min/salary_max       -> salaryRange
budget_approval_code        -> budgetApproval
```

### Quyền đọc/ghi dữ liệu

AI không được tự ý ghi dữ liệu ngược vào hệ thống doanh nghiệp. Quyền nên chia rõ:

| Action type | Có cần approval? |
| --- | --- |
| Read data | Không bắt buộc, nhưng cần quyền truy cập |
| Draft report | Không |
| Draft email/task | Không |
| Create official task | Nên có approval |
| Update ERP/CRM/HRM status | Bắt buộc approval |
| Approve compliance/medical/government decision | Luôn cần human approval |
| Delete/update legal record | Không cho AI thực hiện |

### Integration audit

Mọi tích hợp phải ghi audit:

- Connector nào được gọi.
- Gọi lúc nào.
- Action gì.
- Payload đã masking chưa.
- Ai yêu cầu.
- Có approval hay chưa.
- Kết quả thành công/thất bại.
- Source reference từ hệ thống ngoài.

### Backend cần có

- `GET /api/integrations/connectors`
- `POST /api/integrations/connectors`
- `PUT /api/integrations/connectors/{connector_id}`
- `POST /api/integrations/test-connection`
- `POST /api/integrations/actions/preview`
- `POST /api/integrations/actions/execute`
- `GET /api/integrations/audit`

### UI cần có

- Integration tab trong workspace.
- Connector list theo domain/customer.
- Test connection.
- Data mapping editor.
- Action preview trước khi execute.
- Approval required badge cho action nhạy cảm.
- Integration audit timeline.

### Acceptance Criteria

- Có thể khai báo connector bằng config, không sửa graph.
- Mỗi domain có thể dùng connector khác nhau.
- Dữ liệu từ hệ thống ngoài được normalize vào canonical schema.
- Action ghi ngược chỉ chạy sau approval nếu là hành động nhạy cảm.
- Integration call xuất hiện trong audit log.

## 14. Phase 10 - Production Data Layer

### Mục tiêu

Chuyển từ JSON file sang data layer dễ vận hành hơn.

### Đề xuất

- PostgreSQL cho case/config/audit.
- Object storage cho file upload.
- Vector store thật nếu cần:
  - pgvector
  - Qdrant
  - Chroma
  - LanceDB
- Migration script giữ tương thích với JSON demo hiện tại.

### Acceptance Criteria

- Có thể chạy local bằng Docker Compose.
- Case không mất khi restart.
- Có backup/restore tối thiểu.

## 15. Thứ Tự Ưu Tiên

Vì thời gian không gấp, nên triển khai theo thứ tự này:

1. Customer Config Layer.
2. RAG source citation.
3. Readiness Score.
4. Data Intake / Upload.
5. Report / Evidence Output.
6. Evaluation Layer.
7. Observability.
8. Security/Governance.
9. Enterprise Integration Layer.
10. Production Data Layer.

## 16. Roadmap Theo Mốc

### Mốc A - Demo AI-Native rõ ràng

- Config UI hoàn chỉnh.
- RAG upload theo domain.
- Source citation trong validation.
- Readiness score.
- Report preview.

### Mốc B - Core platform vững

- Upload file.
- Parser cơ bản.
- Evaluation cases.
- Execution log.
- Better audit trail.
- Integration contract bản đầu.

### Mốc C - Sản phẩm hóa

- PostgreSQL.
- Auth/RBAC.
- Object storage.
- Vector DB thật.
- Connector registry.
- Data mapping editor.
- Monitoring dashboard.
- Export PDF.

## 17. Definition of Done Cho AI-Native MVP

Một phiên bản được xem là đạt AI-native MVP khi có đủ:

- Người dùng chọn domain.
- Người dùng tự cấu hình prompt/rule/RAG.
- Hệ thống nhận dữ liệu thô.
- AI trích xuất structured JSON.
- RAG đối chiếu tài liệu domain.
- Rule engine kiểm tra deterministic.
- Hệ thống sinh risk flags và readiness score.
- Người dùng approve/reject/request update.
- Hệ thống tạo output/report/evidence.
- Toàn bộ quá trình có audit log.
- Có bộ evaluation tối thiểu.
- Có hướng tích hợp với hệ thống doanh nghiệp qua connector/adapter, không hardcode từng khách hàng.

## 18. Câu Pitch Nên Dùng

```text
AI-native không phải là thêm chatbot vào phần mềm.
AI-native là thiết kế lại workflow để AI hiểu dữ liệu thô, trích xuất thông tin có cấu trúc,
đối chiếu với tri thức và rule nghiệp vụ, đề xuất hành động, phối hợp với con người phê duyệt,
tạo đầu ra có thể kiểm chứng và lưu lại toàn bộ audit trail.
```

Với dự án này:

```text
Chúng tôi xây dựng một AI-native workflow platform.
Mỗi lĩnh vực được đóng gói thành domain pack gồm form, schema, rules, prompts,
mock data và report template.

Core platform xử lý intake, AI extraction, RAG, validation, approval, audit và report generation.
Điều này cho phép cùng một lõi chạy SME, Agriculture/EUDR, Smart Government hoặc Disaster Response
mà không hardcode từng sản phẩm riêng biệt.
```
