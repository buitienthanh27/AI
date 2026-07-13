# Workflow Module — Architecture Analysis

> **Ngày phân tích:** 2026-07-08
> **Module:** `d:\AI\backend\workflow`
> **Tổng:** 18 files | ~1,078 LOC | 24 classes | 7 node types

---

## 1. Cấu trúc thư mục và files

### Directory tree

```
workflow/
├── __init__.py              (3 LOC)  — Package marker
├── context.py               (76 LOC) — Shared mutable state backbone
├── interfaces.py            (37 LOC) — BaseNode ABC + NodeResult
├── models.py                (89 LOC) — Pydantic: WorkflowDef, WorkflowExecution, enums
├── registry.py              (46 LOC) — NodeRegistry: decorator + factory
├── persistence.py           (134 LOC) — Abstract repo + 2 implementations
├── engine.py                (318 LOC) — ⭐ ENTRY POINT: WorkflowEngine orchestrator
├── graph/
│   ├── __init__.py          (3 LOC)  — Re-exports WorkflowState
│   └── state.py             (18 LOC) — TypedDict LangGraph state schema
├── nodes/
│   ├── __init__.py          (17 LOC)  — Barrel import, exports __all__
│   ├── llm_node.py           (45 LOC)  — LLM invocation node
│   ├── rag_node.py           (52 LOC)  — RAG retrieval node
│   ├── validation_node.py    (46 LOC)  — Business rule validation node
│   ├── condition_node.py     (70 LOC)  — Conditional branching node
│   ├── transform_node.py     (54 LOC)  — JSON parse / field map node
│   ├── output_node.py        (27 LOC)  — Final output assembly node
│   └── human_review_node.py  (42 LOC)  — Human-in-the-loop pause node
└── api/
    └── __init__.py           (1 LOC)  — Stub only, no implementation
```

### Metrics

| Metric | Count |
|--------|-------|
| Source files | 18 |
| Total LOC | 1,078 |
| Total classes | 24 |
| Concrete node impls | 7 |
| Persistence impls | 2 |
| Pydantic models | 6 |
| Enums | 3 |
| Async methods | 7 |
| Sync methods | 50 |
| Stub/empty packages | 2 (api/, graph/__init__ partial) |

### Vai trò từng file chính

| File | Vai trò |
|------|---------|
| **engine.py** | Điểm vào duy nhất. `WorkflowEngine.__init__` nhận registry, repository, LLM, retriever qua DI. `execute()` compile DAG → chạy graph → persist. `resume()` tiếp tục từ paused state. |
| **models.py** | Định nghĩa schema. `WorkflowDef` = config DAG (nodes + edges). `WorkflowExecution` = runtime record. 3 enum: `NodeStatus`, `WorkflowStatus`, `ErrorStrategy`. |
| **context.py** | Shared state giữa nodes. Key-value store + node outputs + audit history. Template renderer (`{var}` syntax). Deep-copy safety cho persistence. |
| **interfaces.py** | `BaseNode` ABC (2 abstract: `execute`, `validate_config`). `NodeResult` dataclass trả kết quả node execution. |
| **registry.py** | Registry pattern: `@NodeRegistry.register(type)` decorator + `create()` factory + `validate_workflow()`. |
| **persistence.py** | Abstract repo (`BaseWorkflowRepository`) cho CRUD workflow + executions. 2 impl: Memory (dev/test) và JSON File (demo). |
| **graph/state.py** | `WorkflowState` TypedDict — state schema LangGraph dùng: `context`, `next_node`, `errors`, `current_node_id`, `execution_id`. |

---

## 2. Design patterns đang dùng

### Patterns nhận diện được

