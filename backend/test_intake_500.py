import sys
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

response = client.post(
    "/api/intake", 
    json={"domain_id": "01-healthcare", "text": "Hello, I need help"}
)

print(response.status_code)
print(response.text)
