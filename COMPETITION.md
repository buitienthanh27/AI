# CropDoctor AI — Competition Submission

## Tổng quan giải pháp

CropDoctor AI là hệ thống chẩn đoán bệnh cây trồng dựa trên đa tác nhân (multi-signal decision fusion), sử dụng kiến trúc **6 lớp xác thực bổ sung** để tăng độ chính xác và độ tin cậy của chẩn đoán.

## Kiến trúc 6 lớp (Multi-Signal Decision Fusion)

```
┌─────────────────────────────────────────────────────────────────┐
│                    CropDoctor AI Pipeline                        │
├─────┬───────────────────────────────────────────────────────────┤
│  1  │  Image Quality Agent (OpenCV)                              │
│     │  Kiểm tra: độ mờ, độ sáng, độ phân giải                   │
├─────┼───────────────────────────────────────────────────────────┤
│  2  │  Vision Agent (PyTorch + ResNet-50)                        │
│     │  Phân loại 38 loại bệnh cây trồng                         │
├─────┼───────────────────────────────────────────────────────────┤
│  3  │  RAG Knowledge Agent (HyDE + ChromaDB + CrossEncoder)      │
│     │  Truy xuất tri thức nông nghiệp/IPM                        │
├─────┼───────────────────────────────────────────────────────────┤
│  4  │  LLM Reasoning Agent (DeepSeek V4)                         │
│     │  Tổng hợp đa tín hiệu → chẩn đoán + khuyến nghị           │
├─────┼───────────────────────────────────────────────────────────┤
│  5  │  Validation Engine (BusinessValidationPlatform)            │
│     │  Kiểm tra ràng buộc, scoring, risk flags                   │
├─────┼───────────────────────────────────────────────────────────┤
│  6  │  Observability (TelemetryDB + AuditLogger)                 │
│     │  Ghi nhận trace, span, latency, cost                       │
└─────┴───────────────────────────────────────────────────────────┘
```

## Công nghệ sử dụng

| Layer | Công nghệ | Mô tả |
|-------|-----------|-------|
| Backend | FastAPI + Python | REST API, async pipeline |
| Vision | PyTorch + Transformers | ResNet-50 pretrained (38 classes) |
| RAG | ChromaDB + Gemini Embeddings + HyDE | Knowledge retrieval + reranking |
| LLM | DeepSeek V4 (OpenAI-compatible) | JSON-structured reasoning |
| Validation | BusinessValidationPlatform | Rule-based + AI scoring |
| Observability | SQLite TelemetryDB | Trace + span logging |
| Frontend | Next.js 16 + Tailwind + Framer Motion | Dark theme, glass surfaces |
| Design | Custom design system | Spotlight cards, stagger animations |

## Điểm mạnh nổi bật

### 1. Đa tín hiệu (Multi-Signal Fusion)
- Mỗi lớp hoạt động độc lập, kết quả được tổng hợp tự nhiên
- Fallback gracefully: nếu tầng RAG lỗi → vẫn chẩn đoán từ Vision + LLM

### 2. Knowledge-Grounded Reasoning
- HyDE (Hypothetical Document Embeddings) rewrite query trước khi search
- CrossEncoder reranker (ms-marco-MiniLM) tăng precision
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
- Token usage + cost tracking (Gemini pricing)

## API Endpoints

```
GET  /api/v1/cropdoctor/health      # Health check
GET  /api/v1/cropdoctor/demo        # Demo response (no model loading)
POST /api/v1/cropdoctor/analyze     # Full 6-layer analysis
GET  /api/v1/cropdoctor/model-report # Model metadata
```

## Performance

- `/health`: < 10ms
- `/demo`: < 50ms (hardcoded)
- `/analyze`: ~2-5s (Vision model load ~1s, LLM ~1-2s, RAG ~0.5s)
- ChromaDB seeding: one-time on first run (~2s for 20 docs)

## Roadmap

- [ ] Fine-tune Vision model trên dataset bệnh cây trồng VN
- [ ] Mở rộng knowledge base (50+ documents)
- [ ] Thêm support realtime weather API
- [ ] Export chẩn đoán ra PDF/QR
- [ ] Mobile app (React Native)

---

*Built for the CropDoctor AI Competition · 2025*
