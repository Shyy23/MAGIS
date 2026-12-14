"""Level player: kurva EXP dan stat per level (catatan balancing).

Aturan:
  - Level 1..10. EXP dari level L ke L+1 = 100 + 10 x (L - 1), jadi 100, 110, ... 180.
  - Player.exp menyimpan sisa EXP di level sekarang (sisa terbawa saat naik level).
    Di level maksimum EXP tidak dihitung lagi.
  - HP maks naik A02 per level dan ATK naik A03 per level (tabel Aturan). MP maks tetap.
"""
from __future__ import annotations

LEVEL_MAKS = 10
EXP_AWAL = 100        # EXP dari level 1 ke level 2
EXP_TAMBAHAN = 10     # kebutuhan EXP naik segini tiap level
HP_DASAR = 100        # stat player di level 1
ATK_DASAR = 10
ID_ATURAN_HP = "A02"  # hp_naik_per_level
ID_ATURAN_ATK = "A03"  # atk_naik_per_level


def exp_dibutuhkan(level: int) -> int | None:
    """EXP untuk naik dari level ini ke level berikutnya. None di level maksimum."""
    if level >= LEVEL_MAKS:
        return None
    return EXP_AWAL + EXP_TAMBAHAN * (level - 1)


def total_exp_mencapai(level: int) -> int:
    """Total EXP sejak awal untuk mencapai level ini (level 1 = 0)."""
    return EXP_AWAL * (level - 1) + EXP_TAMBAHAN * (level - 1) * (level - 2) // 2


def stat_level(level: int, *, katalog) -> tuple[int, int]:
    """(HP maks, ATK) player di level ini. Kenaikan per level dibaca dari tabel Aturan."""
    hp_naik = katalog.ambil_aturan(ID_ATURAN_HP).value
    atk_naik = katalog.ambil_aturan(ID_ATURAN_ATK).value
    return HP_DASAR + hp_naik * (level - 1), ATK_DASAR + atk_naik * (level - 1)


def tambah_exp(player, exp: int, *, katalog) -> int:
    """Tambah EXP ke player lalu naik level selama EXP cukup. Mengembalikan jumlah level naik.

    Mengubah objek player saja; simpan ke repository dilakukan pemanggil.
    """
    if player.level >= LEVEL_MAKS:
        player.exp = 0
        return 0

    player.exp += exp
    naik = 0
    while player.level < LEVEL_MAKS and player.exp >= exp_dibutuhkan(player.level):
        player.exp -= exp_dibutuhkan(player.level)
        player.level += 1
        naik += 1
    if player.level >= LEVEL_MAKS:
        player.exp = 0
    if naik:
        player.hp, player.atk = stat_level(player.level, katalog=katalog)
    return naik
