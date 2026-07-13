import os
import sqlite3
import json
import logging
import threading
from datetime import datetime
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

_backend_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_data_dir = os.path.join(_backend_root, "data")
os.makedirs(_data_dir, exist_ok=True)
TELEMETRY_DB_PATH = os.path.join(_data_dir, "telemetry.db")

_init_lock = threading.Lock()
_init_done = False


def _get_connection() -> sqlite3.Connection:
    """Create a new thread-local connection with WAL + IMMEDIATE mode."""
    conn = sqlite3.connect(TELEMETRY_DB_PATH, timeout=10)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=5000")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.row_factory = sqlite3.Row
    return conn


def _init_db() -> None:
    """Create tables if they don't exist. Thread-safe via module-level lock."""
    global _init_done
    if _init_done:
        return
    with _init_lock:
        if _init_done:
            return
        try:
            conn = _get_connection()
            try:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS traces (
                        trace_id   TEXT PRIMARY KEY,
                        endpoint   TEXT,
                        user_id    TEXT,
                        total_latency_ms INTEGER,
                        timestamp  TEXT
                    )
                """)
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS spans (
                        span_id        TEXT PRIMARY KEY,
                        trace_id       TEXT,
                        step_name      TEXT,
                        latency_ms     INTEGER,
                        input_tokens   INTEGER,
                        output_tokens  INTEGER,
                        cost_usd       REAL,
                        timestamp      TEXT,
                        FOREIGN KEY (trace_id) REFERENCES traces (trace_id)
                    )
                """)
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS events (
                        event_id    INTEGER PRIMARY KEY AUTOINCREMENT,
                        event_type  TEXT,
                        tenant_id   TEXT,
                        payload     TEXT,
                        timestamp   TEXT
                    )
                """)
                conn.commit()
            finally:
                conn.close()
            _init_done = True
            logger.info("Telemetry DB initialized at %s", TELEMETRY_DB_PATH)
        except Exception as exc:
            logger.error("Failed to init telemetry DB: %s", exc)


class TelemetryDB:
    """Thread-safe telemetry storage using per-call SQLite connections + WAL mode."""

    @staticmethod
    def log_trace(
        trace_id: str,
        endpoint: str,
        user_id: Optional[str] = None,
        total_latency_ms: int = 0,
    ) -> None:
        _init_db()
        try:
            conn = _get_connection()
            try:
                conn.execute(
                    "INSERT OR REPLACE INTO traces (trace_id, endpoint, user_id, total_latency_ms, timestamp) "
                    "VALUES (?, ?, ?, ?, ?)",
                    (trace_id, endpoint, user_id, total_latency_ms, datetime.utcnow().isoformat() + "Z"),
                )
                conn.commit()
            finally:
                conn.close()
        except Exception as exc:
            logger.error("Failed to log trace: %s", exc)

    @staticmethod
    def update_trace_latency(trace_id: str, total_latency_ms: int) -> None:
        _init_db()
        try:
            conn = _get_connection()
            try:
                conn.execute(
                    "UPDATE traces SET total_latency_ms = ? WHERE trace_id = ?",
                    (total_latency_ms, trace_id),
                )
                conn.commit()
            finally:
                conn.close()
        except Exception as exc:
            logger.error("Failed to update trace latency: %s", exc)

    @staticmethod
    def log_span(
        span_id: str,
        trace_id: str,
        step_name: str,
        latency_ms: int = 0,
        input_tokens: int = 0,
        output_tokens: int = 0,
        cost_usd: float = 0.0,
    ) -> None:
        _init_db()
        try:
            conn = _get_connection()
            try:
                conn.execute(
                    "INSERT OR REPLACE INTO spans "
                    "(span_id, trace_id, step_name, latency_ms, input_tokens, output_tokens, cost_usd, timestamp) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (
                        span_id, trace_id, step_name, latency_ms,
                        input_tokens, output_tokens, cost_usd,
                        datetime.utcnow().isoformat() + "Z",
                    ),
                )
                conn.commit()
            finally:
                conn.close()
        except Exception as exc:
            logger.error("Failed to log span: %s", exc)

    @staticmethod
    def log_event(
        event_type: str,
        tenant_id: str,
        payload: Dict[str, Any],
    ) -> None:
        _init_db()
        try:
            payload_str = json.dumps(payload, ensure_ascii=False)
            conn = _get_connection()
            try:
                conn.execute(
                    "INSERT INTO events (event_type, tenant_id, payload, timestamp) VALUES (?, ?, ?, ?)",
                    (event_type, tenant_id, payload_str, datetime.utcnow().isoformat() + "Z"),
                )
                conn.commit()
            finally:
                conn.close()
        except Exception as exc:
            logger.error("Failed to log event: %s", exc)
