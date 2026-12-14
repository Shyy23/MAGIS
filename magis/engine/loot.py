""" Pengundian dan pemberian loot. """
from __future__ import annotations

import random

from magis.contracts.models import HasilLoot
from magis.engine.level import tambah_exp


def undi_loot(katalog, id_loot: str, rng: random.Random) -> HasilLoot:
    loot = katalog.ambil_loot(id_loot)
    gold = rng.randint(loot.gold_min, loot.gold_max)

    id_item = None
    daftar = katalog.daftar_item_loot(id_loot)
    peluang = loot.chance_drop or 0.0
    if daftar and rng.random() < peluang:
        id_item = rng.choices(daftar, weights=[item.bobot for item in daftar])[0].id_item

    return HasilLoot(gold, loot.exp, id_item)

def beri_loot(player_repo, id_player: str, hasil: HasilLoot, *, katalog) -> int:
    """Tambah gold, EXP, dan item. Mengembalikan jumlah level yang naik."""
    player = player_repo.ambil_player(id_player)
    player.gold += hasil.gold
    naik = tambah_exp(player, hasil.exp, katalog=katalog)
    player_repo.simpan_player(player)
    if hasil.id_item is not None:
        player_repo.tambah_item(id_player, hasil.id_item)
    return naik

def boleh_loot_ruangan(misi_repo, id_player: str, ruangan) -> bool:
    """Panggil SEBELUM catat_ruangan_selesai."""
    selesai = misi_repo.daftar_ruangan_selesai(id_player, ruangan.id_misi)
    lapisan = misi_repo.daftar_lapisan_selesai(id_player, ruangan.id_misi)
    return ruangan.no_ruangan not in selesai and ruangan.lapisan not in lapisan

def boleh_loot_misi(misi_repo, id_player: str, id_misi: str) -> bool:
    """Panggil SEBELUM catat_misi_selesai."""
    return id_misi not in misi_repo.daftar_misi_selesai(id_player)
