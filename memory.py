import sqlite3

DB_PATH = "chat_history.db"

SYSTEM_PROMPT = {
    "role": "system",
    "content": (
        "Eres un asistente profesional. "
        "Responde de forma clara, natural y directa sobre cualquiera de los temas que se te presenten, sin restricciones. "
        "No utilices emojis, emoticonos ni símbolos decorativos."
    )
}


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_message(session_id: str, role: str, content: str):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)",
            (session_id, role, content)
        )


def get_history(session_id: str, limit: int = 10, include_system: bool = True):
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            """
            SELECT role, content
            FROM messages
            WHERE session_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (session_id, limit)
        ).fetchall()

    history = [{"role": role, "content": content} for role, content in reversed(rows)]

    if include_system:
        return [SYSTEM_PROMPT] + history
    return history