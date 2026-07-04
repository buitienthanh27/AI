from fastapi import APIRouter, HTTPException
from typing import Dict, Any, List
import sqlite3
from observability.database import TELEMETRY_DB_PATH
import json

router = APIRouter()

def get_db():
    conn = sqlite3.connect(TELEMETRY_DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@router.get("/costs", summary="Get cost breakdown")
async def get_costs():
    """
    Returns cost aggregated by endpoint and overall totals.
    """
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            
            # Total Cost and Tokens
            cursor.execute("SELECT SUM(cost_usd) as total_cost, SUM(input_tokens) as total_input, SUM(output_tokens) as total_output FROM spans")
            totals = cursor.fetchone()
            total_cost_usd = totals["total_cost"] or 0.0
            total_tokens = (totals["total_input"] or 0) + (totals["total_output"] or 0)
            
            return {
                "total_cost_usd": total_cost_usd,
                "total_tokens": total_tokens,
                "details": {
                    "input_tokens": totals["total_input"] or 0,
                    "output_tokens": totals["total_output"] or 0
                }
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/traces", summary="List all traces")
async def list_traces(limit: int = 50):
    """
    Returns a list of all traces (without spans).
    """
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM traces ORDER BY timestamp DESC LIMIT ?", (limit,))
            traces = cursor.fetchall()
            return [dict(t) for t in traces]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/traces/{trace_id}", summary="Get trace details")
async def get_trace(trace_id: str):
    """
    Returns a trace and its associated spans for waterfall visualization.
    """
    try:
        with get_db() as conn:
            cursor = conn.cursor()
            
            # Get trace
            cursor.execute("SELECT * FROM traces WHERE trace_id = ?", (trace_id,))
            trace = cursor.fetchone()
            if not trace:
                raise HTTPException(status_code=404, detail="Trace not found")
            
            # Get spans
            cursor.execute("SELECT * FROM spans WHERE trace_id = ? ORDER BY timestamp ASC", (trace_id,))
            spans = cursor.fetchall()
            
            trace_dict = dict(trace)
            trace_dict["spans"] = [dict(span) for span in spans]
            
            return trace_dict
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
