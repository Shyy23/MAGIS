"""Pembantu tampilan terminal."""
import os
import sys


def bersihkan_layar() -> None:
    """Hapus layar terminal. Tidak melakukan apa pun jika output bukan terminal
    (mis. saat test atau output dialihkan ke file)."""
    if not sys.stdout.isatty():
        return
    os.system("cls" if os.name == "nt" else "clear")
