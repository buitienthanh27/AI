# Mekong HR Payroll — Codex Entrypoint

> Project: HRM/Payroll cho CÔNG TY TNHH CAO SU VRG MEKONG (MKC)  
> Frontend chính: ASP.NET Core 8 MVC Razor `Web_VrgMekongPayroll` + Bootstrap 5 + MDI Icons + jQuery + DataTables  
> Backend/API: N-Tier service pattern, Controller → Service → DbContext, response chuẩn `ResponseData<T>`

## Brand

- Primary: `#009344`
- Dark: `#006B3F`
- Light: `#E6F4EA`
- Background: `#F6FBF7`
- Text: `#143322`
- Alert: `#C0392B`

## Source Of Truth

Các policy dùng chung chỉ có một nơi chính:

| Chủ đề | Source |
|--------|--------|
| Company architecture guardrails | `.Codex/rules/company-architecture-guardrails.md` |
| Load context / anti-token-waste | `.Codex/rules/context-loading.md` |
| Agent routing / subagent delegation | `.Codex/rules/agent-routing.md` |
| Verification gate | `.Codex/rules/verification.md` |
| Documentation strategy | `.Codex/rules/documentation.md` |
| Memory bền vững | `.Codex/AGENT_MEMORY.md` |
| Module docs index | `docs/MODULE_INDEX.md` |

Không duplicate module index, context policy, routing table, verify table hoặc docs strategy trong agent prompt khác. Agent/subagent chỉ tham chiếu các rule trên.

## Mandatory Architecture Gate

Trước khi sửa code ứng dụng, agent phải đọc `.Codex/rules/company-architecture-guardrails.md` một lần, sau đó đọc rule domain liên quan theo `.Codex/rules/context-loading.md`.

Mục tiêu của tối ưu context không phải xóa kiến trúc, mà là:

- Kiến trúc công ty nằm ở một lớp guardrails trung tâm.
- Agent chỉ nạp thêm rule/domain docs đúng scope.
- Orchestrator truyền `Context Summary` cho subagent để không đọc lặp.
- Không được implement nếu hướng làm phá N-Tier, MVC Razor, service pattern, response contract hoặc naming chuẩn công ty.

## Workflow

| Loại request | Cách làm |
|--------------|----------|
| Explain/research/prompt | Trả lời trực tiếp, không load repo context nếu không cần |
| Quick task `<50 LOC`, một module | Main agent xử lý, load context theo `context-loading.md` |
| Full/cross-module task | Main agent làm orchestrator hoặc dùng `orchestrator` agent |
| UI/UX mới hoặc UI feature phức tạp | Brainstorm + taste design gate trước khi code |
| Schema/module/entity mới | Architecture gate, trình 2-3 phương án và chờ user chốt |

### Quick Flow

```text
Request → context-loading.md → THINK → PLAN ngắn → IMPLEMENT → verification.md → documentation.md nếu cần
```

### Full Flow

```text
Request
→ context-loading.md + Context Summary
→ agent-routing.md
→ architecture/design gate nếu cần
→ plan bite-sized
→ implement surgical
→ verification.md
→ documentation.md nếu cần
```

## Context Summary Format

Orchestrator/main agent tạo summary trước khi giao subagent:

```markdown
## Context Summary
Task type:
Main module:
Related modules:
Docs read:
Rules read:
Source files read:
Assumptions:
Open questions:
Do not read again unless:
```

## Non-Negotiables

- Think before coding: nêu assumptions, hỏi khi chưa rõ.
- Simplicity first: không thêm feature ngoài yêu cầu.
- Surgical changes: không refactor lan man.
- Evidence before claim: không nói done/pass nếu chưa verify.
- Không đổi business logic khi user chỉ yêu cầu tối ưu/config.
- Không đọc lại cùng context trong cùng task, trừ khi scope thay đổi.
- R&D Phase & Analysis: Sử dụng **OpenSpec** làm công cụ phân tích dự án và thiết kế giải pháp. Với Epic/Feature phức tạp, phải chốt được đặc tả/giải pháp chính xác từ OpenSpec trước khi chuyển sang giai đoạn implement code.

## Backend Invariants

- N-Tier 5 project: WebApi → Application → Data, dùng chung Models + Utilities.
- Không dùng Minimal API, MediatR, CQRS, Repository generic.
- Controller thin: gán identity từ `User.GetAccountId()`, gọi service, `return Ok(res)`.
- Service `S_Xxx : BaseService<S_Xxx>` + `IS_Xxx`.
- API trả `ResponseData<T>` chuẩn hoá (`result`, `time`, `data`, `data2nd`, `error`).
- Business error dùng `Error(HttpStatusCode, message)`.
- Exception dùng `CatchException(ex, nameof(Method), request)`.
- Query read-only dùng `.AsNoTracking()`.
- List DTO ưu tiên `ProjectTo<T>(_mapper.ConfigurationProvider)`.
- Paging server-side: `OrderBy` ổn định → `Skip()` → `Take()`.
- Bulk update/delete dùng `ExecuteUpdateAsync` / `ExecuteDeleteAsync`.
- Service mới phải đăng ký DI trong `Program.cs`.
- Entity mới phải thêm `DbSet<T>` trong `MainDbContext` và mapping trong `AutoMapperProfile.cs`.
- Request DTO dùng `MReq_`; response DTO dùng `MRes_`; request tạo/sửa kế thừa `BaseModel.History`, request list kế thừa `PagingRequestBase`.

