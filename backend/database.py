import sqlite3
import os

DB_PATH = os.environ.get("DB_PATH", "flashcards.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with get_connection() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS decks (
                id      INTEGER PRIMARY KEY AUTOINCREMENT,
                name    TEXT    NOT NULL UNIQUE,
                created_at TEXT DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS cards (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                front      TEXT    NOT NULL,
                back       TEXT    NOT NULL,
                deck_id    INTEGER NOT NULL REFERENCES decks(id) ON DELETE CASCADE,
                created_at TEXT DEFAULT (datetime('now'))
            );

            INSERT OR IGNORE INTO decks (name) VALUES ('General');
        """)
