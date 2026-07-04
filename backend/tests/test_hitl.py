import os
import sys
import pytest
from fastapi.testclient import TestClient
import uuid

# Ensure backend directory is in the path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from main import app

client = TestClient(app)
HEADERS = {"x-api-key": "my-secret-key-123"}

def test_hitl_workflow_lifecycle():
    wf_id = f"wf_hitl_{uuid.uuid4().hex[:8]}"
    wf_def = {
        "id": wf_id,
        "name": "Test HITL Workflow",
        "nodes": [
            {
                "id": "start",
                "name": "Review Node",
                "type": "human_review",
                "config": {
                    "review_prompt": "Please review this.",
                    "required_fields": ["action"]
                }
            }
        ],
        "edges": []
    }

    # 1. Execute workflow -> Should pause
    exec_resp = client.post(
        "/api/v1/workflow/execute",
        json={"workflow_def": wf_def, "initial_input": {}},
        headers=HEADERS
    )
    assert exec_resp.status_code == 200, exec_resp.text
    execution = exec_resp.json()
    assert execution["status"] == "paused"
    assert execution["waiting_node_id"] == "start"
    exec_id = execution["execution_id"]

    # 2. Check pending API
    pending_resp = client.get("/api/v1/workflow/pending", headers=HEADERS)
    assert pending_resp.status_code == 200, pending_resp.text
    pending_list = pending_resp.json()
    assert any(e["execution_id"] == exec_id for e in pending_list), "Execution should be in pending list"

    # 3. Resume with invalid schema (e.g. wrong action enum)
    invalid_resume = client.post(
        f"/api/v1/workflow/executions/{exec_id}/resume",
        json={"action": "INVALID", "comment": "test"},
        headers=HEADERS
    )
    assert invalid_resume.status_code == 422, "Should return 422 for validation error"

    # 3. Resume with APPROVE
    resume_resp = client.post(
        f"/api/v1/workflow/executions/{exec_id}/resume",
        json={
            "action": "APPROVE",
            "comment": "Looks good",
            "override_data": {"user_id": "reviewer_1"}
        },
        headers=HEADERS
    )
    assert resume_resp.status_code == 200, resume_resp.text
    final_exec = resume_resp.json()
    assert final_exec["status"] == "completed", f"Workflow should be completed after resume. Error: {final_exec.get('error', 'None')}"