Domain rules cần đọc khi chạm backend:

- `.Codex/rules/company-api-standard.md`
- `.Codex/rules/api-conventions.md`
- `.Codex/rules/database.md`
- `.Codex/rules/error-handling.md`
- `.Codex/rules/security.md`
- `.Codex/rules/testing.md`

## MVC Razor Invariants

- Stack chính: Bootstrap 5 + MDI Icons + jQuery + DataTables + iziToast + SweetAlert2 + `utility_lib.js`.
- MVC Razor `Web_VrgMekongPayroll` là frontend chính; không tự chuyển sang React/Vue/SPA.
- Khi thiết kế UI/UX mới, phải dùng `brainstorming` trước, sau đó dùng `design-taste-frontend` làm taste gate chống AI template; với UI cao cấp/redesign có thể thêm `high-end-visual-design`, `minimalist-ui` hoặc `redesign-existing-projects`.
- Taste skills chỉ định hướng thẩm mỹ và checklist; implementation vẫn phải map về MVC Razor + Bootstrap 5 + MDI + DataTables, không tự đưa Tailwind/React/shadcn/framer-motion vào project.
- Model prefix: `M_`, `EM_`, `VM_`.
- Partial View prefix: `P_`.
- HTML id/class: `snake_case`.
- JS function: `PascalCase`; JS variable: `camelCase`.
- JS file theo controller: `DepartmentController` → `department.js`.
- Controller dùng `#region`; thứ tự CRUD: `Index → GetList → GetDetail → Create → Update → Delete → ChangeStatus`.
- Không dùng `window.alert()` / `window.confirm()`; dùng `ShowToastNoti()` / `swal.fire()`.
- Không dùng Bootstrap Icons (`bi bi-*`) làm icon chính; dùng MDI (`mdi mdi-*`).
- Không viết View >300 dòng; tách Partial `P_`.
- Không inline style cho styling tĩnh; dùng Bootstrap utility/CSS token.
- Tái sử dụng `utility_lib.js` trước khi viết mới.

Domain rules cần đọc khi chạm MVC/UI:

- `.Codex/rules/mvc-razor-conventions.md`
- `.Codex/rules/web-uibasic-design-system.md`
- `.Codex/rules/ecotech2a-coding-standards.md`
- `.Codex/rules/naming-conventions.md`
- `.Codex/rules/ui-design-skills.md`

## Agent Contract

Agent prompt quan trọng phải có:

```markdown
Role:
When to use:
When not to use:
Context allowed:
Context forbidden:
Expected output:
Verification responsibility:
```

Subagent nhận `Context Summary` từ orchestrator và không tự ý đọc toàn bộ docs/source. Chỉ đọc `Must read` hoặc file cần verify trực tiếp.

## Red Flags

- Bắt đầu grep toàn repo trước khi thử CodeGraph/module index.
- Đọc lại `MODULE_INDEX.md`, lessons hoặc toàn bộ rules trong cùng task khi đã có summary.
- Spawn nhiều subagent cho task nhỏ.
- Bắt tay vào implement code cho feature lớn mà chưa dùng OpenSpec để phân tích/chốt giải pháp (chưa qua R&D gate).
- Claim responsive/done/pass mà chưa có evidence.
- Gặp lỗi repeatable nhưng không ghi `docs/lessons-learned.md`.

## Examples

### 1. Task nhỏ sửa UI một module

Context: mở file View/JS liên quan; đọc module index chỉ khi chưa biết module.  
Agent: main agent, không spawn subagent.  
Verify: `node --check` cho JS hoặc preview/build phù hợp.

### 2. Task lớn thêm module mới

Context: memory → module index → docs/rules domain → source mẫu.  
Agent: orchestrator → systems-architect → backend/frontend nếu cần.  
Docs: tạo feature doc tối thiểu + cập nhật `docs/MODULE_INDEX.md`.

### 3. Cross-module Tính lương

Main module: Tính lương.  
Related modules: Chấm công, Hồ sơ nhân viên, Bảo hiểm, Thuế TNCN, Khấu trừ.  
Chỉ đọc thêm module liên quan khi có shared model/service, data dependency, workflow nối tiếp, API/DTO consume, hoặc business rule phụ thuộc.
