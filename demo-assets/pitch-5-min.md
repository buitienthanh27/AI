# Pitch 5 phút

## 1. Problem

AI trong doanh nghiệp thường mắc kẹt ở chatbot. Chatbot trả lời được, nhưng workflow thật cần nhiều bước hơn:

- nhận input từ form hoặc file
- trích xuất dữ liệu thành cấu trúc
- kiểm tra rule nghiệp vụ
- đối chiếu chính sách
- cảnh báo rủi ro
- chờ người có thẩm quyền duyệt
- tạo báo cáo, evidence pack hoặc task
- ghi audit log

Với Agriculture/EUDR, dữ liệu còn phức tạp hơn: farmer list, farm plot GeoJSON, purchase receipts, lot traceability, shipment và giấy tờ đất.

## 2. Solution

`AI Business Workflow Copilot` là một core platform dùng domain pack.

Domain pack định nghĩa:

- `form-template.json`
- `extraction-schema.json`
- `business-rules.json`
- `mock-data.json`
- prompt
- report/evidence template
- optional assets như GeoJSON, traceability data, QR content

Core platform không biết trước domain là HR hay EUDR. Core chỉ biết đọc config, chạy AI extraction, chạy rule engine, hiển thị validation, approval và audit.

## 3. Why AI-native

AI được dùng đúng chỗ:

- đọc input tự nhiên và tài liệu rời rạc
- chuẩn hóa thành JSON
- giải thích rủi ro bằng ngôn ngữ nghiệp vụ

Code deterministic được dùng đúng chỗ:

- kiểm tra rule
- tính readiness
- hiển thị trạng thái
- lưu audit
- tạo evidence template

Người dùng vẫn là người ra quyết định cuối cùng.

## 4. Demo

Luồng chính là Agriculture/EUDR:

1. Chọn domain pack EUDR.
2. Tạo case lô cà phê `CF-2026-001`.
3. AI trích xuất dữ liệu lô hàng.
4. Rule engine phát hiện thiếu hồ sơ/rủi ro.
5. Map panel hiển thị vùng trồng từ GeoJSON.
6. Evidence pack preview hiển thị dữ liệu đã điền.
7. QR public view cho buyer.
8. Compliance officer duyệt hoặc từ chối.
9. Audit trace ghi lại toàn bộ.

Luồng phụ là SME Productivity để chứng minh cùng một core tái sử dụng được.

## 5. Business Impact

Với nhà xuất khẩu cà phê/cao su:

- giảm thời gian chuẩn bị hồ sơ truy xuất
- phát hiện sớm thiếu dữ liệu vùng trồng
- giảm rủi ro lô hàng chưa sẵn sàng
- tạo bằng chứng minh bạch cho buyer
- có thể mở rộng thành SaaS cho hợp tác xã, đại lý và doanh nghiệp xuất khẩu

## 6. Roadmap

Sau MVP:

- OCR phiếu cân/chứng từ thật
- WebGIS đầy đủ
- kết nối ERP/CRM
- user roles và workspace
- domain pack marketplace cho nhiều ngành
- đánh giá rủi ro nâng cao bằng dữ liệu vệ tinh hoặc nguồn mở
