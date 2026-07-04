# Phase 6: Domain Knowledge Layer & Evidence Verification

## Tổng quan
Module Phase 6 xây dựng **Tầng Tri thức Chuyên ngành (Domain Knowledge Layer)** cho hệ thống AI Nông nghiệp. Mục tiêu là giúp Agent không chỉ đọc và hiểu text thông thường (như Phase 1 & 2) mà còn có khả năng:
1. **Liên kết thực thể**: Xây dựng Knowledge Graph liên kết các đối tượng trong chuỗi cung ứng (Farm -> Lot -> Shipment).
2. **Xác minh logic**: Đối chiếu dữ liệu bằng chứng và kiểm tra tính liên tục của chuỗi cung ứng bằng Hard Logic (chính xác 100%) kết hợp Entity Extraction từ LLM.

## Các Component Kỹ thuật

### 1. Thư viện NetworkX cho Knowledge Graph
Để giữ cho hệ thống "nhẹ" và dễ triển khai theo chuẩn Hackathon, chúng ta sử dụng `networkx.DiGraph` thay cho Neo4j.
- **Node**: Đại diện cho `Farm`, `Lot`, `Shipment`.
- **Edge**: Biểu diễn quan hệ `PRODUCES`, `CONTAINS`.
- **Lưu trữ**: Graph được lưu ở dạng In-memory khi runtime và có thể serialize/deserialize ra file JSON đơn giản.

*Code chính:* `backend/domain_packs/agriculture/knowledge/graph.py`

### 2. Trình xác minh bằng chứng (Evidence Verifier)
Hệ thống sử dụng cơ chế **Hybrid Verification**:
- **LLM**: Trích xuất các thực thể (Certificate ID, Farm ID, v.v.) từ các tài liệu PDF phi cấu trúc.
- **Python Hard Logic**: So khớp các thực thể vừa trích xuất và duyệt qua đồ thị.

Cụ thể, `evidence_verifier.py` cung cấp:
- `CrossDocumentVerifier`: Đối chiếu 1-1 xem thông tin giữa 2 tài liệu có khớp nhau không (vd: mã Certificate).
- `TraceabilityVerifier`: Duyệt Knowledge Graph để đảm bảo Farm_A thực sự nằm trong đường dẫn hình thành nên Shipment_X (Truy xuất nguồn gốc hợp lệ).

*Code chính:* `backend/domain_packs/agriculture/verification/evidence_verifier.py`

### 3. Tích hợp Business Validation Engine
Đã bổ sung một Evaluator mới cho kiến trúc Validation Platform của Phase 3.
- `KnowledgeGraphEvaluator`: Chuyên evaluate các Rule liên quan đến `traceability`. Nó sẽ gọi xuống `TraceabilityVerifier` để từ chối tự động các form submission/intake có chứa nguồn gốc nông sản không tồn tại hoặc bị đứt gãy trong Graph.

*Code chính:* `backend/validation/evaluators/knowledge_evaluator.py`

### 4. Bơm Ngữ cảnh (Context Injection) cho Agent
Bên trong `AgricultureAgent`, trước khi truyền query và chat history vào `Agentic LangGraph`, chúng ta trích xuất Facts và truy vấn Graph, sau đó nhúng trực tiếp Graph Info vào tham số `system_prompt`.
Nhờ vậy, LLM sẽ có đủ bối cảnh từ cả **Văn bản (VectorDB)** và **Mối quan hệ Thực thể (Knowledge Graph)** để trả lời chính xác, tránh sinh ảo giác (hallucination).

*Code chính:* `backend/domain_packs/agriculture/agent.py`

## Kịch bản Test
File `backend/test_knowledge_graph.py` đã cung cấp các kịch bản kiểm thử:
1. Xây dựng đồ thị 2 nhánh cung ứng hợp lệ và 1 nhánh độc lập.
2. Kiểm tra hàm `get_provenance()` xem lô hàng có trace ngược về đúng nông trại không.
3. Kiểm tra tính chặt chẽ của `KnowledgeGraphEvaluator` khi reject dữ liệu sai lệch.
