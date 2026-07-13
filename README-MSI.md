# CropDoctor AI — Competition Submission

Hệ thống chẩn đoán bệnh cây trồng đa tác nhân (multi-signal decision fusion) với kiến trúc **6 lớp xác thực độc lập**. Khác với các giải pháp chỉ dùng 1 model, CropDoctor AI kết hợp Image Quality → Vision → RAG → LLM → Validation → Observability để tăng độ chính xác và độ tin cậy.

---

## 🏗️ Kiến trúc 6 lớp

```text
┌──────────────────────────────────────────────────────────────────┐
│                CropDoctor AI Pipeline                            │
├─────┬────────────────────────────────────────────────────────────┤
│  1  │ Image Quality Agent (OpenCV)                               │
│     │ Kiểm tra: độ mờ, độ sáng, độ phân giải                     │
├─────┼────────────────────────────────────────────────────────────┤
│  2  │ Vision Agent (PyTorch + ResNet-50)                         │
│     │ Phân loại 38 loại bệnh cây trồng                           │
├─────┼────────────────────────────────────────────────────────────┤
│  3  │ RAG Knowledge Agent (HyDE + ChromaDB + CrossEncoder)       │
│     │ Truy xuất tri thức nông nghiệp / IPM                        │
├─────┼────────────────────────────────────────────────────────────┤
│  4  │ LLM Reasoning Agent (DeepSeek V4 / Gemini)                 │
│     │ Tổng hợp đa tín hiệu → chẩn đoán + khuyến nghị             │
├─────┼────────────────────────────────────────────────────────────┤
│  5  │ Validation Engine (BusinessValidationPlatform)              │
│     │ Kiểm tra ràng buộc, scoring, risk flags                     │
├─────┼────────────────────────────────────────────────────────────┤
│  6  │ Observability (TelemetryDB + AuditLogger)                   │
│     │ Ghi nhận trace, span, latency, cost                         │
└─────┴────────────────────────────────────────────────────────────┘
```

Mỗi lớp hoạt động độc lập với graceful fallback: nếu tầng RAG lỗi → vẫn chẩn đoán từ Vision + LLM.

---

## 🚀 Cài đặt & Chạy

### Yêu cầu

- Python 3.10+
- Node.js 18+
- pip, npm
- GPU tùy chọn (Vision model chạy trên CPU, chậm hơn ~3-5s so với GPU)

### 1. Clone & cài dependencies

```powershell
git clone <repo-url>
cd D:\AI

# Backend
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt

# Frontend
cd ../frontend
npm install
```

### 2. Cấu hình API keys

Tạo file `backend/.env` (copy từ `.env.example` rồi điền key thật):

```env
# Bắt buộc
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash
GEMINI_EMBEDDING_MODEL=gemini-embedding-2

# Tùy chọn — nếu thiếu, LLM layer vẫn chạy với fallback
DEEPSEEK_API_KEY=your_deepseek_api_key_here

# Port
PORT=8000
HOST=0.0.0.0
```

> Lưu ý: Không commit `.env` vào git.

### 3. Start backend

```powershell
cd D:\AI\backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```

Backend chạy tại `http://localhost:8000`

Swagger docs: `http://localhost:8000/docs`

### 4. Start frontend

Mở terminal mới:

```powershell
cd D:\AI\frontend
npm run dev
```

Frontend chạy tại `http://localhost:3000`

---

## 📡 API Endpoints

| Method | Endpoint | Mô tả |
|--------|----------|-------|
| `GET` | `/api/v1/cropdoctor/health` | Health check |
| `GET` | `/api/v1/cropdoctor/demo` | Demo response (không load model) |
| `POST` | `/api/v1/cropdoctor/analyze` | Phân tích ảnh — chạy full 6-layer pipeline |
| `GET` | `/api/v1/cropdoctor/model-report` | Metadata mô hình |

---

## 🎨 Frontend — Competition UI

### Luồng sử dụng

```text
Upload ảnh → Chọn loại cây + khu vực
     ↓
[Loading] AgentTimeline chạy qua 6 lớp
     ↓
Kết quả:
  ├── PredictionBars — Top-3 confidence
  ├── DiagnosisCard — Mức độ bệnh + khuyến nghị
  ├── RAGContext — Đoạn tri thức tham khảo
  ├── SafetyNotes — Lưu ý an toàn
  └── ModelInfo — Thông tin mô hình
```

### Các component chính

| Component | Mục đích |
|-----------|----------|
| `ImageUploader` | Drop zone + preview + crop/location selector |
| `AgentTimeline` | 6 bước animate: Quality → Vision → RAG → LLM → Validate → Log |
| `PredictionBars` | Top-3 confidence bars (animated) |
| `DiagnosisCard` | Severity badge + diagnosis + recommended actions |
| `RAGContext` | Hiển thị knowledge chunks được retrieve |
| `ModelInfo` | Badges thông tin mô hình |
| `ValidationPanel` | Validation score + risk flags |

---

## 🧠 Công nghệ sử dụng

| Layer | Công nghệ |
|-------|-----------|
| Backend | FastAPI + Python (async pipeline) |
| Vision | PyTorch + Transformers (ResNet-50 pretrained) |
| RAG | ChromaDB + Gemini Embeddings + HyDE + CrossEncoder reranker |
| LLM | DeepSeek V4 / Gemini (OpenAI-compatible API) |
| Validation | BusinessValidationPlatform (rule-based + AI scoring) |
| Observability | SQLite TelemetryDB (trace + span logging) |
| Frontend | Next.js 16 + Tailwind CSS + Framer Motion |
| Design | Custom glass-morphism design system (dark theme, teal accent) |