| Pattern | Vị trí | Mô tả |
|---------|--------|-------|
| **Registry / Plugin** | `registry.py` + `nodes/__init__.py` | `NodeRegistry` class-level dict map string → BaseNode subclass. Decorator `@NodeRegistry.register(type)` tự đăng ký node khi import. Compile-time auto-discovery. |
| **Strategy** | 7 node classes | Mỗi node type là strategy thực thi khác nhau. Cùng interface `BaseNode.execute()`, khác behavior. Workflow chọn strategy qua `node_def.type`. |
| **Repository (Abstract)** | `persistence.py` | `BaseWorkflowRepository` abstract interface. Swap storage backend (Memory ↔ JSON ↔ DB) mà không đổi engine. |
| **Pipeline / Graph** | `engine.py` + LangGraph | DAG compilation → StateGraph → sequential/conditional execution. LangGraph quản lý checkpoing + resume. |
| **Closure (factory)** | `engine.py:70` | `node_func` là closure bắt `node_def` (Python default arg trick để tránh late-binding). Wraps dependency injection + execution tracking. |

### Patterns đang dùng SAI hoặc có thể improve

| Issue | Chi tiết |
|-------|---------|
| **Hardcoded `"now"` timestamp** | `context.py:42` — `"timestamp": "now"` là string literal, không phải thời gian thực. History audit log vô dụng. |
| **Template renderer thiếu closing** | `context.py:64-76` — `render_template()` không có `return` trước lệnh `def replace_var(match):` — function thực tế return `None` luôn. |
| **Unused imports trong engine.py** | Lines 9, 11: `SqliteSaver` và `RunnableConfig` imported nhưng không dùng. Comment line 40 giải thích SqliteSaver không tương thích nhưng vẫn import. |
| **Mutating `node_def` trong closure** | `engine.py:70-152` — `node_func` là closure bắt `node_def` và ghi đè trạng thái execution vào `node_exec`. Mỗi lần gọi lại `node_func` (retry/resume), nó tạo `NodeExecution` mới, không dùng existing record. |
| **No concurrency protection trong JSON repo** | `persistence.py` — mỗi operation đọc → parse → ghi file. KHÔNG có file lock. Race condition nếu 2 process gọi cùng lúc (2 requests save execution đồng thời). |
| **`from_dict` không restore `_` prefixed keys** | `context.py:14-16` — `to_dict()` loại bỏ key bắt đầu `_`, `from_dict()` không restore chúng. `_llm_provider` và `_retriever` mất sau serialize/deserialize. |
| **`asyncio.to_thread` infer consistency** | `llm_node.py:31`, `rag_node.py:33` — kiểm tra `asyncio.iscoroutinefunction()` mỗi lần gọi. Nếu provider swap sync→async giữa runtime, có inconsistency. |

---

## 3. Data flow nội bộ

```
┌──────────────────────────────────────────────────────────────────┐
│ 1. SETUP PHASE                                                   │
│                                                                  │
│  WorkflowDef (Pydantic) ──load──► JSONFileWorkflowRepository     │
│       │                                                           │
│       │  engine.execute(workflow_def, initial_input)             │
│       ▼                                                           │
│  Create WorkflowExecution ──save──► Repository                   │
│  Init WorkflowContext(initial_input)                             │
│  Compile DAG → LangGraph StateGraph                              │
│    (inject deps: _llm_provider, _retriever vào context)          │
│  Cache compiled graph trong self._compiled_graphs               │
└──────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│ 2. EXECUTE PHASE (aiinvoke)                                      │
│                                                                  │
│  StateGraph chạy qua các node theo topological order            │
│    hoặc theo conditional edge routing:                           │
│                                                                  │
│  [CondNode] → set next_node_override ──────┐                    │
│       │                                     │                    │
│  [LLMNode] → output → context.set()        │  Conditional edges  │
│  [RAGNode] → chunks → context.set()        │  (LangGraph router)  │
│  [TransNode] → parse/map → context.set()   │                    │
│  [ValNode] → validation_platform report    │                    │
│       │                                     │                    │
│  [HumanReview] → interrupt_before ────── PAUSED                 │
│  [OutputNode] → final result ────────── COMPLETED              │
│                                                                  │
│  Mỗi node:                                                       │
│    1. Load context từ state["context"]                           │
│    2. Inject _llm_provider/_retriever nếu có                    │
│    3. NodeRegistry.create(type) → instantiate node              │
│    4. await node.execute(context, config)                       │
│    5. Ghi output vào context + node_execution record             │
│    6. Persist execution qua repository (mỗi node xong)          │
│    7. Return updated state (context dict + next_node + errors)  │
└──────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│ 3. CHECKPOINT / PAUSE                                            │
│                                                                  │
│  LangGraph MemorySaver lưu state sau mỗi node (auto)           │
│  Nếu node human_review: interrupt_before → graph pause           │
│  engine thấy graph_state.next != None → status = PAUSED         │
│  waiting_node_id = next node                                     │
└──────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│ 4. RESUME (human input → continue)                              │
│                                                                  │
│  engine.resume(execution_id, human_input)                        │
│    1. Load execution + workflow_def                              │
│    2. Get LangGraph state từ checkpointer                        │
│    3. Inject human_input vào context.set(k, v, "human_input")   │
│    4. app.update_state() push new context                        │
│    5. await app.ainvoke(None, config) → tiếp từ paused node    │
│    6. Update execution status + final_output                     │
└──────────────────────────────────────────────────────────────────┘
```

