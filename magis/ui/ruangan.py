"""Halaman ekspedisi: memainkan ruangan demi ruangan."""
from magis.engine.ekspedisi import mulai_ekspedisi
from magis.engine.ruangan import pilihan_jalur, selesaikan_misi
from magis.ui.challenge import jalankan_challenge
from magis.ui.chest import jalankan_chest
from magis.ui.inventori import jalankan_inventori
from magis.ui.rest import jalankan_rest
from magis.ui.skill import jalankan_buku_skill
from magis.ui.status import jalankan_status


def _sementara(event, *, bisa_kabur, tanya, tulis) -> str:
    """Pengganti Battle sampai modulnya jadi."""
    tulis(f"({event.type} belum tersedia)")
    menu = "[M] Anggap berhasil" + ("  [F] Kabur" if bisa_kabur else "")
    while True:
        pilihan = tanya(menu + " : ").strip().lower()
        if pilihan == "m":
            return "selesai"
        if pilihan == "f" and bisa_kabur:
            return "kabur"
        tulis("Pilihan tidak valid.")


def _mainkan(ruangan, ekspedisi, *, katalog, player_repo, misi_repo, event_repo,
             rng, tanya, tulis) -> str:
    """Mengembalikan "selesai" atau "kabur"."""
    event = event_repo.ambil_event(ruangan.id_event)
    tulis(f"\n##### {ruangan.name} #####")

    if event.type == "chest":
        jalankan_chest(event, ruangan, ekspedisi.id_player, katalog=katalog,
                       player_repo=player_repo, misi_repo=misi_repo, rng=rng,
                       tanya=tanya, tulis=tulis)
        return "selesai"
    if event.type == "challenge":
        jalankan_challenge(event, ruangan, ekspedisi.id_player, katalog=katalog,
                           player_repo=player_repo, misi_repo=misi_repo,
                           event_repo=event_repo, rng=rng, tanya=tanya, tulis=tulis)
        return "selesai"
    if event.type == "rest":
        jalankan_rest(event, ruangan, ekspedisi, event_repo=event_repo,
                      misi_repo=misi_repo, tanya=tanya, tulis=tulis)
        return "selesai"

    tulis(event.prolog)
    if event.type != "flag":
        hasil = _sementara(event, bisa_kabur=event.type in ("monster", "boss"),
                           tanya=tanya, tulis=tulis)
        if hasil == "kabur":
            tulis("Kamu kabur.")
            return "kabur"

    tulis(event.epilog)
    misi_repo.catat_ruangan_selesai(ekspedisi.id_player, ruangan.id_misi, ruangan.no_ruangan)
    return "selesai"


def _pilih_jalur(jalur, ekspedisi, *, katalog, player_repo, tanya, tulis):
    """Menu di antara ruangan. Mengembalikan Ruangan tujuan, atau None jika keluar."""
    while True:
        tulis(f"\nHP {ekspedisi.hp}/{ekspedisi.hp_maks}   MP {ekspedisi.mp}/{ekspedisi.mp_maks}")
        tulis("Pilih jalur:")
        for nomor, (arah, tujuan) in enumerate(jalur, 1):
            tulis(f"[{nomor}] {arah.title()} - {tujuan.name}")
        tulis("[I] Inventori  [S] Status  [B] Buku Skill")
        tulis("[0] Keluar misi (mulai lagi dari awal)")

        pilihan = tanya("Pilihan: ").strip().lower()
        if pilihan == "0":
            return None
        if pilihan == "i":
            jalankan_inventori(ekspedisi.id_player, katalog=katalog,
                               player_repo=player_repo, tanya=tanya, tulis=tulis)
        elif pilihan == "s":
            jalankan_status(ekspedisi.id_player, player_repo=player_repo,
                            ekspedisi=ekspedisi, tanya=tanya, tulis=tulis)
        elif pilihan == "b":
            jalankan_buku_skill(ekspedisi.id_player, katalog=katalog,
                                player_repo=player_repo, tanya=tanya, tulis=tulis)
        elif pilihan in [str(n) for n in range(1, len(jalur) + 1)]:
            return jalur[int(pilihan) - 1][1]
        else:
            tulis("Pilihan tidak valid.")


def jalankan_ekspedisi(id_player, id_misi, *, katalog, player_repo, misi_repo, event_repo,
                       rng, tanya=input, tulis=print) -> str:
    """Mengembalikan "selesai", "keluar", atau "kabur" (kabur dari ruangan awal)."""
    ekspedisi = mulai_ekspedisi(id_player, id_misi, player_repo=player_repo,
                                misi_repo=misi_repo)
    asal = None

    while True:
        ruangan = misi_repo.ambil_ruangan(id_misi, ekspedisi.no_ruangan)
        hasil = _mainkan(ruangan, ekspedisi, katalog=katalog, player_repo=player_repo,
                         misi_repo=misi_repo, event_repo=event_repo, rng=rng,
                         tanya=tanya, tulis=tulis)
        if hasil == "kabur":
            if asal is None:  # tidak ada ruangan sebelumnya
                return "kabur"
            ekspedisi.no_ruangan = asal

        jalur = pilihan_jalur(ekspedisi, misi_repo=misi_repo)
        if not jalur:
            break

        pilihan = _pilih_jalur(jalur, ekspedisi, katalog=katalog, player_repo=player_repo,
                               tanya=tanya, tulis=tulis)
        if pilihan is None:
            return "keluar"

        asal = ekspedisi.no_ruangan
        ekspedisi.no_ruangan = pilihan.no_ruangan

    loot = selesaikan_misi(id_player, id_misi, katalog=katalog, player_repo=player_repo,
                           misi_repo=misi_repo, rng=rng)
    tulis("\n*** MISI SELESAI ***")
    if loot:
        tulis(f"+{loot.gold} gold, +{loot.exp} exp")
        if loot.id_item:
            tulis(f"Kamu mendapat: {katalog.ambil_item(loot.id_item).name}")
    tanya("[Enter] untuk kembali ke Jurnal Misi...")
    return "selesai"
