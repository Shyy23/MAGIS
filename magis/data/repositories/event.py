from __future__ import annotations

import sqlite3

from magis.contracts.errors import DataTidakDitemukan
from magis.contracts.models import (
    Aturan,
    Boss,
    BossAction,
    Event,
    MonsterEvent,
    SoalEvent,
)

_KOLOM_EVENT = "id_event, name, prolog, epilog, type, id_loot"
_KOLOM_SOAL_EVENT = 'id_event, id_soal, "order"'
_KOLOM_MONSTER_EVENT = "id_event, id_monster, amount, spawn_order"
_KOLOM_BOSS = "id_boss, id_event, name, hp, mp, atk, level"
_KOLOM_BOSS_ACTION = 'id_event, id_boss, "order"'
_KOLOM_ATURAN = "id_aturan, name, value, effect_type"


class EventRepositorySqlite:
    """Pencarian data event misi yang hanya dibaca dari SQLite."""

    def __init__(self, db: sqlite3.Connection) -> None:
        self._db = db
        self._db.execute("PRAGMA foreign_keys = ON")

    def ambil_event(self, id_event: str) -> Event:
        baris = self._db.execute(
            f"SELECT {_KOLOM_EVENT} FROM Event WHERE id_event = ?",
            (id_event,),
        ).fetchone()
        if baris is None:
            raise DataTidakDitemukan(f"event {id_event} tidak ada")
        return Event(*baris)

    def daftar_soal_event(self, id_event: str) -> list[SoalEvent]:
        self.ambil_event(id_event)
        baris = self._db.execute(
            f'SELECT {_KOLOM_SOAL_EVENT} FROM SoalEvent WHERE id_event = ? ORDER BY "order"',
            (id_event,),
        ).fetchall()
        return [SoalEvent(*b) for b in baris]

    def daftar_monster_event(self, id_event: str) -> list[MonsterEvent]:
        self.ambil_event(id_event) #melempar error kalo event tidak ada
        baris = self._db.execute(
            f"""
            SELECT {_KOLOM_MONSTER_EVENT}
            FROM MonsterEvent
            WHERE id_event = ?
            ORDER BY spawn_order
            """,
            (id_event,),
        ).fetchall()
        return [MonsterEvent(*b) for b in baris]

    def ambil_boss_by_event(self, id_event: str) -> Boss:
        self.ambil_event(id_event) #melempar error kalo event tidak ada
        baris = self._db.execute(
            f"SELECT {_KOLOM_BOSS} FROM Boss WHERE id_event = ?",
            (id_event,),
        ).fetchone()
        if baris is None:
            raise DataTidakDitemukan(f"boss untuk event {id_event} tidak ada")
        return Boss(*baris)

    def daftar_aksi_boss(self, id_event: str) -> list[BossAction]:
        self.ambil_event(id_event) #melempar error kalo event tidak ada
        baris = self._db.execute(
            f'SELECT {_KOLOM_BOSS_ACTION} FROM BossAction WHERE id_event = ? ORDER BY "order"',
            (id_event,),
        ).fetchall()
        return [BossAction(*b) for b in baris]

    def daftar_aturan_event(self, id_event: str, condition: int) -> list[Aturan]:
        self.ambil_event(id_event) #melempar error kalo event tidak ada
        baris = self._db.execute(
            f"""
            SELECT {_KOLOM_ATURAN}
            FROM Aturan
            WHERE id_aturan IN (
                SELECT id_aturan FROM AturanEvent
                WHERE id_event = ? AND condition = ?
            )
            ORDER BY id_aturan
            """,
            (id_event, condition),
        ).fetchall()
        return [Aturan(*b) for b in baris]
