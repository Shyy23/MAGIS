from __future__ import annotations

import sqlite3

from magis.contracts.errors import DataTidakDitemukan
from magis.contracts.models import (
    Aturan,
    Boss,
    Item,
    ItemLoot,
    Loot,
    Monster,
    SkillMonster,
    SkillPlayer,
    Soal,
    TahapanSoal,
    Tema,
)

_KOLOM_TEMA = "id_tema, name"
_KOLOM_ITEM = "id_item, name, effect_value, effect_type, target, description"
_KOLOM_MONSTER = "id_monster, name, jenis, hp, mp, atk, level"
_KOLOM_BOSS = "id_boss, id_event, name, hp, mp, atk, level"
_KOLOM_LOOT = "id_loot, gold_min, gold_max, exp, chance_drop"
_KOLOM_ITEM_LOOT = "id_loot, id_item, bobot"
_KOLOM_SKILL_PLAYER = (
    "id_skill, id_tema, name, damage, price, description, "
    "level_min, tingkat_kesulitan, mp_cost, id_prasyarat"
)
_KOLOM_SKILL_MONSTER = "id_skill, name, damage, description, mp_cost"
_KOLOM_SOAL = "id_soal, id_tema, penjelasan_lengkap, ekspresi_soal, jenis, tingkat_kesulitan"
_KOLOM_TAHAPAN_SOAL = (
    "id_soal, no_tahap, perintah, opsi_a, opsi_b, opsi_c, opsi_d, kunci_jawaban"
)
_KOLOM_ATURAN = "id_aturan, name, value, effect_type"


