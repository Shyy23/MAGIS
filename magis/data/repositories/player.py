from __future__ import annotations

import sqlite3
import uuid

from magis.contracts.errors import DataTidakDitemukan
from magis.contracts.models import Player

_KOLOM = "id_player, name, gold, level, exp, hp, mp, atk"


class PlayerRepositorySqlite:
    """Penyimpanan data player di SQLite."""

    def __init__(self, db: sqlite3.Connection) -> None:
        self._db = db
        self._db.execute("PRAGMA foreign_keys = ON")

    def _pastikan_player_ada(self, id_player: str) -> None:
        baris = self._db.execute(
            "SELECT 1 FROM Player WHERE id_player = ?",
            (id_player,),
        ).fetchone()
        if baris is None:
            raise DataTidakDitemukan(f"player {id_player} tidak ada")

    def _pastikan_item_ada(self, id_item: str) -> None:
        baris = self._db.execute(
            "SELECT 1 FROM Item WHERE id_item = ?",
            (id_item,),
        ).fetchone()
        if baris is None:
            raise DataTidakDitemukan(f"item {id_item} tidak ada")

    def pemain_tesimpan(self) -> Player | None:
        baris = self._db.execute(
            f"SELECT {_KOLOM} FROM Player ORDER BY rowid DESC LIMIT 1"
        ).fetchone()
        if baris is None:
            return None
        return Player(*baris)

    def buat(self, name: str) -> Player:
        player = Player(id_player=str(uuid.uuid4()), name=name)
        with self._db:
            self._db.execute(
                f"INSERT INTO Player ({_KOLOM}) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    player.id_player,
                    player.name,
                    player.gold,
                    player.level,
                    player.exp,
                    player.hp,
                    player.mp,
                    player.atk,
                ),
            )
        return player

    def ambil(self, id_player: str) -> Player:
        baris = self._db.execute(
            f"SELECT {_KOLOM} FROM Player WHERE id_player = ?",
            (id_player,),
        ).fetchone()
        if baris is None:
            raise DataTidakDitemukan(f"player {id_player} tidak ada")
        return Player(*baris)

    def simpan(self, player: Player) -> None:
        with self._db:
            cursor = self._db.execute(
                """
                UPDATE Player
                SET name = ?, gold = ?, level = ?, exp = ?, hp = ?, mp = ?, atk = ?
                WHERE id_player = ?
                """,
                (
                    player.name,
                    player.gold,
                    player.level,
                    player.exp,
                    player.hp,
                    player.mp,
                    player.atk,
                    player.id_player,
                ),
            )
            if cursor.rowcount == 0:
                raise DataTidakDitemukan(f"player {player.id_player} tidak ada")

    def tambah_item(self, id_player: str, id_item: str) -> None:
        self._pastikan_player_ada(id_player)
        self._pastikan_item_ada(id_item)
        with self._db:
            self._db.execute(
                """
                INSERT INTO PlayerItem (id_player, id_item, quantity)
                VALUES (?, ?, 1)
                ON CONFLICT(id_player, id_item) DO UPDATE SET quantity = quantity + 1
                """,
                (id_player, id_item),
            )

    def kurangi_item(self, id_player: str, id_item: str) -> None:
        self._pastikan_player_ada(id_player)
        self._pastikan_item_ada(id_item)
        with self._db:
            baris = self._db.execute(
                "SELECT quantity FROM PlayerItem WHERE id_player = ? AND id_item = ?",
                (id_player, id_item),
            ).fetchone()
            if baris is None:
                raise DataTidakDitemukan(
                    f"item {id_item} tidak dimiliki player {id_player}"
                )
            if baris[0] > 1:
                self._db.execute(
                    """
                    UPDATE PlayerItem
                    SET quantity = quantity - 1
                    WHERE id_player = ? AND id_item = ?
                    """,
                    (id_player, id_item),
                )
            else:
                self._db.execute(
                    "DELETE FROM PlayerItem WHERE id_player = ? AND id_item = ?",
                    (id_player, id_item),
                )

    def inventori(self, id_player: str) -> dict[str, int]:
        self._pastikan_player_ada(id_player)
        rows = self._db.execute(
            "SELECT id_item, quantity FROM PlayerItem WHERE id_player = ? ORDER BY id_item",
            (id_player,),
        ).fetchall()
        return {row[0]: row[1] for row in rows}

    def id_skill_dimiliki(self, id_player: str) -> set[str]:
        self._pastikan_player_ada(id_player)
        rows = self._db.execute(
            "SELECT id_skill FROM PlayerSkill WHERE id_player = ?",
            (id_player,),
        ).fetchall()
        return {row[0] for row in rows}
