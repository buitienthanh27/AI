import sqlite3
import os
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

# Put DB file in the data folder or just next to this file.
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "memory.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    logger.info(f"Initializing SQLite memory database at {DB_PATH}")
    conn = get_connection()
    cursor = conn.cursor()
    
    # Create tables
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    ''')
    
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_messages_session_id ON messages (session_id);
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS entities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT,
            tenant_id TEXT,
            fact TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    ''')
    
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_entities_session_id ON entities (session_id);
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS evaluations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            tenant_id TEXT,
            domain TEXT,
            prompt_version TEXT,
            query TEXT,
            faithfulness_score REAL,
            relevance_score REAL,
            latency REAL,
            timestamp TEXT NOT NULL
        )
    ''')
    
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_evaluations_session_id ON evaluations (session_id);
    ''')
    
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_evaluations_prompt_version ON evaluations (prompt_version);
    ''')
    
    conn.commit()
    conn.close()

# Initialize when module is imported
init_db()
