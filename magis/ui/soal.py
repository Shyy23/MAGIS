"""Tampilan soal bertahap di terminal (09-soal-tema bagian 4). Dipakai Challenge dan Battle."""
from __future__ import annotations

from magis.engine.soal import HURUF, HasilSoal, SesiSoal, opsi_tahap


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
                  tunjukkan_kunci: bool = True, selingan: str | None = None) -> HasilSoal:
    """Menampilkan semua tahap sampai tuntas atau gagal. Mengembalikan HasilSoal.

    tunjukkan_kunci: tampilkan jawaban benar setelah salah (bahan belajar). Matikan bila
    desain memutuskan kunci tidak boleh terlihat.
    """
    while not sesi_soal.selesai:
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
