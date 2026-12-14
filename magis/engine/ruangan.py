"""Logika pergerakan antar ruangan dan penyelesaian misi.

Aturan:
  - Jalur searah: player hanya bisa maju lewat KoneksiRuangan.
  - Kabur (hanya monster/boss) kembali ke ruangan sebelumnya untuk memilih jalur lagi.
  - Keluar membuang ekspedisi; misi berikutnya mulai lagi dari ruangan awal.
"""
from __future__ import annotations

from magis.engine.loot import beri_loot, boleh_loot_misi, undi_loot


def pilihan_jalur(ekspedisi, *, misi_repo) -> list[tuple]:
    """Daftar (arah, Ruangan) dari posisi sekarang. Kosong = ruangan terakhir."""
    return [
        (k.direction, misi_repo.ambil_ruangan(ekspedisi.id_misi, k.no_ruangan_tujuan))
        for k in misi_repo.daftar_koneksi(ekspedisi.id_misi, ekspedisi.no_ruangan)
    ]


def selesaikan_misi(id_player, id_misi, *, katalog, player_repo, misi_repo, rng):
    """Beri loot misi (hanya pertama kali) lalu catat selesai. Mengembalikan HasilLoot/None."""
    misi = misi_repo.ambil_misi(id_misi)
    hasil = None
    if misi.id_loot and boleh_loot_misi(misi_repo, id_player, id_misi):
        hasil = undi_loot(katalog, misi.id_loot, rng)
        beri_loot(player_repo, id_player, hasil, katalog=katalog)
    misi_repo.catat_misi_selesai(id_player, id_misi)
    return hasil
