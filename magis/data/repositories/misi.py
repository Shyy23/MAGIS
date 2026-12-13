from __future__ import annotations

import sqlite3

from magis.contracts.errors import DataTidakDitemukan
from magis.contracts.models import KoneksiRuangan, Misi, Ruangan
from magis.contracts.repositories import PlayerRepository

_KOLOM_MISI = "id_misi, name, description, type, min_level, max_level, id_loot, id_prasyarat"
_KOLOM_RUANGAN = "id_misi, no_ruangan, name, id_event, lapisan, id_tema, tingkat_kesulitan"
_KOLOM_KONEKSI = "id_misi, no_ruangan_asal, no_ruangan_tujuan, direction"


class MisiRepositorySqlite:
    """Penyimpanan misi, navigasi ruangan, dan progres misi player di SQLite."""

    def __init__(self, db: sqlite3.Connection, player_repo: PlayerRepository) -> None:
        self._db = db
        self._player_repo = player_repo  # untuk cek player
        self._db.execute("PRAGMA foreign_keys = ON")

    # --- misi ---

    def daftar_misi(self) -> list[Misi]:
        baris = self._db.execute(
            f"SELECT {_KOLOM_MISI} FROM Misi ORDER BY id_misi"
        ).fetchall()
        return [Misi(*b) for b in baris]

    def ambil_misi(self, id_misi: str) -> Misi:
        baris = self._db.execute(
            f"SELECT {_KOLOM_MISI} FROM Misi WHERE id_misi = ?",
            (id_misi,),
        ).fetchone()
        if baris is None:
            raise DataTidakDitemukan(f"misi {id_misi} tidak ada")
        return Misi(*baris)

    # --- ruangan ---

    def ambil_ruangan_awal(self, id_misi: str) -> Ruangan:
        # Cek misi ada (raise kalau tidak).
        self.ambil_misi(id_misi)
        # Ruangan awal = nomor paling kecil.
        baris = self._db.execute(
            f"SELECT {_KOLOM_RUANGAN} FROM Ruangan WHERE id_misi = ? ORDER BY no_ruangan LIMIT 1",
            (id_misi,),
        ).fetchone()
        if baris is None:
            raise DataTidakDitemukan(f"ruangan awal misi {id_misi} tidak ada")
        return Ruangan(*baris)

    def daftar_ruangan(self, id_misi: str) -> list[Ruangan]:
        # Cek misi ada, supaya id yang salah tidak jadi list kosong.
        self.ambil_misi(id_misi)
        baris = self._db.execute(
            f"SELECT {_KOLOM_RUANGAN} FROM Ruangan WHERE id_misi = ? ORDER BY no_ruangan",
            (id_misi,),
        ).fetchall()
        return [Ruangan(*b) for b in baris]

    def ambil_ruangan(self, id_misi: str, no_ruangan: int) -> Ruangan:
        baris = self._db.execute(
            f"SELECT {_KOLOM_RUANGAN} FROM Ruangan WHERE id_misi = ? AND no_ruangan = ?",
            (id_misi, no_ruangan),
        ).fetchone()
        if baris is None:
            raise DataTidakDitemukan(f"ruangan {no_ruangan} pada misi {id_misi} tidak ada")
        return Ruangan(*baris)

    def daftar_koneksi(self, id_misi: str, no_ruangan: int) -> list[KoneksiRuangan]:
        # Cek ruangan ada, supaya id yang salah tidak jadi list kosong.
        self.ambil_ruangan(id_misi, no_ruangan)
        baris = self._db.execute(
            f"""
            SELECT {_KOLOM_KONEKSI}
            FROM KoneksiRuangan
            WHERE id_misi = ? AND no_ruangan_asal = ?
            ORDER BY no_ruangan_tujuan
            """,
            (id_misi, no_ruangan),
        ).fetchall()
        return [KoneksiRuangan(*b) for b in baris]

    # --- progres player ---

    def daftar_misi_selesai(self, id_player: str) -> set[str]:
        # Cek player ada (raise kalau tidak).
        self._player_repo.ambil_player(id_player)
        baris = self._db.execute(
            "SELECT id_misi FROM PlayerMisi WHERE id_player = ? AND status = 1",
            (id_player,),
        ).fetchall()
        return {b[0] for b in baris}

    def catat_misi_selesai(self, id_player: str, id_misi: str) -> None:
        # Cek player dan misi ada.
        self._player_repo.ambil_player(id_player)
        self.ambil_misi(id_misi)

        # Sudah tercatat? Ya sudah, selesai.
        if id_misi in self.daftar_misi_selesai(id_player):
            return

        with self._db:
            self._db.execute(
                "INSERT INTO PlayerMisi (id_player, id_misi, status) VALUES (?, ?, 1)",
                (id_player, id_misi),
            )

    def daftar_ruangan_selesai(self, id_player: str, id_misi: str) -> set[int]:
        # Cek player dan misi ada.
        self._player_repo.ambil_player(id_player)
        self.ambil_misi(id_misi)
        baris = self._db.execute(
            """
            SELECT no_ruangan FROM PlayerRuangan
            WHERE id_player = ? AND id_misi = ? AND status = 1
            """,
            (id_player, id_misi),
        ).fetchall()
        return {b[0] for b in baris}

    def daftar_lapisan_selesai(self, id_player: str, id_misi: str) -> set[int]:
            # Cek player dan misi ada.
            self._player_repo.ambil_player(id_player)
            self.ambil_misi(id_misi)
            # PlayerRuangan tidak menyimpan lapisan, jadi diambil dari Ruangan.
            baris = self._db.execute(
                """
                SELECT r.lapisan
                FROM PlayerRuangan pr
                JOIN Ruangan r
                ON r.id_misi = pr.id_misi AND r.no_ruangan = pr.no_ruangan
                WHERE pr.id_player = ? AND pr.id_misi = ? AND pr.status = 1
                """,
                (id_player, id_misi),
            ).fetchall()
            return {b[0] for b in baris}
    def catat_ruangan_selesai(self, id_player: str, id_misi: str, no_ruangan: int) -> None:
        # Cek player dan ruangan ada.
        self._player_repo.ambil_player(id_player)
        self.ambil_ruangan(id_misi, no_ruangan)

        if no_ruangan in self.daftar_ruangan_selesai(id_player, id_misi):
            return
        
        with self._db:
            self._db.execute(
                """
                INSERT INTO PlayerRuangan (id_player, id_misi, no_ruangan, status)
                VALUES (?, ?, ?, 1)
                """,
                (id_player, id_misi, no_ruangan),
            )