class KatalogRepositorySqlite:
    """Pencarian data master yang hanya dibaca dari SQLite."""

    def __init__(self, db: sqlite3.Connection) -> None:
        self._db = db
        self._db.execute("PRAGMA foreign_keys = ON")

    def ambil_tema(self, id_tema: str) -> Tema:
        baris = self._db.execute(
            f"SELECT {_KOLOM_TEMA} FROM Tema WHERE id_tema = ?",
            (id_tema,),
        ).fetchone()
        if baris is None:
            raise DataTidakDitemukan(f"tema {id_tema} tidak ada")
        return Tema(*baris)

    def ambil_item(self, id_item: str) -> Item:
        baris = self._db.execute(
            f"SELECT {_KOLOM_ITEM} FROM Item WHERE id_item = ?",
            (id_item,),
        ).fetchone()
        if baris is None:
            raise DataTidakDitemukan(f"item {id_item} tidak ada")
        return Item(*baris)

    def ambil_monster(self, id_monster: str) -> Monster:
        baris = self._db.execute(
            f"SELECT {_KOLOM_MONSTER} FROM Monster WHERE id_monster = ?",
            (id_monster,),
        ).fetchone()
        if baris is None:
            raise DataTidakDitemukan(f"monster {id_monster} tidak ada")
        return Monster(*baris)

    def ambil_boss(self, id_boss: str) -> Boss:
        baris = self._db.execute(
            f"SELECT {_KOLOM_BOSS} FROM Boss WHERE id_boss = ?",
            (id_boss,),
        ).fetchone()
        if baris is None:
            raise DataTidakDitemukan(f"boss {id_boss} tidak ada")
        return Boss(*baris)

    def ambil_loot(self, id_loot: str) -> Loot:
        baris = self._db.execute(
            f"SELECT {_KOLOM_LOOT} FROM Loot WHERE id_loot = ?",
            (id_loot,),
        ).fetchone()
        if baris is None:
            raise DataTidakDitemukan(f"loot {id_loot} tidak ada")
        return Loot(*baris)

    def daftar_item_loot(self, id_loot: str) -> list[ItemLoot]:
        # Cek loot ada, supaya id yang salah tidak jadi list kosong.
        self.ambil_loot(id_loot)
        baris = self._db.execute(
            f"SELECT {_KOLOM_ITEM_LOOT} FROM ItemLoot WHERE id_loot = ? ORDER BY id_item",
            (id_loot,),
        ).fetchall()
        return [ItemLoot(*b) for b in baris]

    def ambil_skill_player(self, id_skill: str) -> SkillPlayer:
        baris = self._db.execute(
            f"SELECT {_KOLOM_SKILL_PLAYER} FROM SkillPlayer WHERE id_skill = ?",
            (id_skill,),
        ).fetchone()
        if baris is None:
            raise DataTidakDitemukan(f"skill_player {id_skill} tidak ada")
        return SkillPlayer(*baris)

    def daftar_skill_player(self) -> list[SkillPlayer]:
        baris = self._db.execute(
            f"SELECT {_KOLOM_SKILL_PLAYER} FROM SkillPlayer ORDER BY id_skill"
        ).fetchall()
        return [SkillPlayer(*b) for b in baris]

    def daftar_skill_monster(self, id_monster: str) -> list[SkillMonster]:
        # Cek monster ada, supaya id yang salah tidak jadi list kosong.
        self.ambil_monster(id_monster)
        baris = self._db.execute(
            f"""
            SELECT {_KOLOM_SKILL_MONSTER}
            FROM SkillMonster
            WHERE id_skill IN (
                SELECT id_skill FROM MonsterSkill WHERE id_monster = ?
            )
            ORDER BY id_skill
            """,
            (id_monster,),
        ).fetchall()
        return [SkillMonster(*b) for b in baris]

    def daftar_skill_boss(self, id_boss: str) -> list[SkillMonster]:
        # Cek boss ada, supaya id yang salah tidak jadi list kosong.
        self.ambil_boss(id_boss)
        baris = self._db.execute(
            f"""
            SELECT {_KOLOM_SKILL_MONSTER}
            FROM SkillMonster
            WHERE id_skill IN (
                SELECT id_skill FROM BossSkill WHERE id_boss = ?
            )
            ORDER BY id_skill
            """,
            (id_boss,),
        ).fetchall()
        return [SkillMonster(*b) for b in baris]

    def ambil_soal(self, id_soal: str) -> Soal:
        baris = self._db.execute(
            f"SELECT {_KOLOM_SOAL} FROM Soal WHERE id_soal = ?",
            (id_soal,),
        ).fetchone()
        if baris is None:
            raise DataTidakDitemukan(f"soal {id_soal} tidak ada")
        return Soal(*baris)

    def daftar_tahapan_soal(self, id_soal: str) -> list[TahapanSoal]:
        # Cek soal ada, supaya id yang salah tidak jadi list kosong.
        self.ambil_soal(id_soal)
        baris = self._db.execute(
            f"SELECT {_KOLOM_TAHAPAN_SOAL} FROM TahapanSoal WHERE id_soal = ? ORDER BY no_tahap",
            (id_soal,),
        ).fetchall()
        return [TahapanSoal(*b) for b in baris]

    def daftar_soal_battle(self, id_tema: str, tingkat_maks: int) -> list[Soal]:
        # Semua soal battle dari tingkat 1 sampai tingkat_maks. Diacak di engine.
        baris = self._db.execute(
            f"""
            SELECT {_KOLOM_SOAL}
            FROM Soal
            WHERE id_tema = ? AND jenis = 'battle' AND tingkat_kesulitan <= ?
            ORDER BY id_soal
            """,
            (id_tema, tingkat_maks),
        ).fetchall()
        return [Soal(*b) for b in baris]

    def ambil_aturan(self, id_aturan: str) -> Aturan:
        baris = self._db.execute(
            f"SELECT {_KOLOM_ATURAN} FROM Aturan WHERE id_aturan = ?",
            (id_aturan,),
        ).fetchone()
        if baris is None:
            raise DataTidakDitemukan(f"aturan {id_aturan} tidak ada")
        return Aturan(*baris)
