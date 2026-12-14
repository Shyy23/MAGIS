"""Halaman ekspedisi: memainkan ruangan demi ruangan."""
from magis.engine.ekspedisi import mulai_ekspedisi, selaraskan_stat
from magis.engine.ruangan import pilihan_jalur, selesaikan_misi
from magis.ui.battle import jalankan_battle
from magis.ui.challenge import jalankan_challenge
from magis.ui.chest import jalankan_chest
from magis.ui.inventori import jalankan_inventori
from magis.ui.layar import bersihkan_layar, tunggu_enter
from magis.ui.rest import jalankan_rest
from magis.ui.skill import jalankan_buku_skill
from magis.ui.status import jalankan_status


def _mainkan(ruangan, ekspedisi, *, katalog, player_repo, misi_repo, event_repo,
             battle_repo, rng, tanya, tulis) -> str:
    """Mengembalikan "selesai", "kabur", atau "kalah"."""
    event = event_repo.ambil_event(ruangan.id_event)
    bersihkan_layar()  # tiap ruangan = layar baru
    tulis(f"\n##### {ruangan.name} #####")

    if event.type == "chest":
        jalankan_chest(event, ruangan, ekspedisi.id_player, katalog=katalog,
                       player_repo=player_repo, misi_repo=misi_repo, rng=rng,
                       tanya=tanya, tulis=tulis)
        return "selesai"
    if event.type == "challenge":
        jalankan_challenge(event, ruangan, ekspedisi.id_player, katalog=katalog,
                           player_repo=player_repo, misi_repo=misi_repo,
                           event_repo=event_repo, rng=rng, ekspedisi=ekspedisi,
                           tanya=tanya, tulis=tulis)
        return "selesai"
    if event.type == "rest":
        jalankan_rest(event, ruangan, ekspedisi, event_repo=event_repo,
                      misi_repo=misi_repo, tanya=tanya, tulis=tulis)
        return "selesai"

    tulis(event.prolog)
    if event.type in ("monster", "boss"):
        # battle memberi loot dan mencatat ruangan sendiri
        return jalankan_battle(event, ruangan, ekspedisi, katalog=katalog,
                               player_repo=player_repo, misi_repo=misi_repo,
                               event_repo=event_repo, battle_repo=battle_repo,
                               rng=rng, tanya=tanya, tulis=tulis)

    tulis(event.epilog)
    misi_repo.catat_ruangan_selesai(ekspedisi.id_player, ruangan.id_misi, ruangan.no_ruangan)
    return "selesai"


def _pilih_jalur(jalur, ekspedisi, *, katalog, player_repo, tanya, tulis):
    """Menu di antara ruangan. Mengembalikan Ruangan tujuan, atau None jika keluar.

    Selalu layar baru: hasil ruangan sebelumnya sudah ditahan Enter oleh _proses_ruangan.
    """
    pesan = None
    while True:
        bersihkan_layar()
        tulis(f"\nHP {ekspedisi.hp}/{ekspedisi.hp_maks}   MP {ekspedisi.mp}/{ekspedisi.mp_maks}")
        tulis("Pilih jalur:")
        for nomor, (arah, tujuan) in enumerate(jalur, 1):
            tulis(f"[{nomor}] {arah.title()} - {tujuan.name}")
        tulis("[I] Inventori  [S] Status  [B] Buku Skill")
        tulis("[0] Simpan & Keluar ke menu utama")
        if pesan:  # tampil di layar yang digambar ulang
            tulis(pesan)
            pesan = None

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
            pesan = "Pilihan tidak valid."


def _siapkan_ekspedisi(id_player, id_misi, lanjutan, ekspedisi_repo, *,
                       player_repo, misi_repo):
    if lanjutan is not None:
        return lanjutan
    if ekspedisi_repo:
        ekspedisi_repo.hapus()
    return mulai_ekspedisi(id_player, id_misi, player_repo=player_repo,
                           misi_repo=misi_repo)


def _umumkan_naik_level(level_lama, id_player, player_repo, tulis, ekspedisi=None) -> None:
    """Jika level bertambah: umumkan dan (di dalam ekspedisi) selaraskan HP/MP berjalan."""
    player = player_repo.ambil_player(id_player)
    if player.level == level_lama:
        return
    tulis(f"\n*** NAIK LEVEL! Lv.{level_lama} -> Lv.{player.level} ***")
    tulis(f"HP maks {player.hp} | MP maks {player.mp} | ATK {player.atk}")
    if ekspedisi is not None:
        tambah = selaraskan_stat(ekspedisi, player)
        if tambah:
            tulis(f"HP kamu bertambah {tambah} (sekarang {ekspedisi.hp}/{ekspedisi.hp_maks}).")


