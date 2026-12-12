from __future__ import annotations

from typing import Protocol

from magis.contracts.models import (
    Aturan,
    Boss,
    BossAction,
    Event,
    Item,
    ItemLoot,
    Koneksi,
    Loot,
    Misi,
    Monster,
    MonsterEvent,
    Player,
    Ruangan,
    SkillBoss,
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


class PlayerRepository(Protocol):
    """Data player: karakter, inventori, dan skill yang dimiliki."""

    def pemain_tersimpan(self) -> Player | None:
        """None berarti belum ada karakter: tampilkan menu game baru."""
        ...

    def buat(self, name: str) -> Player:
        """Membuat player baru dengan name inputan.
        Skill dasar langsung dicatat di PlayerSKill sebagai milik player, tanpa biaya,
        sehingga id_skill_dimiliki sudah memuatnya sejak awal."""
        ...

    def ambil(self, id_player: str) -> Player:
        """Melempar DataTidakDitemukan jika id_player tidak ada. Hasilnya salinan."""
        ...

    def simpan(self, player: Player) -> None:
        """Melempar DataTidakDitemukan jika id player tidak ada."""
        ...

    def hapus_progres(self) -> None:
        """Menghapus player beserta semua data turunannya (inventori, skill,
        misi selesai, ruangan selesai). Tidak membuat apa-apa.
        Tidak melempar galat bila belum ada player."""
        ...

    def tambah_item(self, id_player: str, id_item: str) -> None:
        """Melempar DataTidakDitemukan jika id_player atau id_item tidak ada."""
        ...

    def kurangi_item(self, id_player: str, id_item: str) -> None:
        """Melempar DataTidakDitemukan jika id_player atau id_item tidak ada.
        Melempar ItemKurang jika player tidak punya item tersebut."""
        ...

    def inventori(self, id_player: str) -> dict[str, int]:
        """Melempar DataTidakDitemukan jika id_player tidak ada.
        Hasilnya dictionary {id_item: jumlah}."""
        ...

    def id_skill_dimiliki(self, id_player: str) -> set[str]:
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


class MisiRepository(Protocol):
    """Data misi, navigasi ruangan, dan progres misi player."""

    def daftar(self) -> list[Misi]:
        """Semua misi, urut menurut id_misi."""
        ...

    def ambil(self, id_misi: str) -> Misi:
        """Melempar DataTidakDitemukan jika id_misi tidak ada."""
        ...

    def ruangan_awal(self, id_misi: str) -> Ruangan:
        """Ruangan pertama misi.
        Melempar DataTidakDitemukan jika id_misi tidak ada."""
        ...

    def ruangan(self, id_misi: str, no: int) -> Ruangan:
        """Melempar DataTidakDitemukan jika id_misi atau ruangan no tidak ada."""
        ...

    def koneksi_dari(self, id_misi: str, no: int) -> list[Koneksi]:
        """Pilihan arah dari ruangan no, urut menurut tujuan.
        Melempar DataTidakDitemukan jika id_misi atau ruangan no tidak ada."""
        ...

    def misi_selesai(self, id_player: str) -> set[str]:
        """id_misi yang sudah berhasil diselesaikan player.
        Melempar DataTidakDitemukan jika id_player tidak ada."""
        ...

    def catat_misi_selesai(self, id_player: str, id_misi: str) -> None:
        """Mencatat misi berhasil. Hanya misi berhasil yang dicatat.
        Mencatat dua kali tidak mengubah apa-apa.
        Melempar DataTidakDitemukan jika id_player atau id_misi tidak ada."""
        ...

    def ruangan_selesai(self, id_player: str, id_misi: str) -> set[int]:
        """Nomor ruangan yang sudah selesai. Dipakai untuk aturan loot ulang:
        ada catatan berarti tidak ada loot.
        Melempar DataTidakDitemukan jika id_player atau id_misi tidak ada."""
        ...

    def catat_ruangan_selesai(self, id_player: str, id_misi: str, no: int) -> None:
        """Mencatat ruangan selesai. Mencatat dua kali tidak mengubah apa-apa.
        Melempar DataTidakDitemukan jika id_player, id_misi, atau ruangan no tidak ada."""
        ...


class EventRepository(Protocol):
    """Data event misi. Hanya dibaca."""

    def event(self, id_event: str) -> Event:
        """Melempar DataTidakDitemukan jika id_event tidak ada."""
        ...

    def soal_event(self, id_event: str) -> list[SoalEvent]:
        """Soal yang terpasang di event, urut menurut order.
        Melempar DataTidakDitemukan jika id_event tidak ada."""
        ...

    def monster_event(self, id_event: str) -> list[MonsterEvent]:
        """Monster di event, urut menurut spawn_order.
        Melempar DataTidakDitemukan jika id_event tidak ada."""
        ...

    def boss_event(self, id_event: str) -> Boss:
        """Boss yang terpasang di event (lewat Boss.id_event).
        Melempar DataTidakDitemukan jika id_event tidak ada
        atau event tersebut tidak punya boss."""
        ...

    def boss_action(self, id_event: str) -> list[BossAction]:
        """Aksi boss di event, urut menurut order.
        Melempar DataTidakDitemukan jika id_event tidak ada."""
        ...

    def aturan_event(self, id_event: str) -> list[Aturan]:
        """Aturan yang berlaku di event, urutan pasti.
        Melempar DataTidakDitemukan jika id_event tidak ada."""
        ...


class KatalogRepository(Protocol):
    """Pencarian data master yang hanya dibaca."""

    def tema(self, id_tema: str) -> Tema:
        """Melempar DataTidakDitemukan jika id tidak ada."""
        ...

    def item(self, id_item: str) -> Item:
        """Melempar DataTidakDitemukan jika id tidak ada."""
        ...

    def monster(self, id_monster: str) -> Monster:
        """Melempar DataTidakDitemukan jika id tidak ada."""
        ...

    def boss(self, id_boss: str) -> Boss:
        """Melempar DataTidakDitemukan jika id tidak ada."""
        ...

    def loot(self, id_loot: str) -> Loot:
        """Melempar DataTidakDitemukan jika id_loot tidak ada."""
        ...

    def item_loot(self, id_loot: str) -> list[ItemLoot]:
        """Isi loot, urutan pasti.
        Melempar DataTidakDitemukan jika id_loot tidak ada."""
        ...

    def skill_player(self, id_skill: str) -> SkillPlayer:
        """Melempar DataTidakDitemukan jika id_skill tidak ada."""
        ...

    def daftar_skill_player(self) -> list[SkillPlayer]:
        """Semua skill player untuk toko skill, urut menurut id_skill."""
        ...

    def skill_monster(self, id_monster: str) -> list[SkillMonster]:
        """Skill milik monster, urutan pasti.
        Melempar DataTidakDitemukan jika id_monster tidak ada."""
        ...

    def skill_boss(self, id_boss: str) -> list[SkillBoss]:
        """Skill milik boss, urutan pasti.
        Melempar DataTidakDitemukan jika id_boss tidak ada."""
        ...

    def soal(self, id_soal: str) -> Soal:
        """Melempar DataTidakDitemukan jika id_soal tidak ada."""
        ...

    def tahapan_soal(self, id_soal: str) -> list[TahapanSoal]:
        """Tahapan soal, urut menurut urutan tahap.
        Melempar DataTidakDitemukan jika id_soal tidak ada."""
        ...

    def daftar_soal(self, id_tema: str, tingkat_kesulitan: str, jenis: str) -> list[Soal]:
        """Soal yang cocok dengan ketiga kriteria, urut menurut id_soal.
        Daftar kosong bila tidak ada yang cocok. Pengacakan dilakukan
        service dengan rng, bukan di repository, supaya tetap deterministik."""
        ...

    def aturan(self, id_aturan: str) -> Aturan:
        """Efek aturan event.
        Melempar DataTidakDitemukan jika id_aturan tidak ada."""
        ...

## TODO: Battle