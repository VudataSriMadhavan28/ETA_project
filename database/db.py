import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).resolve().parent / "history.db"

def connect():
    return sqlite3.connect(DB_PATH)

def init_db():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transformations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_name TEXT NOT NULL,
                task TEXT NOT NULL,
                result TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

def save_transformation(source_name, task, result):
    with connect() as conn:
        conn.execute(
            "INSERT INTO transformations (source_name, task, result, created_at) VALUES (?, ?, ?, ?)",
            (source_name, task, result, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )

def get_history():
    with connect() as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT source_name, task, result, created_at FROM transformations ORDER BY id DESC LIMIT 50"
        ).fetchall()
        return [dict(row) for row in rows]