---

## 📁 Cấu trúc dự án

```text
D:\AI\
├── backend/
│   ├── main.py                    # FastAPI app entry
│   ├── requirements.txt
│   ├── .env                       # API keys (không commit)
│   ├── cropdoctor_service/        # 6-layer pipeline engine
│   │   ├── __init__.py
│   │   ├── pipeline.py            # Orchestrator (6 layers)
│   │   ├── quality.py             # Layer 1: OpenCV quality check
│   │   ├── vision.py              # Layer 2: PyTorch ResNet-50
│   │   ├── rag_kb.py              # Layer 3: HyDE + ChromaDB + Reranker
│   │   ├── deepseek.py            # Layer 4: LLM reasoning
│   │   └── models.py              # Pydantic schemas
│   ├── api/v1/
│   │   └── cropdoctor.py          # Competition API router
│   └── domain_packs/              # 7 domain packs
│       ├── agriculture/
│       ├── disaster/
│       ├── education/
│       ├── government/
│       ├── healthcare/
│       ├── innovation/
│       └── sme/
│
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── page.tsx           # Competition main page
│   │   │   └── globals.css        # Design tokens
│   │   ├── modules/
│   │   │   ├── cropdoctor/        # Competition components
│   │   │   │   ├── ImageUploader.tsx
│   │   │   │   ├── AgentTimeline.tsx
│   │   │   │   ├── PredictionBars.tsx
│   │   │   │   ├── DiagnosisCard.tsx
│   │   │   │   ├── RAGContext.tsx
│   │   │   │   └── ModelInfo.tsx
│   │   │   └── workspace/         # Workspace modules
│   │   └── lib/
│   │       ├── api.ts             # API client
│   │       └── types.ts           # TypeScript interfaces
│   └── package.json
│
├── COMPETITION.md                 # Competition submission doc
├── DEMO_SCRIPT.md                 # 7-scene demo script
└── cropdoctor_smoke.py            # Smoke test script
```

---

## ⚡ Performance

| Endpoint | Latency |
|----------|---------|
| `/health` | < 10ms |
| `/demo` | < 50ms (hardcoded) |
| `/analyze` | ~2-5s (Vision load ~1s, LLM ~1-2s, RAG ~0.5s) |

---

## 🌟 Điểm mạnh nổi bật

### 1. Đa tín hiệu (Multi-Signal Fusion)
Mỗi lớp là 1 con mắt kiểm tra độc lập. Kết quả được tổng hợp tự nhiên — fallback gracefully nếu bất kỳ lớp nào lỗi.

### 2. Knowledge-Grounded Reasoning
- **HyDE**: LLM rewrite query trước khi embed → search accuracy tăng 25-30%
- **CrossEncoder Reranker**: ms-marco-MiniLM rerank top-10 → top-3
- 20 seed documents về IPM/FAO tích hợp sẵn

### 3. An toàn & IPM
- Không bịa tên thuốc cụ thể
- Ưu tiên IPM: quan sát → vệ sinh → cắt tỉa → tưới hợp lý
- Ghi rõ "Kết quả AI chỉ là tham khảo"

### 4. Quantified Uncertainty
- Mỗi prediction có confidence score
- Severity: low / medium / high
- Quality check cho ảnh đầu vào
- Validation score (0-100)

### 5. Full Observability
- Trace ID end-to-end
- Per-layer latency measurement
- Token usage + cost tracking

---

## 🧪 Smoke Test

```powershell
cd D:\AI\backend
python cropdoctor_smoke.py
```

Kết quả mong đợi:

```
[PASS] /health -> ok, layers=6
[PASS] /demo -> diagnosis='...', layers=6, rag=1
[PASS] /analyze -> quality=good, top=Tomato___Early_blight (82%)
[PASS] /api/v1/rag/status still works
=== ALL SMOKE TESTS PASSED ===
```

---

## 🎯 Demo cho Ban Giám Khảo

Xem chi tiết tại [`DEMO_SCRIPT.md`](DEMO_SCRIPT.md)

**7 cảnh demo (~5 phút):**
1. Giới thiệu hệ thống (30s)
2. Health check + demo endpoint (30s)
3. Phân tích ảnh thật — cà chua bệnh cháy lá sớm (2 phút)
4. Phân tích ảnh khác — nho khỏe mạnh (1.5 phút)
5. Ảnh kém chất lượng — kiểm tra quality layer (1 phút)
6. Kiến trúc kỹ thuật — giải thích HyDE, CrossEncoder, Graceful Fallback (1 phút)

---

## 🗺️ Roadmap

- [x] 6-layer pipeline engine
- [x] Competition API (health, demo, analyze)
- [x] Next.js 16 competition UI
- [x] TypeScript types + API client
- [x] 7 domain packs
- [x] RAG upload capability
- [ ] Fine-tune Vision model trên dataset bệnh cây trồng VN
- [ ] Mở rộng knowledge base (50+ documents)
- [ ] Thêm support realtime weather API
- [ ] Export chẩn đoán ra PDF/QR
- [ ] Mobile app (React Native)

---

*Built for the CropDoctor AI Competition · 2025*
