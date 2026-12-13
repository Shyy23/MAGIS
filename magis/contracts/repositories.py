from __future__ import annotations

from typing import Protocol, runtime_checkable

from magis.contracts.models import (
    Aturan,
    Battle,
    Boss,
    BossAction,
    Event,
    Item,
    ItemLoot,
    KoneksiRuangan,
    Loot,
    Misi,
    Monster,
    MonsterEvent,
    Player,
    Ruangan,
    SkillMonster,
    SkillPlayer,
    Soal,
    SoalEvent,
    TahapanSoal,
    Tema,
)

# Aturan umum semua repository:
# - Semua id bertipe str.
# - Fungsi yang mencari satu data melempar DataTidakDitemukan bila id tidak ada.
# - Fungsi yang mengembalikan daftar selalu punya urutan pasti.
# - Daftar yang kosong dikembalikan sebagai list/set/dict kosong, bukan galat.
# - Semua galat berasal dari magis.contracts.errors.
# - Protocol ini @runtime_checkable: isinstance(repo, PlayerRepository) memeriksa bahwa semua
#   method kontrak ada (tidak memeriksa tanda tangannya). Dipakai tests/test_kontrak.py.
# - Hanya ada satu save player (ambil_player_tersimpan mengambil satu baris, hapus_player
#   menghapus semuanya).


@runtime_checkable
class PlayerRepository(Protocol):
    """Data player: karakter, inventori, dan skill yang dimiliki."""

    def ambil_player_tersimpan(self) -> Player | None:
        """None berarti belum ada karakter: tampilkan menu game baru."""
        ...

    def buat_player(self, name: str, id_skill_awal: list[str]) -> Player:
        """Membuat player baru dan mencatat skill awal tanpa biaya.
        Melempar DataTidakDitemukan jika id_skill_awal tidak ada."""
        ...

    def ambil_player(self, id_player: str) -> Player:
        """Melempar DataTidakDitemukan jika id_player tidak ada. Hasilnya salinan."""
        ...

    def simpan_player(self, player: Player) -> None:
        """Melempar DataTidakDitemukan jika id player tidak ada.
        Setelah buka_skill, ambil ulang player sebelum menyimpan agar gold lama
        tidak menimpa gold yang sudah dipotong."""
        ...

    def hapus_player(self) -> None:
        """Menghapus player beserta semua data turunannya (inventori, skill,
        misi selesai, ruangan selesai, battle). Tidak membuat apa-apa.
        Tidak melempar galat bila belum ada player."""
        ...

    def tambah_item(self, id_player: str, id_item: str) -> None:
        """Melempar DataTidakDitemukan jika id_player atau id_item tidak ada."""
        ...

    def kurangi_item(self, id_player: str, id_item: str) -> None:
        """Melempar DataTidakDitemukan jika id_player atau id_item tidak ada.
        Melempar ItemKurang jika player tidak punya item tersebut."""
        ...

    def ambil_inventori(self, id_player: str) -> dict[str, int]:
        """Melempar DataTidakDitemukan jika id_player tidak ada.
        Hasilnya dictionary {id_item: jumlah}."""
        ...

    def daftar_id_skill(self, id_player: str) -> set[str]:
        """Melempar DataTidakDitemukan jika id_player tidak ada.
        Hasilnya set id_skill yang dimiliki player."""
        ...

    def buka_skill(self, id_player: str, id_skill: str, harga: int) -> None:
        """Atomik: mengurangi gold sebesar harga dan mencatat skill.
        Hanya untuk skill yang dibeli (skill dasar sudah diberikan oleh buat).
        Melempar DataTidakDitemukan jika id_player atau id_skill tidak ada.
        Melempar GoldKurang jika gold kurang dari harga.
        Melempar SkillSudahTerbuka jika skill sudah dimiliki.
        Bila melempar galat, gold dan skill tidak berubah."""
        ...


@runtime_checkable
class MisiRepository(Protocol):
    """Data misi, navigasi ruangan, dan progres misi player."""

    def daftar_misi(self) -> list[Misi]:
        """Semua misi, urut menurut id_misi."""
        ...

    def ambil_misi(self, id_misi: str) -> Misi:
        """Melempar DataTidakDitemukan jika id_misi tidak ada."""
        ...

    def ambil_ruangan_awal(self, id_misi: str) -> Ruangan:
        """Ruangan pertama misi, yaitu ruangan yang tidak menjadi tujuan koneksi mana pun.
        Melempar DataTidakDitemukan jika id_misi tidak ada."""
        ...

    def daftar_ruangan(self, id_misi: str) -> list[Ruangan]:
        """Semua ruangan milik misi, urut menurut no_ruangan.
        Dipakai peta (total ruangan, persen jelajah).
        Melempar DataTidakDitemukan jika id_misi tidak ada."""
        ...
        
    def ambil_ruangan(self, id_misi: str, no_ruangan: int) -> Ruangan:
        """Melempar DataTidakDitemukan jika id_misi atau no_ruangan tidak ada."""
        ...

    def daftar_koneksi(self, id_misi: str, no_ruangan: int) -> list[KoneksiRuangan]:
        """Pilihan arah dari no_ruangan, urut menurut tujuan.
        Melempar DataTidakDitemukan jika id_misi atau no_ruangan tidak ada."""
        ...

    def daftar_misi_selesai(self, id_player: str) -> set[str]:
        """id_misi yang sudah berhasil diselesaikan player.
        Melempar DataTidakDitemukan jika id_player tidak ada."""
        ...

    def catat_misi_selesai(self, id_player: str, id_misi: str) -> None:
        """Mencatat misi berhasil. Hanya misi berhasil yang dicatat.
        Mencatat dua kali tidak mengubah apa-apa.
        Melempar DataTidakDitemukan jika id_player atau id_misi tidak ada."""
        ...

    def daftar_ruangan_selesai(self, id_player: str, id_misi: str) -> set[int]:
        """Nomor ruangan yang sudah selesai. Dipakai untuk aturan loot ulang:
        ada catatan berarti tidak ada loot.
        Melempar DataTidakDitemukan jika id_player atau id_misi tidak ada."""
        ...

    def daftar_lapisan_selesai(self, id_player: str, id_misi: str) -> set[int]:
        """Lapisan yang sudah punya ruangan selesai. Dipakai untuk aturan loot ulang:
        ruangan di lapisan yang sudah tercatat tidak memberi loot, meskipun
        ruangan itu sendiri belum pernah diselesaikan.
        Melempar DataTidakDitemukan jika id_player atau id_misi tidak ada."""
        ...

    def catat_ruangan_selesai(self, id_player: str, id_misi: str, no_ruangan: int) -> None:
        """Mencatat ruangan selesai. Mencatat dua kali tidak mengubah apa-apa.
        Melempar DataTidakDitemukan jika id_player, id_misi, atau no_ruangan tidak ada."""
        ...

