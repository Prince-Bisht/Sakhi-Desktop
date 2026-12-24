
import sqlite3

from pathlib import Path
from contextlib import contextmanager


DATA_DIR = Path(__file__).resolve().parent / "data"

DB_PATH = DATA_DIR / "sakhi.db"


@contextmanager
def get_connection():

    DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(
        DB_PATH,
        timeout=10
    )

    connection.row_factory = sqlite3.Row

    try:
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def initialize_database():

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS api_usage (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                provider TEXT NOT NULL,

                model TEXT NOT NULL,

                category TEXT NOT NULL,

                input_tokens INTEGER,

                output_tokens INTEGER,

                total_tokens INTEGER,

                latency_ms REAL NOT NULL,

                success INTEGER NOT NULL,

                http_status INTEGER,

                created_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP

            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_usage_provider_date

            ON api_usage (
                provider,
                created_at
            )
        """)


if __name__ == "__main__":

    initialize_database()

    print("Sakhi database initialized.")
    print("Database location:", DB_PATH)
