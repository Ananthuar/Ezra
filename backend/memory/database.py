import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "data" / "ezra.db"


class EzraMemory:

    def __init__(self):
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()
        DB_PATH.chmod(0o600)

    def initialize(self):
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

    def remember(self, content):
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute(
                "INSERT INTO memories (content) VALUES (?)",
                (content,)
            )

    def recall(self):
        with sqlite3.connect(DB_PATH) as conn:
            return conn.execute(
                "SELECT id, content FROM memories ORDER BY id"
            ).fetchall()

    def forget(self, memory_id):
        with sqlite3.connect(DB_PATH) as conn:
            result = conn.execute(
                "DELETE FROM memories WHERE id = ?",
                (memory_id,)
            )
            return result.rowcount > 0
