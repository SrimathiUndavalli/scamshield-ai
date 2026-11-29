import re
import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).parent / "scan_history.db"


def hide_private_details(message):
    message = re.sub(r"\S+@\S+\.\S+", "[EMAIL HIDDEN]", message)
    return re.sub(r"\d(?:[ -]?\d){3,}", "[NUMBER HIDDEN]", message)


def create_table():
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS scans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT DEFAULT (datetime('now', 'localtime')),
                message TEXT NOT NULL,
                prediction TEXT NOT NULL,
                risk_score REAL NOT NULL
            )
        """)


def save_scan(message, prediction, risk_score):
    with closing(sqlite3.connect(DB_PATH)) as connection, connection:
        connection.execute(
            "INSERT INTO scans (message, prediction, risk_score) VALUES (?, ?, ?)",
            (hide_private_details(message), prediction, risk_score),
        )


def get_history():
    with closing(sqlite3.connect(DB_PATH)) as connection:
        connection.row_factory = sqlite3.Row

        total = connection.execute("SELECT COUNT(*) FROM scans").fetchone()[0]
        suspicious = connection.execute(
            "SELECT COUNT(*) FROM scans WHERE prediction = ?",
            ("Potentially Suspicious",),
        ).fetchone()[0]
        rows = connection.execute(
            "SELECT * FROM scans ORDER BY id DESC LIMIT 10"
        ).fetchall()

    return {
        "total": total,
        "suspicious": suspicious,
        "legitimate": total - suspicious,
        "recent": [dict(row) for row in rows],
    }