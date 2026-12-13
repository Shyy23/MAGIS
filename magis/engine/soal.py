"""Mesin soal bertahap, dipakai bersama oleh Challenge dan Battle (09-soal-tema).

Aturan:
  - Soal event: urutan dan jumlahnya = baris SoalEvent milik event, urut `order`.
  - Soal battle: diundi dari soal jenis battle pada tema dan tingkat 1..N milik ruangan.
  - Satu soal terdiri dari 1-3 tahap. Gagal di satu tahap menghentikan soal (tahap berikut
    tidak ditampilkan). Jumlah tahap diambil dari TahapanSoal, bukan dari tingkat_kesulitan.
  - Pada soal bertingkat 2-3, ekspresi tahap berikutnya adalah kunci jawaban tahap sebelumnya.
    Pada tingkat 1, tiap tahap berdiri sendiri dan perintahnya sudah lengkap.
  - Engine ini hanya menilai. Math bonus, hukuman, dan hadiah diurus Battle / Challenge.
"""
from __future__ import annotations

import random

from magis.contracts.errors import DataTidakDitemukan
from magis.contracts.models import Soal, TahapanSoal, HasilTahap, HasilSoal

HURUF = ("A", "B", "C", "D")
@property
def tuntas(self) -> bool:
    return self.tahap_benar == self.total_tahap

def opsi_tahap(tahap: TahapanSoal) -> dict[str, str]:
    return {"A": tahap.opsi_a, "B": tahap.opsi_b, "C": tahap.opsi_c, "D": tahap.opsi_d}

def huruf_kunci(tahap: TahapanSoal) -> str:
    """Kunci disimpan sebagai huruf A-D; teks yang sama dengan salah satu opsi juga diterima."""
    kunci = tahap.kunci_jawaban.strip()
    if kunci.upper() in HURUF:
        return kunci.upper()
    for huruf, teks in opsi_tahap(tahap).items():
        if teks.strip() == kunci:
            return huruf
    raise DataTidakDitemukan(
        f"kunci jawaban soal {tahap.id_soal} tahap {tahap.no_tahap} tidak cocok dengan opsi mana pun"
    )

class SesiSoal:
    """Satu soal yang sedang dikerjakan: tahap sekarang, jawaban, dan hasilnya."""

    def __init__(self, soal: Soal, tahapan: list[TahapanSoal]) -> None:
        if not tahapan:
            raise DataTidakDitemukan(f"soal {soal.id_soal} tidak punya tahapan")
        self.soal = soal
        self._tahapan = sorted(tahapan, key=lambda t: t.no_tahap)
        self._indeks = 0
        self._benar = 0
        self._gagal = False

    @property
    def total_tahap(self) -> int:
        return len(self._tahapan)

    @property
    def selesai(self) -> bool:
        return self._gagal or self._indeks >= self.total_tahap

    @property
    def tahap_sekarang(self) -> TahapanSoal | None:
        return None if self.selesai else self._tahapan[self._indeks]

    @property
    def nomor_tahap(self) -> int:
        """Tahap yang sedang tampil, mulai dari 1."""
        return self._indeks + 1

    def ekspresi_tampil(self) -> str | None:
        """Ekspresi di atas perintah. None bila tahap itu tidak butuh ekspresi."""
        if self._indeks == 0:
            return self.soal.ekspresi_soal
        if self.soal.tingkat_kesulitan >= 2:
            sebelum = self._tahapan[self._indeks - 1]
            return opsi_tahap(sebelum)[huruf_kunci(sebelum)]
        return None

    def jawab(self, huruf: str) -> HasilTahap:
        if self.selesai:
            raise ValueError("soal sudah selesai")
        huruf = huruf.strip().upper()
        if huruf not in HURUF:
            raise ValueError("jawaban harus salah satu dari A, B, C, D")

        tahap = self._tahapan[self._indeks]
        kunci = huruf_kunci(tahap)
        benar = huruf == kunci
        if benar:
            self._benar += 1
            self._indeks += 1
        else:
            self._gagal = True
        return HasilTahap(benar, kunci, opsi_tahap(tahap)[kunci], self.selesai)

    def hasil(self) -> HasilSoal:
        return HasilSoal(self.soal.id_soal, self._benar, self.total_tahap)

def mulai_soal(id_soal: str, *, katalog) -> SesiSoal:
    return SesiSoal(katalog.ambil_soal(id_soal), katalog.daftar_tahapan_soal(id_soal))


def daftar_id_soal_event(id_event: str, *, event_repo) -> list[str]:
    """Soal event berurutan menurut `order`. Jumlah soal = jumlah baris SoalEvent."""
    return [se.id_soal for se in sorted(event_repo.daftar_soal_event(id_event), key=lambda s: s.order)]


def undi_soal_battle(id_tema: str, tingkat_maks: int, *, katalog, rng: random.Random) -> Soal:
    """Satu soal acak untuk satu giliran. Melempar DataTidakDitemukan bila bank soal kosong."""
    kandidat = katalog.daftar_soal_battle(id_tema, tingkat_maks)
    if not kandidat:
        raise DataTidakDitemukan(
            f"tidak ada soal battle untuk tema {id_tema} sampai tingkat {tingkat_maks}"
        )
    return rng.choice(kandidat)
