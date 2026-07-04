# AI Business Workflow Copilot

`hackathon-boilerplate` là core AI-native chuẩn bị cho AI-Native Challenge VN 2026. Dự án không đi theo hướng chatbot đơn thuần, mà xây một workflow có cấu hình theo domain pack: AI extraction, rule engine, RAG, human-in-the-loop approval và audit log.

## 1. Luồng xử lý chính

```text
Người dùng nhập form / mô tả / mock data
        |
        v
DomainConfig loader đọc domain-packs/
        |
        v
AI extraction theo extraction-schema.json
        |
        v
Rule engine kiểm tra business-rules.json
        |
        v
RAG đối chiếu tài liệu/chính sách đã nạp
        |
        v
Human approval / rejection
        |
        v
Audit log + report/evidence/QR preview
```

## 2. Cấu trúc dự án

```text
hackathon-boilerplate/
  README.md
  docker-compose.yml
  knowledge_base_rules.txt

  backend/
    main.py
    requirements.txt
    .env.example
    Dockerfile
    app/
      api/
        endpoints.py
      core/
        domain_config.py
        graph.py
        llm.py
        rag.py
        rules_engine.py

  frontend/
    package.json
    Dockerfile
    src/
      app/
      modules/

  domain-packs/
    01-healthcare/
    02-education/
    03-disaster-response/
    04-innovation/
    05-sme-productivity/
    06-smart-government/
    07-agriculture-eudr/

  docs/
    ai-native-readiness.md
    codegraph.md
    rag-workflow.md
    data-prep-checklist.md

  demo-assets/
    demo-runbook.md
    pitch-3-min.md
    pitch-5-min.md
    q-and-a.md
    remaining-roadmap.md
```

## 3. Tài liệu kỹ thuật AI-native

Nên đọc các file này trước khi đi thi:

| File | Nội dung |
| --- | --- |
| `docs/ai-native-readiness.md` | Tổng quan mức độ sẵn sàng AI-native |
| `docs/codegraph.md` | Sơ đồ graph, state, node extract/validate/human review |
| `docs/rag-workflow.md` | Luồng nạp tài liệu, embedding, retrieval, RAG reference |
| `docs/data-prep-checklist.md` | Checklist dữ liệu cần chuẩn bị cho 7 chủ đề |

## 4. Nâng cấp cốt lõi (Gần đây)

### Tính năng AI (Tích hợp PyTorch)
Hệ thống áp dụng kiến trúc Hybrid (PyTorch + LLM API) để tối ưu chi phí, tốc độ và giảm hallucination:
- **Domain Classifier**: Sử dụng `sentence-transformers` để tự động phân loại domain (VD: Agricultural, Healthcare) từ nội dung văn bản.
- **Document Parser**: Trích xuất dữ liệu đa định dạng (PDF bằng PyMuPDF, Excel bằng openpyxl) và xử lý hình ảnh qua PyTorch TrOCR fallback.
- **NER Extractor**: Tích hợp `vinai/phobert-base-v2` cho Named Entity Recognition tiếng Việt (trích xuất Tên, Địa điểm, Tổ chức, Tiền tệ, v.v.), chạy trước bước LLM để mớm dữ liệu vào prompt, giúp LLM hoạt động chính xác hơn.

### Cải thiện Frontend UI/UX
- Cấu trúc lại giao diện với **Framer Motion**, bổ sung các animation sống động và hiện đại: 
- Bổ sung `StaggerContainer`, `SpotlightCard`, `MagneticButton`, `AnimatedCounter`, `TextScramble`, và `BreathingDot`.
- Tối ưu hóa các state xử lý lỗi, trạng thái Offline của Backend và màn hình empty/loading state (Dynamic Island status pill).
- Giao diện đáp ứng mượt mà và trực quan hơn trong quá trình Review/Audit log.
## 5. Các domain đã chuẩn bị

| Domain | Ý tưởng demo |
| --- | --- |
| `01-healthcare` | AI Patient Service Copilot |
| `02-education` | AI Learning Path Advisor |
| `03-disaster-response` | AI Disaster Response Coordinator |
| `04-innovation` | AI Innovation Portfolio Copilot |
| `05-sme-productivity` | AI SME Operations Copilot |
| `06-smart-government` | AI Public Service Dossier Assistant |
| `07-agriculture-eudr` | AgriTrace AI: truy xuất nguồn gốc, EUDR evidence pack, QR buyer view |

Mỗi domain pack có các file cấu hình chính:

```text
domain.json
form-template.json
extraction-schema.json
business-rules.json
mock-data.json
prompts.md
demo-script.md
report-template.md
```

## 6. Cấu hình API key

Tạo file `.env` cho backend:

```powershell
cd hackathon-boilerplate/backend
copy .env.example .env
```

Điền key thật trong `backend/.env`:

```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash
GEMINI_EMBEDDING_MODEL=text-embedding-004
PORT=8000
HOST=0.0.0.0
KB_VECTOR_DB_PATH=kb_vector_db.json
```

Lưu ý:

- Không commit `backend/.env`.
- `.env.example` chỉ chứa placeholder.
- Nếu có cả `OPENAI_API_KEY` và `GEMINI_API_KEY`, backend ưu tiên OpenAI. Nếu chỉ có Gemini thì dùng Gemini.
- Model chat và embedding đều lấy từ env, không hardcode trong workflow.

## 7. Chạy backend

```powershell
cd "C:\Users\Admin\OneDrive\Tài liệu\Travel-AI-Assistant\hackathon-boilerplate\backend"
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
python main.py
```

Backend chạy tại:

```text
http://localhost:8000
```

Swagger API:

```text
http://localhost:8000/docs
```

## 8. Chạy frontend

Mở terminal thứ hai:

```powershell
cd "C:\Users\Admin\OneDrive\Tài liệu\Travel-AI-Assistant\hackathon-boilerplate\frontend"
npm install
npm run dev
```

Frontend chạy tại:

```text
http://localhost:3000
```

## 9. Chạy bằng Docker Compose

Từ thư mục `hackathon-boilerplate`:

```powershell
docker compose up --build
```

Sau khi chạy:

- Backend: `http://localhost:8000`
- Frontend: `http://localhost:3000`

Dừng service:

```powershell
docker compose down
```

## 10. API chính

```text
GET  /api/domains
GET  /api/domains/{domain_id}/form-template
GET  /api/domains/{domain_id}/mock-data
GET  /api/domains/{domain_id}/assets
POST /api/intake
POST /api/approve
GET  /api/requests
GET  /api/requests/{case_id}
POST /api/knowledge-base/upload
```

## 11. Nạp tài liệu RAG

Chạy backend, mở Swagger tại:

```text
http://localhost:8000/docs
```

Gọi:

```text
POST /api/knowledge-base/upload
```

Ví dụ:

| Field | Giá trị |
| --- | --- |
| `source_name` | `SME HR Policy Q2/2026` |
| `text` | Nội dung trong `knowledge_base_rules.txt` |

Sau khi nạp, khi tạo case mới, graph sẽ tìm tài liệu liên quan và đưa vào `validation_results.rag_reference`.

## 12. Luồng demo khuyến nghị

Demo chính nên dùng `07-agriculture-eudr`:

1. Mở `http://localhost:3000`.
2. Chọn domain `AgriTrace AI - EUDR Traceability Copilot`.
3. Chọn mock case `Coffee export lot CF-2026-001`.
4. Bấm tạo case bằng AI.
5. Trình bày AI extraction, rule validation, RAG reference, traceability dashboard, evidence pack, QR public view, approval và audit log.

Demo phụ:

- Chuyển sang SME, Healthcare hoặc Smart Government.
- Chứng minh form, schema, rule và prompt thay đổi theo domain pack, còn core workflow giữ nguyên.

## 13. Kiểm tra trước khi demo

Backend compile:

```powershell
cd hackathon-boilerplate/backend
.venv\Scripts\activate
python -m compileall app main.py
```

Kiểm tra đủ 7 domain:

```powershell
python -c "from app.core.domain_config import list_domain_configs; print(len(list_domain_configs()), [d['domainId'] for d in list_domain_configs()])"
```

Frontend:

```powershell
cd ../frontend
npm run lint
npm run build
```

Kết quả mong đợi:

```text
7 ['01-healthcare', '02-education', '03-disaster-response', '04-innovation', '05-sme-productivity', '06-smart-government', '07-agriculture-eudr']
```

## 14. Ghi chú quan trọng

- 7 domain pack đã sẵn sàng để nạp dữ liệu khi đi thi.
- Agriculture/EUDR là vertical chính để pitch.
- Core không hardcode theo từng domain.
- Rule engine đọc từ `business-rules.json`.
- Form frontend đọc từ `form-template.json`.
- AI extraction đọc từ `extraction-schema.json`.
- RAG đọc tài liệu đã nạp qua API upload.
- Người dùng vẫn là người ra quyết định cuối cùng thông qua approval.
