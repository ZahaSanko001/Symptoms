import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "medical.db")


class Database:
    """Lightweight SQLite helper for the medical expert system."""

    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path

    def connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON")
        conn.row_factory = sqlite3.Row
        return conn

    def execute(self, query, params=(), fetch=None, commit=False):
        """
        fetch: None | "one" | "all"
        commit: if True, commits and returns lastrowid instead of a fetch result
        """
        conn = self.connect()
        cur = conn.cursor()
        cur.execute(query, params)

        result = None
        if fetch == "one":
            result = cur.fetchone()
        elif fetch == "all":
            result = cur.fetchall()

        if commit:
            conn.commit()
            result = cur.lastrowid

        conn.close()
        return result

    def create_tables(self):
        conn = self.connect()
        cur = conn.cursor()
        cur.executescript("""
        CREATE TABLE IF NOT EXISTS symptoms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        );

        CREATE TABLE IF NOT EXISTS diseases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            description TEXT,
            recommendation TEXT
        );

        -- The "rules": which symptoms point to which disease, and how strongly.
        -- weight is what feedback adjusts over time.
        CREATE TABLE IF NOT EXISTS disease_symptoms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            disease_id INTEGER NOT NULL,
            symptom_id INTEGER NOT NULL,
            weight REAL NOT NULL DEFAULT 1.0,
            FOREIGN KEY (disease_id) REFERENCES diseases(id) ON DELETE CASCADE,
            FOREIGN KEY (symptom_id) REFERENCES symptoms(id) ON DELETE CASCADE,
            UNIQUE(disease_id, symptom_id)
        );

        -- History of user feedback, kept so you can show "the system learned from N cases"
        CREATE TABLE IF NOT EXISTS feedback_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            disease_id INTEGER NOT NULL,
            selected_symptoms TEXT NOT NULL,
            was_correct INTEGER NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (disease_id) REFERENCES diseases(id) ON DELETE CASCADE
        );
        """)
        conn.commit()
        conn.close()