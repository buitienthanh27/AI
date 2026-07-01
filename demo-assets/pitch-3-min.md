# Pitch 3 phút

## 0:00 - 0:30: Mở vấn đề

Nhiều doanh nghiệp không thiếu ý tưởng AI, họ thiếu một cách đưa AI vào workflow thật: tiếp nhận hồ sơ, đọc dữ liệu, kiểm tra rule, cảnh báo rủi ro, xin người có thẩm quyền duyệt và tạo bằng chứng để hành động tiếp.

Trong xuất khẩu nông sản, đặc biệt với EUDR, bài toán này rất rõ: doanh nghiệp cần gom dữ liệu nông hộ, vùng trồng, chứng từ thu mua, sản lượng và hồ sơ pháp lý để chứng minh nguồn gốc. Nếu thiếu một polygon hoặc thiếu giấy tờ đất, lô hàng có thể bị giữ lại hoặc cần bổ sung.

## 0:30 - 1:10: Giải pháp

Chúng tôi xây dựng `AI Business Workflow Copilot`: một core platform cấu hình bằng domain pack.

Core gồm:

- AI extraction từ input tự nhiên hoặc tài liệu
- deterministic rule validation
- RAG policy reference
- human-in-the-loop approval
- audit log
- evidence pack và QR public view

Điểm quan trọng là SME HR hay Agriculture/EUDR không nằm cứng trong code. Mỗi nghiệp vụ là một domain pack gồm form, schema, rule, mock data, prompt và template báo cáo.

## 1:10 - 2:20: Demo

Ở domain Agriculture/EUDR, tôi tạo case cho lô cà phê `CF-2026-001`.

AI trích xuất dữ liệu như mã lô, loại hàng, nhà cung cấp, số nông hộ, số vùng trồng, tổng diện tích, khối lượng và giấy tờ còn thiếu.

Rule engine kiểm tra các điều kiện EUDR cơ bản: thiếu polygon vùng trồng, thiếu hồ sơ đất, sản lượng/ha bất thường. Đây là rule deterministic, không để LLM tự phán quyết.

Giao diện hiển thị bản đồ vùng trồng từ GeoJSON, traceability readiness, evidence pack preview và QR public view cho buyer. Người phụ trách compliance có thể duyệt, từ chối hoặc yêu cầu cập nhật. Audit trace lưu toàn bộ luồng xử lý.

Sau đó tôi chuyển sang SME Productivity để chứng minh cùng một core chạy workflow khác, với form và rule khác.

## 2:20 - 3:00: Giá trị

Sản phẩm này không cạnh tranh với chatbot chung chung. Nó giúp doanh nghiệp biến dữ liệu rời rạc thành case có thể ra quyết định.

Với EUDR, giá trị là giảm rủi ro lô hàng thiếu bằng chứng, tăng tốc chuẩn bị hồ sơ xuất khẩu và tạo traceability page cho buyer.

Sau hackathon, hướng mở rộng là thêm OCR thật, WebGIS sâu hơn, kết nối ERP/CRM và triển khai domain pack cho nhiều ngành khác.