### Dependencies với module khác

| External Module | Used By | Nature |
|----------------|---------|--------|
| `langgraph` (StateGraph, START, END, MemorySaver) | engine.py | Core orchestration framework |
| `langchain_core.runnables` (RunnableConfig) | engine.py (imported, unused) | Supposed config, không dùng thực tế |
| `rag.interfaces.llm` (BaseLLMProvider) | engine.py | DI inject vào context |
| `rag.interfaces.retriever` (BaseRetriever) | engine.py | DI inject vào context |
| `validation.validation_platform` | validation_node.py | External validation engine call |

### Kiến trúc tương tác

```
                    ┌─────────────────────────┐
                    │   Domain Packs (agriculture)       │
                    │   gọi S_Xxx → workflow engine     │
                    └──────────┬──────────────┘
                               │
                    ┌──────────▼──────────────┐
     workflow.engine │  WorkflowEngine         │
     (orchestrator)  │  - compile()            │───► LangGraph StateGraph
                    │  - execute()            │───► MemorySaver checkpoint
                    │  - resume()             │───► Repository (persist)
                    └──────────┬──────────────┘
                               │
              ┌────────────────┼────────────────┐
              │                │                │
        ┌─────▼─────┐  ┌──────▼──────┐  ┌─────▼──────┐
        │ NodeRegistry│ │ WorkflowCtx  │  │ Repository │
        │ (plugin map)│ │ (state bus)  │  │ (CRUD)      │
        └────────────┘  └──────────────┘  └────────────┘
              │
    ┌─────────┼──────────┬──────────┬──────────┐
    │         │          │          │          │
  LLMNode  RAGNode  ValNode  CondNode  TransformNode
   Output   HumanReview
```

---

## 4. Kỹ thuật đặc thù của module

### Workflow Engine (LangGraph)

| Kỹ thuật | Implementation | Ghi chú |
|-----------|---------------|---------|
| **Graph compilation** | `StateGraph` build từ `WorkflowDef` mỗi lần `execute()`. Cache trong `_compiled_graphs`. | Compile mỗi execution cho workflow_def mới. Reuse cho cùng workflow_id. |
| **Checkpointing** | `MemorySaver` (in-memory). `interrupt_before` cho human_review nodes. | Comment line 40 giải thích `SqliteSaver` không tương thích với `ainvoke()` — cần xác nhận lại với LangGraph version hiện tại. |
| **Dynamic routing** | Node trả `next_node_override` → engine set `state["next_node"]` → LangGraph conditional edge dùng giá trị này. | ConditionNode dùng cho multi-branch; LLMNode có thể override routing nếu config cho phép. |
| **Error strategy** | `ErrorStrategy` enum: RETRY/SKIP/ABORT. Hiện ABORT = raise error + append vào `state["errors"]` → graph kết thúc. | ⚠️ Không có retry loop thực sự — chỉ set status = SKIPPED, không retry lại node. |
| **HITL (Human-in-the-loop)** | `interrupt_before` + `MemorySaver` pause. Resume qua `update_state()` + `ainvoke(None)`. | HumanReviewNode dùng `_is_resume` flag trong context. Engine inject human_input rồi gọi resume. |
| **Closure factory** | `node_func(state, node_def=node_def)` — default arg trick tránh Python late-binding closure bug. | ✅ Pattern đúng. Mỗi node_def có closure riêng. |

