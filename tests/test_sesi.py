from __future__ import annotations

import dataclasses

import pytest

from magis.contracts.errors import (
    DataTidakDitemukan,
    GoldKurang,
    ItemKurang,
    SaveSudahAda,
    SkillSudahTerbuka,
    ValidasiNamaError,
)
from magis.contracts.models import KoneksiRuangan, Misi, Player, PlayerMisi, PlayerRuangan, Ruangan
from magis.contracts.repositories import MisiRepository, PlayerRepository
from magis.engine.sesi import SKILL_AWAL, SesiGame


class FakePlayerRepo:
    def __init__(self) -> None:
        self._player: Player | None = None
        self._skills: dict[str, set[str]] = {}
        self._inventori: dict[str, dict[str, int]] = {}
        self._seq = 0

    def ambil_player_tersimpan(self) -> Player | None:
        return dataclasses.replace(self._player) if self._player is not None else None

    def buat_player(self, name: str, id_skill_awal: list[str]) -> Player:
        self._seq += 1
        player = Player(id_player=f"P{self._seq}", name=name)
        self._player = dataclasses.replace(player)
        self._skills[player.id_player] = set(id_skill_awal)
        self._inventori[player.id_player] = {}
        return dataclasses.replace(player)

    def ambil_player(self, id_player: str) -> Player:
        if self._player is None or self._player.id_player != id_player:
            raise DataTidakDitemukan(f"player {id_player} tidak ada")
        return dataclasses.replace(self._player)

    def simpan_player(self, player: Player) -> None:
        if self._player is None or self._player.id_player != player.id_player:
            raise DataTidakDitemukan(f"player {player.id_player} tidak ada")
        self._player = dataclasses.replace(player)

    def hapus_player(self) -> None:
        self._player = None
        self._skills.clear()
        self._inventori.clear()

    def tambah_item(self, id_player: str, id_item: str) -> None:
        self.ambil_player(id_player)
        inv = self._inventori[id_player]
        inv[id_item] = inv.get(id_item, 0) + 1

    def kurangi_item(self, id_player: str, id_item: str) -> None:
        self.ambil_player(id_player)
        inv = self._inventori[id_player]
        if inv.get(id_item, 0) <= 0:
            raise ItemKurang(f"item {id_item} tidak ada")
        if inv[id_item] == 1:
            del inv[id_item]
        else:
            inv[id_item] -= 1

    def ambil_inventori(self, id_player: str) -> dict[str, int]:
        self.ambil_player(id_player)
        return dict(self._inventori[id_player])

    def daftar_id_skill(self, id_player: str) -> set[str]:
        self.ambil_player(id_player)
        return set(self._skills[id_player])

    def buka_skill(self, id_player: str, id_skill: str, harga: int) -> None:
        player = self.ambil_player(id_player)
        if id_skill in self._skills[id_player]:
            raise SkillSudahTerbuka(id_skill)
        if player.gold < harga:
            raise GoldKurang(id_skill)
        player.gold -= harga
        self._player = player
        self._skills[id_player].add(id_skill)


class FakeMisiRepo:
    def __init__(self) -> None:
        self._misi = [
            Misi(
                id_misi="M01",
                name="Misi 1",
                description="Awal",
                type="eksplorasi",
                min_level=5,
                id_prasyarat=None,
            ),
            Misi(
                id_misi="M02",
                name="Misi 2",
                description="Lanjut",
                type="boss",
                min_level=10,
                id_prasyarat="M01",
            ),
        ]
        self._ruangan = {
            ("M01", 1): Ruangan("M01", 1, "Gerbang", "E01", 1),
            ("M02", 1): Ruangan("M02", 1, "Sarang", "E02", 1),
        }
        self._misi_selesai: dict[str, set[str]] = {}
        self._ruangan_selesai: dict[tuple[str, str], set[int]] = {}

    def daftar_misi(self) -> list[Misi]:
        return list(self._misi)

    def ambil_misi(self, id_misi: str) -> Misi:
        for m in self._misi:
            if m.id_misi == id_misi:
                return m
        raise DataTidakDitemukan(id_misi)

    def ambil_ruangan_awal(self, id_misi: str) -> Ruangan:
        self.ambil_misi(id_misi)
        return self._ruangan[(id_misi, 1)]

    def ambil_ruangan(self, id_misi: str, no_ruangan: int) -> Ruangan:
        kunci = (id_misi, no_ruangan)
        if kunci not in self._ruangan:
            raise DataTidakDitemukan(str(kunci))
        return self._ruangan[kunci]

    def daftar_koneksi(self, id_misi: str, no_ruangan: int) -> list[KoneksiRuangan]:
        self.ambil_ruangan(id_misi, no_ruangan)
        return []

    def daftar_misi_selesai(self, id_player: str) -> set[str]:
        return set(self._misi_selesai.get(id_player, set()))

    def catat_misi_selesai(self, id_player: str, id_misi: str) -> None:
        self.ambil_misi(id_misi)
        self._misi_selesai.setdefault(id_player, set()).add(id_misi)

    def daftar_ruangan_selesai(self, id_player: str, id_misi: str) -> set[int]:
        self.ambil_misi(id_misi)
        return set(self._ruangan_selesai.get((id_player, id_misi), set()))

    def daftar_lapisan_selesai(self, id_player: str, id_misi: str) -> set[int]:
        self.ambil_misi(id_misi)
        return set()

    def catat_ruangan_selesai(self, id_player: str, id_misi: str, no_ruangan: int) -> None:
        self.ambil_ruangan(id_misi, no_ruangan)
        self._ruangan_selesai.setdefault((id_player, id_misi), set()).add(no_ruangan)


