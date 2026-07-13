# Registries RAG Hardening

> **Last updated:** 2026-07-08
> **Owner:** Codex
> **Status:** Review

## 1. Overview

### Purpose
This change hardens `registries/CapabilityRegistry` for RAG and evaluation flows. It reduces repeated disk scans, caches workflow module imports, and prevents RAG evaluator prompt loading from failing the whole evaluation when a registry or prompt path is unavailable.

### Scope
- Add a shared process-wide capability registry factory.
- Add workflow module caching inside each `CapabilityRegistry` instance.
- Add safe fallback behavior for `LLMJudgeEvaluator._get_prompt`.
- Route RAG evaluation, agriculture workflow execution, and system capability endpoint through the shared registry.

### Out of scope
- Removing the `registries/__init__.py` path bootstrap.
- Full manifest schema validation with Pydantic or JSON Schema.
- Runtime hot-reload API endpoint.

## 2. Business Rules

| ID | Rule | Description |
|----|------|-------------|
| BR-01 | Registry reuse | Runtime callers should use `get_capability_registry()` when they do not need an isolated test instance. |
| BR-02 | Safe RAG prompt fallback | If a domain capability, pack path, or prompt file cannot be resolved, the evaluator must use the default prompt. |
| BR-03 | Pack boundary | Evaluator prompt files must be loaded only from inside the selected domain pack path. |
| BR-04 | Backward compatibility | Existing direct `CapabilityRegistry()` construction remains supported for tests and isolated scans. |

## 3. Flow

```text
RAG evaluator / system API / agriculture workflow
    -> get_capability_registry()
    -> shared CapabilityRegistry instance
    -> manifest + UI schemas loaded once per process/path
    -> workflow modules cached per registry instance
    -> evaluator prompt loaded from pack prompts/evaluator/*.md
    -> fallback prompt used when registry or prompt is unavailable
```

## 4. Code Structure

| File | Role |
|------|------|
| `backend/registries/capability_registry.py` | Shared registry factory, workflow cache, refresh support, safer pack scanning. |
| `backend/rag/evaluation/llm_judge.py` | Uses shared registry by default and falls back safely when prompt lookup fails. |
| `backend/main.py` | `/api/system/capabilities` uses shared registry. |
| `backend/domain_packs/agriculture/agent.py` | Workflow execution uses shared registry. |
| `backend/run_evaluations.py` | Evaluation runner uses shared registry and dependency-managed LLM provider. |
| `backend/tests/test_capability_registry.py` | Singleton regression coverage. |
| `backend/tests/test_capability_decoupling.py` | Workflow module cache regression coverage. |
| `backend/tests/test_dependencies.py` | RAG evaluator registry and prompt fallback regression coverage. |

## 5. Key Logic

### `get_capability_registry(packs_dir=None, force_reload=False)`

- Normalizes the target `packs_dir`.
- Reuses a process-wide `CapabilityRegistry` when the path is unchanged.
- Creates a new instance when `force_reload=True` or the pack path changes.
- Protected by a `threading.Lock` for safe concurrent access.

### `CapabilityRegistry.get_workflow(pack_id, workflow_name)`

- Checks capability existence.
- Builds the conventional module path: `domain_packs.{pack_id}.workflows.{workflow_name}`.
- Imports the module once per registry instance.
- Calls the first `build_*_workflow` function found in the module.

### `LLMJudgeEvaluator._get_prompt(domain, prompt_type, fallback_prompt)`

- Returns fallback for `default` domain.
- Catches registry lookup failures.
- Requires a valid `cap["path"]`.
- Normalizes the prompt path and rejects paths outside the pack directory.
- Reads `prompts/evaluator/{prompt_type}.md` when present.
- Returns fallback when any prompt lookup step fails.

## 6. Validation & Error Handling

| Case | Handling |
|------|----------|
| Missing `domain_packs` directory | Log error and return an empty registry. |
| Invalid manifest shape | Skip pack and log warning. |
| Missing manifest `id` | Skip pack and log warning. |
| Broken UI schema file | Log error and continue loading the pack. |
| Workflow import failure | Log error and return `None`. |
| Workflow builder failure | Log error and return `None`. |
| Registry failure during RAG prompt lookup | Log error and use fallback prompt. |
| Prompt path outside pack path | Log error and use fallback prompt. |

## 7. Test Cases

| Test | Expected |
|------|----------|
| `test_capability_registry_singleton_reuses_instance` | Same registry object is reused for the same pack directory. |
| `test_capability_registry_caches_workflow_modules` | Repeated workflow lookup imports the workflow module only once per registry. |
| `test_llm_judge_uses_shared_capability_registry_by_default` | Evaluator uses `get_capability_registry()` when no registry is injected. |
| `test_llm_judge_prompt_falls_back_when_registry_errors` | Prompt lookup returns fallback instead of raising. |
| Existing registry tests | Agriculture pack and all known packs still load. |

## 8. Notes & TODOs

- Next production step: add explicit manifest schema validation for `id`, `name`, `version`, `capabilities`, workflows, and prompt metadata.
- Consider a small admin-only reload endpoint if domain packs will be deployed without process restart.
- Keep direct `CapabilityRegistry()` available for test isolation and one-off scans.
