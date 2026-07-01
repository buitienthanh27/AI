# Demo Runbook

## Mục tiêu demo

Chứng minh đây là một core platform AI-native có thể gắn domain pack, không phải một chatbot hoặc một app HR viết cứng.

## Luồng demo chính: Agriculture/EUDR

1. Mở frontend tại `http://localhost:3000`.
2. Chọn domain pack `AgriTrace AI - EUDR Traceability Copilot`.
3. Chọn mock case `Coffee export lot CF-2026-001`.
4. Bấm `Tạo case bằng AI`.
5. Trình bày các điểm sau:
   - AI trích xuất dữ liệu lô hàng thành JSON có cấu trúc.
   - Rule engine phát hiện thiếu hồ sơ/thiếu dữ liệu vùng trồng hoặc rủi ro sản lượng.
   - Panel bản đồ hiển thị vùng trồng từ `farm-plots.geojson`.
   - Evidence pack preview được sinh từ template.
   - QR public view có link `/public-trace/{caseId}` cho buyer.
   - Compliance officer duyệt hoặc từ chối case.
   - Audit trace ghi lại toàn bộ luồng.

## Luồng demo phụ: SME Productivity

1. Chuyển domain pack sang `SME HR Request Copilot`.
2. Chọn một mock case tuyển dụng.
3. Cho thấy cùng một core xử lý được domain khác:
   - form khác
   - schema khác
   - rule khác
   - validation khác
   - cùng approval/audit workflow

## 7 domain pack đã chuẩn bị

- `01-healthcare`: tiếp nhận yêu cầu y tế, kiểm tra hồ sơ, phân loại ưu tiên.
- `02-education`: cá nhân hóa lộ trình học, phát hiện lỗ hổng kỹ năng.
- `03-disaster-response`: tiếp nhận báo cáo thiên tai, phân loại mức khẩn cấp.
- `04-innovation`: chuẩn hóa ý tưởng đổi mới, đánh giá impact/feasibility.
- `05-sme-productivity`: tự động hóa yêu cầu vận hành SME.
- `06-smart-government`: kiểm tra hồ sơ dịch vụ công.
- `07-agriculture-eudr`: traceability, EUDR evidence pack và QR buyer view.

## Thứ tự nói trong 3 phút

1. Vấn đề: doanh nghiệp có nhiều workflow nghiệp vụ, dữ liệu rời rạc, quyết định cần kiểm tra rule và người duyệt.
2. Giải pháp: core platform + domain pack.
3. Demo EUDR: extraction, rule, map, evidence, QR, approval.
4. Điểm AI-native: AI không quyết định thay người; AI chuyển dữ liệu lộn xộn thành case có cấu trúc, rule engine kiểm tra, người phụ trách duyệt.
5. Khả năng mở rộng: đổi domain pack là đổi workflow.

## Checklist trước khi demo

- Backend chạy ở `http://localhost:8000`.
- Frontend chạy ở `http://localhost:3000`.
- `GET /api/domains` trả về ít nhất 2 domain.
- `npm run build` pass.
- Có sẵn một case Agriculture/EUDR đã xử lý để mở nhanh nếu API key gặp sự cố.
- Có video backup hoặc ảnh chụp các màn chính.
