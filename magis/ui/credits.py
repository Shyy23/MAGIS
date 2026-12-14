"""Halaman Credits di terminal (tanpa akses database)."""
from magis.ui.layar import bersihkan_layar

DAFTAR_CREDITS = (
    ("Judul Game", ("MAGIS - Math Adventure Game in Terminal",)),
    ("Tim Pengembang", ("Kelompok MAGIS - Dasar Pemrograman",)),
    ("Pembimbing", ("Dosen Pengampu Dasar Pemrograman",)),
    ("Tools", ("Python", "SQLite", "Figma")),
    ("Terima Kasih", ("Terima kasih telah memainkan MAGIS!",)),
)


def jalankan_credits(*, tanya=None, tulis=None) -> None:
    """Menampilkan halaman credits lalu kembali setelah user menekan Enter."""
    tanya = input if tanya is None else tanya
    tulis = print if tulis is None else tulis

    bersihkan_layar()
    tulis("\n=== CREDITS ===")
    for peran, daftar_nama in DAFTAR_CREDITS:
        tulis(f"\n[{peran}]")
        for nama in daftar_nama:
            tulis(f"  - {nama}")

    tanya("\n[Enter] untuk kembali...")
