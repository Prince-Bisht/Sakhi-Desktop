
import sqlite3
import uuid

from pathlib import Path
from contextlib import contextmanager


DATA_DIR = Path(__file__).resolve().parent / "data"

MEMORY_DB = DATA_DIR / "memory.db"

MAX_CONTEXT_MESSAGES = 10
MAX_CONTEXT_CHARS = 6000


@contextmanager
def memory_connection():

    DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(
        MEMORY_DB,
        timeout=10
    )

    connection.row_factory = sqlite3.Row

    connection.execute(
        "PRAGMA foreign_keys = ON"
    )

    try:

        yield connection

        connection.commit()

    except Exception:

        connection.rollback()

        raise

    finally:

        connection.close()


def initialize_memory():

    with memory_connection() as connection:

        connection.executescript("""

            CREATE TABLE IF NOT EXISTS conversations (

                id TEXT PRIMARY KEY,

                title TEXT NOT NULL,

                created_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP,

                updated_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP

            );


            CREATE TABLE IF NOT EXISTS messages (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                conversation_id TEXT NOT NULL,

                role TEXT NOT NULL
                    CHECK(role IN ('user', 'assistant')),

                content TEXT NOT NULL,

                created_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY(conversation_id)
                    REFERENCES conversations(id)
                    ON DELETE CASCADE

            );


            CREATE TABLE IF NOT EXISTS memories (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                memory_key TEXT NOT NULL UNIQUE,

                memory_value TEXT NOT NULL,

                category TEXT NOT NULL
                    DEFAULT 'general',

                created_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP,

                updated_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP

            );


            CREATE INDEX IF NOT EXISTS
                idx_messages_conversation

            ON messages(conversation_id, id);

        """)


def create_conversation(title="New conversation"):

    conversation_id = str(uuid.uuid4())

    with memory_connection() as connection:

        connection.execute("""

            INSERT INTO conversations (
                id,
                title
            )

            VALUES (?, ?)

        """, (
            conversation_id,
            title.strip()[:100] or "New conversation"
        ))

    return conversation_id


def save_message(
    conversation_id,
    role,
    content
):

    if role not in ("user", "assistant"):

        raise ValueError("Invalid message role")

    content = content.strip()

    if not content:

        raise ValueError("Empty message")

    with memory_connection() as connection:

        connection.execute("""

            INSERT INTO messages (
                conversation_id,
                role,
                content
            )

            VALUES (?, ?, ?)

        """, (
            conversation_id,
            role,
            content
        ))

        connection.execute("""

            UPDATE conversations

            SET updated_at = CURRENT_TIMESTAMP

            WHERE id = ?

        """, (conversation_id,))


def get_conversations():

    with memory_connection() as connection:

        rows = connection.execute("""

            SELECT *

            FROM conversations

            ORDER BY updated_at DESC, rowid DESC

        """).fetchall()

    return [dict(row) for row in rows]


def get_messages(conversation_id):

    with memory_connection() as connection:

        rows = connection.execute("""

            SELECT
                id,
                role,
                content,
                created_at

            FROM messages

            WHERE conversation_id = ?

            ORDER BY id ASC

        """, (conversation_id,)).fetchall()

    return [dict(row) for row in rows]


def get_recent_context(
    conversation_id,
    limit=MAX_CONTEXT_MESSAGES
):

    limit = max(
        1,
        min(limit, MAX_CONTEXT_MESSAGES)
    )

    with memory_connection() as connection:

        rows = connection.execute("""

            SELECT role, content

            FROM messages

            WHERE conversation_id = ?

            ORDER BY id DESC

            LIMIT ?

        """, (
            conversation_id,
            limit
        )).fetchall()

    context = []

    remaining = MAX_CONTEXT_CHARS

    for row in rows:

        if remaining <= 0:
            break

        content = row["content"]

        if len(content) > remaining:

            content = content[-remaining:]

        context.append({
            "role": row["role"],
            "content": content
        })

        remaining -= len(content)

    context.reverse()

    return context


def save_memory(
    key,
    value,
    category="general"
):

    key = key.strip().lower()
    value = value.strip()
    category = category.strip()

    if not key or not value:

        raise ValueError(
            "Memory key and value are required"
        )

    if len(key) > 100 or len(value) > 2000:

        raise ValueError(
            "Memory exceeds allowed size"
        )

    with memory_connection() as connection:

        connection.execute("""

            INSERT INTO memories (
                memory_key,
                memory_value,
                category
            )

            VALUES (?, ?, ?)

            ON CONFLICT(memory_key)

            DO UPDATE SET

                memory_value = excluded.memory_value,

                category = excluded.category,

                updated_at = CURRENT_TIMESTAMP

        """, (
            key,
            value,
            category
        ))


def get_memory(key):

    with memory_connection() as connection:

        row = connection.execute("""

            SELECT *

            FROM memories

            WHERE memory_key = ?

        """, (
            key.strip().lower(),
        )).fetchone()

    return dict(row) if row else None


def get_all_memories():

    with memory_connection() as connection:

        rows = connection.execute("""

            SELECT *

            FROM memories

            ORDER BY updated_at DESC, id DESC

        """).fetchall()

    return [dict(row) for row in rows]


def delete_memory(key):

    with memory_connection() as connection:

        cursor = connection.execute("""

            DELETE FROM memories

            WHERE memory_key = ?

        """, (
            key.strip().lower(),
        ))

        return cursor.rowcount > 0


def delete_conversation(conversation_id):

    with memory_connection() as connection:

        cursor = connection.execute("""

            DELETE FROM conversations

            WHERE id = ?

        """, (conversation_id,))

        return cursor.rowcount > 0


if __name__ == "__main__":

    initialize_memory()

    print("Sakhi Memory initialized successfully.")

    print("Database:", MEMORY_DB)
