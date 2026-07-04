import os
import sys
import pytest
from fastapi.testclient import TestClient
import sqlite3

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))

from backend.main import app

client = TestClient(app)
API_KEY = os.getenv("API_KEY_SECRET", "my-secret-key-123")

def test_observability_tracing_and_cost():
    # 1. Send a Chat Request
    headers = {
        "X-API-Key": API_KEY,
        "x-user-id": "test_user_123"
    }
    chat_payload = {
        "query": "Làm thế nào để trồng lúa năng suất cao?",
        "top_k": 3,
        "session_id": "test_session_1",
        "tenant_id": "tenant_1"
    }
    
    response = client.post("/api/rag/chat/agriculture", json=chat_payload, headers=headers)
    assert response.status_code == 200, f"Chat failed: {response.text}"
    
    # 2. Extract Trace ID from response headers
    trace_id = response.headers.get("x-trace-id")
    assert trace_id is not None, "X-Trace-Id header is missing"
    
    # 3. Verify Trace in Observability API
    trace_resp = client.get(f"/api/observability/traces/{trace_id}")
    assert trace_resp.status_code == 200
    trace_data = trace_resp.json()
    
    assert trace_data["trace_id"] == trace_id
    assert trace_data["user_id"] == "test_user_123"
    assert trace_data["endpoint"] == "/api/rag/chat/agriculture"
    
    # Check if there are spans (at least 1 for LLM Generation)
    spans = trace_data.get("spans", [])
    assert len(spans) > 0, "No spans recorded for the trace"
    
    llm_span = next((span for span in spans if "LLM" in span["step_name"]), None)
    assert llm_span is not None, "No LLM generation span found"
    assert llm_span["cost_usd"] > 0, "Cost should be greater than 0"
    
    # 4. Verify Total Costs API
    costs_resp = client.get("/api/observability/costs")
    assert costs_resp.status_code == 200
    costs_data = costs_resp.json()
    
    assert "total_cost_usd" in costs_data
    assert costs_data["total_cost_usd"] > 0
    assert costs_data["total_tokens"] > 0

    print("Observability test passed successfully!")

if __name__ == "__main__":
    test_observability_tracing_and_cost()
