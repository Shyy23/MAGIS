"""Titik masuk game: merakit database, repository, dan sesi.

Pembagian tugas:
  data/init_db.py   membuat dan membuka database (satu-satunya tempat koneksi dibuat)
  app.py            merakit repository, sesi, dan UI
  engine, ui        hanya memakai repository; tidak pernah menyentuh sqlite3 atau lokasi file
"""

from __future__ import annotations

import random
import sys
from pathlib import Path

from magis.data.init_db import (
    DEFAULT_DB_PATH,
    ensure_database,
    get_connection,
)
from magis.data.repositories import (
    BattleRepositorySqlite,
    KatalogRepositorySqlite,
    MisiRepositorySqlite,
    EventRepositorySqlite,
    PlayerRepositorySqlite,
)
from magis.data.repositories.ekspedisi import EkspedisiRepositoryJson
from magis import audio
from magis.data.seed_loader import muat_seed
from magis.engine.sesi import SesiGame
from magis.ui.keluar import KeluarGame, buat_input_aman
from magis.ui.menu import jalankan_menu


def jalankan(db_path: Path | str = DEFAULT_DB_PATH) -> None:
    try:
        ensure_database(
            db_path=db_path,
            seed_fn=muat_seed,
        )
    except Exception as exc:
        print(
            f"[ERROR] Gagal menyiapkan database: {exc}",
            file=sys.stderr,
        )
        raise SystemExit(1) from exc

    conn = get_connection(db_path)
    audio.mulai_musik()

    try:
        katalog = KatalogRepositorySqlite(conn)
        player = PlayerRepositorySqlite(conn, katalog)
        misi = MisiRepositorySqlite(conn, player)
        event = EventRepositorySqlite(conn)
        battle = BattleRepositorySqlite(conn, player, event)
        ekspedisi = EkspedisiRepositoryJson(Path(db_path).with_name("ekspedisi.json"))
        sesi = SesiGame(player, misi)
        repo = {
            "katalog": katalog,
            "player_repo": player,
            "misi_repo": misi,
            "event_repo": event,
            "battle_repo": battle,
            "ekspedisi_repo": ekspedisi,
            "rng": random.Random(),
        }
        # Ctrl+C di mana pun pemain menunggu input -> konfirmasi keluar, bukan traceback.
        jalankan_menu(sesi, repo=repo, tanya=buat_input_aman(input, print))

    except (KeluarGame, KeyboardInterrupt):
        # KeyboardInterrupt di luar prompt (mis. saat layar dicetak) ditutup rapi juga.
        print("\nSampai jumpa di MAGIS!")

    finally:
        audio.hentikan_musik()
        conn.close()


if __name__ == "__main__":
    jalankan()