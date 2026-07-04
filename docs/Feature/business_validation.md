# Business Validation Platform (Phase 3)

Nền tảng kiểm tra quy tắc nghiệp vụ (Business Validation Platform) được xây dựng theo chuẩn AI-Native, hướng tới việc thay thế các if-else engine truyền thống. Platform này tập trung vào tính mềm dẻo, dễ dàng tích hợp các tính năng AI, Tool, và có khả năng chạy song song mượt mà.

## Các tính năng chính (Features)

1. **Domain Objects thay cho Dictionaries**
   Sử dụng Pydantic models (như `Rule`, `ValidationResult`, `ValidationReport`, `RiskFlag`) để giữ cho toàn bộ cấu trúc dữ liệu type-safe, có validattion rõ ràng ở lớp ngoài cùng. Báo cáo (`ValidationReport`) trả về được quy chuẩn hóa cho mọi loại Evaluator.

2. **Registry Pattern**
   Toàn bộ logic mapping (Tool nào xử lý, Evaluator nào chạy, Prompt nào được gọi) đều thông qua Registries:
   - `EvaluatorRegistry`: Quản lý các loại Evaluator (`static`, `tool`, `ai`).
   - `ToolRegistry`: Nơi đăng ký các công cụ chuyên biệt (như `AnomalyTool`, `OCRTool`, `GeospatialTool`).
   - `PromptRegistry`: Module nạp prompt động từ các Domain Packs.

3. **External Prompts qua Domain Packs**
   Tách biệt các câu prompt ra khỏi source code. Prompt được coi như một phần của cấu hình Domain, ví dụ:
   `domain_packs/agriculture/prompts/validation/eudr.md`.

4. **Kiến trúc Parallel/Async**
   Core Engine (với `ValidationPlanner`) chuẩn bị sẵn các tasks theo danh sách rule, và kích hoạt `asyncio.gather()` để chạy đồng thời nhiều luật (cả API LLM và Tool). Thời gian chạy sẽ tối ưu đáng kể.

5. **Phân rã Evaluator**
   - **Static Evaluator**: Xử lý các phép toán cơ bản.
   - **Tool Evaluator**: Chạy logic Python phức tạp (ví dụ: PyTorch Anomaly Autoencoder).
   - **AI Evaluator (LLM-as-a-judge)**: Đưa data và rule cho AI xử lý, trả về JSON qua Structured Output.

## Kiến Trúc (Architecture)

```mermaid
graph TD
    Engine[Validation Engine] --> Planner[Planner]
    Planner --> PQ[Priority Queue / Async Tasks]
    PQ --> SE[Static Evaluator]
    PQ --> AE[AI Evaluator]
    PQ --> TE[Tool Evaluator]
    
    SE --> RuleSet[Rule Set Configs]
    AE --> PromptSet[Prompt Registry]
    TE --> ToolReg[Tool Registry]
    
    SE --> Merge
    AE --> Merge
    TE --> Merge
    Merge --> Report[Validation Report]
```

## Các Module Chính

- `validation/models.py`: Nơi định nghĩa Pydantic Models.
- `validation/registry.py`: Đăng ký class bằng Decorator pattern.
- `validation/engine.py`: Vận hành chính.
- `validation/evaluators/`: Các loại đánh giá.
- `validation/tools/`: Kho công cụ (anomaly, geospatial, ocr, v.v.).
