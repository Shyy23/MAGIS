"""Halaman Buku Skill di terminal."""
from magis.engine.skill import buka, daftar_buku_skill
from magis.ui.layar import bersihkan_layar

LABEL = {"dimiliki": "Dimiliki", "terkunci": "Terkunci",
         "gold_kurang": "Gold kurang", "bisa_dibuka": "Bisa dibuka"}


def jalankan_buku_skill(id_player, *, tanya=input, tulis=print, **repo):
    pesan: list[str] = []  # detail skill / hasil / peringatan, tampil di bawah daftar
    while True:
        bersihkan_layar()
        daftar = daftar_buku_skill(id_player, **repo)
        gold = repo["player_repo"].ambil_player(id_player).gold
        tulis(f"\n=== BUKU SKILL === Gold: {gold}")
        for nomor, b in enumerate(daftar, 1):
            tulis(f"[{nomor}] {b.skill.name} - {LABEL[b.status]}")
        tulis("[0] Kembali")
        for baris in pesan:
            tulis(baris)
        pesan = []

        pilihan = tanya("Pilih skill: ").strip()
        if pilihan == "0":
            return
        if pilihan not in [str(n) for n in range(1, len(daftar) + 1)]:
            pesan = ["Pilihan tidak valid."]
            continue

        b = daftar[int(pilihan) - 1]
        s = b.skill
        detail = [f"\n{s.name}: {s.description}",
                  f"Damage {s.damage} | MP {s.mp_cost or 0} | Harga {s.price}"]
        if b.alasan:
            pesan = detail + ["Belum bisa dibuka: " + ", ".join(b.alasan)]
        elif b.status == "bisa_dibuka":
            for baris in detail:
                tulis(baris)
            if tanya("Buka skill ini? (y/n): ").strip().lower() == "y":
                buka(id_player, s.id_skill, **repo)
                pesan = [f"{s.name} terbuka!"]
        else:
            pesan = detail
