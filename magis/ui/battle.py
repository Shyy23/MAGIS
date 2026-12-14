"""Halaman Battle di terminal."""
from magis.contracts.errors import DataTidakDitemukan, ItemTidakBerguna, MPKurang
from magis.engine.battle import (SesiBattle, akhiri_battle, siapkan_aksi_boss,
                                 siapkan_musuh)
from magis.engine.inventori import daftar_inventori
from magis.engine.soal import daftar_id_soal_event, mulai_soal, undi_soal_battle
from magis.ui.layar import bersihkan_layar, tunggu_enter
from magis.ui.soal import jalankan_soal

KE_RUANGAN = {"victory": "selesai", "lose": "kalah", "fleed": "kabur"}


def _pilih_nomor(judul, baris, *, tanya, tulis):
    """Mengembalikan indeks pilihan, atau None jika kembali."""
    tulis(f"\n{judul}")
    for nomor, teks in enumerate(baris, 1):
        tulis(f"[{nomor}] {teks}")
    tulis("[0] Kembali")
    while True:
        pilihan = tanya("Pilih: ").strip()
        if pilihan == "0":
            return None
        if pilihan in [str(n) for n in range(1, len(baris) + 1)]:
            return int(pilihan) - 1
        tulis("Pilihan tidak valid.")


def _aksi_skill(sesi, id_player, *, katalog, player_repo, tanya, tulis, lapor) -> bool:
    dimiliki = player_repo.daftar_id_skill(id_player)
    skill = [s for s in katalog.daftar_skill_player() if s.id_skill in dimiliki]
    terjangkau = sesi.skill_terjangkau(skill)
    if not terjangkau:
        termurah = min((s.mp_cost or 0) for s in skill)
        tulis(f"MP tidak cukup untuk skill apa pun (MP {sesi.ekspedisi.mp}, "
              f"termurah butuh {termurah}). Pakai item pemulih MP atau kabur.")
        return False
    i = _pilih_nomor(
        f"Skill (MP {sesi.ekspedisi.mp})",
        [f"{s.name} - damage {s.damage}, MP {s.mp_cost or 0}"
         + ("" if s in terjangkau else "  (MP kurang)") for s in skill],
        tanya=tanya,
        tulis=tulis,
    )
    if i is None:
        return False

    musuh = sesi.musuh
    damage = sesi.serang(skill[i])
    lapor(f"{musuh.name} menerima {damage} damage.")
    if musuh.hp == 0:
        lapor(f"{musuh.name} kalah!")
    return True


def _aksi_item(sesi, id_player, *, katalog, player_repo, tanya, tulis, lapor) -> bool:
    isi = daftar_inventori(id_player, katalog=katalog, player_repo=player_repo)
    if not isi:
        tulis("Inventori masih kosong.")
        return False

    i = _pilih_nomor(
        "Item",
        [f"{item.name} x{n} - {item.description}" for item, n in isi],
        tanya=tanya,
        tulis=tulis,
    )
    if i is None:
        return False

    lapor(sesi.pakai_item(isi[i][0], player_repo=player_repo))
    return True


def _konfirmasi_kabur(*, tanya, tulis) -> bool:
    """Minta konfirmasi y/n sebelum kabur. True jika pemain yakin."""
    tulis("Kabur mengakhiri battle ini tanpa hadiah apa pun.")
    while True:
        jawaban = tanya("Yakin ingin kabur? (y/n): ").strip().lower()
        if jawaban == "y":
            return True
        if jawaban == "n":
            return False
        tulis("[Peringatan] Masukkan 'y' untuk ya atau 'n' untuk tidak.")


def _fase_aksi(sesi, *, katalog, player_repo, tanya, tulis, lapor) -> bool:
    """Satu aksi: skill, item, atau kabur. Mengembalikan True jika kabur."""
    id_player = sesi.ekspedisi.id_player
    handler_aksi = {
        "1": _aksi_skill,
        "2": _aksi_item,
    }

    while True:
        tulis("\n-- Fase Aksi --")
        pilihan = tanya("[1] Skill  [2] Item  [F] Kabur : ").strip().lower()
        if pilihan == "f":
            if _konfirmasi_kabur(tanya=tanya, tulis=tulis):
                return True
            continue  # batal kabur: kembali memilih aksi

        aksi = handler_aksi.get(pilihan)
        if aksi is None:
            tulis("Pilihan tidak valid.")
            continue

        try:
            if aksi(sesi, id_player, katalog=katalog, player_repo=player_repo,
                    tanya=tanya, tulis=tulis, lapor=lapor):
                return False
        except (MPKurang, ItemTidakBerguna) as err:
            tulis(str(err))


def _tampilkan_hasil_battle(status: str, event, loot, katalog, tulis) -> None:
    if status == "victory":
        tulis("\nKamu menang!")
        tulis(event.epilog)
        if loot:
            tulis(f"+{loot.gold} gold, +{loot.exp} exp")
            if loot.id_item:
                tulis(f"Kamu mendapat: {katalog.ambil_item(loot.id_item).name}")
    elif status == "lose":
        tulis("\nKamu kalah. Misi diulang dari ruangan pertama.")
    else:
        tulis("\nKamu kabur.")


