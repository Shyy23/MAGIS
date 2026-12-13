
from magis.contracts.models import HasilLoot, HasilChest
from magis.contracts.errors import TipeEventSalah
from magis.engine.loot import (
    beri_loot,
    boleh_loot_ruangan,
    undi_loot
)

def buka_chest(event, ruangan, id_player, *, katalog, player_repo, misi_repo, rng) -> HasilChest:
    if event.type != "chest":
        raise TipeEventSalah(f"event {event.id_event} bukan chest")

    loot = None
    nama_item = None
    if event.id_loot and boleh_loot_ruangan(misi_repo, id_player, ruangan):
        loot = undi_loot(katalog, event.id_loot, rng)
        beri_loot(player_repo, id_player, loot)
        if loot.id_item:
            nama_item = katalog.ambil_item(loot.id_item).name

    misi_repo.catat_ruangan_selesai(id_player, ruangan.id_misi, ruangan.no_ruangan)
    return HasilChest(loot, nama_item)
