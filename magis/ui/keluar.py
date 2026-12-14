"""Penanganan Ctrl+C (dan Ctrl+D / Ctrl+Z) supaya pemain tidak melihat traceback.

Cara kerja:
  * `buat_input_aman()` membungkus input(). Jika pemain menekan Ctrl+C saat game
    menunggu input, muncul konfirmasi "Keluar dari game?".
      - y  -> KeluarGame dilempar, naik ke app.jalankan, lalu game ditutup rapi
              (musik dihentikan, koneksi database ditutup).
      - n  -> pertanyaan yang tadi ditanyakan diulang; game lanjut seperti biasa.
      - Ctrl+C lagi saat konfirmasi -> dianggap ingin keluar.
  * Jika input ditutup (EOF: Ctrl+D di Linux/macOS, Ctrl+Z + Enter di Windows),
    konfirmasi tidak mungkin ditampilkan, jadi game langsung ditutup rapi.

Progres: ekspedisi otomatis tersimpan setiap kali pemain tiba di persimpangan jalur,
jadi keluar di tengah ruangan hanya mengulang ruangan yang sedang berjalan.
"""
from __future__ import annotations


class KeluarGame(Exception):
    """Sinyal bahwa pemain memilih keluar dari game (bukan error)."""


PESAN_KONFIRMASI = "Keluar dari game? Progres terakhir yang tersimpan tetap aman. (y/n): "


def _yakin_keluar(tanya, tulis, pesan_konfirmasi: str) -> bool:
    while True:
        try:
            jawaban = tanya(pesan_konfirmasi).strip().lower()
        except (KeyboardInterrupt, EOFError):
            return True  # Ctrl+C dua kali = memang ingin keluar
        if jawaban in ("y", "ya"):
            return True
        if jawaban in ("n", "t", "tidak"):
            return False
        tulis("[Peringatan] Masukkan 'y' untuk ya atau 'n' untuk tidak.")


def buat_input_aman(tanya=input, tulis=print, *, pesan_konfirmasi: str = PESAN_KONFIRMASI):
    """Mengembalikan fungsi pengganti input() yang aman terhadap Ctrl+C."""

    def tanya_aman(pesan: str = "") -> str:
        while True:
            try:
                return tanya(pesan)
            except EOFError:
                tulis("\nInput ditutup. Keluar dari game.")
                raise KeluarGame from None
            except KeyboardInterrupt:
                tulis("")  # pindah baris agar tidak menempel di prompt
                if _yakin_keluar(tanya, tulis, pesan_konfirmasi):
                    raise KeluarGame from None
                # pemain memilih lanjut: ulangi pertanyaan semula

    return tanya_aman