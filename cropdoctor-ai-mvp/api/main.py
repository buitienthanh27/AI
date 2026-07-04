import io
import uuid
from pathlib import Path
from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image

from app.config import VISION_MODEL_ID, DEEPSEEK_MODEL, DEMO_MODE
from app.services.image_quality_service import check_image_quality
from app.services.vision_service import predict_disease
from app.services.reasoning_service import reason_about_case
from app.services.logging_service import append_log, read_recent_logs

app = FastAPI(title="CropDoctor AI MVP", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = Path(__file__).resolve().parent / "app" / "storage" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@app.get("/health")
def health():
    return {"status": "ok", "service": "cropdoctor-ai-api"}


@app.get("/api/model/report")
def model_report():
    return {
        "model_name": VISION_MODEL_ID,
        "framework": "PyTorch + HuggingFace Transformers",
        "task": "Plant disease image classification",
        "classes": 38,
        "status": "pretrained_baseline",
        "metrics_note": (
            "MVP dùng pretrained model. Phase 2 sẽ fine-tune và "
            "tự log accuracy, F1, confusion matrix."
        ),
        "deepseek_model": DEEPSEEK_MODEL,
        "endpoints": [
            "POST /api/analyze",
            "GET /api/agent/logs",
            "GET /api/model/report",
        ],
    }


@app.get("/api/agent/logs")
def agent_logs(limit: int = 20):
    return {"items": read_recent_logs(limit)}


@app.get("/api/demo-case")
def demo_case():
    return {
        "request_id": "demo-001",
        "image_quality": {
            "score": 0.91,
            "status": "good",
            "message": "Ảnh đạt yêu cầu.",
        },
        "top_predictions": [
            {"label": "Tomato___Early_blight", "confidence": 0.82},
            {"label": "Tomato___Late_blight", "confidence": 0.11},
            {"label": "Tomato___healthy", "confidence": 0.07},
        ],
        "diagnosis": "Nghi bệnh cháy lá sớm trên cà chua",
        "confidence": 0.82,
        "severity": "medium",
        "reasoning": ["Triệu chứng hình ảnh phù hợp với nhóm bệnh đốm/cháy lá."],
        "recommended_actions": ["Theo dõi thêm 24–48 giờ.", "Giữ vườn thông thoáng."],
        "follow_up_questions": ["Bệnh xuất hiện sau mưa không?"],
        "safety_notes": ["Không tự ý pha trộn thuốc BVTV."],
        "agent_logs": [
            {"agent": "VisionAgent", "status": "done", "message": "Demo prediction loaded.", "metadata": {}}
        ],
        "model_info": {"vision_model": "demo-fallback", "llm_model": DEEPSEEK_MODEL},
    }


@app.post("/api/analyze")
async def analyze(file: UploadFile = File(...), crop_type: str = "unknown", location: str = "Vietnam"):
    request_id = str(uuid.uuid4())
    raw = await file.read()
    image = Image.open(io.BytesIO(raw)).convert("RGB")

    save_path = UPLOAD_DIR / f"{request_id}_{file.filename}"
    image.save(save_path)

    agent_logs = []

    image_quality = check_image_quality(image)
    agent_logs.append({
        "agent": "ImageQualityAgent",
        "status": "done",
        "message": image_quality["message"],
        "metadata": image_quality,
    })

    top_predictions = predict_disease(image, top_k=3)
    agent_logs.append({
        "agent": "VisionAgent",
        "status": "done",
        "message": f"Top prediction: {top_predictions[0]['label']} ({top_predictions[0]['confidence']})",
        "metadata": {"top_predictions": top_predictions, "model": VISION_MODEL_ID},
    })

    reasoning_payload = {
        "crop_type": crop_type,
        "location": location,
        "image_quality": image_quality,
        "top_predictions": top_predictions,
        "context": {
            "weather": "unknown_in_mvp",
            "farmer_notes": "not_provided",
        },
    }

    reasoning = reason_about_case(reasoning_payload)
    agent_logs.append({
        "agent": "ReasoningAgent",
        "status": "done",
        "message": "Đã tổng hợp kết quả vision + ngữ cảnh thành chẩn đoán sơ bộ.",
        "metadata": {"diagnosis": reasoning.get("diagnosis"), "severity": reasoning.get("severity")},
    })

    agent_logs.append({
        "agent": "SafetyIPMAgent",
        "status": "done",
        "message": "Đã lọc khuyến nghị theo nguyên tắc an toàn/IPM, không bịa tên thuốc cụ thể.",
        "metadata": {"safety_notes": reasoning.get("safety_notes", [])},
    })

    agent_logs.append({
        "agent": "FollowUpAgent",
        "status": "done",
        "message": "Đã sinh câu hỏi tiếp theo để xác nhận triệu chứng.",
        "metadata": {"questions": reasoning.get("follow_up_questions", [])},
    })

    append_log(request_id, agent_logs)

    return {
        "request_id": request_id,
        "image_quality": image_quality,
        "top_predictions": top_predictions,
        "diagnosis": reasoning.get("diagnosis", top_predictions[0]["label"]),
        "confidence": reasoning.get("confidence", top_predictions[0]["confidence"]),
        "severity": reasoning.get("severity", "medium"),
        "reasoning": reasoning.get("reasoning", []),
        "recommended_actions": reasoning.get("recommended_actions", []),
        "follow_up_questions": reasoning.get("follow_up_questions", []),
        "safety_notes": reasoning.get("safety_notes", []),
        "agent_logs": agent_logs,
        "model_info": {
            "vision_model": VISION_MODEL_ID,
            "llm_model": DEEPSEEK_MODEL,
            "framework": "PyTorch + FastAPI",
        },
    }
