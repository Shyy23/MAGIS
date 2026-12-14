"""Pembantu tampilan terminal.

Aturan layar di seluruh UI:
  1. Layar hanya dibersihkan di AWAL tampilan baru.
  2. Teks yang masih harus dibaca tidak boleh terhapus mendadak: tahan dengan
     tunggu_enter() sebelum membersihkan, atau (untuk peringatan input salah) tampilkan
     di layar yang digambar ulang sehingga tetap terlihat sampai input berikutnya.
"""
import os
import sys


def bersihkan_layar() -> None:
    """Hapus layar terminal. Tidak melakukan apa pun jika output bukan terminal
    (mis. saat test atau output dialihkan ke file)."""
    if not sys.stdout.isatty():
        return
    os.system("cls" if os.name == "nt" else "clear")


def tunggu_enter(tanya=input, pesan: str = "[Enter] untuk lanjut...") -> None:
    """Tahan layar sampai pemain menekan Enter, supaya teks terbaca sebelum layar diganti."""
    tanya(pesan)
