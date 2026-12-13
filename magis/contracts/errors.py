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

class ValidasiNamaError(MagisError):
    """Dipakai saat nama kosong, hanya spasi, bukan str, atau lebih dari 20 karakter."""

class SaveSudahAda(MagisError):
    """Dipakai saat sudah ada save player dan timpa=False."""

class MisiTerkunci(MagisError):
    """Dipakai saat misi dimulai padahal misi prasyaratnya belum selesai."""

class JawabanTidakValid(MagisError):
    """Dipakai saat jawaban di luar A-D, sudah dicoret, atau soal sudah selesai."""


class MPKurang(MagisError):
    """Dipakai saat MP tidak cukup untuk memakai skill."""

class ItemTidakBerguna(MagisError):
    """Dipakai saat item tidak akan berefek, misalnya HP sudah penuh."""


class StatTidakValid(MagisError):
    """Dipakai saat nama stat bukan hp atau mp."""


class JumlahPemulihanTidakValid(MagisError):
    """Dipakai saat jumlah pemulihan bernilai negatif."""


class PilihanRestTidakValid(MagisError):
    """Dipakai saat pilihan event rest bukan pilihan HP atau MP."""


class DatabaseTidakValid(MagisError):
    """Dipakai saat database tidak lolos pemeriksaan integritas atau skema."""