### Workflow Context (Shared State)

| Kỹ thuật | Implementation |
|-----------|--------------|
| **Deep copy safety** | `set()` dùng `copy.deepcopy(value)` cho non-`_` keys. `_llm_provider`/`_retriever` giữ reference (không deepcopy). |
| **Arena keys** | Key bắt đầu `_` → private/internal (LLM provider, retriever). Các node chỉ đọc `_` keys, không xóa. |
| **Audit trail** | Mỗi `set()` ghi 1 entry vào `_history`. Hiện timestamp = `"now"` (string) — không parse được làm datetime. |
| **Template rendering** | Regex `r'\{([^{}]+)\}'` replace `{key}` → `context.get(key)`. Hỗ trợ nested dot-path trong ConditionNode (không trong render_template). |

### Nodes — Chi tiết từng type

| Node | Config keys | Output | Đặc điểm |
|------|------------|--------|---------|
| `llm` | `prompt_template`, `system_prompt`, `output_key` | `{output_key: response}` | Sync/async aware qua `asyncio.iscoroutinefunction()` |
| `rag_retrieval` | `query_template`, `top_k`, `domain_filter`, `output_key` | `{output_key: str_chunks, output_key+"_raw": [...]}` | Injects `_retriever`, sync/async aware |
| `validation` | `input_key`, `output_key`, `rules` | `{output_key: report.model_dump()}` | Gọi `validation_platform.validate()` — external module |
| `condition` | `conditions[]` (field/operator/value/target_node), `default_target` | `{matched_condition, target_node}` | Supports dot-path nested access, 8 operators |
| `transform` | `input_key`, `output_key`, `transform_type` (json_parse/map_fields) | `{output_key: result}` | json_parse strip markdown fences |
| `human_review` | `review_prompt`, `required_fields[]` | `{review_prompt}` or `{human_reviewed: True}` | `_is_resume` flag phân biệt first pass vs resume |
| `output` | `template` or `gather_keys[]`, `output_key` | `{output_key: result}` | Template mode hoặc gather mode |

---

## 5. Điểm mạnh và điểm yếu

### Điểm mạnh

| # | Điểm mạnh | Chi tiết |
|---|-----------|---------|
| 1 | **Plugin architecture sạch** | Registry + decorator pattern cho phép thêm node type mới chỉ cần `@NodeRegistry.register()` — không cần sửa engine. |
| 2 | **Closure factory pattern đúng** | `node_def=node_def` default arg trick tránh late-binding closure bug trong Python — pattern đúng. |
| 3 | **Separation of concerns rõ ràng** | Mỗi node là 1 class độc lập, config-driven. Thêm business logic không sửa engine. |
| 4 | **State serialization** | `WorkflowContext.to_dict()` / `from_dict()` cho persistence + resume. Deep copy bảo vệ state. |
| 5 | **ConditionNode linh hoạt** | Hỗ trợ 8 operators + dot-path nested field + fallback default_target. Đủ cho branching phức tạp. |
| 6 | **Sync/async bridge** | `asyncio.to_thread()` cho sync providers — LLM/Retriever có thể sync hoặc async mà node không cần biết. |
| 7 | **Pydantic validation** | `WorkflowDef`, `WorkflowExecution` là Pydantic models — auto-validation, `model_dump()`, type safety. |

### Điểm yếu

