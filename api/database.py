import os
from contextlib import contextmanager
import psycopg2
from psycopg2.extras import RealDictCursor
 
# Read from environment variable — set this in Vercel dashboard

DATABASE_URL = os.environ.get("DATABASE_URL")

DB_PATH = "quiz.db"


def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS scores (
                id           SERIAL PRIMARY KEY,
                anon_id      TEXT NOT NULL,
                country      TEXT NOT NULL,
                score        INTEGER NOT NULL,
                total        INTEGER NOT NULL,
                timezone     TEXT,
                screen_width INTEGER,
                played_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS plays (
                country    TEXT PRIMARY KEY,
                count      INTEGER NOT NULL DEFAULT 0
            )
        """)
 
 
@contextmanager
def get_db():
    """Yield a database cursor as a context manager."""
    conn = psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)
    cursor = conn.cursor()
    try:
        yield cursor
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()