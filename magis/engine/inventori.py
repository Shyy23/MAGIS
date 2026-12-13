"""Logika Inventori: hanya membaca (pakai item menyusul)."""


def daftar_inventori(id_player, *, katalog, player_repo) -> list[tuple]:
    """Daftar (Item, jumlah), urut menurut id_item."""
    isi = player_repo.ambil_inventori(id_player)
    return [(katalog.ambil_item(id_item), isi[id_item]) for id_item in sorted(isi)]

## TODO : Kurangi item dan terapkan efek