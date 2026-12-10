from __future__ import annotations

import sqlite3
from typing import TypeVar

from magis.contracts.errors import DataTidakDitemukan
from magis.contracts.models import Boss, Item, Monster, Tema

_T = TypeVar("_T")

_KOLOM_TEMA = "id_tema, name"
_KOLOM_ITEM = "id_item, name, effect_value, effect_type, target, description"
_KOLOM_MONSTER = "id_monster, name, jenis, hp, mp, atk, level"
_KOLOM_BOSS = "id_boss, name, hp, mp, atk, level"


class KatalogRepositorySqlite:
    """Pencarian data master (Tema, Item, Monster, Boss) di SQLite."""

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
