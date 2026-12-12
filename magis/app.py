"""Titik masuk game: merakit database, repository, dan sesi.

Pembagian tugas:
  data/init_db.py   membuat dan membuka database (satu-satunya tempat koneksi dibuat)
  app.py            merakit repository, sesi, dan UI
  engine, ui        hanya memakai repository; tidak pernah menyentuh sqlite3 atau lokasi file
"""

from __future__ import annotations

import sys
from pathlib import Path

from magis.data.init_db import (
    DEFAULT_DB_PATH,
    ensure_database,
    get_connection,
)
from magis.data.repositories import (
    KatalogRepositorySqlite,
    MisiRepositorySqlite,
    PlayerRepositorySqlite,
)
from magis.data.seed_loader import _muat_seed
from magis.engine.sesi import SesiGame
from magis.ui.menu import jalankan_menu


def jalankan(db_path: Path | str = DEFAULT_DB_PATH) -> None:
    try:
        ensure_database(
            db_path=db_path,
            seed_fn=_muat_seed,
        )
    except Exception as exc:
        print(
            f"[ERROR] Gagal menyiapkan database: {exc}",
            file=sys.stderr,
        )
        raise SystemExit(1) from exc

    conn = get_connection(db_path)

    try:
        katalog = KatalogRepositorySqlite(conn)
        player = PlayerRepositorySqlite(conn, katalog)
        misi = MisiRepositorySqlite(conn, player)
        sesi = SesiGame(player, misi)
        jalankan_menu(sesi)

    finally:
        conn.close()


if __name__ == "__main__":
    jalankan()