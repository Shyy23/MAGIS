from __future__ import annotations

from magis.contracts.errors import DataTidakDitemukan, SaveSudahAda, ValidasiNamaError
from magis.contracts.models import Player, PlayerMisi, PlayerRuangan
from magis.contracts.repositories import MisiRepository, PlayerRepository

NAMA_MAKS_KARAKTER = 20
SKILL_AWAL = ("SP01", "SP02")  # Fireball dan Ice Spear: tidak ada skill tanpa MP


class SesiGame:
    """Pengelola siklus sesi satu pemain: game baru, lanjut, dan simpan."""

    def __init__(self, player_repo: PlayerRepository, misi_repo: MisiRepository) -> None:
        self._player_repo = player_repo
        self._misi_repo = misi_repo
        self.player: Player | None = None
        self.misi_aktif: PlayerMisi | None = None
        self.ruangan_aktif: PlayerRuangan | None = None

    @property
    def misi_repo(self) -> MisiRepository:
        return self._misi_repo

    def pemain_tersimpan(self) -> Player | None:
        return self._player_repo.ambil_player_tersimpan()

    def cek_save_tersedia(self) -> bool:
        return self.pemain_tersimpan() is not None

    def validasi_nama(self, nama: str) -> str:
        if not isinstance(nama, str):
            raise ValidasiNamaError("Nama tidak boleh kosong atau hanya spasi.")

        nama_bersih = nama.strip()
        if nama_bersih == "":
            raise ValidasiNamaError("Nama tidak boleh kosong atau hanya spasi.")
        if len(nama_bersih) > NAMA_MAKS_KARAKTER:
            raise ValidasiNamaError(
                f"Nama terlalu panjang (maksimal {NAMA_MAKS_KARAKTER} karakter)."
            )
        return nama_bersih

    def _mulai_sesi(self, player: Player) -> None:
        self.player = player
        selesai = self._misi_repo.daftar_misi_selesai(player.id_player)

        misi_terpilih = None
        for misi in self._misi_repo.daftar_misi():
            if misi.id_misi in selesai:
                continue
            if misi.id_prasyarat is None or misi.id_prasyarat in selesai:
                misi_terpilih = misi
                break

        if misi_terpilih is None:
            self.misi_aktif = None
            self.ruangan_aktif = None
            return

        ruangan_awal = self._misi_repo.ambil_ruangan_awal(misi_terpilih.id_misi)
        self.misi_aktif = PlayerMisi(player.id_player, misi_terpilih.id_misi, status=0)
        self.ruangan_aktif = PlayerRuangan(
            player.id_player,
            misi_terpilih.id_misi,
            ruangan_awal.no_ruangan,
            False,
        )

    def baru_game(self, nama: str, timpa: bool = False) -> Player:
        nama_bersih = self.validasi_nama(nama)

        if self.pemain_tersimpan() is not None:
            if not timpa:
                raise SaveSudahAda("Sudah ada save player tersimpan.")
            self._player_repo.hapus_player()

        player = self._player_repo.buat_player(nama_bersih, list(SKILL_AWAL))
        self._mulai_sesi(player)
        return player

    def lanjut(self) -> Player:
        player = self.pemain_tersimpan()
        if player is None:
            raise DataTidakDitemukan("Belum ada data player tersimpan.")

        self._mulai_sesi(player)
        return player

    def simpan(self, player: Player | None = None) -> None:
        target = player if player is not None else self.player
        if target is None:
            raise DataTidakDitemukan("Tidak ada player aktif untuk disimpan.")

        self._player_repo.simpan_player(target)
        self.player = target

    def segarkan_player(self) -> Player:
        if self.player is None:
            raise DataTidakDitemukan("Tidak ada player aktif.")

        self.player = self._player_repo.ambil_player(self.player.id_player)
        return self.player

    def daftar_id_skill(self) -> set[str]:
        if self.player is None:
            raise DataTidakDitemukan("Tidak ada player aktif.")

        return self._player_repo.daftar_id_skill(self.player.id_player)

    def ambil_inventori(self) -> dict[str, int]:
        if self.player is None:
            raise DataTidakDitemukan("Tidak ada player aktif.")

        return self._player_repo.ambil_inventori(self.player.id_player)
