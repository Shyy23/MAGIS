"""Halaman Buku Skill di terminal."""
from magis.engine.skill import buka, daftar_buku_skill
from magis.ui.layar import bersihkan_layar

LABEL = {"dimiliki": "Dimiliki", "terkunci": "Terkunci",
         "gold_kurang": "Gold kurang", "bisa_dibuka": "Bisa dibuka"}
def jalankan_buku_skill(id_player, *, tanya=input, tulis=print, **repo):
    bersihkan_layar()
    while True:
        daftar = daftar_buku_skill(id_player, **repo)
        gold = repo["player_repo"].ambil_player(id_player).gold
        tulis(f"\n=== BUKU SKILL === Gold: {gold}")
        for nomor, b in enumerate(daftar, 1):
            tulis(f"[{nomor}] {b.skill.name} - {LABEL[b.status]}")
        tulis("[0] Kembali")

        pilihan = tanya("Pilih skill: ").strip()
        if pilihan == "0":
            return
        if pilihan not in [str(n) for n in range(1, len(daftar) + 1)]:
            tulis("Pilihan tidak valid.")
            continue

        b = daftar[int(pilihan) - 1]
        s = b.skill
        tulis(f"\n{s.name}: {s.description}")
        tulis(f"Damage {s.damage} | MP {s.mp_cost or 0} | Harga {s.price}")
        if b.alasan:
            tulis("Belum bisa dibuka: " + ", ".join(b.alasan))
        elif b.status == "bisa_dibuka":
            if tanya("Buka skill ini? (y/n): ").strip().lower() == "y":
                buka(id_player, s.id_skill, **repo)
                tulis(f"{s.name} terbuka!")