"""Halaman Status Pemain di terminal."""
from magis.engine.status import ambil_status


def jalankan_status(id_player, *, tanya=input, tulis=print, **repo):
    player, jumlah_skill = ambil_status(id_player, **repo)
    tulis("\n=== STATUS PEMAIN ===")
    tulis(f"Nama  : {player.name}")
    tulis(f"Level : {player.level} | EXP: {player.exp}")
    tulis(f"Gold  : {player.gold}")
    tulis(f"HP    : {player.hp} | MP: {player.mp} | ATK: {player.atk}")
    tulis(f"Skill : {jumlah_skill} dimiliki")
    tanya("[Enter] untuk kembali...")
