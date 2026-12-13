class MagisError(Exception):
    """Induk semua galat di MAGIS."""


class DataTidakDitemukan(MagisError):
    """Dipakai saat id yang dicari tidak ada."""


class ItemKurang(MagisError):
    """Dipakai saat player tidak punya item yang ingin dikurangi."""


class GoldKurang(MagisError):
    """Dipakai saat gold player kurang dari harga."""


class SkillSudahTerbuka(MagisError):
    """Dipakai saat skill sudah dimiliki player."""

class TipeEventSalah(MagisError):
    """Dipakai saat event dijalankan oleh handler tipe yang berbeda."""

class SkillTerkunci(MagisError):
    """Dipakai saat level atau skill prasyarat belum terpenuhi."""

