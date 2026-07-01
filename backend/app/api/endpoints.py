import datetime
import json
import os
import tempfile
import uuid
from typing import Any, Dict, Optional

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, Field

from app.core.customer_config import (
    CustomerConfigUpdate,
    get_customer_config,
    reset_customer_config,
    update_customer_config,
    validate_customer_rules,
)
from app.core.domain_config import DEFAULT_DOMAIN_ID, list_domain_configs, load_domain_config
from app.core.document_parser import document_parser
from app.core.graph import agent_graph, human_review_node
from app.core.rag import rag_db

router = APIRouter()

DB_FILE = "cases_db.json"


def load_db() -> Dict[str, Any]:
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {}
    return {}


def save_db(data: Dict[str, Any]):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def infer_case_title(extracted: Dict[str, Any], fallback: str) -> str:
    configured_title = extracted.get("title")
    if configured_title:
        return str(configured_title)

    for value in extracted.values():
        if isinstance(value, str) and value.strip():
            return value.strip()

    return fallback


class IntakeRequest(BaseModel):
    text: str = ""
    domain_id: str = DEFAULT_DOMAIN_ID
    case_type: Optional[str] = None
    input_data: Dict[str, Any] = Field(default_factory=dict)


class ApprovalRequest(BaseModel):
    request_id: str
    decision: str
    notes: Optional[str] = None
    updated_data: Optional[Dict[str, Any]] = None


class RuleValidationRequest(BaseModel):
    business_rules: Dict[str, Any]


class KnowledgeSearchRequest(BaseModel):
    domain_id: str = DEFAULT_DOMAIN_ID
    query: str
    k: int = 3


@router.get("/domains")
async def get_domains():
    return list_domain_configs()


@router.get("/domains/{domain_id}/form-template")
async def get_domain_form_template(domain_id: str):
    try:
        return load_domain_config(domain_id)["formTemplate"]
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/domains/{domain_id}/mock-data")
async def get_domain_mock_data(domain_id: str):
    try:
        domain_path = load_domain_config(domain_id)["domainPath"]
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    mock_path = os.path.join(domain_path, "mock-data.json")
    if not os.path.exists(mock_path):
        return {"cases": []}

    with open(mock_path, "r", encoding="utf-8") as f:
        return json.load(f)


