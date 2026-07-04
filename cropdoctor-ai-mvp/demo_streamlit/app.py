import requests
import streamlit as st

API_URL = "http://localhost:8000/api/analyze"

st.set_page_config(page_title="CropDoctor AI Demo", layout="wide")
st.title("🌱 CropDoctor AI — Demo chạy trước")
st.caption("Upload ảnh lá/thân/quả → PyTorch model → DeepSeek agent → khuyến nghị IPM")

crop_type = st.text_input("Loại cây", "tomato")
location = st.text_input("Khu vực", "Vietnam")
file = st.file_uploader("Upload ảnh cây", type=["jpg", "jpeg", "png", "webp"])

if file and st.button("Phân tích"):
    with st.spinner("Đang phân tích..."):
        files = {"file": (file.name, file.getvalue(), file.type)}
        resp = requests.post(
            API_URL,
            params={"crop_type": crop_type, "location": location},
            files=files,
            timeout=120,
        )
        data = resp.json()

    col1, col2 = st.columns([1, 1])
    with col1:
        st.image(file, caption="Ảnh đầu vào", use_container_width=True)
        st.subheader("Kết quả model")
        st.json(data.get("top_predictions", []))

    with col2:
        st.subheader("Chẩn đoán sơ bộ")
        st.metric("Diagnosis", data.get("diagnosis", "N/A"))
        st.metric("Confidence", data.get("confidence", 0))
        st.metric("Severity", data.get("severity", "N/A"))

    st.subheader("Giải thích")
    for item in data.get("reasoning", []):
        st.write("-", item)

    st.subheader("Khuyến nghị xử lý")
    for item in data.get("recommended_actions", []):
        st.write("-", item)

    st.subheader("Câu hỏi cần hỏi thêm")
    for item in data.get("follow_up_questions", []):
        st.write("-", item)

    st.subheader("Nhật ký Agent")
    st.json(data.get("agent_logs", []))
