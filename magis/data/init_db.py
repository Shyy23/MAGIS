from __future__ import annotations

import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DEFAULT_DB_PATH = BASE_DIR / "save" / "magis.db"
SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"


def get_connection(db_path: Path | str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    """Membuka koneksi ke database SQLite dan memastikan folder save/ tersedia."""
    path = Path(db_path)
    if str(db_path) != ":memory:":
        path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(conn: sqlite3.Connection | None = None) -> None:
    """Mengeksekusi schema.sql untuk membuat tabel jika belum ada."""
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")

    if conn is not None:
        conn.executescript(schema_sql)
        conn.commit()
    else:
        new_conn = get_connection()
        try:
            new_conn.executescript(schema_sql)
        finally:
            new_conn.close()