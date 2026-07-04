import datetime
import time
from typing import Any, Dict, List, Optional, Tuple, TypedDict

from langgraph.graph import END, StateGraph
from pydantic import BaseModel, Field, create_model

from app.core.customer_config import apply_customer_overrides
from app.core.domain_config import DEFAULT_DOMAIN_ID, load_domain_config
from app.core.llm import llm_service
from app.core.rag import rag_db
import asyncio
try:
    from validation import validation_platform
except ImportError:
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    from validation import validation_platform


class AgentState(TypedDict):
    domain_id: str
    case_type: str
    form_text: str
    input_data: Dict[str, Any]
    extracted_data: Dict[str, Any]
    validation_results: Dict[str, Any]
    risk_flags: List[Dict[str, Any]]
    recommendations: List[str]
    human_approval: Optional[str]
    status: str
    audit_logs: List[Dict[str, Any]]


def add_audit_log(state: AgentState, message: str, step: str) -> List[Dict[str, Any]]:
    logs = list(state.get("audit_logs", []))
    logs.append(
        {
            "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
            "step": step,
            "message": message,
        }
    )
    return logs


def _field_type(field_type: str) -> Any:
    type_map = {
        "string": str,
        "integer": int,
        "number": float,
        "boolean": bool,
        "array_string": List[str],
        "array_object": List[Dict[str, Any]],
        "object": Dict[str, Any],
    }
    return type_map.get(field_type, str)


def build_extraction_model(extraction_schema: Dict[str, Any]) -> type[BaseModel]:
    fields: Dict[str, Tuple[Any, Any]] = {}
    for schema_field in extraction_schema.get("fields", []):
        name = schema_field["name"]
        python_type = _field_type(schema_field.get("type", "string"))
        default = schema_field.get("default", "")
        description = schema_field.get("description", name)
        fields[name] = (python_type, Field(default=default, description=description))

    return create_model(extraction_schema.get("title", "DomainExtractionResult"), **fields)


def _extract_title(extracted: Dict[str, Any], domain_name: str) -> str:
    configured_title = extracted.get("title")
    if configured_title:
        return str(configured_title)

    for value in extracted.values():
        if isinstance(value, str) and value.strip():
            return value.strip()

    return f"{domain_name} case"


