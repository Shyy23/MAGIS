"""Menu utama dan alur navigasi awal terminal MAGIS."""

from magis.contracts.errors import (
    DataTidakDitemukan,
    SaveSudahAda,
    ValidasiNamaError,
)
from magis.ui.credits import jalankan_credits
from magis.ui.layar import bersihkan_layar, tunggu_enter
from magis.ui.misi import jalankan_daftar_misi
from magis.ui.penutup import jalankan_penutup
from magis.ui.prolog import jalankan_prolog
from magis.ui.ruangan import jalankan_ekspedisi


def tanya_konfirmasi(pesan, *, tanya=input, tulis=print) -> bool:
    while True:
        jawaban = tanya(pesan).strip().lower()
        if jawaban == "y":
            return True
        if jawaban == "n":
            return False
        tulis("[Peringatan] Masukkan 'y' untuk ya atau 'n' untuk tidak.")


def proses_buat_player(sesi, *, timpa=False, tanya=input, tulis=print):
    peringatan = None
    while True:
        bersihkan_layar()
        tulis("\n=== KARAKTER BARU ===")
        if peringatan:  # tampil di layar yang digambar ulang, tidak terhapus mendadak
            tulis(peringatan)
        nama = tanya("Masukkan nama player (maks 20 karakter): ")
        try:
            player = sesi.baru_game(nama, timpa=timpa)
        except ValidasiNamaError as err:
            peringatan = f"[Peringatan] {err}"
            continue
        except SaveSudahAda as err:
            tulis(f"[Peringatan] {err}")
            tunggu_enter(tanya, "[Enter] untuk kembali...")
            return None
        tulis(f"\nKarakter '{player.name}' berhasil dibuat!")
        tunggu_enter(tanya, "[Enter] untuk memulai prolog...")
        return player


def _misi_terakhir(sesi, id_misi) -> bool:
    """Misi terakhir = tidak menjadi prasyarat misi mana pun."""
    return all(m.id_prasyarat != id_misi for m in sesi.misi_repo.daftar_misi())


def _jurnal_misi(sesi, id_player, repo, *, tanya, tulis) -> bool:
    """Mengembalikan True jika permainan tamat (misi terakhir selesai)."""
    while True:
        id_misi = jalankan_daftar_misi(id_player, misi_repo=sesi.misi_repo,
                                       tanya=tanya, tulis=tulis)
        if id_misi is None or repo is None:
            return False
        hasil = jalankan_ekspedisi(id_player, id_misi, tanya=tanya, tulis=tulis, **repo)
        if hasil == "keluar":  # Simpan & Keluar: ke menu utama
            return False
        if hasil == "selesai" and _misi_terakhir(sesi, id_misi):
            jalankan_penutup(tanya=tanya, tulis=tulis)
            return True


def _mulai_permainan(sesi, player_tersimpan, *, repo=None, tanya=input, tulis=print) -> bool:
    timpa = False
    if player_tersimpan is not None:
        tulis(
            f"[Peringatan] Save lama ({player_tersimpan.name} - "
            f"Lv.{player_tersimpan.level}) akan ditimpa."
        )
        if not tanya_konfirmasi("Yakin ingin menimpa save lama? (y/n): ", tanya=tanya, tulis=tulis):
            return False
        timpa = True

    player = proses_buat_player(sesi, timpa=timpa, tanya=tanya, tulis=tulis)
    if player is None:
        return False

    if repo and repo.get("ekspedisi_repo"):
        repo["ekspedisi_repo"].hapus()  # simpanan milik karakter lama
    jalankan_prolog(tanya=tanya, tulis=tulis)
    return _jurnal_misi(sesi, player.id_player, repo, tanya=tanya, tulis=tulis)


def _muat_permainan(sesi, *, repo=None, tanya=input, tulis=print) -> bool:
    try:
        player = sesi.lanjut()
    except DataTidakDitemukan as err:
        tulis(f"[Peringatan] {err}")
        tunggu_enter(tanya, "[Enter] untuk kembali...")  # beri waktu baca sebelum layar dibersihkan
        return False

    simpanan = None
    if repo and repo.get("ekspedisi_repo"):
        simpanan = repo["ekspedisi_repo"].ambil(player.id_player)
    if simpanan is not None:
        hasil = jalankan_ekspedisi(player.id_player, simpanan.id_misi, lanjutan=simpanan,
                                   tanya=tanya, tulis=tulis, **repo)
        if hasil == "keluar":
            return False
        if hasil == "selesai" and _misi_terakhir(sesi, simpanan.id_misi):
            jalankan_penutup(tanya=tanya, tulis=tulis)
            return True

    return _jurnal_misi(sesi, player.id_player, repo, tanya=tanya, tulis=tulis)


def _tampilkan_menu(player_tersimpan, tulis) -> None:
    tulis("\n========================================")
    tulis("                 MAGIS                  ")
    tulis("========================================")

    label_muat = (
        "(belum ada save)"
        if player_tersimpan is None
        else f"({player_tersimpan.name} - Lv.{player_tersimpan.level})"
    )

    tulis("[1] Mulai Permainan")
    tulis(f"[2] Muat Permainan {label_muat}")
    tulis("[3] Credits")
    tulis("[0] Keluar")


def jalankan_menu(sesi, *, repo=None, tanya=None, tulis=None) -> None:
    tanya = tanya or input
    tulis = tulis or print

    pesan = None
    while True:
        bersihkan_layar()
        player_tersimpan = sesi.pemain_tersimpan()
        _tampilkan_menu(player_tersimpan, tulis)
        if pesan:  # peringatan tampil di layar yang digambar ulang
            tulis(pesan)
            pesan = None

        aksi_menu = {
            "1": lambda p=player_tersimpan: _mulai_permainan(sesi, p, repo=repo, tanya=tanya, tulis=tulis),
            "2": lambda: _muat_permainan(sesi, repo=repo, tanya=tanya, tulis=tulis),
            "3": lambda: jalankan_credits(tanya=tanya, tulis=tulis),
            "0": lambda: (tulis("Sampai jumpa di MAGIS!"), True)[1],
        }

        pilihan = tanya("Pilih menu: ").strip()
        aksi = aksi_menu.get(pilihan)
        if aksi is None:
            pesan = "[Peringatan] Input tidak valid. Pilih angka 1, 2, 3, atau 0."
        elif aksi():
            break
