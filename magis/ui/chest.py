"""Halaman Event Chest di terminal."""
from magis.engine.chest import buka_chest


def jalankan_chest(event, ruangan, id_player, *, tanya=input, tulis=print, **repo):
    tulis(f"\n=== {event.name} ===")
    tulis(event.prolog)
    tanya("[Enter] untuk membuka peti...")

    hasil = buka_chest(event, ruangan, id_player, **repo)
    if hasil.loot is None:
        tulis("Tidak ada hadiah baru di sini.")
    else:
        tulis(f"+{hasil.loot.gold} gold, +{hasil.loot.exp} exp")
        if hasil.nama_item:
            tulis(f"Kamu mendapat: {hasil.nama_item}")

    tulis(event.epilog)
    return hasil  # jeda Enter sebelum layar berganti ditangani ruangan._proses_ruangan
