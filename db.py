import json
import sqlite3
from datetime import datetime

DB_NAME = "weather_history.db"


def get_conn():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                searched_for TEXT,
                city TEXT,
                country TEXT,
                temp_c REAL,
                condition TEXT,
                searched_at TEXT,
                data TEXT
            )
        """)


def save_search(w):
    with get_conn() as conn:
        cur = conn.execute(
            """INSERT INTO history
               (searched_for, city, country, temp_c, condition, searched_at, data)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                w["searched_for"], w["city"], w["country"], w["temp_c"],
                w["condition"], datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                json.dumps(w),
            ),
        )
        return cur.lastrowid


def get_search(search_id):
    """Aik search ka poora weather data wapis deta hai (PDF ke liye)."""
    with get_conn() as conn:
        row = conn.execute(
            "SELECT data, searched_at FROM history WHERE id = ?", (search_id,)
        ).fetchone()
    if not row or not row["data"]:
        return None
    w = json.loads(row["data"])
    w["searched_at"] = row["searched_at"]
    return w


def get_history(limit=None):
    query = "SELECT id, searched_for, city, country, temp_c, condition, searched_at FROM history ORDER BY id DESC"
    if limit:
        query += f" LIMIT {int(limit)}"
    with get_conn() as conn:
        return conn.execute(query).fetchall()


def clear_history():
    with get_conn() as conn:
        conn.execute("DELETE FROM history")