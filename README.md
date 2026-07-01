# AI Business Workflow Copilot

Đây là dự án nền tảng quản lý luồng nghiệp vụ kinh doanh tích hợp AI (AI-native workflow) có khả năng tuỳ biến theo từng cấu hình của khách hàng (Customer-configurable).

## 🚀 Các Thay Đổi & Nâng Cấp Gần Đây
Quá trình nâng cấp hệ thống đã giải quyết những điểm nghẽn lớn, hoàn thiện luồng từ Backend đến UI:

*   **Hoàn thiện Core RAG Modules:** Xây dựng toàn bộ kiến trúc lõi cho hệ thống RAG (Retrieval-Augmented Generation) bao gồm `models.py`, `gemini_embedding.py`, `gemini_llm.py`, `chroma_store.py`, `core_retriever.py`, và Domain Agent đặc thù (`agriculture/agent.py`).
*   **Xử lý triệt để lỗi mất kết nối API (404 Not Found):** Khắc phục lỗi backend (FastAPI) bỏ qua các legacy API routes (như `/api/domains`, `/api/requests`). Nguyên nhân do thiếu thư viện `langchain_community` trong Virtual Environment đã được phát hiện và cài đặt thành công, khôi phục toàn bộ giao tiếp Frontend - Backend.
*   **Tính năng Upload Tài liệu đa định dạng cho RAG:** Cập nhật Frontend (`RagUploadPanel`) bổ sung tính năng chọn và tải lên các file tài liệu (Word, Excel, PDF), đồng thời cấu hình `useWorkflowWorkspace` gửi payload dưới dạng `FormData` để backend có thể tiếp nhận qua endpoint `/knowledge-base/upload`.
*   **Sửa lỗi Hydration Mismatch của Next.js:** Khắc phục lỗi bất đồng bộ state giữa quá trình Server-Side Rendering (SSR) và Client Hydration tại tính năng Đổi màu nền Sáng/Tối (`ThemeProvider.tsx`), giúp giao diện khởi chạy mượt mà và xóa bỏ hoàn toàn lỗi Console.

## 🧠 Chức năng của RAG trong Dự án
Hệ thống **RAG (Retrieval-Augmented Generation)** là trung tâm điều phối trí tuệ của dự án, có tác dụng "dạy" cho AI biết được luật chơi riêng của từng công ty:

1.  **Quản lý Tri thức Phân mảnh (Domain-isolated Knowledge Base):**
    RAG cho phép khách hàng đưa các bộ tài liệu vận hành thực tế (SOPs, Checklist, Chính sách nội bộ, Hợp đồng mẫu) bằng các định dạng phổ biến (Word, Excel, PDF) vào hệ thống. Các tài liệu này được băm nhỏ (chunking), mã hoá (embedding thông qua AI) và lưu trữ tách biệt theo từng Domain.
2.  **Truy xuất Ngữ cảnh Thông minh (Contextual Retrieval):**
    Khi một hồ sơ nghiệp vụ (Case/Request) được nộp vào, hệ thống không chỉ dùng AI để phân tích suông, mà RAG sẽ làm nhiệm vụ quét lại toàn bộ kho tri thức của khách hàng để "rút trích" ra những quy định, luật lệ liên quan sát nhất với hồ sơ đó.
3.  **Loại bỏ Ảo giác AI (Zero Hallucination):**
    RAG ép buộc LLM (Mô hình ngôn ngữ) phải đọc và đánh giá hồ sơ dựa trên chính xác những tài liệu mà khách hàng đã upload. Nếu hồ sơ vi phạm một checklist được quy định trong file Excel khách hàng đưa lên, AI sẽ báo lỗi dựa vào đúng quy định đó, thay vì tự bịa ra lý do.
4.  **Khả năng Cập nhật Thời gian thực:**
    Doanh nghiệp có thể thay đổi quy trình, cập nhật luật mới chỉ bằng một thao tác upload file mới lên mục RAG. AI sẽ lập tức tuân theo bộ luật mới trong các hồ sơ tiếp theo mà không cần phải can thiệp vào code hay tốn tiền train lại mô hình (Fine-tuning).