| # | Điểm yếu | Rủi ro |
|---|----------|--------|
| 1 | **render_template() return None** | `context.py:76` — function thiếu `return` trước `re.sub(...)`. Khi node gọi `context.render_template()`, luôn nhận `None` thay vì rendered string. LLM_node và RAG_node nhận prompt rỗng. |
| 2 | **No real retry mechanism** | `ErrorStrategy.RETRY` = chỉ set status SKIPPED, không retry lại. Node chết 1 lần → skip luôn. |
| 3 | **from_dict mất internal keys** | `_llm_provider`, `_retriever`, `_is_resume` mất sau `to_dict() → from_dict()`. Resume sẽ fail vì LLM/Retriever không có trong context sau resume. |
| 4 | **JSON file repo không thread-safe** | Read → parse → write pattern không có file lock. 2 concurrent request → 1 ghi đè bỏ cái kia. |
| 5 | **MemorySager single-process** | `MemorySaver()` lưu state in-memory. Restart server → mất toàn bộ paused execution. Scaling horizontal → mất state giữa instances. |
| 6 | **Engine closure quá phức tạp** | `node_func` 80+ dòng closure bọc DI + execution tracking + error handling. Vi phạm SRP — khó test, khó debug. |
| 7 | **ValidationNode sys.path hack** | `validation_node.py:11-13` — thêm `sys.path.append` để import `validation_platform`. Hardcoded path assumption. |
| 8 | **Timestamp "now" string** | `context.py:42` — ghi `"now"` thay vì `datetime.utcnow().isoformat()`. Audit log không tra cứu được thời gian. |

### Rủi ro production

