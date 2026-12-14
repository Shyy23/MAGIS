"""Event Challenge (asesmen formatif).

Mode "ulang"  : opsi yang salah dicoret, tahap diulang sampai benar, reward penuh.
Mode "lanjut" : salah tetap lanjut ke soal berikutnya, reward berkurang.
"""
from __future__ import annotations

from magis.contracts.errors import JawabanTidakValid
from magis.contracts.models import HasilTahap
from magis.engine.loot import HasilLoot, beri_loot, boleh_loot_ruangan, undi_loot
from magis.engine.soal import HURUF, SesiSoal, huruf_kunci, opsi_tahap

# Tidak ada kolom mode di tabel Event: daftarkan id event mode "lanjut" di sini.
EVENT_MODE_LANJUT: frozenset[str] = frozenset({"E10"})  # M04: Dinding Teka-teki

BUFF_CHALLENGE_PERSEN = 10  # tiap Challenge selesai: bonus damage untuk satu battle berikutnya


def mode_event(id_event: str) -> str:
    return "lanjut" if id_event in EVENT_MODE_LANJUT else "ulang"


class SesiSoalUlang(SesiSoal):
    """Salah tidak menghentikan soal: opsi dicoret dan tahap yang sama diulang."""

    def __init__(self, soal, tahapan) -> None:
        super().__init__(soal, tahapan)
        self.dicoret: set[str] = set()

    def jawab(self, huruf: str) -> HasilTahap:
        huruf = huruf.strip().upper()
        if self.selesai or huruf not in HURUF or huruf in self.dicoret:
            raise JawabanTidakValid("jawaban tidak bisa dipilih")
        tahap = self.tahap_sekarang
        kunci = huruf_kunci(tahap)
        if huruf != kunci:
            self.dicoret.add(huruf)
            return HasilTahap(False, "", "", False)  # kunci tidak dibocorkan
        hasil = super().jawab(huruf)
        self.dicoret = set()
        return hasil


def beri_buff_challenge(ekspedisi) -> int:
    """Tambahkan buff ke ekspedisi (dipakai sebagai bagian math bonus). Mengembalikan persen."""
    ekspedisi.bonus_challenge += BUFF_CHALLENGE_PERSEN
    return BUFF_CHALLENGE_PERSEN


def persen_reward(benar: int, total: int) -> int:
    if benar == total:
        return 100
    if benar == 0:
        return 0
    return {1: 70, 2: 40}.get(total - benar, 0)


def selesaikan_challenge(event, ruangan, id_player, persen: int, *, katalog,
                         player_repo, misi_repo, rng) -> HasilLoot | None:
    """Beri loot sesuai persen (item hanya jika 100), lalu catat ruangan selesai."""
    hasil = None
    if event.id_loot and boleh_loot_ruangan(misi_repo, id_player, ruangan):
        penuh = undi_loot(katalog, event.id_loot, rng)
        hasil = HasilLoot(penuh.gold * persen // 100, penuh.exp * persen // 100,
                          penuh.id_item if persen == 100 else None)
        beri_loot(player_repo, id_player, hasil, katalog=katalog)
    misi_repo.catat_ruangan_selesai(id_player, ruangan.id_misi, ruangan.no_ruangan)
    return hasil