def _soal_aksi(aksi, *, katalog, event_repo, tanya, tulis, header=None) -> bool:
    """Soal tersusun milik event aksi boss. True jika semuanya benar."""
    event = event_repo.ambil_event(aksi.id_event)
    tulis(f"\n!! AKSI KHUSUS BOSS: {event.name} !!")
    if event.type == "action":
        tulis(event.prolog)
    for urutan, id_soal in enumerate(daftar_id_soal_event(aksi.id_event, event_repo=event_repo)):
        if urutan:  # soal berikutnya = layar baru, setelah hasil sebelumnya sempat terbaca
            tunggu_enter(tanya)
            bersihkan_layar()
            if header:
                header()
        hasil = jalankan_soal(mulai_soal(id_soal, katalog=katalog), tanya=tanya, tulis=tulis,
                              header=header)
        if not hasil.tuntas:
            return False
    return True


def _jalankan_fase_soal(sesi, aksi, undi, *, katalog, event_repo, tanya, tulis, lapor,
                        header=None) -> bool:
    """Menjalankan fase soal (khusus aksi boss atau soal acak). Mengembalikan status benar.

    header: dicetak ulang di tiap layar baru selama fase soal (status musuh dan judul fase).
    """
    tulis(f"\n-- Turn {sesi.turn}: Fase Soal --")
    if aksi:  # soal dari event, bukan acak; tanpa math bonus dan hukuman -5
        return _soal_aksi(aksi, katalog=katalog, event_repo=event_repo,
                          tanya=tanya, tulis=tulis, header=header)

    soal = undi()
    hasil = jalankan_soal(mulai_soal(soal.id_soal, katalog=katalog),
                          tanya=tanya, tulis=tulis, header=header)
    hukuman = sesi.catat_jawaban(hasil)
    if hukuman:
        lapor(f"Salah di tahap pertama: -{hukuman} HP")
    return hasil.tuntas


def _giliran_musuh(sesi, aksi, benar: bool, *, event_repo, rng, lapor) -> None:
    """Menjalankan serangan musuh (aksi khusus boss atau serangan reguler)."""
    penyerang = sesi.musuh
    if aksi:
        damage = sesi.aksi_khusus(
            benar, event_repo.daftar_aturan_event(aksi.id_event, 0))
        lapor("Kamu menghindari aksi boss!" if benar
              else f"Aksi {penyerang.name} mengenaimu: -{damage} HP")
        return

    nama, damage = sesi.serang_player(rng)
    lapor(f"{penyerang.name} memakai {nama}: -{damage} HP")


def jalankan_battle(event, ruangan, ekspedisi, *, katalog, player_repo, misi_repo,
                    event_repo, battle_repo, rng, tanya=input, tulis=print) -> str:
    """Mengembalikan "selesai", "kalah", atau "kabur"."""
    def undi():
        return undi_soal_battle(ruangan.id_tema, ruangan.tingkat_kesulitan,
                                katalog=katalog, rng=rng)

    try:
        undi()  # cek bank soal sebelum battle dimulai
    except DataTidakDitemukan as err:
        tulis(f"[Peringatan] Battle tidak bisa dimulai: {err}")
        return "kabur"

    misi = misi_repo.ambil_misi(ekspedisi.id_misi)
    sesi = SesiBattle(
        ekspedisi,
        player_repo.ambil_player(ekspedisi.id_player).atk,
        siapkan_musuh(event, misi, katalog=katalog, event_repo=event_repo, rng=rng),
        siapkan_aksi_boss(event, event_repo=event_repo),
    )
    catatan: list[str] = []  # kejadian turn ini, dibawa ke layar turn berikutnya

    def lapor(teks):
        catatan.append(teks)
        tulis(teks)

    def tampilkan_status():
        musuh = sesi.musuh
        tulis(f"\n{musuh.name} Lv.{musuh.level} - HP {musuh.hp}"
              f" (antrean: {len(sesi.antrean) - 1})")
        tulis(f"HP kamu {ekspedisi.hp}/{ekspedisi.hp_maks} | MP {ekspedisi.mp}/{ekspedisi.mp_maks}"
              f" | Math bonus {sesi.math_bonus}%"
              + (f" | Buff challenge {ekspedisi.bonus_challenge}%"
                 if ekspedisi.bonus_challenge else ""))

    status = None
    giliran = 0
    while status is None:
        giliran += 1
        if giliran > 1:  # turn pertama: prolog ruangan masih perlu terbaca
            bersihkan_layar()
            tulis(f"-- Hasil turn {giliran - 1} --")
            for baris in catatan:
                tulis(baris)
        catatan.clear()
        tampilkan_status()
        sesi.mulai_turn()
        aksi = sesi.aksi_turn_ini

        def header_soal():
            tampilkan_status()
            tulis(f"\n-- Turn {sesi.turn}: Fase Soal --")

        benar = _jalankan_fase_soal(sesi, aksi, undi, katalog=katalog,
                                    event_repo=event_repo, tanya=tanya, tulis=tulis, lapor=lapor,
                                    header=header_soal)

        if sesi.status is None and _fase_aksi(sesi, katalog=katalog, player_repo=player_repo,
                                              tanya=tanya, tulis=tulis, lapor=lapor):
            status = "fleed"
            break

        if sesi.status is None:
            _giliran_musuh(sesi, aksi, benar, event_repo=event_repo, rng=rng, lapor=lapor)
        status = sesi.status

    loot = akhiri_battle(sesi, status, event, ruangan, katalog=katalog,
                         player_repo=player_repo, misi_repo=misi_repo,
                         battle_repo=battle_repo, rng=rng)
    _tampilkan_hasil_battle(status, event, loot, katalog, tulis)
    return KE_RUANGAN[status]