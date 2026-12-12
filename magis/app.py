"""Titik masuk game: merakit database, repository, dan sesi.

Pembagian tugas:
  data/init_db.py   membuat dan membuka database (satu-satunya tempat koneksi dibuat)
  app.py            memutuskan database perlu dibuat atau cukup dibuka, lalu merakit semuanya
  engine, ui        hanya memakai repository; tidak pernah menyentuh sqlite3 atau lokasi file
"""

from __future__ import annotations

from pathlib import Path

from magis.data.init_db import DEFAULT_DB_PATH, create_database, get_connection
from magis.data.repositories import KatalogRepositorySqlite, PlayerRepositorySqlite
from magis.data.seed_loader import _muat_seed
from magis.engine.sesi import SesiGame
from magis.ui.menu import jalankan_menu


def siapkan_database(db_path: Path | str = DEFAULT_DB_PATH, seed_fn=_muat_seed) -> bool:
    """Membuat database (skema, seed, validasi) bila filenya belum ada.

    Mengembalikan True bila database baru dibuat. Database yang sudah ada tidak disentuh,
    supaya progres pemain aman. Untuk membuat ulang: python -m magis.data.init_db --reset --seed
    """
    if Path(db_path).exists():
        return False
    create_database(db_path, seed_fn=seed_fn)
    return True


def jalankan(db_path: Path | str = DEFAULT_DB_PATH) -> None:
    siapkan_database(db_path)
    conn = get_connection(db_path)
    try:
        katalog = KatalogRepositorySqlite(conn)
        player = PlayerRepositorySqlite(conn, katalog)
        sesi = SesiGame(player)
        jalankan_menu(sesi)
    finally:
        conn.close()  # selalu tertutup, juga saat keluar karena galat


if __name__ == "__main__":
    jalankan()