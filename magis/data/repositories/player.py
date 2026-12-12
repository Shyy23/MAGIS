from __future__ import annotations

import sqlite3
import uuid
from dataclasses import asdict, astuple

from magis.contracts.errors import (
    DataTidakDitemukan,
    GoldKurang,
    ItemKurang,
    SkillSudahTerbuka,
)
from magis.contracts.models import Player
from magis.contracts.repositories import KatalogRepository

_KOLOM = "id_player, name, gold, level, exp, hp, mp, atk"


class PlayerRepositorySqlite:
    """Penyimpanan data player di SQLite."""

    def __init__(self, db: sqlite3.Connection, katalog: KatalogRepository) -> None:
        self._db = db
        self._katalog = katalog  # untuk cek item dan skill
        self._db.execute("PRAGMA foreign_keys = ON")

    def ambil_player_tersimpan(self) -> Player | None:
        # Tanpa id: cek apakah sudah ada save. None itu wajar (belum pernah main).
        baris = self._db.execute(f"SELECT {_KOLOM} FROM Player LIMIT 1").fetchone()
        return Player(*baris) if baris else None

    def buat_player(self, name: str, id_skill_awal: list[str]) -> Player:
        # Cek semua skill dulu, supaya player tidak dibuat kalau ada id yang salah.
        for id_skill in id_skill_awal:
            self._katalog.ambil_skill_player(id_skill)

        player = Player(id_player=str(uuid.uuid4()), name=name)
        with self._db:  # player dan semua skill masuk bersamaan
            self._db.execute(
                f"INSERT INTO Player ({_KOLOM}) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                astuple(player),
            )
            self._db.executemany(
                "INSERT INTO PlayerSkill (id_player, id_skill) VALUES (?, ?)",
                [(player.id_player, id_skill) for id_skill in id_skill_awal],
            )
        return player

    def ambil_player(self, id_player: str) -> Player:
        # Dengan id: player harus ada. Kalau tidak ada berarti ada yang salah.
        baris = self._db.execute(
            f"SELECT {_KOLOM} FROM Player WHERE id_player = ?", (id_player,)
        ).fetchone()
        if baris is None:
            raise DataTidakDitemukan(f"player {id_player} tidak ada")
        return Player(*baris)

    def simpan_player(self, player: Player) -> None:
        # Cek dulu: UPDATE dengan id yang salah tidak error, cuma tidak mengubah apa-apa.
        self.ambil_player(player.id_player)
        with self._db:
            self._db.execute(
                """
                UPDATE Player
                SET name = :name, gold = :gold, level = :level, exp = :exp,
                    hp = :hp, mp = :mp, atk = :atk
                WHERE id_player = :id_player
                """,
                asdict(player),
            )

    def hapus_player(self) -> None:
        # Data turunan ikut terhapus lewat ON DELETE CASCADE di schema.
        with self._db:
            self._db.execute("DELETE FROM Player")

    def tambah_item(self, id_player: str, id_item: str) -> None:
        # Cek player dan item dulu, supaya errornya jelas (DataTidakDitemukan).
        self.ambil_player(id_player)
        self._katalog.ambil_item(id_item)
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
        # Bedakan id yang salah (DataTidakDitemukan) dari stok kosong (ItemKurang).
        self.ambil_player(id_player)
        self._katalog.ambil_item(id_item)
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

    def ambil_inventori(self, id_player: str) -> dict[str, int]:
        # Tanpa cek, id yang salah hanya menghasilkan {} (mirip inventori kosong).
        self.ambil_player(id_player)
        rows = self._db.execute(
            "SELECT id_item, quantity FROM PlayerItem WHERE id_player = ? ORDER BY id_item",
            (id_player,),
        ).fetchall()
        return {row[0]: row[1] for row in rows}

    def daftar_id_skill(self, id_player: str) -> set[str]:
        # Tanpa cek, id yang salah hanya menghasilkan set kosong.
        self.ambil_player(id_player)
        rows = self._db.execute(
            "SELECT id_skill FROM PlayerSkill WHERE id_player = ? ORDER BY id_skill",
            (id_player,),
        ).fetchall()
        return {row[0] for row in rows}

    def buka_skill(self, id_player: str, id_skill: str, harga: int) -> None:
        # Cek player dan skill ada di database.
        self.ambil_player(id_player)
        self._katalog.ambil_skill_player(id_skill)

        # Cek skill belum dimiliki, supaya gold tidak terpotong dua kali.
        if id_skill in self.daftar_id_skill(id_player):
            raise SkillSudahTerbuka(f"skill {id_skill} sudah dimiliki player {id_player}")

        with self._db:  # potong gold dan catat skill: berhasil semua atau batal semua
            # Cek gold sekaligus potong: baris hanya berubah kalau gold cukup.
            cursor = self._db.execute(
                "UPDATE Player SET gold = gold - ? WHERE id_player = ? AND gold >= ?",
                (harga, id_player, harga),
            )
            if cursor.rowcount == 0:
                raise GoldKurang(f"gold player {id_player} kurang dari {harga}")
            self._db.execute(
                "INSERT INTO PlayerSkill (id_player, id_skill) VALUES (?, ?)",
                (id_player, id_skill),
            )
