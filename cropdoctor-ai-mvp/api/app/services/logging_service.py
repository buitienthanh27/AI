import json
from datetime import datetime, timezone
from pathlib import Path

LOG_PATH = Path(__file__).resolve().parents[1] / "storage" / "agent_logs.jsonl"
LOG_PATH.parent.mkdir(parents=True, exist_ok=True)


def append_log(request_id: str, logs: list):
    record = {
        "request_id": request_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "logs": logs,
    }
    with LOG_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def read_recent_logs(limit: int = 50):
    if not LOG_PATH.exists():
        return []
    lines = LOG_PATH.read_text(encoding="utf-8").splitlines()[-limit:]
    return [json.loads(line) for line in lines if line.strip()]
