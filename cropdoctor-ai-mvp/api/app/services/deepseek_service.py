import json
from openai import OpenAI
from app.config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_MODEL

client = OpenAI(api_key=DEEPSEEK_API_KEY, base_url=DEEPSEEK_BASE_URL)


def ask_deepseek_json(system_prompt: str, user_payload: dict):
    fallback = {
        "diagnosis": user_payload.get("top_predictions", [{}])[0].get("label", "Unknown"),
        "confidence": user_payload.get("top_predictions", [{}])[0].get("confidence", 0.5),
        "severity": "medium",
        "reasoning": [
            "Dựa trên nhãn dự đoán cao nhất từ model thị giác.",
            "Cần hỏi thêm triệu chứng để xác nhận do ảnh đơn lẻ có thể gây nhầm lẫn.",
            "Ưu tiên biện pháp IPM và theo dõi trước khi dùng thuốc.",
        ],
        "recommended_actions": [
            "Cách ly hoặc đánh dấu cây nghi bệnh để theo dõi.",
            "Cắt bỏ lá bị bệnh nặng nếu vùng bệnh nhỏ và dụng cụ được khử khuẩn.",
            "Giữ ruộng/vườn thông thoáng, tránh tưới lên lá vào chiều tối.",
            "Nếu bệnh lan nhanh, liên hệ cán bộ kỹ thuật hoặc chuyên gia BVTV địa phương.",
        ],
        "follow_up_questions": [
            "Triệu chứng xuất hiện bao lâu rồi?",
            "Bệnh có lan nhanh sau mưa hoặc sau khi tưới không?",
            "Lá già hay lá non bị trước?",
            "Gần đây có phun thuốc hoặc bón phân gì không?",
        ],
        "safety_notes": [
            "Không tự ý pha trộn thuốc bảo vệ thực vật.",
            "Nếu dùng thuốc, phải tuân thủ nhãn, đồ bảo hộ và thời gian cách ly.",
            "Kết quả AI chỉ là tham khảo, không thay thế chuyên gia nông nghiệp.",
        ],
    }

    if not DEEPSEEK_API_KEY:
        return fallback

    try:
        resp = client.chat.completions.create(
            model=DEEPSEEK_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": json.dumps(user_payload, ensure_ascii=False)},
            ],
            response_format={"type": "json_object"},
            temperature=0.2,
            stream=False,
            max_tokens=8000,
        )
        content = resp.choices[0].message.content
        return json.loads(content)
    except Exception as e:
        print(f"[DeepSeek] API call failed, using fallback: {e}")
        return fallback
