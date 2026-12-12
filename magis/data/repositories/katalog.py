from __future__ import annotations

import sqlite3
from typing import TypeVar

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

_T = TypeVar("_T")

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

    def _ambil_satu(
        self,
        tabel: str,
        kolom_id: str,
        kolom: str,
        nilai_id: str,
        model_cls: type[_T],
        label: str,
    ) -> _T:
        baris = self._db.execute(
            f"SELECT {kolom} FROM {tabel} WHERE {kolom_id} = ?",
            (nilai_id,),
        ).fetchone()
        if baris is None:
            raise DataTidakDitemukan(f"{label} {nilai_id} tidak ada")
        return model_cls(*baris)

    def tema(self, id_tema: str) -> Tema:
        return self._ambil_satu("Tema", "id_tema", _KOLOM_TEMA, id_tema, Tema, "tema")

    def item(self, id_item: str) -> Item:
        return self._ambil_satu("Item", "id_item", _KOLOM_ITEM, id_item, Item, "item")

    def monster(self, id_monster: str) -> Monster:
        return self._ambil_satu(
            "Monster", "id_monster", _KOLOM_MONSTER, id_monster, Monster, "monster"
        )

    def boss(self, id_boss: str) -> Boss:
        return self._ambil_satu("Boss", "id_boss", _KOLOM_BOSS, id_boss, Boss, "boss")

    def loot(self, id_loot: str) -> Loot:
        return self._ambil_satu("Loot", "id_loot", _KOLOM_LOOT, id_loot, Loot, "loot")

    def item_loot(self, id_loot: str) -> list[ItemLoot]:
        self.loot(id_loot)
        baris = self._db.execute(
            f"SELECT {_KOLOM_ITEM_LOOT} FROM ItemLoot WHERE id_loot = ? ORDER BY id_item",
            (id_loot,),
        ).fetchall()
        return [ItemLoot(*b) for b in baris]

    def skill_player(self, id_skill: str) -> SkillPlayer:
        return self._ambil_satu(
            "SkillPlayer",
            "id_skill",
            _KOLOM_SKILL_PLAYER,
            id_skill,
            SkillPlayer,
            "skill_player",
        )

    def daftar_skill_player(self) -> list[SkillPlayer]:
        baris = self._db.execute(
            f"SELECT {_KOLOM_SKILL_PLAYER} FROM SkillPlayer ORDER BY id_skill"
        ).fetchall()
        return [SkillPlayer(*b) for b in baris]

    def skill_monster(self, id_monster: str) -> list[SkillMonster]:
        self.monster(id_monster)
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

    def skill_boss(self, id_boss: str) -> list[SkillMonster]:
        self.boss(id_boss)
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

    def soal(self, id_soal: str) -> Soal:
        return self._ambil_satu("Soal", "id_soal", _KOLOM_SOAL, id_soal, Soal, "soal")

    def tahapan_soal(self, id_soal: str) -> list[TahapanSoal]:
        self.soal(id_soal)
        baris = self._db.execute(
            f"SELECT {_KOLOM_TAHAPAN_SOAL} FROM TahapanSoal WHERE id_soal = ? ORDER BY no_tahap",
            (id_soal,),
        ).fetchall()
        return [TahapanSoal(*b) for b in baris]

    def daftar_soal(self, id_tema: str, tingkat_kesulitan: str | int, jenis: str) -> list[Soal]:
        try:
            kesulitan = int(tingkat_kesulitan)
        except (TypeError, ValueError):
            kesulitan = tingkat_kesulitan

        baris = self._db.execute(
            f"""
            SELECT {_KOLOM_SOAL}
            FROM Soal
            WHERE id_tema = ? AND tingkat_kesulitan = ? AND jenis = ?
            ORDER BY id_soal
            """,
            (id_tema, kesulitan, jenis),
        ).fetchall()
        return [Soal(*b) for b in baris]

    def aturan(self, id_aturan: str) -> Aturan:
        return self._ambil_satu(
            "Aturan", "id_aturan", _KOLOM_ATURAN, id_aturan, Aturan, "aturan"
        )
