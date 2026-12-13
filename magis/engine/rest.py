"""Event Rest: pilih pulihkan HP atau MP.

Besar pemulihan diambil dari Aturan.value yang dipasang lewat AturanEvent:
  condition 0 = pilihan HP, condition 1 = pilihan MP.
Aturan.value dibaca sebagai PERSEN dari maksimum (25 = 25%), dibulatkan ke bawah.
"""
from __future__ import annotations

from magis.contracts.errors import DataTidakDitemukan, PilihanRestTidakValid, TipeEventSalah
from magis.contracts.models import Ekspedisi, HasilRest, OpsiRest
from magis.engine.ekspedisi import pulihkan

PILIHAN_STAT = {0: "hp", 1: "mp"}

def _cek_tipe(event) -> None:
    if event.type != "rest":
        raise TipeEventSalah(f"event {event.id_event} bukan rest")


def _persen(event, pilihan: int, event_repo) -> int:
    stat = PILIHAN_STAT[pilihan]
    aturan = [
        a for a in event_repo.daftar_aturan_event(event.id_event, pilihan)
        if a.effect_type == stat
    ]
    if not aturan:
        raise DataTidakDitemukan(
            f"event {event.id_event} tidak punya aturan {stat} untuk condition {pilihan}"
        )
    return sum(a.value for a in aturan)


def daftar_opsi_rest(event, *, event_repo) -> list[OpsiRest]:
    """Pilihan yang ditampilkan di halaman Rest (HP dulu, lalu MP)."""
    _cek_tipe(event)
    return [OpsiRest(p, PILIHAN_STAT[p], _persen(event, p, event_repo)) for p in (0, 1)]


def istirahat(
        event, ruangan, ekspedisi: Ekspedisi, pilihan: int, *, event_repo, misi_repo
        ) -> HasilRest:
    """Terapkan pilihan Rest ke ekspedisi lalu catat ruangan selesai."""
    _cek_tipe(event)
    if pilihan not in PILIHAN_STAT:
        raise PilihanRestTidakValid("pilihan rest harus 0 (HP) atau 1 (MP)")

    stat = PILIHAN_STAT[pilihan]
    persen = _persen(event, pilihan, event_repo)
    maks = getattr(ekspedisi, f"{stat}_maks")
    sebelum = getattr(ekspedisi, stat)
    dipulihkan = pulihkan(ekspedisi, stat, maks * persen // 100)

    misi_repo.catat_ruangan_selesai(ekspedisi.id_player, ruangan.id_misi, ruangan.no_ruangan)
    return HasilRest(stat, persen, dipulihkan, sebelum, sebelum + dipulihkan)
