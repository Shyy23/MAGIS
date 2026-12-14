"""Tampilan soal bertahap di terminal (09-soal-tema bagian 4). Dipakai Challenge dan Battle."""
from __future__ import annotations

from magis.engine.soal import HURUF, HasilSoal, SesiSoal, opsi_tahap
from magis.ui.layar import bersihkan_layar, tunggu_enter


def _minta_jawaban(tanya, tulis) -> str:
    while True:
        jawaban = tanya("Jawaban (A/B/C/D): ").strip().upper()
        if jawaban in HURUF:
            return jawaban
        tulis("Pilihan tidak valid. Ketik A, B, C, atau D.")


def _tampilkan_hasil(hasil, tulis, tunjukkan_kunci: bool) -> None:
    if hasil.benar:  # HasilTahap (satu tahap), bukan HasilSoal
        tulis("Benar!")
        return

    tulis("Salah.")
    if tunjukkan_kunci:
        tulis(f"Jawaban yang benar: {hasil.huruf_kunci}. {hasil.teks_kunci}")


def jalankan_soal(sesi_soal: SesiSoal, *, tanya=input, tulis=print,
                  tunjukkan_kunci: bool = True, selingan: str | None = None,
                  header=None) -> HasilSoal:
    """Menampilkan semua tahap sampai tuntas atau gagal. Mengembalikan HasilSoal.

    Tahap pertama tampil di layar yang sudah disiapkan pemanggil. Tiap tahap berikutnya
    memakai layar baru: hasil tahap sebelumnya ditahan sampai Enter, lalu layar dibersihkan
    dan header() (jika ada) dicetak ulang supaya konteks (mis. status musuh) tidak hilang.

    tunjukkan_kunci: tampilkan jawaban benar setelah salah (bahan belajar). Matikan bila
    desain memutuskan kunci tidak boleh terlihat.
    """
    pertama = True
    while not sesi_soal.selesai:
        if not pertama:
            tunggu_enter(tanya)
            bersihkan_layar()
            if header:
                header()
        pertama = False
        tahap = sesi_soal.tahap_sekarang
        if selingan and sesi_soal.nomor_tahap == sesi_soal.total_tahap:
            tulis(f"\n{selingan}")
        tulis(f"\n--- Soal, tahap {sesi_soal.nomor_tahap}/{sesi_soal.total_tahap} ---")

        ekspresi = sesi_soal.ekspresi_tampil()
        if ekspresi:
            tulis(ekspresi)

        tulis(tahap.perintah)
        for huruf, teks in opsi_tahap(tahap).items():
            tulis(f"  {huruf}. {teks}")

        jawaban = _minta_jawaban(tanya, tulis)
        hasil = sesi_soal.jawab(jawaban)
        _tampilkan_hasil(hasil, tulis, tunjukkan_kunci)

    return sesi_soal.hasil()

def tampilkan_penjelasan(soal, *, tulis=print) -> None:
    tulis("\nPenjelasan:")
    tulis(soal.penjelasan_lengkap)
