"""Data untuk halaman StatusPemain ."""

def ambil_status(id_player, *, player_repo):
    """Mengembalikan (Player, jumlah skill yang dimiliki)."""
    player = player_repo.ambil_player(id_player)
    return player, len(player_repo.daftar_id_skill(id_player))
