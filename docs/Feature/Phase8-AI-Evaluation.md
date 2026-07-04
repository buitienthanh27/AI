# Phase 8: AI Evaluation & A/B Testing Framework

## Tổng quan (Overview)
Phase 8 thiết lập hệ thống Đo lường & Đánh giá (AI Evaluation) toàn diện, đảm bảo chất lượng phản hồi của hệ thống AI-Native. Nền tảng không chỉ dừng lại ở ứng dụng RAG cơ bản mà còn trang bị công cụ để tự động chấm điểm, so sánh hiệu năng các phiên bản Prompt (A/B Testing), và chạy kiểm thử tự động (Continuous Evaluation).

## 1. Kiến trúc Kỹ thuật (Technical Architecture)

Hệ thống được thiết kế theo các mẫu (patterns) hiện đại, tích hợp sâu với kiến trúc Domain Pack của Phase 7:

*   **Metrics Storage (SQLite):** 
    - Bảng `evaluations` lưu trữ toàn bộ lịch sử chấm điểm, bao gồm `session_id`, `domain`, `prompt_version`, `query`, `faithfulness_score`, `relevance_score` và `latency`. 
    - Việc sử dụng cơ sở dữ liệu quan hệ (thay vì text log) hỗ trợ query OLAP (GROUP BY) hiệu quả, sẵn sàng tích hợp với các hệ thống BI Dashboard (Superset, Metabase).
    
*   **Dynamic LLM-as-a-judge:** 
    - Class `LLMJudgeEvaluator` không dùng prompt cứng mà sử dụng `CapabilityRegistry` để tự động đọc nội dung file prompt (`faithfulness.md`, `relevance.md`) từ các thư mục của Business Capability Pack (VD: `domain_packs/agriculture/prompts/evaluator/`). 
    - Hỗ trợ Multi-tenant, Multi-domain: Ngành Y tế (Healthcare) có thể thiết lập prompt khắt khe, trong khi ngành Sáng tạo (Innovation) có thể linh hoạt hơn.

*   **A/B Testing API:** 
    - Endpoint `GET /api/evaluation/metrics` tại `evaluation_endpoints.py` tự động truy vấn SQLite, nhóm theo `domain` và `prompt_version`, tính điểm trung bình (AVG) theo thời gian thực.
    - Giúp so sánh hiệu quả giữa phiên bản Prompt cũ (v1) và Prompt mới (v2).

*   **Continuous Evaluation (CI/CD):** 
    - Sử dụng bộ dữ liệu chuẩn (Golden Dataset - `golden_dataset.json`).
    - Cung cấp script tự động hóa `run_evaluations.py` dùng để ép Agent phải trả lời các câu hỏi chuẩn mực, sau đó kích hoạt LLM-as-a-judge chấm điểm hàng loạt.

## 2. Giá trị Doanh nghiệp (Business Value)

Kiến trúc AI Evaluation đem lại các lợi ích cốt lõi sau cho vận hành và kinh doanh:

1.  **Đo lường được ROI (Return on Investment):**
    Ban lãnh đạo có thể thấy rõ định lượng (điểm 0-10) về chất lượng của Trợ lý ảo tăng bao nhiêu phần trăm sau mỗi đợt nâng cấp (release) thay vì chỉ đánh giá theo cảm tính.

2.  **Kiểm soát Rủi ro Ảo giác (Hallucination Control):**
    Bằng cách theo dõi sát sao điểm `Faithfulness`, các doanh nghiệp đặc biệt trong những mảng nhạy cảm (như Y tế, Pháp lý, Kế toán) có thể kiểm soát và cảnh báo sớm tình trạng AI bịa đặt câu trả lời.

3.  **Tăng tốc chu kỳ phát triển (CI/CD Automation):**
    Việc tích hợp `run_evaluations.py` vào các luồng pipeline (GitHub Actions/GitLab CI) cung cấp lưới an toàn (safety net). Đội ngũ Prompt Engineer và AI Engineer tự tin chỉnh sửa RAG/Prompt, vì mọi sự sụt giảm chất lượng trên Golden Dataset sẽ làm failed pipeline, ngăn chặn lỗi được deploy lên môi trường Production.

## 3. Các File liên quan (Key Files)
- `backend/memory/database.py`: Định nghĩa cấu trúc bảng `evaluations`.
- `backend/rag/evaluation/llm_judge.py`: Chứa class `LLMJudgeEvaluator`.
- `backend/app/api/evaluation_endpoints.py`: Endpoint `GET /api/evaluation/metrics`.
- `backend/rag/evaluation/golden_dataset.json`: Tập dữ liệu chuẩn để kiểm thử.
- `backend/run_evaluations.py`: Script chạy đánh giá tự động (CI/CD).
- `backend/domain_packs/*/prompts/evaluator/`: Chứa các file `faithfulness.md` và `relevance.md` phân rã theo Domain.
