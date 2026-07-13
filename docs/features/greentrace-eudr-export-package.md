# GreenTrace EUDR Evidence And Export Package

> **Cập nhật lần cuối:** 2026-07-07  
> **Người thực hiện:** Codex  
> **Trạng thái:** Review

## 1. Tổng Quan

### Mục Đích
DDS export package và Evidence Dossier biến một EUDR case đã đánh giá thành hồ sơ có metadata bằng chứng, audit trail và artefact JSON có thể tải xuống để compliance team review.

### Phạm Vi
- Tạo package xuất dữ liệu cho case cà phê hoặc cao su.
- Attach metadata bằng chứng theo từng required evidence.
- Reassess case sau khi attach evidence để cập nhật missing evidence và DDS draft.
- Bao gồm DDS draft, summary đánh giá, evidence manifest, plot manifest, findings, audit events và checksum.
- Không lưu binary file, không submit DDS lên hệ thống EU, không ký số, không thay thế phê duyệt của con người.

### Liên Quan Đến
- EUDR assessment deterministic checks.
- EUDR case lifecycle và human approval.
- GreenTrace frontend DDS approval workspace.

## 2. Business Rules

| STT | Quy tắc | Mô tả | Ví dụ |
|-----|---------|-------|-------|
| BR-01 | Export theo case đã lưu | Chỉ case tồn tại trong repository mới export được. | `eudr-coffee-cof2026010` |
| BR-02 | Manifest evidence theo requirement | Mỗi required evidence có status `attached` hoặc `missing`. | `farm_plot_geojson` attached |
| BR-03 | Package giữ audit trail | Mọi event tạo case/phê duyệt/từ chối được đưa vào export. | `case_created`, `decision_approved` |
| BR-04 | Checksum canonical | `content_sha256` tính trên payload ổn định, không phụ thuộc thời điểm tải file. | 64 ký tự hex |
| BR-05 | Không bypass risk gate | Blocked case vẫn export được để review, nhưng không approve được nếu chưa xử lý critical findings. | Rubber thiếu geolocation |
| BR-06 | Evidence attach có audit event | Mỗi lần attach evidence ghi `evidence_attached` với document metadata. | `doc-land-030` |
| BR-07 | Approved case bị khóa | Không attach evidence trực tiếp vào case đã approved. | Phải tạo revision sau này |
| BR-08 | Required evidence only | Evidence key phải thuộc requirement của commodity hiện tại. | Rubber có `tapping_block_map` |

## 3. Luồng Xử Lý

```text
User chọn case
    ↓
Frontend attach evidence metadata nếu cần
    ↓
Backend update evidence_records, reassess case, rebuild DDS draft
    ↓
Frontend gọi GET /api/v1/eudr/cases/{case_id}/export
    ↓
EudrCaseService lấy case từ JSON repository
    ↓
Service build DDS sections, evidence manifest, plot manifest, findings, audit trail
    ↓
Service tính content_sha256
    ↓
Frontend tải JSON theo file_name từ response
```

```mermaid
flowchart TD
    A["DDS panel"] --> B["GET export endpoint"]
    B --> C{"Case exists?"}
    C -->|No| D["404"]
    C -->|Yes| E["Attach/list evidence"]
    E --> F["Build export package"]
    F --> G["Compute checksum"]
    G --> H["Download JSON"]
```

## 4. Cấu Trúc Code

| File | Vai trò | Ghi chú |
|------|---------|---------|
| `backend/domain_packs/agriculture/eudr_case_service.py` | Business logic | `EudrExportPackage`, `build_export_package` |
| `backend/api/v1/eudr.py` | API endpoint | `GET /cases/{case_id}/export` |
| `backend/tests/test_eudr_case_lifecycle.py` | Unit/service tests | Kiểm manifest, DDS, checksum |
| `backend/tests/test_eudr_coffee_rubber.py` | API tests | Kiểm endpoint export |
| `frontend/src/lib/types.ts` | Frontend contract | `EudrExportPackage` |
| `frontend/src/lib/api.ts` | API client | `eudrApi.exportCase` |
| `frontend/src/modules/eudr/EudrComplianceWorkspace.tsx` | UI | Nút `Export JSON` trong DDS panel |

## 5. API Endpoints

| Method | Endpoint | Mô tả | Request | Response |
|--------|----------|-------|---------|----------|
| GET | `/api/v1/eudr/cases/{case_id}/evidence` | List evidence records của case | Path `case_id` | `EudrEvidenceRecord[]` |
| POST | `/api/v1/eudr/cases/{case_id}/evidence` | Attach evidence metadata và reassess case | `EudrEvidencePayload` | `EudrCaseRecord` |
| GET | `/api/v1/eudr/cases/{case_id}/export` | Xuất DDS audit package | Path `case_id` | `EudrExportPackage` |

### Response Chính

| Field | Kiểu | Ghi chú |
|-------|------|---------|
| `format_version` | string | `greentrace-eudr-export-v1` |
| `file_name` | string | Tên file tải xuống |
| `dds_sections` | object | Snapshot DDS draft |
| `evidence_manifest` | array | Required evidence và trạng thái |
| `plot_manifest` | array | Plot metadata và số điểm tọa độ |
| `audit_events` | array | Lịch sử case |
| `integrity.content_sha256` | string | Checksum payload canonical |

## 6. Validation & Error Handling

| Case | Điều kiện | Xử lý |
|------|-----------|-------|
| Case không tồn tại | Repository không tìm thấy `case_id` | API trả 404 |
| Evidence key không hợp lệ | Không thuộc required evidence của commodity | API trả 400 |
| Case đã approved | Attach evidence vào case đã khóa | API trả 400 |
| Evidence thiếu | Evidence key không nằm trong `request.evidence_documents` | Manifest item có `status = missing` |
| Plot không có coordinates hợp lệ | Coordinates không phải list tọa độ | `coordinate_points = 0` |
| Frontend export lỗi | API không phản hồi hoặc trả lỗi | Hiển thị inline error trong DDS panel |

## 7. Test Cases

| Test Case | Expected | Status |
|-----------|----------|--------|
| `test_export_package_contains_dds_manifest_integrity_and_audit_trail` | Package có DDS ID, evidence manifest, audit count, checksum | Pass |
| `test_attach_evidence_reassesses_case_and_updates_export_manifest` | Attach evidence cập nhật request, reassessment, audit, export manifest | Pass |
| `test_eudr_api_case_export_endpoint` | Endpoint trả export JSON cho case cao su | Pass |
| `test_eudr_api_attach_and_list_case_evidence` | API attach/list evidence hoạt động với case cà phê | Pass |
| `test_blocked_case_cannot_be_approved` | Blocked case không approve được | Pass |

## 8. Notes & TODOs

### Lưu Ý
- Export hiện là JSON để dễ audit, diff và lưu trữ.
- Checksum là integrity signal nội bộ, chưa phải chữ ký số.
- Backend `.venv` cũ đang trỏ tới Python 3.11 không còn tồn tại; verification hiện dùng dependency target `D:\AI\.tmp\py312-fastapi`.

### TODOs
- [ ] Thêm signed export khi có certificate/key management.
- [ ] Thêm PDF human-readable nếu compliance team yêu cầu.
- [ ] Thêm binary/object storage cho file thật thay vì chỉ metadata.
- [ ] Thêm storage abstraction nếu chuyển từ JSON file sang database/object storage.