def test_fake_repo_memenuhi_protocol():
    assert isinstance(FakePlayerRepo(), PlayerRepository)
    assert isinstance(FakeMisiRepo(), MisiRepository)


def test_baru_game_validasi_nama_dan_state_awal():
    player_repo = FakePlayerRepo()
    misi_repo = FakeMisiRepo()
    sesi = SesiGame(player_repo, misi_repo)

    assert sesi.pemain_tersimpan() is None
    assert sesi.cek_save_tersedia() is False

    for nama_salah in ("", "   ", "A" * 21, 123):
        with pytest.raises(ValidasiNamaError):
            sesi.baru_game(nama_salah)

    assert sesi.cek_save_tersedia() is False

    player = sesi.baru_game("  Daffa  ")
    assert isinstance(player, Player)
    assert player.name == "Daffa"
    assert (player.level, player.gold, player.exp, player.hp, player.mp, player.atk) == (
        1,
        0,
        0,
        100,
        100,
        10,
    )
    assert sesi.daftar_id_skill() == set(SKILL_AWAL)
    assert sesi.ambil_inventori() == {}
    assert sesi.misi_aktif == PlayerMisi(player.id_player, "M01", status=0)
    assert sesi.ruangan_aktif == PlayerRuangan(player.id_player, "M01", 1, False)
    assert sesi.cek_save_tersedia() is True


def test_baru_game_save_sudah_ada_dan_timpa():
    player_repo = FakePlayerRepo()
    misi_repo = FakeMisiRepo()
    sesi = SesiGame(player_repo, misi_repo)

    lama = sesi.baru_game("Daffa")
    with pytest.raises(SaveSudahAda):
        sesi.baru_game("Budi", timpa=False)
    assert sesi.pemain_tersimpan().id_player == lama.id_player

    # Nama tidak valid tidak boleh menghapus save lama meski timpa=True
    with pytest.raises(ValidasiNamaError):
        sesi.baru_game("   ", timpa=True)
    assert sesi.pemain_tersimpan().id_player == lama.id_player

    baru = sesi.baru_game("Budi", timpa=True)
    assert baru.id_player != lama.id_player
    assert sesi.pemain_tersimpan().name == "Budi"


def test_lanjut_misi_progres_dan_semua_misi_selesai():
    player_repo = FakePlayerRepo()
    misi_repo = FakeMisiRepo()
    sesi = SesiGame(player_repo, misi_repo)

    with pytest.raises(DataTidakDitemukan):
        sesi.lanjut()

    p = sesi.baru_game("Daffa")
    misi_repo.catat_misi_selesai(p.id_player, "M01")

    sesi_baru = SesiGame(player_repo, misi_repo)
    loaded = sesi_baru.lanjut()
    assert loaded.id_player == p.id_player
    assert sesi_baru.misi_aktif == PlayerMisi(p.id_player, "M02", status=0)
    assert sesi_baru.ruangan_aktif == PlayerRuangan(p.id_player, "M02", 1, False)

    misi_repo.catat_misi_selesai(p.id_player, "M02")
    sesi_selesai = SesiGame(player_repo, misi_repo)
    sesi_selesai.lanjut()
    assert sesi_selesai.misi_aktif is None
    assert sesi_selesai.ruangan_aktif is None


def test_simpan_segarkan_dan_galat_tanpa_player():
    player_repo = FakePlayerRepo()
    misi_repo = FakeMisiRepo()
    sesi = SesiGame(player_repo, misi_repo)

    for aksi in (sesi.simpan, sesi.segarkan_player, sesi.daftar_id_skill, sesi.ambil_inventori):
        with pytest.raises(DataTidakDitemukan):
            aksi()

    p = sesi.baru_game("Daffa")
    p.gold = 200
    sesi.simpan()
    assert sesi.pemain_tersimpan().gold == 200

    player_repo.buka_skill(p.id_player, "SP02", 50)
    player_repo.tambah_item(p.id_player, "I01")
    segarkan = sesi.segarkan_player()
    assert segarkan.gold == 150
    assert sesi.daftar_id_skill() == {"SP01", "SP02"}
    assert sesi.ambil_inventori() == {"I01": 1}

    with pytest.raises(DataTidakDitemukan):
        sesi.simpan(Player(id_player="TIDAK_ADA", name="X"))
