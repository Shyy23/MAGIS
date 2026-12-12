from __future__ import annotations

import sqlite3

from magis.contracts.errors import DataTidakDitemukan
from magis.contracts.models import KoneksiRuangan, Misi, Ruangan

_KOLOM_MISI = "id_misi, name, description, type, min_level, max_level, id_loot, id_prasyarat"
_KOLOM_RUANGAN = "id_misi, no_ruangan, name, id_event, lapisan"
_KOLOM_KONEKSI = "id_misi, no_ruangan_asal, no_ruangan_tujuan, direction"


class MisiRepositorySqlite:
    """Penyimpanan misi, navigasi ruangan, dan progres misi player di SQLite."""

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

    def _pastikan_misi_ada(self, id_misi: str) -> None:
        baris = self._db.execute(
            "SELECT 1 FROM Misi WHERE id_misi = ?",
            (id_misi,),
        ).fetchone()
        if baris is None:
            raise DataTidakDitemukan(f"misi {id_misi} tidak ada")

    def daftar(self) -> list[Misi]:
        baris = self._db.execute(
            f"SELECT {_KOLOM_MISI} FROM Misi ORDER BY id_misi"
        ).fetchall()
        return [Misi(*b) for b in baris]

    def ambil(self, id_misi: str) -> Misi:
        baris = self._db.execute(
            f"SELECT {_KOLOM_MISI} FROM Misi WHERE id_misi = ?",
            (id_misi,),
        ).fetchone()
        if baris is None:
            raise DataTidakDitemukan(f"misi {id_misi} tidak ada")
        return Misi(*baris)

    def ruangan_awal(self, id_misi: str) -> Ruangan:
        self._pastikan_misi_ada(id_misi)
        baris = self._db.execute(
            f"SELECT {_KOLOM_RUANGAN} FROM Ruangan WHERE id_misi = ? ORDER BY no_ruangan LIMIT 1",
            (id_misi,),
        ).fetchone()
        if baris is None:
            raise DataTidakDitemukan(f"ruangan awal misi {id_misi} tidak ada")
        return Ruangan(*baris)

    def ruangan(self, id_misi: str, no: int) -> Ruangan:
        baris = self._db.execute(
            f"SELECT {_KOLOM_RUANGAN} FROM Ruangan WHERE id_misi = ? AND no_ruangan = ?",
            (id_misi, no),
        ).fetchone()
        if baris is None:
            raise DataTidakDitemukan(f"ruangan {no} pada misi {id_misi} tidak ada")
        return Ruangan(*baris)

    def koneksi_dari(self, id_misi: str, no: int) -> list[KoneksiRuangan]:
        self.ruangan(id_misi, no)
        baris = self._db.execute(
            f"""
            SELECT {_KOLOM_KONEKSI}
            FROM KoneksiRuangan
            WHERE id_misi = ? AND no_ruangan_asal = ?
            ORDER BY no_ruangan_tujuan
            """,
            (id_misi, no),
        ).fetchall()
        return [KoneksiRuangan(*b) for b in baris]

    def misi_selesai(self, id_player: str) -> set[str]:
        self._pastikan_player_ada(id_player)
        baris = self._db.execute(
            "SELECT id_misi FROM PlayerMisi WHERE id_player = ? AND status = 1 ORDER BY id_misi",
            (id_player,),
        ).fetchall()
        return {b[0] for b in baris}

    def catat_misi_selesai(self, id_player: str, id_misi: str) -> None:
        self._pastikan_player_ada(id_player)
        self._pastikan_misi_ada(id_misi)
        with self._db:
            baris = self._db.execute(
                "SELECT status FROM PlayerMisi WHERE id_player = ? AND id_misi = ?",
                (id_player, id_misi),
            ).fetchone()
            if baris is None:
                self._db.execute(
                    "INSERT INTO PlayerMisi (id_player, id_misi, status) VALUES (?, ?, 1)",
                    (id_player, id_misi),
                )
            elif baris[0] != 1:
                self._db.execute(
                    "UPDATE PlayerMisi SET status = 1 WHERE id_player = ? AND id_misi = ?",
                    (id_player, id_misi),
                )

    def ruangan_selesai(self, id_player: str, id_misi: str) -> set[int]:
        self._pastikan_player_ada(id_player)
        self._pastikan_misi_ada(id_misi)
        baris = self._db.execute(
            """
            SELECT no_ruangan FROM PlayerRuangan
            WHERE id_player = ? AND id_misi = ? AND status = 1
            ORDER BY no_ruangan
            """,
            (id_player, id_misi),
        ).fetchall()
        return {b[0] for b in baris}

    def catat_ruangan_selesai(self, id_player: str, id_misi: str, no: int) -> None:
        self._pastikan_player_ada(id_player)
        self.ruangan(id_misi, no)
        with self._db:
            baris = self._db.execute(
                """
                SELECT status FROM PlayerRuangan
                WHERE id_player = ? AND id_misi = ? AND no_ruangan = ?
                """,
                (id_player, id_misi, no),
            ).fetchone()
            if baris is None:
                self._db.execute(
                    """
                    INSERT INTO PlayerRuangan (id_player, id_misi, no_ruangan, status)
                    VALUES (?, ?, ?, 1)
                    """,
                    (id_player, id_misi, no),
                )
            elif baris[0] != 1:
                self._db.execute(
                    """
                    UPDATE PlayerRuangan SET status = 1
                    WHERE id_player = ? AND id_misi = ? AND no_ruangan = ?
                    """,
                    (id_player, id_misi, no),
                )
