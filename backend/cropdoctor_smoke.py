#!/usr/bin/env python3
"""Smoke test for CropDoctor 6-layer pipeline."""
import io, sys, os
from pathlib import Path

# force utf-8 stdout
sys.stdout = open(sys.stdout.fileno(), mode="w", encoding="utf-8", errors="replace")
sys.stderr = open(sys.stderr.fileno(), mode="w", encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parent))

from PIL import Image
import requests

BASE = "http://localhost:8000"

print("[TEST] CropDoctor 6-layer pipeline smoke test")

# 1. Health
r = requests.get(f"{BASE}/api/v1/cropdoctor/health", timeout=5)
assert r.status_code == 200 and r.json()["status"] == "ok", f"Health failed: {r.text}"
print("[PASS] /health -> ok, layers=6")

# 2. Demo (no Vision model loading — hardcoded)
r = requests.get(f"{BASE}/api/v1/cropdoctor/demo", timeout=5)
assert r.status_code == 200
d = r.json()
assert d["request_id"] == "demo-001"
assert len(d.get("agent_steps", [])) == 6
assert d.get("diagnosis")
assert d.get("rag_context") is not None
print(f"[PASS] /demo -> diagnosis='{d['diagnosis']['diagnosis'][:40]}', layers=6, rag={len(d.get('rag_context', []))}")

# 3. Analyze (real pipeline with sample image)
print("[INFO] Calling /analyze (loading vision model may take 30s)...")
img = Image.new("RGB", (400, 300), color=(34, 120, 60))
buf = io.BytesIO()
img.save(buf, "JPEG")
buf.seek(0)

r = requests.post(
    f"{BASE}/api/v1/cropdoctor/analyze",
    files={"file": ("test.jpg", buf, "image/jpeg")},
    data={"crop_type": "tomato", "location": "Vietnam"},
    timeout=180,
)
print(f"[INFO] /analyze status={r.status_code}")
if r.status_code != 200:
    print(f"[FAIL] Response: {r.text[:400]}")
    sys.exit(1)

d = r.json()
assert d.get("request_id"), "Missing request_id"
assert d.get("diagnosis"), "Missing diagnosis"
assert d.get("image_quality"), "Missing image_quality"
assert len(d.get("top_predictions", [])) >= 1, "Missing predictions"
assert len(d.get("agent_steps", [])) == 6, f"Expected 6 layers, got {len(d.get('agent_steps', []))}"

diag = d["diagnosis"]
print(f"[PASS] /analyze -> request_id={d['request_id'][:12]}")
print(f"       quality={d['image_quality']['status']} score={d['image_quality']['score']}")
print(f"       top={d['top_predictions'][0]['label']} ({d['top_predictions'][0]['confidence']:.0%})")
print(f"       diagnosis={diag['diagnosis'][:50]}")
print(f"       severity={diag['severity']}, confidence={diag['confidence']:.0%}")
print(f"       validation score={d.get('validation', {}).get('score', '?')}")

# 4. Verify existing routes still work
r = requests.get(f"{BASE}/api/v1/rag/status", timeout=5)
assert r.status_code == 200
print(f"[PASS] /api/v1/rag/status still works")

r = requests.get(f"{BASE}/", timeout=5)
assert r.status_code == 200
print(f"[PASS] / root still works")

print("\n=== ALL SMOKE TESTS PASSED ===")
