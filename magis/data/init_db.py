from __future__ import annotations

import contextlib
import sqlite3
from collections.abc import Callable
from pathlib import Path

from magis.contracts.errors import DatabaseTidakValid
from magis.data.seed_loader import muat_seed

BASE_DIR = Path(__file__).resolve().parents[2]
DEFAULT_DB_PATH = Path(__file__).resolve().parents[1] / "save" / "magis.db"
SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"


def get_connection(db_path: Path | str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    """Membuka koneksi ke database SQLite dan memastikan direktori tujuan tersedia."""
    path = Path(db_path)
    if str(db_path) != ":memory:":
        path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(
    conn: sqlite3.Connection | None = None,
    db_path: Path | str = DEFAULT_DB_PATH,
) -> None:
    """Mengeksekusi schema.sql untuk membuat tabel jika belum ada."""
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")

    if conn is not None:
        conn.executescript(schema_sql)
        return

    new_conn = get_connection(db_path)
    try:
        new_conn.executescript(schema_sql)
    finally:
        new_conn.close()


def validasi_database(conn: sqlite3.Connection) -> list[str]:
    """Memvalidasi integritas database dan mengambil daftar tabel yang terbuat."""
    fk_errors = conn.execute("PRAGMA foreign_key_check;").fetchall()
    if fk_errors:
        raise DatabaseTidakValid(
            f"Validasi gagal: ditemukan error foreign key ({len(fk_errors)} baris)."
        )

    integrity = conn.execute("PRAGMA integrity_check;").fetchone()[0]
    if integrity != "ok":
        raise DatabaseTidakValid(f"Validasi integritas SQLite gagal: {integrity}")

    rows = conn.execute(
        """
        SELECT name FROM sqlite_master
        WHERE type = 'table' AND name NOT LIKE 'sqlite_%'
        ORDER BY name;
        """
    ).fetchall()

    tables = [row[0] for row in rows]
    if not tables:
        raise DatabaseTidakValid("Validasi gagal: tidak ada tabel yang ditemukan di database.")

    return tables


def create_database(
    db_path: Path | str = DEFAULT_DB_PATH,
    seed_fn: Callable[[sqlite3.Connection], None] | None = None,
    reset: bool = False,
) -> list[str]:
    """Menjalankan rangkaian lengkap: pembuatan skema, seeding opsional, dan validasi."""
    path = Path(db_path)
    if reset and str(db_path) != ":memory:" and path.exists():
        path.unlink()

    conn = get_connection(db_path)
    try:
        init_db(conn)

        if seed_fn is not None:
            seed_fn(conn)
            conn.commit()

        return validasi_database(conn)
    finally:
        conn.close()

def ensure_database(
    db_path: Path | str = DEFAULT_DB_PATH,
    seed_fn: Callable[[sqlite3.Connection], None] | None = None,
) -> bool:
    """Memastikan database siap digunakan.

     Skema dan seed selalu diperiksa; seed_fn harus aman dipanggil berulang
        (muat_seed melewati tabel yang sudah terisi). File yang ada tetapi masih
        kosong (tanpa seed) ikut terisi, dan data player tidak disentuh.

    Return:
        True  -> database baru dibuat
        False -> database sudah ada
    """
    path = Path(db_path)

    if not path.exists():
        try:
            create_database(path, seed_fn=seed_fn)
        except Exception:
            # Seed gagal hapus database.
            path.unlink(missing_ok=True)
            raise
        return True

    conn = get_connection(path)
    try:
        init_db(conn)
        if seed_fn is not None:
            seed_fn(conn)
            conn.commit()
        validasi_database(conn)
    finally:
        conn.close()
    return False


def reset_database(
    db_path: Path | str = DEFAULT_DB_PATH,
    seed_fn: Callable[[sqlite3.Connection], None] | None = muat_seed,
) -> list[str]:
    """Hapus database dan simpanan ekspedisi, bangun ulang dari skema, lalu isi seed.

    Semua progres player hilang. Mengembalikan daftar tabel hasil validasi.
    """
    path = Path(db_path)
    try:
        tabel = create_database(path, seed_fn=seed_fn, reset=True)
    except Exception:
        with contextlib.suppress(OSError):
            path.unlink(missing_ok=True)  # jangan tinggalkan database setengah jadi
        raise

    if str(db_path) != ":memory:":
        path.with_name("ekspedisi.json").unlink(missing_ok=True)
    return tabel