@router.get("/domains/{domain_id}/assets")
async def get_domain_assets(domain_id: str):
    try:
        config = load_domain_config(domain_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    domain_path = config["domainPath"]
    asset_paths = config["domain"].get("assetPaths", {})
    assets: Dict[str, Any] = {}

    for asset_key, relative_path in asset_paths.items():
        asset_path = os.path.join(domain_path, relative_path)
        if not os.path.exists(asset_path):
            continue

        if relative_path.endswith(".json") or relative_path.endswith(".geojson"):
            with open(asset_path, "r", encoding="utf-8") as f:
                assets[asset_key] = json.load(f)
        else:
            with open(asset_path, "r", encoding="utf-8") as f:
                assets[asset_key] = f.read()

    return assets


@router.get("/domains/{domain_id}/customer-config")
async def get_domain_customer_config(domain_id: str):
    try:
        load_domain_config(domain_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    return get_customer_config(domain_id)


@router.put("/domains/{domain_id}/customer-config")
async def update_domain_customer_config(domain_id: str, req: CustomerConfigUpdate):
    try:
        load_domain_config(domain_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    if req.business_rules is not None:
        validation = validate_customer_rules(req.business_rules)
        if not validation["is_valid"]:
            raise HTTPException(status_code=400, detail=validation)

    return update_customer_config(domain_id, req)


@router.post("/domains/{domain_id}/customer-config/validate")
async def validate_domain_customer_config(domain_id: str, req: RuleValidationRequest):
    try:
        load_domain_config(domain_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    return validate_customer_rules(req.business_rules)


@router.post("/domains/{domain_id}/customer-config/reset")
async def reset_domain_customer_config(domain_id: str):
    try:
        load_domain_config(domain_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    return reset_customer_config(domain_id)


@router.post("/intake")
async def process_intake(req: IntakeRequest):
    case_id = str(uuid.uuid4())
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()

    try:
        config = load_domain_config(req.domain_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    initial_state = {
        "domain_id": req.domain_id,
        "case_type": req.case_type or config["domain"].get("defaultCaseType", "generic_case"),
        "form_text": req.text,
        "input_data": req.input_data,
        "extracted_data": {},
        "validation_results": {},
        "risk_flags": [],
        "recommendations": [],
        "human_approval": "pending",
        "status": "intake",
        "audit_logs": [],
    }

    try:
        final_state = agent_graph.invoke(initial_state)
        extracted = final_state["extracted_data"]
        title = infer_case_title(extracted, config["domain"]["displayName"])

        db = load_db()
        db[case_id] = {
            "id": case_id,
            "domain_id": req.domain_id,
            "domain_name": config["domain"]["displayName"],
            "case_type": final_state["case_type"],
            "title": title,
            "priority": "normal",
            "form_text": req.text,
            "input_data": req.input_data,
            "extracted_data": extracted,
            "validation_results": final_state["validation_results"],
            "risk_flags": final_state["risk_flags"],
            "recommendations": final_state["recommendations"],
            "human_approval": final_state["human_approval"],
            "approval_status": final_state["human_approval"],
            "status": final_state["status"],
            "audit_logs": final_state["audit_logs"],
            "created_at": now,
            "updated_at": now,
        }
        save_db(db)
        return db[case_id]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi xử lý agent: {str(e)}")


@router.post("/approve")
async def approve_request(req: ApprovalRequest):
    db = load_db()
    if req.request_id not in db:
        raise HTTPException(status_code=404, detail="Không tìm thấy case.")

    if req.decision not in {"approved", "rejected"}:
        raise HTTPException(status_code=400, detail="Decision must be approved or rejected.")

    record = db[req.request_id]
    if req.updated_data:
        record["extracted_data"] = req.updated_data

    record["human_approval"] = req.decision
    record["approval_status"] = req.decision
    if req.notes:
        record["approval_notes"] = req.notes

    try:
        current_state = {
            "domain_id": record.get("domain_id", DEFAULT_DOMAIN_ID),
            "case_type": record.get("case_type", "generic_case"),
            "form_text": record.get("form_text", ""),
            "input_data": record.get("input_data", {}),
            "extracted_data": record["extracted_data"],
            "validation_results": record["validation_results"],
            "risk_flags": record.get("risk_flags", []),
            "recommendations": record.get("recommendations", []),
            "human_approval": req.decision,
            "status": record["status"],
            "audit_logs": record["audit_logs"],
        }

        final_state = human_review_node(current_state)
        record["status"] = final_state["status"]
        record["audit_logs"] = final_state.get("audit_logs", record["audit_logs"])
        record["updated_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()

        db[req.request_id] = record
        save_db(db)
        return record
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi xử lý duyệt: {str(e)}")


@router.get("/requests")
async def get_requests():
    db = load_db()
    return sorted(db.values(), key=lambda item: item.get("created_at", ""), reverse=True)


@router.get("/requests/{case_id}")
async def get_request(case_id: str):
    db = load_db()
    if case_id not in db:
        raise HTTPException(status_code=404, detail="Không tìm thấy case.")
    return db[case_id]


@router.get("/knowledge-base/documents")
async def list_knowledge_documents(domain_id: Optional[str] = None):
    if domain_id:
        try:
            load_domain_config(domain_id)
        except ValueError as e:
            raise HTTPException(status_code=404, detail=str(e))

    return rag_db.list_documents(domain_id)


@router.post("/knowledge-base/search")
async def search_knowledge_base(req: KnowledgeSearchRequest):
    try:
        load_domain_config(req.domain_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    return rag_db.similarity_search(req.query, k=req.k, metadata_filter={"domain_id": req.domain_id})


@router.delete("/knowledge-base/documents/{document_id}")
async def delete_knowledge_document(document_id: str):
    deleted = rag_db.delete_document(document_id)
    if deleted == 0:
        raise HTTPException(status_code=404, detail="Không tìm thấy tài liệu RAG.")
    return {"status": "success", "document_id": document_id, "deleted_chunks": deleted}

def _split_knowledge_text(raw_text: str) -> list[str]:
    return [p.strip() for p in raw_text.split("\n\n") if p.strip()]


@router.post("/knowledge-base/upload")
async def upload_document(
    text: str = Form(""),
    source_name: str = Form(...),
    domain_id: str = Form(DEFAULT_DOMAIN_ID),
    file: Optional[UploadFile] = File(None),
):
    try:
        load_domain_config(domain_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    try:
        text_parts = [text.strip()] if text.strip() else []
        parsed_file: Optional[Dict[str, Any]] = None

        if file and file.filename:
            content = await file.read()
            if content:
                suffix = os.path.splitext(file.filename)[1] or ".txt"
                temp_path = ""
                try:
                    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
                        temp_file.write(content)
                        temp_path = temp_file.name

                    parsed = document_parser.parse(
                        temp_path,
                        file.content_type or suffix.lstrip(".").lower(),
                    )
                finally:
                    if temp_path and os.path.exists(temp_path):
                        os.remove(temp_path)

                parsed_text = str(parsed.get("text", "")).strip()
                if parsed_text:
                    text_parts.append(parsed_text)

                parsed_file = {
                    "file_name": file.filename,
                    "content_type": file.content_type,
                    "parser_type": parsed.get("type"),
                    "page_count": parsed.get("page_count"),
                    "row_count": parsed.get("row_count"),
                    "feature_count": parsed.get("feature_count"),
                    "error": parsed.get("error"),
                }

        paragraphs = _split_knowledge_text("\n\n".join(text_parts))
        if not paragraphs:
            raise HTTPException(status_code=400, detail="Text or a parseable file is required.")

        metadatas = []
        for i in range(len(paragraphs)):
            metadata = {"source": source_name, "domain_id": domain_id, "chunk_index": i}
            if parsed_file:
                metadata["file_name"] = parsed_file["file_name"]
                metadata["file_type"] = parsed_file.get("parser_type")
            metadatas.append(metadata)

        document_id = rag_db.add_documents(paragraphs, metadatas)
        return {
            "status": "success",
            "message": f"Đã học xong {len(paragraphs)} đoạn tài liệu từ {source_name}",
            "domain_id": domain_id,
            "document_id": document_id,
            "chunks": len(paragraphs),
            "parsed_file": parsed_file,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi nạp tài liệu: {str(e)}")


class DomainClassifyRequest(BaseModel):
    text: str

@router.post("/classify-domain")
async def classify_domain(req: DomainClassifyRequest):
    """Auto-detect domain từ input text bằng PyTorch classifier."""
    text = req.text
    if not text.strip():
        raise HTTPException(400, "Text is required")

    try:
        from app.core.domain_classifier import domain_classifier
        result = domain_classifier.predict(text)
        return result
    except Exception as e:
        raise HTTPException(500, f"Error classifying domain: {str(e)}")


@router.post("/train-classifier")
async def train_classifier():
    """Train domain classifier từ mock data (demo only)."""
    try:
        from app.core.domain_classifier import domain_classifier
        from app.core.domain_config import _domain_root
        domain_classifier.train_from_mock_data(str(_domain_root()))
        return {"status": "trained"}
    except Exception as e:
        raise HTTPException(500, f"Error training classifier: {str(e)}")