| # | Rủi ro | Mức độ |
|---|--------|--------|
| 1 | Memory leak: `_compiled_graphs` không có eviction. Mỗi unique `workflow_def.id` giữ compiled graph mãi. | Medium |
| 2 | Race condition: JSON file repo + concurrent write | High |
| 3 | State loss: MemorySaver + server restart | High |
| 4 | Template rendering failure (bug #1) toàn node LLM/RAG/Output | High — hầu hết workflow sẽ fail |
| 5 | Resume fail: from_dict mất internal keys | High — HITL không resume được |
| 6 | No timeout enforcement: `node_def.timeout_seconds` không được dùng | Medium — node có thể chạy vô hạn |

---

## 6. Metrics

### Code metrics

| Metric | Value |
|--------|-------|
| Total LOC | 1,078 |
| Non-empty non-comment LOC | ~983 |
| Total classes | 24 |
| Total methods (sync) | 50 |
| Total methods (async) | 7 |
| Interfaces/ABC | 2 (`BaseNode`, `BaseWorkflowRepository`) |
| Pydantic models | 6 |
| Enums | 3 |
| Concrete nodes | 7 |
| Persistence impls | 2 |

### Cyclomatic complexity (ước tính)

| File | Complexity drivers | Ước CC |
|------|-------------------|--------|
| engine.py | closures lồng nhau (if/try/except/for), multiple def trong for loop | ~35 ( cao ) |
| condition_node.py | if/elif chain 8 operators + nested dot-path | ~12 |
| llm_node.py | if sync + if async + try/except | ~8 |
| human_review_node.py | if is_resume + for required_fields | ~6 |
| persistence.py | CRUD methods, mỗi method ~3-5 CC | ~5 mỗi method |
| context.py | if key.startswith + try/regex | ~4 |

### Coupling matrix

| Component | Depends On |
|-----------|-----------|
| engine.py | models, context, registry, persistence, graph.state, rag.interfaces, langgraph |
| nodes/* | interfaces, context, registry (+ validation_node → validation.validation_platform) |
| registry.py | interfaces, models |
| persistence.py | models |
| context.py | stdlib only (perfect isolation) |

### External dependencies

```
langgraph >= 0.x (StateGraph, MemorySaver)
langchain_core (RunnableConfig — imported but unused)
pydantic >= 2.x
rag.interfaces.llm.BaseLLMProvider
rag.interfaces.retriever.BaseRetriever
validation.validation_platform
```

---

## 7. Recommendations

### Top 3 improvements có impact lớn nhất

| # | Improvement | Impact | Effort |
|---|-------------|--------|--------|
| **1** | **Fix `render_template()` — thêm `return` trước `re.sub()`** | **Critical** — Hiện tại TẤT CẢ workflow dùng template rendering sẽ trả `None`. LLM prompts, RAG queries, output templates đều fail. | 1 dòng — thêm `return` |
| **2** | **Implement retry logic thật trong engine** | High — `ErrorStrategy.RETRY` hiện chỉ skip. Cần retry loop trong `node_func` với backoff + max_retries từ `NodeDef` | Medium — thay đổi engine closure |
| **3** | **Fix `from_dict` restore internal keys** | High — HITL resume fail vì mất `_llm_provider`/`_retriever`. Cần inject lại từ engine sau from_dict. | Medium — engine.execute() + engine.resume() |

### Nên refactor hay giữ nguyên

| Component | Khuyến nghị | Lý do |
|-----------|-------------|-------|
| **Node registry pattern** | **Giữ nguyên** | Pattern sạch, extensible, plug-and-play. Không cần thay đổi. |
| **node closure factory** | **Refactor** | 80+ dòng closure vi phạm SRP. Tách thành `NodeExecutor` class riêng: `execute_node(node_def, context, execution)`. Dễ test, dễ debug. |
| **JSONFileWorkflowRepository** | **Replace** | Dùng SQLite (`SQLiteWorkflowRepository`) cho production. JSON file không thread-safe, không query được, full file read/write mỗi lần. |
| **HumanReviewNode _is_resume** | **Giữ nguyên logic, rename flag** | `_is_resume` là convention giữa engine và node. OK nhưng nên đặt tên rõ hơn: `_human_review_resumed`. |
| **ConditionNode** | **Refactor validation** | `validate_config` chỉ check `"conditions" in config`. Nên validate mỗi condition có đủ `field/operator/target_node`. |

### Production readiness checklist

| Item | Trạng thái | Hành động cần làm |
|------|-----------|------------------|
| Persistence | ❌ Không thread-safe | Chuyển JSONFile → SQLite (SQLiteSaver hoặc SQLAlchemy) |
| Checkpointer | ⚠️ MemorySaver | MemorySaver mất state khi restart. Dùng SqliteSaver hoặc PostgresSaver. |
| Concurrency | ❌ None | Thêm file lock cho JSON repo, hoặc chuyển DB. |
| Logging | ❌ None | Thêm `ILogger` tracing mỗi node execution, graph compilation. |
| Monitoring | ❌ None | Thêm metrics: node duration, error rate, retry count, workflow SLA. |
| Timeout | ❌ Not enforced | `NodeDef.timeout_seconds` không dùng. Cần `asyncio.wait_for()` trong node_func. |
| Auth/Permission | ❌ None | Workflow execution cần gắn `account_id`, kiểm tra quyền thực thi workflow. |
| Input validation | ⚠️ Pydantic only | `WorkflowDef` valid qua Pydantic, nhưng `NodeDef.config` là `Dict[Any, Any]` — không validate config từng node type ở compile time. |
| Error recovery | ❌ No retry | `ErrorStrategy.RETRY` không retry thực sự. Cần implement. |
| API layer | ❌ Stub | `api/__init__.py` trống. Chưa có REST API để trigger workflow, xem execution, resume. |

---

## Kết luận

Module `workflow` có **kiến trúc sáng** với Registry pattern + LangGraph orchestration. Plugin system cho nodes tốt, dễ mở rộng. 3 vấn đề **critical** cần fix trước production:

1. **`render_template()` return None** — break hầu hết workflow
2. **`from_dict()` mất internal keys** — break HITL resume
3. **Persistence không thread-safe + MemorySaver mất state** — không production-ready

Sau khi fix 3 vấn đề trên, architecture đã đủ tốt để đi lên production với thêm logging + monitoring.
