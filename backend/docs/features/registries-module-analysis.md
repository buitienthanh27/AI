# Module Analysis — Registries (`registries/`)

> **Ngày phân tích:** 2026-07-08
> **Module chính:** `d:\AI\backend\registries\`
> **Scope:** Chỉ đọc và phân tích — không sửa code

---

## 1. Cấu trúc thư mục và files

| File | Vai trò | Dòng |
|------|---------|------|
| `__init__.py` | Path bootstrap — thêm `backend/` vào `sys.path` để import cross-module | 5 |
| `capability_registry.py` | **Entry point / Core class** — `CapabilityRegistry` quét domain packs, đọc manifest + UI schemas, expose API | 119 |
| `__pycache__/` | Compiled bytecode (bỏ qua) | — |

**Tổng:** 2 file nguồn, ~124 dòng code thực tế, 1 class chính (`CapabilityRegistry`), 6 public methods, 2 private methods.

**Method breakdown:**

| Method | Visibility | Mục đích |
|--------|-----------|----------|
| `__init__(packs_dir)` | public | Khởi tạo + trigger `_load_all_packs()` |
| `_load_all_packs()` | private | Quét toàn bộ `domain_packs/` |
| `_load_pack(pack_path, folder_name)` | private | Đọc 1 pack: manifest.yaml + UI schemas |
| `_load_ui_schemas(pack_path)` | private | Load JSON schemas từ `ui/` subdir |
| `get_capability(pack_id)` | public | Lấy capability theo ID |
| `get_workflow(pack_id, workflow_name)` | public | Dynamic import + builder function discovery |
| `list_capabilities()` | public | Trả về summary tất cả capabilities |

---

## 2. Design patterns đang dùng

### 2.1. Registry Pattern ✅ Đúng chuẩn
- **Cách implement:** `CapabilityRegistry` đóng vai trò central lookup — scan directory một lần, cache vào `self.capabilities: Dict`, expose `get_capability(id)` / `get_workflow(id, name)`.
- **Files sử dụng:**
  - `main.py:215` — endpoint `/api/system/capabilities`
  - `run_evaluations.py:43` — tạo registry để evaluate
  - `rag/evaluation/llm_judge.py:24` — inject vào evaluator
  - `domain_packs/agriculture/agent.py:233` — tạo instance riêng

### 2.2. Conventions-over-Configuration
- **Cách implement:** Workflow builder được tìm bằng convention `build_{name}_workflow` trong module (`get_workflow` line 97-102).
- **Ưu điểm:** Không cần config mapping tên → function.
- **Nhược điểm:** Implicit — nếu quên đặt tên `build_*_workflow` thì method trả `None` mà không rõ lý do (log error ở line 104).

### 2.3. Lazy Import (importlib) cho Workflow
- **Cách implement:** `get_workflow` dùng `importlib.import_module()` chỉ khi cần (line 94).
- **Ưu điểm:** Giảm startup time, có thể load workflow bộ phận.
- **Nhược điểm:** Không cache module đã import → mỗi lần gọi `get_workflow` đều import lại.

### 2.4. Pattern có thể improve

| Pattern | Vấn đề | Đề xuất |
|---------|--------|---------|
| **Singleton thiếu** | `main.py:216` và `agriculture/agent.py:233` đều `CapabilityRegistry()` — tạo instance mới mỗi lần, quét disk lặp | Singleton hoặc DI-managed instance |
| **No caching cho workflow module** | `get_workflow` import mỗi lần | Cache module đã import trong `self._loaded_workflows` |
| **Tight coupling filesystem** | Hardcode path structure `domain_packs/{id}/workflows/{name}.py` | Cho phép override pack_dir ở config level |

---

## 3. Data flow nội bộ

```
┌─────────────────────────────────────────────────────────────────┐
│  INITIALIZATION FLOW                                            │
│                                                                  │
│  CapabilityRegistry()                                           │
│      └─ __init__(packs_dir)                                      │
│          └─ _load_all_packs()                                    │
│              ├─ os.listdir(domain_packs/)                        │
│              ├─ FOR mỗi subdir (không bắt đầu bằng "_"):        │
│              │   └─ _load_pack(pack_path, folder_name)           │
│              │       ├─ Đọc manifest.yaml                        │
│              │       │   └─ Validate: có 'id'?                   │
│              │       └─ Load UI schemas (ui/*.json)               │
│              │           └─ Cache vào self.capabilities[pack_id]  │
│              └─ LOG: "Successfully loaded pack: {id} v{version}"│
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│  RUNTIME FLOW                                                   │
│                                                                  │
│  GET /api/system/capabilities (main.py:214-216)                 │
│      └─ CapabilityRegistry().list_capabilities()                 │
│          └─ Return [ {id, manifest, ui} ]                        │
│                                                                  │
│  llm_judge.py → _get_prompt(domain, prompt_type, fallback)      │
│      └─ registry.get_capability(domain)                          │
│          └─ cap["path"] + join("prompts/evaluator/{name}.md")   │
│              └─ Read prompt file từ disk                         │
│                                                                  │
│  get_workflow(pack_id, workflow_name)                            │
│      └─ Dynamic import: domain_packs.{pack_id}.workflows.{name} │
│          └─ Tìm hàm build_{name}_workflow → gọi → return result │
└─────────────────────────────────────────────────────────────────┘
```

### Dependencies với module khác

| Module consume registries | Cách dùng | Frequency |
|---------------------------|-----------|-----------|
| `main.py` | `CapabilityRegistry().list_capabilities()` | Per API request |
| `run_evaluations.py` | `CapabilityRegistry()` → inject vào `LLMJudgeEvaluator` | On-demand |
| `rag/evaluation/llm_judge.py` | `registry.get_capability()` để load domain prompt files | Per evaluate call |
| `domain_packs/agriculture/agent.py` | `CapabilityRegistry()` instance riêng | Startup + per query |
| `tests/test_capability_registry.py` | Unit test | CI only |

**Shared dependencies:**
- `domain_packs/` — directory structure mà registries phụ thuộc
- `yaml` (PyYAML) — đọc manifest
- `json` — đọc UI schemas
- `importlib` — dynamic workflow import

---

## 4. Kỹ thuật đặc thù của module

### 4.1. Plugin Discovery (Convention-based)
- **Cách hoạt động:** Quét `domain_packs/` bằng `os.listdir()`, filter: chỉ thư mục + không bắt đầu bằng `_`, kiểm tra `manifest.yaml` tồn tại + có field `id`.
- **7 packs đăng ký thành công:** agriculture, disaster, education, government, healthcare, innovation, sme.
- **Schema validation:** Tối thiểu — chỉ check `manifest` tồn tại + có key `id`. Không validate schema đầy đủ.

### 4.2. Dynamic Workflow Loading
- **Mechanism:** `importlib.import_module(f"domain_packs.{pack_id}.workflows.{workflow_name}")`
- **Builder convention:** Tìm `build_{workflow_name}_workflow()` bằng `dir(module)` + `getattr`.
- **Return type:** `Optional[Any]` — không có type contract cụ thể, phụ thuộc convention.

### 4.3. UI Schema Pre-loading
- Mỗi pack có thể có `ui/*.json` — được load toàn bộ vào memory khi init.
- agriculture pack có 6 schema files: dashboard, form, human_review, menu, permissions, theme.

---

## 5. Điểm mạnh và điểm yếu

### Điểm mạnh
1. **Plugin architecture sạch:** Thêm domain pack mới chỉ cần tạo thư mục + `manifest.yaml` — không sửa code registry. Tuân thủ Open/Closed Principle.
2. **Convention over configuration:** Không cần config file listing các packs — tự động discovery.
3. **Test coverage cơ bản:** Có unit test cho load + list + workflow loading.
4. **Graceful degradation:** Mỗi pack lỗi không crash toàn bộ registry (`try/except` ở `_load_pack`).

### Điểm yếu
1. **No Singleton / DI:** Mỗi nơi import đều `CapabilityRegistry()` — quét disk lặp. Không chạm vấn đề này.
2. **Lazy import unsafe:** `_load_all_packs` chạy ở `__init__` —方式 any filesystem error đều raise exception giữa chừng, không atomic.
3. **Tight coupling filesystem layout:** Hardcode path `domain_packs/{pack_id}/workflows/{workflow}` — khó test, khó mock.
4. **No schema validation:** manifest.yaml chỉ check có `id` — không validate version, name, capabilities list format.
5. **Race condition tiềm ẩn:** `os.listdir` + file read không có lock — nếu deploy hot-reload có thể đọc manifest đang ghi.
6. **No caching cho workflow module:** `get_workflow` import mỗi lần → overhead không cần thiết.
7. **`__init__.py` path hack:** `sys.path.insert(0, ...)` là global side-effect — ảnh hưởng toàn bộ Python process.

### Rủi ro production
| Rủi ro | Mức độ | Mô tả |
|---------|--------|-------|
| Memory leak | 🟡 Thấp | `_load_all_packs` cache manifest vào memory — bình thường, nhưng không có cache eviction |
| Race condition | 🟡 Thấp | Hot-deploy có thể đọc manifest incomplete |
| Performance | 🟢 Thấp | `list_capabilities` O(n) trên dict — nhanh. Nhưng `get_workflow` import mỗi call |
| Scale | 🟢 Thấp | 7 packs nhỏ — scale tốt lên hàng trăm packs cũng OK |

---

## 6. Metrics

| Metric | Giá trị | Ghi chú |
|--------|---------|---------|
| Tổng dòng code (source) | ~124 | 2 file `.py` |
| Số class | 1 | `CapabilityRegistry` |
| Số public methods | 4 | `get_capability`, `get_workflow`, `list_capabilities`, `__init__` |
| Số private methods | 2 | `_load_all_packs`, `_load_pack`, `_load_ui_schemas` (3) |
| Cyclomatic complexity | ~4-5 per method | Phương thức ngắn, logic song song, ít lồng if |
| External dependencies | 4 | `os`, `sys`, `yaml`, `json`, `logging`, `importlib` (6 stdlib) |
| Test files | 2 | `test_capability_registry.py`, `test_capability_decoupling.py` |
| Test count | 3 | Load agriculture, list all, workflow loading |
| Integration points | 4 | main.py, llm_judge.py, run_evaluations.py, agriculture/agent.py |

---

## 7. Recommendations

### Top 3 improvements có impact lớn nhất

1. **Singleton / DI-managed Registry** (Impact: HIGH)
   - **Vấn đề:** Mỗi `CapabilityRegistry()` quét disk lặp. `main.py` tạo mới mỗi request.
   - **Fix:** Module-level lazy singleton hoặc inject từ FastAPI DI (`app.state`).
   - **Benefit:** Giảm I/O, consistent state, dễ test.

2. **Cache workflow module sau import** (Impact: MEDIUM)
   - **Vấn đề:** `get_workflow` `importlib.import_module` mỗi call — vô dụng nếu gọi lại cùng workflow.
   - **Fix:** Thêm `self._workflow_cache: Dict[str, Any] = {}` trong `__init__`, cache sau lần đầu.
   - **Benefit:** Giảm ~90% import overhead cho hot workflow.

3. **Xóa `sys.path.insert` trong `__init__.py`** (Impact: MEDIUM)
   - **Vấn đề:** Global side-effect — mọi import sau khi import `registries` bị ảnh hưởng path resolution.
   - **Fix:** Chuyển sang package config (`pyproject.toml`) hoặc `pip install -e .`, hoặc để `main.py` handle path.
   - **Benefit:** Tránh surprise import behavior, clean architecture.

### Nên refactor hay giữ nguyên

| Phần | Đề xuất | Lý do |
|------|---------|-------|
| Core logic (`capability_registry.py`) | **Giữ nguyên** + small improvements | Đã clean, đúng Registry pattern, dễ maintain |
| `_load_ui_schemas` | **Refactor nhỏ** — thêm schema validation | Hiện tại silent catch + log — có thể miss malformed schemas |
| `get_workflow` builder convention | **Giữ nguyên** — nó đủ đơn giản và hiệu quả | Convention rõ ràng, không cần config mapping |
| `domain_packs/registry.py` (DomainRegistry) | **Review riêng** — khác với `registries/capability_registry.py`, target agent discovery | Đây là registry khác cho agents, không phải capabilities |

### Cần thêm gì để production-ready

1. **Health check / reload mechanism** — Nếu domain pack thay đổi lúc runtime, cần trigger re-scan.
2. **Schema validation cho manifest.yaml** — Dùng `pydantic` hoặc `jsonschema` để validate cấu trúc manifest.
3. **Lazy loading tùy chọn** — Cho phép config `load_all: false` + load on-demand để giảm startup time.
4. **Caching layer** — `functools.lru_cache` hoặc `diskcache` cho manifest + UI schemas.
5. **Logging structured (JSON)** — Ưu tiên JSON log cho production observability.

---

## Cross-reference

- Module này cũng được đề cập trong: `docs/features/rag-module-analysis.md` (section Domain Registry)
- Domain packs root: `d:\AI\backend\domain_packs\` — chứa 7 domain capability packs
