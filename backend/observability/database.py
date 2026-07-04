import os
import sqlite3
import json
import logging
from datetime import datetime
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# Make logs dir at backend root for telemetry
backend_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
log_dir = os.path.join(backend_root, "logs")
os.makedirs(log_dir, exist_ok=True)
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(DATA_DIR, exist_ok=True)
TELEMETRY_DB_PATH = os.path.join(DATA_DIR, "telemetry.db")

def get_connection():
    return sqlite3.connect(TELEMETRY_DB_PATH)

def init_db():
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            
            # Traces table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS traces (
                    trace_id TEXT PRIMARY KEY,
                    endpoint TEXT,
                    user_id TEXT,
                    total_latency_ms INTEGER,
                    timestamp TEXT
                )
            """)
            
            # Spans table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS spans (
                    span_id TEXT PRIMARY KEY,
                    trace_id TEXT,
                    step_name TEXT,
                    latency_ms INTEGER,
                    input_tokens INTEGER,
                    output_tokens INTEGER,
                    cost_usd REAL,
                    timestamp TEXT,
                    FOREIGN KEY (trace_id) REFERENCES traces (trace_id)
                )
            """)
            
            # Events table (replaces audit logger)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS events (
                    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_type TEXT,
                    tenant_id TEXT,
                    payload TEXT,
                    timestamp TEXT
                )
            """)
            
            conn.commit()
    except Exception as e:
        logger.error(f"Failed to initialize telemetry database: {e}")

# Initialize db on module load
init_db()

class TelemetryDB:
    @staticmethod
    def log_trace(trace_id: str, endpoint: str, user_id: Optional[str] = None, total_latency_ms: int = 0):
        try:
            timestamp = datetime.utcnow().isoformat() + "Z"
            with get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO traces (trace_id, endpoint, user_id, total_latency_ms, timestamp) VALUES (?, ?, ?, ?, ?)",
                    (trace_id, endpoint, user_id, total_latency_ms, timestamp)
                )
                conn.commit()
        except Exception as e:
            logger.error(f"Failed to log trace: {e}")

    @staticmethod
    def update_trace_latency(trace_id: str, total_latency_ms: int):
        try:
            with get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "UPDATE traces SET total_latency_ms = ? WHERE trace_id = ?",
                    (total_latency_ms, trace_id)
                )
                conn.commit()
        except Exception as e:
            logger.error(f"Failed to update trace latency: {e}")

    @staticmethod
    def log_span(span_id: str, trace_id: str, step_name: str, latency_ms: int = 0, input_tokens: int = 0, output_tokens: int = 0, cost_usd: float = 0.0):
        try:
            timestamp = datetime.utcnow().isoformat() + "Z"
            with get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO spans (span_id, trace_id, step_name, latency_ms, input_tokens, output_tokens, cost_usd, timestamp) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (span_id, trace_id, step_name, latency_ms, input_tokens, output_tokens, cost_usd, timestamp)
                )
                conn.commit()
        except Exception as e:
            logger.error(f"Failed to log span: {e}")

    @staticmethod
    def log_event(event_type: str, tenant_id: str, payload: Dict[str, Any]):
        try:
            timestamp = datetime.utcnow().isoformat() + "Z"
            payload_str = json.dumps(payload, ensure_ascii=False)
            with get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO events (event_type, tenant_id, payload, timestamp) VALUES (?, ?, ?, ?)",
                    (event_type, tenant_id, payload_str, timestamp)
                )
                conn.commit()
        except Exception as e:
            logger.error(f"Failed to log event: {e}")
