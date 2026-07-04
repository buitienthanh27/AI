from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_api_v1_rag_status():
    response = client.get("/api/v1/rag/status")
    assert response.status_code == 200

def test_api_v1_workflow_node_types():
    response = client.get("/api/v1/workflow/node-types")
    assert response.status_code == 200
