import uuid

from magis.contracts.errors import DataTidakDitemukan

NAMA_MAKS_KARAKTER = 20
SKILL_AWAL = ["SP01"]
MISI_AWAL_ID = "M01"
RUANGAN_AWAL_NO = 1


class ValidasiNamaError(Exception):
    """Error saat nama player kosong, hanya spasi, atau melebihi batas karakter."""


class NamaDuplikatError(Exception):
    """Error saat nama player sudah dipakai di database."""


class SesiGame:
    """Mengelola logika sesi player: baru_game, lanjut, dan simpan."""

    def __init__(self, repo):
        # Menerima objek repository lewat dependency injection (SQLite atau Fake Repo)
        self.repo = repo
        self.player = None
        self.player_aktif = None

    def cek_save_tersedia(self):
        return self.pemain_tersimpan()

    def pemain_tersimpan(self):
        # Mengembalikan dictionary player yang tersimpan atau None jika database kosong
        return self.repo.pemain_tersimpan()

    def validasi_nama(self, nama_input):
        if not isinstance(nama_input, str):
            raise ValidasiNamaError("Nama tidak boleh kosong atau hanya spasi.")

        nama = nama_input.strip()
        if nama == "":
            raise ValidasiNamaError("Nama tidak boleh kosong atau hanya spasi.")
        if len(nama) > NAMA_MAKS_KARAKTER:
            raise ValidasiNamaError(
                f"Nama terlalu panjang (maksimal {NAMA_MAKS_KARAKTER} karakter)."
            )
        return nama

    def baru_game(self, nama, timpa=False, timpa_semua=False):
        # Validasi nama dilakukan lebih dulu sebelum menghapus save lama
        nama_bersih = self.validasi_nama(nama)

        duplikat = self.repo.cari_nama(nama_bersih)
        if duplikat is not None and not timpa:
            raise NamaDuplikatError(
                f"Nama '{nama_bersih}' sudah digunakan. Pilih nama lain atau timpa save lama."
            )

        # Membuat data awal player memakai struktur dictionary dan list standar
        player_baru = {
            "id_player": str(uuid.uuid4()),
            "name": nama_bersih,
            "level": 1,
            "gold": 0,
            "exp": 0,
            "hp": 100,
            "mp": 100,
            "atk": 10,
            "skills": list(SKILL_AWAL),
            "misi": {
                "id_misi": MISI_AWAL_ID,
                "status": 0,
            },
            "ruangan": {
                "id_misi": MISI_AWAL_ID,
                "no_ruangan": RUANGAN_AWAL_NO,
                "status": 0,
            },
        }

        if timpa_semua:
            self.repo.hapus_semua()
        elif timpa and duplikat is not None:
            self.repo.hapus(duplikat["id_player"])

        self.repo.buat(player_baru)
        self.player = player_baru
        self.player_aktif = player_baru
        return player_baru

    def lanjut(self):
        # Memuat data player tersimpan dari repository
        player = self.repo.pemain_tersimpan()
        if player is None:
            raise DataTidakDitemukan("Belum ada data player tersimpan.")

        self.player = player
        self.player_aktif = player
        return player

    def simpan(self, player=None):
        # Menyimpan perubahan data player ke repository
        target = player if player is not None else self.player
        if target is None:
            raise DataTidakDitemukan("Tidak ada player aktif untuk disimpan.")

        self.repo.simpan(target)
        self.player = target
        self.player_aktif = target