def _proses_ruangan(id_misi, ekspedisi, asal, *, katalog, player_repo, misi_repo,
                    event_repo, battle_repo, rng, tanya, tulis) -> str | None:
    """Memainkan ruangan saat ini. Mengembalikan 'kalah'/'kabur' jika ekspedisi berhenti.

    Satu jeda Enter di sini menahan semua teks ruangan (hasil, loot, naik level) sebelum
    layar pilihan jalur menggantikannya.
    """
    ruangan = misi_repo.ambil_ruangan(id_misi, ekspedisi.no_ruangan)
    level_lama = player_repo.ambil_player(ekspedisi.id_player).level
    hasil = _mainkan(ruangan, ekspedisi, katalog=katalog, player_repo=player_repo,
                     misi_repo=misi_repo, event_repo=event_repo,
                     battle_repo=battle_repo, rng=rng, tanya=tanya, tulis=tulis)
    _umumkan_naik_level(level_lama, ekspedisi.id_player, player_repo, tulis, ekspedisi)
    if hasil == "kalah":
        return "kalah"  # pemanggil menahan layar dengan Enter sebelum kembali ke Jurnal Misi
    if hasil == "kabur":
        if asal is None:  # tidak ada ruangan sebelumnya
            return "kabur"
        ekspedisi.no_ruangan = asal
    tunggu_enter(tanya)
    return None


def _tampilkan_hadiah_misi(loot, katalog, tanya, tulis, setelah_hadiah=None) -> None:
    tulis("\n*** MISI SELESAI ***")
    if loot:
        tulis(f"+{loot.gold} gold, +{loot.exp} exp")
        if loot.id_item:
            tulis(f"Kamu mendapat: {katalog.ambil_item(loot.id_item).name}")
    if setelah_hadiah:
        setelah_hadiah()
    tanya("[Enter] untuk kembali ke Jurnal Misi...")


def jalankan_ekspedisi(id_player, id_misi, *, katalog, player_repo, misi_repo, event_repo,
                       battle_repo, rng, ekspedisi_repo=None, lanjutan=None,
                       tanya=input, tulis=print) -> str:
    """Mengembalikan "selesai", "keluar", "kalah", atau "kabur" (dari ruangan awal)."""
    def hapus_simpanan():
        if ekspedisi_repo:
            ekspedisi_repo.hapus()

    ekspedisi = _siapkan_ekspedisi(id_player, id_misi, lanjutan, ekspedisi_repo,
                                   player_repo=player_repo, misi_repo=misi_repo)
    mainkan = lanjutan is None
    asal = None

    while True:
        if mainkan:
            status_henti = _proses_ruangan(
                id_misi, ekspedisi, asal, katalog=katalog, player_repo=player_repo,
                misi_repo=misi_repo, event_repo=event_repo, battle_repo=battle_repo,
                rng=rng, tanya=tanya, tulis=tulis,
            )
            if status_henti:
                hapus_simpanan()
                tanya("[Enter] untuk kembali ke Jurnal Misi...")
                return status_henti
        mainkan = True

        jalur = pilihan_jalur(ekspedisi, misi_repo=misi_repo)
        if not jalur:
            break

        if ekspedisi_repo:  # otomatis tersimpan, aman jika program tertutup
            ekspedisi_repo.simpan(ekspedisi)
        pilihan = _pilih_jalur(jalur, ekspedisi, katalog=katalog, player_repo=player_repo,
                               tanya=tanya, tulis=tulis)
        if pilihan is None:
            return "keluar"

        asal = ekspedisi.no_ruangan
        ekspedisi.no_ruangan = pilihan.no_ruangan

    hapus_simpanan()
    bersihkan_layar()  # ruangan terakhir sudah ditahan Enter; hadiah misi = layar baru
    level_lama = player_repo.ambil_player(id_player).level
    loot = selesaikan_misi(id_player, id_misi, katalog=katalog, player_repo=player_repo,
                           misi_repo=misi_repo, rng=rng)
    _tampilkan_hadiah_misi(
        loot, katalog, tanya, tulis,
        setelah_hadiah=lambda: _umumkan_naik_level(level_lama, id_player, player_repo, tulis))
    return "selesai"