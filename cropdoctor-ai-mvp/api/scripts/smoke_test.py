"""Smoke test for CropDoctor AI MVP.

Run this AFTER starting uvicorn:
    cd api
    uvicorn main:app --reload --port 8000

Then in another terminal:
    python scripts/smoke_test.py
"""

import requests

BASE = "http://localhost:8000"


def test_health():
    r = requests.get(f"{BASE}/health", timeout=5)
    assert r.status_code == 200, f"Health failed: {r.status_code}"
    data = r.json()
    assert data["status"] == "ok"
    print("✓ /health OK")


def test_model_report():
    r = requests.get(f"{BASE}/api/model/report", timeout=5)
    assert r.status_code == 200
    data = r.json()
    assert data["vision_model"].endswith("resnet50") or data["status"] == "pretrained_baseline"
    print("✓ /api/model/report OK")


def test_demo_case():
    r = requests.get(f"{BASE}/api/demo-case", timeout=5)
    assert r.status_code == 200
    data = r.json()
    assert "top_predictions" in data
    assert "agent_logs" in data
    print("✓ /api/demo-case OK")


def test_analysis(image_path: str):
    with open(image_path, "rb") as f:
        r = requests.post(
            f"{BASE}/api/analyze?crop_type=tomato&location=Vietnam",
            files={"file": ("test.jpg", f.read(), "image/jpeg")},
            timeout=120,
        )
    assert r.status_code == 200, f"Analyze failed: {r.status_code} — {r.text[:200]}"
    data = r.json()
    assert "top_predictions" in data
    assert "diagnosis" in data
    assert "agent_logs" in data
    assert len(data["top_predictions"]) > 0
    print(f"✓ /api/analyze OK  →  {data['top_predictions'][0]['label']} "
          f"({data['top_predictions'][0]['confidence']})")


if __name__ == "__main__":
    print("--- CropDoctor AI Smoke Test ---")
    test_health()
    test_model_report()
    test_demo_case()
    print("\n--- Analysis with image (skip if no image) ---")
    import sys
    if len(sys.argv) > 1:
        test_analysis(sys.argv[1])
    else:
        print("  (skip: pass an image path as argument)")
    print("\n✅ All smoke tests passed.")
