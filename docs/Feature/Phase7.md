# Phase 7: Business Capability Pack Architecture

## Tổng quan (Overview)
Trong Phase 7, hệ thống AI Business Workflow Copilot được tái cấu trúc thành một **Enterprise Platform** đích thực (tương tự như VSCode).
Các nghiệp vụ chuyên ngành (7 chủ đề của Vietnam AI Challenge) được tách rời hoàn toàn khỏi Core, và trở thành các gói độc lập gọi là **Business Capability Packs**.

Thay vì hard-code các thành phần của domain vào core, hệ thống sử dụng một trình quản lý đăng ký (**Capability Registry**) để nạp động (dynamic loading) các gói năng lực.

## Kiến trúc (Architecture)

1. **Core Platform**: Đóng vai trò môi trường nền (host), không chứa bất kỳ logic nghiệp vụ ngành nghề nào. Cung cấp các API và công cụ để đọc, xác thực và thực thi các Capability Packs.
2. **CapabilityRegistry (`backend/registries/capability_registry.py`)**: 
   - Quét thư mục `domain_packs/`.
   - Đọc và phân tích `manifest.yaml` của từng gói.
   - Nạp các tệp tĩnh (UI schemas) và cung cấp chúng qua API.
3. **Capability Packs**:
   - `agriculture`, `healthcare`, `education`, `disaster`, `innovation`, `sme`, `government`.
   - Mỗi pack là một thế giới thu nhỏ bao gồm: Ontology, Taxonomy, RAG configurations, Rules, Prompts, UI Schemas, Workflows, etc.

## Cấu trúc của một Capability Pack

Một Capability Pack chuẩn (ví dụ `agriculture`) tuân thủ cấu trúc thư mục sau:

```text
backend/domain_packs/agriculture/
├── manifest.yaml           # Định danh, version, capabilities, dependencies
├── ontology/               # Định nghĩa Knowledge Graph (entities.yaml, relations.yaml)
├── taxonomy/               # Phân loại 
├── entities/               # Data model của các thực thể
├── workflows/              # Các quy trình nghiệp vụ đặc thù
├── prompts/                # Các thư mục con: retrieval/, validation/, report/, vv.
├── rules/                  # Business Validation Rules
├── tools/                  # Function calling tools
├── knowledge/              # Graph Logic
├── rag/                    # Các tuỳ chỉnh RAG (chunking.json, embedding.json, retrieval.json, prompt.md)
├── reports/                # Report Pipeline (ví dụ: base_report.py chuyển JSON sang HTML qua Jinja2)
├── ui/                     # UI Schemas (dashboard.json, form.json, menu.json, theme.json, permissions.json)
├── assets/                 # Các tài nguyên tĩnh
└── tests/                  # Unit tests riêng biệt của pack
```

## Các API mới (New APIs)

- `GET /api/system/capabilities`
  - Chức năng: Liệt kê tất cả các Capability Packs đang được nạp.
  - Phản hồi: JSON chứa ID, chi tiết từ `manifest.yaml`, và các giao diện người dùng (UI Schemas) để frontend có thể tự động render.

## Cách tiếp cận (Implementation Approach)
- **Dependency**: Đã thêm `PyYAML` và `Jinja2` vào `requirements.txt` phục vụ phân tích cấu hình YAML và render báo cáo HTML.
- **Test-Driven**: Quá trình đăng ký (Registry) được viết Unit Test tại `backend/tests/test_capability_registry.py` để đảm bảo hệ thống có thể nạp thành công manifest và ui schema.
- **Boilerplate**: `agriculture` được xây dựng đầy đủ các tệp boilerplate (như cấu hình RAG, UI schema cơ bản), trong khi 6 domain còn lại cũng đã được scaffold cấu trúc thư mục sẵn sàng cho việc phát triển tiếp theo.