@runtime_checkable
class EventRepository(Protocol):
    """Data event misi. Hanya dibaca."""

    def ambil_event(self, id_event: str) -> Event:
        """Melempar DataTidakDitemukan jika id_event tidak ada."""
        ...

    def daftar_soal_event(self, id_event: str) -> list[SoalEvent]:
        """Soal yang terpasang di event, urut menurut order.
        Melempar DataTidakDitemukan jika id_event tidak ada."""
        ...

    def daftar_monster_event(self, id_event: str) -> list[MonsterEvent]:
        """Monster di event, urut menurut spawn_order.
        Melempar DataTidakDitemukan jika id_event tidak ada."""
        ...

    def ambil_boss_by_event(self, id_event: str) -> Boss:
        """Boss yang terpasang di event (lewat Boss.id_event).
        Melempar DataTidakDitemukan jika id_event tidak ada
        atau event tersebut tidak punya boss."""
        ...

    def daftar_aksi_boss(self, id_event: str) -> list[BossAction]:
        """Aksi boss di event, urut menurut order.
        Melempar DataTidakDitemukan jika id_event tidak ada."""
        ...

    def daftar_aturan_event(self, id_event: str, condition: int) -> list[Aturan]:
        """Aturan di event untuk condition tertentu, urutan pasti.
        challenge/action: 0 = salah, 1 = benar. rest: 0 = HP, 1 = MP.
        Melempar DataTidakDitemukan jika id_event tidak ada."""
        ...


@runtime_checkable
class KatalogRepository(Protocol):
    """Pencarian data master yang hanya dibaca."""

    def ambil_tema(self, id_tema: str) -> Tema:
        """Melempar DataTidakDitemukan jika id tidak ada."""
        ...

    def ambil_item(self, id_item: str) -> Item:
        """Melempar DataTidakDitemukan jika id tidak ada."""
        ...

    def ambil_monster(self, id_monster: str) -> Monster:
        """Melempar DataTidakDitemukan jika id tidak ada."""
        ...

    def ambil_boss(self, id_boss: str) -> Boss:
        """Melempar DataTidakDitemukan jika id tidak ada."""
        ...

    def ambil_loot(self, id_loot: str) -> Loot:
        """Melempar DataTidakDitemukan jika id_loot tidak ada."""
        ...

    def daftar_item_loot(self, id_loot: str) -> list[ItemLoot]:
        """Isi loot, urutan pasti.
        Melempar DataTidakDitemukan jika id_loot tidak ada."""
        ...

    def ambil_skill_player(self, id_skill: str) -> SkillPlayer:
        """Melempar DataTidakDitemukan jika id_skill tidak ada."""
        ...

    def daftar_skill_player(self) -> list[SkillPlayer]:
        """Semua skill player untuk toko skill, urut menurut id_skill."""
        ...

    def daftar_skill_monster(self, id_monster: str) -> list[SkillMonster]:
        """Skill milik monster, urutan pasti.
        Melempar DataTidakDitemukan jika id_monster tidak ada."""
        ...

    def daftar_skill_boss(self, id_boss: str) -> list[SkillMonster]:
        """Skill milik boss, urutan pasti.
        Melempar DataTidakDitemukan jika id_boss tidak ada."""
        ...

    def ambil_soal(self, id_soal: str) -> Soal:
        """Melempar DataTidakDitemukan jika id_soal tidak ada."""
        ...

    def daftar_tahapan_soal(self, id_soal: str) -> list[TahapanSoal]:
        """Tahapan soal, urut menurut urutan tahap.
        Melempar DataTidakDitemukan jika id_soal tidak ada."""
        ...

    def daftar_soal_battle(self, id_tema: str, tingkat_maks: int) -> list[Soal]:
        """Soal berjenis battle pada tema tersebut dengan tingkat 1 sampai tingkat_maks,
        urut menurut id_soal. Daftar kosong bila tidak ada yang cocok.
        Pengacakan dilakukan service dengan rng, bukan di repository,
        supaya tetap deterministik."""
        ...

    def ambil_aturan(self, id_aturan: str) -> Aturan:
        """Efek aturan event.
        Melempar DataTidakDitemukan jika id_aturan tidak ada."""
        ...


@runtime_checkable
class BattleRepository(Protocol):
    """Riwayat battle player yang sudah berakhir."""

    def catat_battle(self, battle: Battle) -> None:
        """Dipanggil sekali saat battle berakhir, dengan status victory, lose,
        atau fleed. Status ongoing tidak pernah dicatat.
        Melempar DataTidakDitemukan jika id_player atau id_event tidak ada."""
        ...