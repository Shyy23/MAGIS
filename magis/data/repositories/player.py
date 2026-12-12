from __future__ import annotations

import sqlite3
import uuid

from magis.contracts.errors import (
    DataTidakDitemukan,
    GoldKurang,
    ItemKurang,
    SkillSudahTerbuka,
)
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

    def _pastikan_skill_ada(self, id_skill: str) -> None:
        baris = self._db.execute(
            "SELECT 1 FROM SkillPlayer WHERE id_skill = ?",
            (id_skill,),
        ).fetchone()
        if baris is None:
            raise DataTidakDitemukan(f"skill {id_skill} tidak ada")

    def pemain_tersimpan(self) -> Player | None:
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

            # Berikan skill awal gratis (price = 0 dan tanpa prasyarat)
            skill_awal = self._db.execute(
                """
                SELECT id_skill FROM SkillPlayer
                WHERE price = 0 AND id_prasyarat IS NULL
                ORDER BY id_skill
                """
            ).fetchall()
            for row in skill_awal:
                self._db.execute(
                    "INSERT INTO PlayerSkill (id_player, id_skill) VALUES (?, ?)",
                    (player.id_player, row[0]),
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

    def hapus_progres(self) -> None:
        with self._db:
            self._db.execute("DELETE FROM Player")

    def tambah_item(self, id_player: str, id_item: str) -> None:
        self._pastikan_player_ada(id_player)
        self._pastikan_item_ada(id_item)
        with self._db:
            baris = self._db.execute(
                "SELECT quantity FROM PlayerItem WHERE id_player = ? AND id_item = ?",
                (id_player, id_item),
            ).fetchone()
            if baris is None:
                self._db.execute(
                    "INSERT INTO PlayerItem (id_player, id_item, quantity) VALUES (?, ?, 1)",
                    (id_player, id_item),
                )
            else:
                self._db.execute(
                    "UPDATE PlayerItem SET quantity = ? WHERE id_player = ? AND id_item = ?",
                    (baris[0] + 1, id_player, id_item),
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
                raise ItemKurang(f"player {id_player} tidak punya item {id_item}")
            if baris[0] > 1:
                self._db.execute(
                    "UPDATE PlayerItem SET quantity = ? WHERE id_player = ? AND id_item = ?",
                    (baris[0] - 1, id_player, id_item),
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
            "SELECT id_skill FROM PlayerSkill WHERE id_player = ? ORDER BY id_skill",
            (id_player,),
        ).fetchall()
        return {row[0] for row in rows}

    def buka_skill(self, id_player: str, id_skill: str, harga: int) -> None:
        self._pastikan_player_ada(id_player)
        self._pastikan_skill_ada(id_skill)

        sudah_dimiliki = self._db.execute(
            "SELECT 1 FROM PlayerSkill WHERE id_player = ? AND id_skill = ?",
            (id_player, id_skill),
        ).fetchone()
        if sudah_dimiliki is not None:
            raise SkillSudahTerbuka(f"skill {id_skill} sudah dimiliki player {id_player}")

        baris_gold = self._db.execute(
            "SELECT gold FROM Player WHERE id_player = ?",
            (id_player,),
        ).fetchone()
        gold_sekarang = baris_gold[0]
        if gold_sekarang < harga:
            raise GoldKurang(f"gold player {id_player} kurang ({gold_sekarang} < {harga})")

        with self._db:
            self._db.execute(
                "UPDATE Player SET gold = ? WHERE id_player = ?",
                (gold_sekarang - harga, id_player),
            )
            self._db.execute(
                "INSERT INTO PlayerSkill (id_player, id_skill) VALUES (?, ?)",
                (id_player, id_skill),
            )
