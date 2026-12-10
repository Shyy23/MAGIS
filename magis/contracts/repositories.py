from __future__ import annotations

from typing import Protocol

from magis.contracts.models import (
    Loot,
    Player,
    Misi,
    Tema,
    Item,
    Monster,
    Boss,
)

class PlayerRepository(Protocol):
    def pemain_tesimpan(self) -> Player | None:
        """None berarti belum ada karakter: tampilkan menu game baru."""
        ...
    def buat(self, name:str) -> Player:
        "Membuat player baru dengan name inputan."
        ...
    def ambil(self, id_player:str) -> Player: 
        """Melempar DataTidkDitemukan jika id tidak ada. Hasilnya salinan"""
        ...
    def simpan(self, player: Player) -> None: 
        """Melempar dataTidakDitemukan jika id tidak ada."""
        ...
    def tambah_item(self, id_player:str, id_item:str) -> None:
        """Melempar DataTidakDitemukan jika id_player atau id_item tidak ada."""
        ...
    def kurangi_item(self, id_player:str, id_item:str) -> None:
        """Melempar DataTidakDitemukan jika id_player atau id_item tidak ada."""
        ...
    def inventori(self, id_player:str) -> dict[str, int]:
        """Melempar DataTidakDitemukan jika id_player tidak ada.
        Hasilnya dictionary {id_item: jumlah}."""
        ...
    def id_skill_dimiliki(self, id_player:str) -> set[str]:
        """Melempar DataTidakDitemukan jika id_player tidak ada.
        Hasilnya list id_skill yang dimiliki player."""
        ...

class KatalogRepository(Protocol):
    """Pencarian data master yang hanya dibaca."""

    def tema(self, id_tema:str) -> Tema:
        """Melempar DataTidakDitemukan jika id tidak ada."""
        ...
    def item(self, id_item:str) -> Item:
        """Melempar DataTidakDitemukan jika id tidak ada."""
        ...
    def monster(self, id_monster:str) -> Monster:
        """Melempar DataTidakDitemukan jika id tidak ada."""
        ...
    def boss(self, id_boss:str) -> Boss:
        """Melempar DataTidakDitemukan jika id tidak ada."""
        ...

class MisiRepository(Protocol):
    def daftar(self) -> list[Misi]:
        "Semua misi, urut menurut id_misi."
        ...

    def ambil(self, id_misi:str) -> Misi:
        "Melempar DataTidkDitemukan jika id_misi tidak ada."
        ... 

class LootRepository(Protocol):
    def ambil(self, id_loot:str) -> Loot:
        "Melempar DataTidkDitemukan jika id_loot tidak ada."
        ...
        