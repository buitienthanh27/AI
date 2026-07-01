# Q&A chuẩn bị cho giám khảo

## Đây có phải chỉ là chatbot không?

Không. Chat chỉ là một kiểu input. Hệ thống chính là workflow platform: extraction, validation, RAG, approval, audit log, report/evidence generation.

## AI quyết định case hợp lệ hay không?

Không. Rule engine deterministic đánh dấu lỗi/cảnh báo. AI hỗ trợ trích xuất và giải thích. Người phụ trách vẫn duyệt hoặc từ chối.

## Vì sao cần domain pack?

Vì mỗi ngành có form, schema, rule và tài liệu riêng. Domain pack giúp đổi workflow mà không viết lại core.

## Vì sao chọn Agriculture/EUDR làm demo chính?

Vì có giá trị business rõ: traceability, compliance, vùng trồng, chứng từ, buyer view và rủi ro xuất khẩu. Demo có chiều sâu hơn một form approval thông thường.

## Dữ liệu hiện tại có thật không?

Dữ liệu demo là giả lập để tránh thông tin nhạy cảm. Kiến trúc đã sẵn sàng thay bằng dữ liệu thật hoặc tích hợp hệ thống nội bộ.

## Điểm kỹ thuật khác biệt là gì?

Backend đọc `domain-packs`, tạo schema extraction động, chạy rule từ JSON config và giữ workflow approval/audit dùng chung. Frontend render form động và hiển thị asset theo config.

## Nếu mất API key LLM thì demo có chạy không?

Core UI, domain pack, form, rule config, map/evidence/QR vẫn trình bày được. Nên chuẩn bị sẵn một case đã xử lý trong mock DB hoặc video backup.

## Sau hackathon có thể thương mại hóa thế nào?

Có thể đi theo SaaS cho doanh nghiệp xuất khẩu hoặc triển khai nội bộ cho hợp tác xã/đại lý. Mô hình giá có thể theo số workspace, số case/tháng hoặc pilot theo chuỗi cung ứng.