def _rag_sources(search_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    sources = []
    for doc in search_results:
        metadata = doc.get("metadata", {})
        sources.append(
            {
                "source_name": metadata.get("source", "Unknown source"),
                "document_id": metadata.get("document_id"),
                "chunk_id": metadata.get("chunk_id"),
                "chunk_index": metadata.get("chunk_index"),
                "score": round(float(doc.get("score", 0)), 4),
                "text_preview": str(doc.get("text", ""))[:280],
            }
        )
    return sources


def extract_node(state: AgentState) -> Dict[str, Any]:
    domain_id = state.get("domain_id") or DEFAULT_DOMAIN_ID
    config = apply_customer_overrides(load_domain_config(domain_id))
    domain = config["domain"]
    text = state.get("form_text", "")
    input_data = state.get("input_data", {})
    logs = add_audit_log(
        state,
        f"Bắt đầu trích xuất dữ liệu cho domain {domain['displayName']}.",
        "extraction",
    )

    extraction_model = build_extraction_model(config["extractionSchema"])
    system_prompt = (
        f"Bạn là AI chuyên trích xuất dữ liệu cho domain {domain['displayName']}.\n"
        "Hãy trả về JSON đúng schema được cấu hình. Chỉ trích xuất dữ kiện có trong input, "
        "không tự bịa dữ liệu còn thiếu.\n\n"
        f"{config['prompts']}"
    )

    source_text = text.strip()
    if input_data:
        source_text = f"{source_text}\n\nDữ liệu form có cấu trúc:\n{input_data}"

    # STEP 1: PyTorch NER pre-extraction (fast, deterministic)
    pre_extracted = {}
    try:
        from app.core.ner_extractor import ner_extractor
        entities = ner_extractor.extract_entities(source_text)
        pre_extracted = ner_extractor.entities_to_pre_extraction(
            entities, config["extractionSchema"].get("fields", [])
        )
        logs.append({
            "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
            "step": "ner_extraction",
            "message": f"NER trích xuất {len(entities)} entities: {[e['label'] for e in entities]}",
        })
    except Exception as e:
        logs.append({
            "timestamp": datetime.datetime.now().strftime("%H:%M:%S"), 
            "step": "ner_extraction",
            "message": f"NER skipped: {str(e)}"
        })

    # STEP 2: LLM structured extraction (fill gaps + verify)
    enhanced_prompt = system_prompt
    if pre_extracted:
        enhanced_prompt += (
            f"\n\nNER đã pre-extract các field sau, hãy verify và bổ sung (giữ nguyên nếu thấy hợp lý):\n"
            f"{pre_extracted}"
        )

    start_time = time.time()
    result = llm_service.extract_structured_data(source_text, extraction_model, enhanced_prompt)
    duration_ms = int((time.time() - start_time) * 1000)
    extracted = result.model_dump()

    # Merge: NER fills missing
    for key, value in pre_extracted.items():
        if extracted.get(key) in [None, "", [], {}]:
            extracted[key] = value

    for key, value in input_data.items():
        if extracted.get(key) in [None, "", [], {}]:
            extracted[key] = value

    logs.append(
        {
            "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
            "step": "extraction",
            "message": (
                f"Trích xuất hoàn tất bằng {llm_service.provider}/{llm_service.model_name}: "
                f"{_extract_title(extracted, domain['displayName'])}."
            ),
            "provider": llm_service.provider,
            "model": llm_service.model_name,
            "duration_ms": duration_ms,
        }
    )

    return {
        "domain_id": domain_id,
        "case_type": state.get("case_type") or domain.get("defaultCaseType", "generic_case"),
        "extracted_data": extracted,
        "status": "validating",
        "audit_logs": logs,
    }


def validate_node(state: AgentState) -> Dict[str, Any]:
    domain_id = state.get("domain_id") or DEFAULT_DOMAIN_ID
    config = apply_customer_overrides(load_domain_config(domain_id))
    domain = config["domain"]
    data = state["extracted_data"]
    logs = add_audit_log(
        state,
        f"Bắt đầu kiểm tra rule cấu hình cho domain {domain['displayName']}.",
        "validation",
    )

    # Call new Validation Platform
    val_context = {"domain_id": domain_id}
    # Run async validation synchronously since this node is currently sync
    loop = asyncio.get_event_loop()
    if loop.is_running():
        # Fallback if already in event loop, but langgraph usually supports async nodes.
        # Assuming we can just use asyncio.run in a thread, or block. For safety:
        # Actually, langgraph supports async natively if we make the node async.
        # Let's keep it simple with asyncio.run if there's no loop, or create task.
        pass
    report = asyncio.run(validation_platform.validate(data, config.get("businessRules", {}), val_context))
    
    validation_results = report.model_dump()
    # To match previous output shape for downstream
    validation_results["errors"] = [v["message"] for v in report.violations if v.get("severity", "high") in ["high", "critical"]]
    validation_results["warnings"] = [w["message"] for w in report.warnings]
    validation_results["readiness_score"] = report.score
    
    risk_flags = [f.model_dump() for f in report.risk_flags]
    recommendations = []
    for f in risk_flags:
        if f.get("suggested_action"):
            recommendations.append(f["suggested_action"])

    search_query = f"{domain['displayName']} policy business rule {_extract_title(data, domain['displayName'])}"
    search_results = rag_db.similarity_search(search_query, k=3, metadata_filter={"domain_id": domain_id})
    rag_context = "\n".join([doc["text"] for doc in search_results])
    sources = _rag_sources(search_results)

    if search_results:
        logs.append(
            {
                "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
                "step": "rag_search",
                "message": f"Tìm thấy {len(search_results)} đoạn tài liệu chính sách liên quan.",
            }
        )

    validation_results["rag_reference"] = (
        rag_context[:700] if rag_context else "Không tìm thấy chính sách liên quan trực tiếp."
    )
    validation_results["rag_sources"] = sources

    logs.append(
        {
            "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
            "step": "validation",
            "message": (
                f"Kiểm tra hoàn tất. Lỗi: {len(validation_results.get('errors', []))}, "
                f"cảnh báo: {len(validation_results.get('warnings', []))}, "
                f"readiness: {validation_results.get('readiness_score', report.score)}%."
            ),
        }
    )

    return {
        "validation_results": validation_results,
        "risk_flags": risk_flags,
        "recommendations": recommendations,
        "status": "pending_approval",
        "audit_logs": logs,
    }


def human_review_node(state: AgentState) -> Dict[str, Any]:
    approval = state.get("human_approval")
    logs = list(state.get("audit_logs", []))

    if approval == "approved":
        logs.append(
            {
                "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
                "step": "human_review",
                "message": "Người phụ trách đã duyệt case.",
            }
        )
        return {"status": "completed", "audit_logs": logs}

    if approval == "rejected":
        logs.append(
            {
                "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
                "step": "human_review",
                "message": "Người phụ trách đã từ chối case.",
            }
        )
        return {"status": "completed", "audit_logs": logs}

    return {"status": "pending_approval"}


def build_graph():
    builder = StateGraph(AgentState)
    builder.add_node("extract", extract_node)
    builder.add_node("validate", validate_node)
    builder.add_node("human_review", human_review_node)
    builder.set_entry_point("extract")
    builder.add_edge("extract", "validate")
    builder.add_edge("validate", "human_review")
    builder.add_edge("human_review", END)
    return builder.compile()


agent_graph = build_graph()
