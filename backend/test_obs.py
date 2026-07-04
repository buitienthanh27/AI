import sqlite3
from observability.database import TELEMETRY_DB_PATH
import json

conn = sqlite3.connect(TELEMETRY_DB_PATH)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

try:
    cursor.execute("SELECT * FROM traces ORDER BY start_time DESC LIMIT ?", (50,))
    traces = cursor.fetchall()
    print([dict(t) for t in traces])
except Exception as e:
    import traceback
    traceback.print_exc()
