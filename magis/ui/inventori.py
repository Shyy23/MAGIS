"""Halaman Inventori di terminal."""
from magis.engine.inventori import daftar_inventori
from magis.ui.layar import bersihkan_layar

TARGET = {"self": "diri sendiri", "enemy": "musuh"}


def jalankan_inventori(id_player, *, tanya=input, tulis=print, **repo):
    bersihkan_layar()
    while True:
        daftar = daftar_inventori(id_player, **repo)
        tulis("\n=== INVENTORI ===")
        if not daftar:
            tulis("Inventori masih kosong.")
        for nomor, (item, jumlah) in enumerate(daftar, 1):
            tulis(f"[{nomor}] {item.name} x{jumlah}")
        tulis("[0] Kembali")

        pilihan = tanya("Pilih item: ").strip()
        if pilihan == "0":
            return
        if pilihan not in [str(n) for n in range(1, len(daftar) + 1)]:
            tulis("Pilihan tidak valid.")
            continue

        item = daftar[int(pilihan) - 1][0]
        tulis(f"\n{item.name}: {item.description}")
        tulis(f"Efek: {item.effect_type.upper()} {item.effect_value}"
              f" | Target: {TARGET[item.target]}")
