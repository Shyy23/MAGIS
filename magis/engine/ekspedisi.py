"""State ekspedisi: HP/MP yang sedang berjalan dan posisi ruangan.

HP/MP di Player adalah stat dasar (maksimum) dan tidak diubah di sini.
State ini hidup di memori selama satu ekspedisi; belum disimpan ke database.
"""
from __future__ import annotations

from magis.contracts.errors import JumlahPemulihanTidakValid, StatTidakValid
from magis.contracts.models import Ekspedisi

STAT_VALID = ("hp", "mp")

def mulai_ekspedisi(id_player: str, id_misi: str, *, player_repo, misi_repo) -> Ekspedisi:
    """Mulai di ruangan awal misi dengan HP/MP penuh."""
    player = player_repo.ambil_player(id_player)
    ruangan = misi_repo.ambil_ruangan_awal(id_misi)
    return Ekspedisi(
        id_player=id_player,
        id_misi=id_misi,
        no_ruangan=ruangan.no_ruangan,
        hp=player.hp,
        mp=player.mp,
        hp_maks=player.hp,
        mp_maks=player.mp,
    )


def selaraskan_stat(ekspedisi: Ekspedisi, player) -> int:
    """Samakan batas HP/MP ekspedisi dengan stat player setelah naik level.

    HP yang sedang berjalan ikut naik sebesar kenaikan batasnya (tidak pulih penuh).
    MP maks tetap 100, jadi MP tidak berubah. Mengembalikan tambahan HP.
    """
    tambah_hp = max(player.hp - ekspedisi.hp_maks, 0)
    ekspedisi.hp_maks += tambah_hp
    ekspedisi.hp += tambah_hp
    tambah_mp = max(player.mp - ekspedisi.mp_maks, 0)
    ekspedisi.mp_maks += tambah_mp
    ekspedisi.mp += tambah_mp
    return tambah_hp


def pulihkan_penuh(ekspedisi: Ekspedisi) -> None:
    """Dipakai saat kalah: HP/MP kembali penuh."""
    ekspedisi.hp = ekspedisi.hp_maks
    ekspedisi.mp = ekspedisi.mp_maks


def pulihkan(ekspedisi: Ekspedisi, stat: str, jumlah: int) -> int:
    """Tambah HP atau MP sebesar jumlah, tidak melebihi maksimum.

    Mengembalikan jumlah yang benar-benar bertambah (kelebihan dibuang).
    """
    if stat not in STAT_VALID:
        raise StatTidakValid(f"stat harus salah satu dari {STAT_VALID}, bukan {stat!r}")
    if jumlah < 0:
        raise JumlahPemulihanTidakValid("jumlah pemulihan tidak boleh negatif")

    sekarang = getattr(ekspedisi, stat)
    maks = getattr(ekspedisi, f"{stat}_maks")
    baru = min(sekarang + jumlah, maks)
    setattr(ekspedisi, stat, baru)
    return baru - sekarang
