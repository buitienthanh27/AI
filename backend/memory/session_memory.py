import sqlite3
from typing import List, Dict, Any
from datetime import datetime
from memory.database import get_connection

class SQLiteSessionMemory:
    """
    SQLite-backed store for conversation history.
    Replaces the old in-memory conversation_store.py.
    """
    
    def add_message(self, session_id: str, role: str, content: str):
        conn = get_connection()
        cursor = conn.cursor()
        timestamp = datetime.utcnow().isoformat()
        
        cursor.execute(
            "INSERT INTO messages (session_id, role, content, timestamp) VALUES (?, ?, ?, ?)",
            (session_id, role, content, timestamp)
        )
        conn.commit()
        conn.close()
        
    def get_history(self, session_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT role, content, timestamp FROM messages WHERE session_id = ? ORDER BY id ASC",
            (session_id,)
        )
        
        rows = cursor.fetchall()
        conn.close()
        
        messages = [{"role": row["role"], "content": row["content"], "timestamp": row["timestamp"]} for row in rows]
        return messages[-limit:]
        
    def format_history_for_llm(self, session_id: str, limit: int = 10) -> str:
        """Format history into a string suitable for passing to LLM."""
        history = self.get_history(session_id, limit)
        if not history:
            return ""
            
        formatted = []
        for msg in history:
            role_str = "User" if msg["role"] == "user" else "Assistant"
            formatted.append(f"{role_str}: {msg['content']}")
            
        return "\n".join(formatted)

# Global singleton to be used across the app
conversation_store = SQLiteSessionMemory()
