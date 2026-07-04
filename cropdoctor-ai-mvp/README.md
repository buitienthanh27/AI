# CropDoctor AI — MVP

## Chạy trong 2–4 giờ

### 1. Tạo venv + cài dependencies

```powershell
cd d:\AI\cropdoctor-ai-mvp\api
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

```bash
pip install -r requirements.txt
```

Nếu `torch` lỗi trên Windows (river CPU-only):

```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt --no-deps
```

### 2. Cấu hình `.env`

```powershell
Copy-Item .env.example .env
```

Thêm `DEEPSEEK_API_KEY=sk-...` vào `api/.env`.

### 3. Chạy backend

```bash
cd d:\AI\cropdoctor-ai-mvp\api
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Test manh

```bash
curl http://localhost:8000/health
curl http://localhost:8000/api/model/report
```

### 5. Upload ảnh

```powershell
curl.exe -X POST "http://localhost:8000/api/analyze?crop_type=tomato&location=Vietnam" -F "file=@LEAF.JPG"
```

### 6. Chạy Streamlit (option B)

```bash
cd d:\AI\cropdoctor-ai-mvp\demo_streamlit
pip install -r requirements.txt
streamlit run app.py
```

## API Contract

| Method | Path | Mô tả |
|--------|------|-------|
| GET | `/health` | Health check |
| GET | `/api/model/report` | Thông tin model đang dùng |
| GET | `/api/agent/logs` | Nhật ký các agent gần nhất |
| GET | `/api/demo-case` | Demo case (không cần upload) |
| POST | `/api/analyze` | Upload ảnh → phân tích bệnh |

## Luồng Agent

1. **ImageQualityAgent** — kiểm tra mờ/sáng/tối/resolution
2. **VisionAgent** — ResNet-50 dự đoán top-3 bệnh
3. **ReasoningAgent** — DeepSeek tổng hợp ngữ cảnh
4. **SafetyIPMAgent** — lọc khuyến nghị theo IPM
5. **FollowUpAgent** — sinh câu hỏi tiếp theo
