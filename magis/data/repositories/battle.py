from __future__ import annotations

import sqlite3
from dataclasses import asdict

from magis.contracts.models import Battle
from magis.contracts.repositories import EventRepository, PlayerRepository


class BattleRepositorySqlite:
    """Riwayat battle player yang sudah berakhir, disimpan di SQLite."""

    def __init__(
        self,
        db: sqlite3.Connection,
        player_repo: PlayerRepository,
        event_repo: EventRepository,
    ) -> None:
        self._db = db
        self._player_repo = player_repo  # untuk cek player
        self._event_repo = event_repo  # untuk cek event
        self._db.execute("PRAGMA foreign_keys = ON")

    def catat_battle(self, battle: Battle) -> None:
        # Cek player dan event ada (raise DataTidakDitemukan kalau tidak).
        self._player_repo.ambil_player(battle.id_player)
        self._event_repo.ambil_event(battle.id_event)

        # Tiap pertarungan jadi baris baru: victory, lose, atau fleed.
        with self._db:
            self._db.execute(
                """
                INSERT INTO Battle (id_battle, id_player, id_event, status, total_turn)
                VALUES (:id_battle, :id_player, :id_event, :status, :total_turn)
                """,
                asdict(battle),
            )
