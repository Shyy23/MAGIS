"""Halaman Status Pemain di terminal."""
from magis.engine.status import ambil_status


def jalankan_status(id_player, *, ekspedisi=None, tanya=input, tulis=print, **repo):
    player, jumlah_skill = ambil_status(id_player, **repo)
    tulis("\n=== STATUS PEMAIN ===")
    tulis(f"Nama  : {player.name}")
    tulis(f"Level : {player.level} | EXP: {player.exp}")
    tulis(f"Gold  : {player.gold}")
    hp, mp = player.hp, player.mp
    if ekspedisi is not None:  # sedang di dalam misi: tampilkan yang berjalan
        hp = f"{ekspedisi.hp}/{ekspedisi.hp_maks}"
        mp = f"{ekspedisi.mp}/{ekspedisi.mp_maks}"
    tulis(f"HP    : {hp} | MP: {mp} | ATK: {player.atk}")
    tulis(f"Skill : {jumlah_skill} dimiliki")
    tanya("[Enter] untuk kembali...")
