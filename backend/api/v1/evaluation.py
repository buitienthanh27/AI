from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional, Dict, Any
import logging
import sqlite3
from memory.database import get_connection

router = APIRouter()
logger = logging.getLogger(__name__)

@router.get("/metrics")
async def get_evaluation_metrics(domain: Optional[str] = Query(None, description="Filter by domain")):
    """
    Retrieve evaluation metrics grouped by prompt_version and domain.
    Calculates the average faithfulness and relevance scores.
    """
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT 
                domain, 
                prompt_version, 
                AVG(faithfulness_score) as avg_faithfulness, 
                AVG(relevance_score) as avg_relevance,
                AVG(latency) as avg_latency,
                COUNT(*) as total_evaluations
            FROM evaluations
        '''
        params = []
        
        if domain:
            query += ' WHERE domain = ?'
            params.append(domain)
            
        query += ' GROUP BY domain, prompt_version ORDER BY domain, prompt_version DESC'
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        results = []
        for row in rows:
            results.append({
                "domain": row["domain"],
                "prompt_version": row["prompt_version"],
                "avg_faithfulness": round(row["avg_faithfulness"] or 0, 2),
                "avg_relevance": round(row["avg_relevance"] or 0, 2),
                "avg_latency": round(row["avg_latency"] or 0, 3),
                "total_evaluations": row["total_evaluations"]
            })
            
        conn.close()
        return {"status": "success", "metrics": results}
        
    except Exception as e:
        logger.error(f"Error retrieving evaluation metrics: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
