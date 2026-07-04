import json
import logging
from datetime import datetime
from typing import List
from memory.database import get_connection
from rag.interfaces.llm import BaseLLMProvider

logger = logging.getLogger(__name__)

class MemoryExtractor:
    def __init__(self, llm: BaseLLMProvider):
        self.llm = llm

    def extract_and_store(self, session_id: str, tenant_id: str, user_message: str):
        """Extract facts from user message and store in DB."""
        prompt = (
            f"Bạn là một hệ thống trích xuất thông tin (Fact Extraction).\n"
            f"Tin nhắn của người dùng: '{user_message}'\n"
            f"Hãy trích xuất những thông tin cá nhân, sở thích, hoặc sự thật quan trọng về người dùng từ tin nhắn trên.\n"
            f"Chỉ trả về một mảng JSON chứa các chuỗi sự thật (facts), ví dụ: [\"Nông trại có 10 hecta\", \"Thích báo cáo tiếng Việt\"].\n"
            f"Nếu không có thông tin gì đáng nhớ, trả về mảng rỗng [].\n"
            f"Chỉ trả về đúng định dạng JSON, không giải thích."
        )
        
        try:
            response = self.llm.generate(prompt=prompt)
            if response.startswith("```json"):
                response = response.replace("```json", "").replace("```", "").strip()
            elif response.startswith("```"):
                response = response.replace("```", "").strip()
                
            facts = json.loads(response)
            if isinstance(facts, list) and len(facts) > 0:
                conn = get_connection()
                cursor = conn.cursor()
                timestamp = datetime.utcnow().isoformat()
                for fact in facts:
                    if isinstance(fact, str):
                        cursor.execute(
                            "INSERT INTO entities (session_id, tenant_id, fact, timestamp) VALUES (?, ?, ?, ?)",
                            (session_id, tenant_id, fact, timestamp)
                        )
                conn.commit()
                conn.close()
                logger.info(f"Extracted and stored {len(facts)} facts for session {session_id}")
        except Exception as e:
            logger.warning(f"Failed to extract memory: {e}")

    def get_facts(self, session_id: str) -> List[str]:
        """Retrieve facts for a session."""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT fact FROM entities WHERE session_id = ?", (session_id,))
        rows = cursor.fetchall()
        conn.close()
        return [row["fact"] for row in rows]
