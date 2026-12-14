"""Halaman Event Challenge di terminal."""
from magis.engine.challenge import (SesiSoalUlang, beri_buff_challenge, mode_event,
                                    persen_reward, selesaikan_challenge)
from magis.engine.soal import HURUF, daftar_id_soal_event, mulai_soal, opsi_tahap
from magis.ui.layar import bersihkan_layar, tunggu_enter
from magis.ui.soal import jalankan_soal, tampilkan_penjelasan


def _tampilkan_tahap_ulang(sesi, tahap, tulis) -> None:
    tulis(f"\n--- Tahap {sesi.nomor_tahap}/{sesi.total_tahap} ---")
    ekspresi = sesi.ekspresi_tampil()
    if ekspresi:
        tulis(ekspresi)
    tulis(tahap.perintah)
    for huruf, teks in opsi_tahap(tahap).items():
        coret = " (sudah dicoba, salah)" if huruf in sesi.dicoret else ""
        tulis(f"  {huruf}. {teks}{coret}")


def _kerjakan_ulang(sesi, *, selingan=None, tanya, tulis, header=None) -> None:
    pertama = True
    while not sesi.selesai:
        if not pertama:  # hasil percobaan sebelumnya dibaca dulu, baru layar digambar ulang
            tunggu_enter(tanya)
            bersihkan_layar()
            if header:
                header()
        pertama = False
        tahap = sesi.tahap_sekarang
        if selingan and sesi.nomor_tahap == sesi.total_tahap:
            tulis(f"\n{selingan}")
            selingan = None  # cukup sekali, walau tahap diulang

        _tampilkan_tahap_ulang(sesi, tahap, tulis)

        while True:  # salah input cukup ditanya ulang, layar tidak digambar ulang
            jawaban = tanya("Jawaban (A/B/C/D): ").strip().upper()
            if jawaban in HURUF and jawaban not in sesi.dicoret:
                break
            tulis("Pilihan tidak bisa dipilih.")
        tulis("Benar!" if sesi.jawab(jawaban).benar else "Belum tepat, coba lagi.")


def jalankan_challenge(event, ruangan, id_player, *, katalog, player_repo, misi_repo,
                       event_repo, rng, ekspedisi=None, mode=None, tanya=input, tulis=print):
    """Urutan: prolog, soal awal, epilog, soal terakhir, penjelasan, loot, buff.

    Tidak menunggu Enter di akhir: jeda sebelum layar berganti ditangani pemanggil
    (ruangan._proses_ruangan).
    """
    mode = mode or mode_event(event.id_event)
    daftar = daftar_id_soal_event(event.id_event, event_repo=event_repo)
    benar = 0

    def header(nomor):  # dicetak di tiap layar baru agar pemain tahu sedang di soal mana
        tulis(f"\n=== {event.name} ===")
        tulis(f"Soal {nomor}/{len(daftar)}")

    tulis(f"\n=== {event.name} ===")
    tulis(event.prolog)
    for nomor, id_soal in enumerate(daftar, 1):
        if nomor == 1:
            tulis(f"\nSoal {nomor}/{len(daftar)}")  # menyusul prolog di layar yang sama
        else:  # soal baru = layar baru, setelah hasil soal sebelumnya sempat terbaca
            tunggu_enter(tanya)
            bersihkan_layar()
            header(nomor)
        # epilog disisipkan sebelum tahap terakhir dari soal terakhir
        selingan = event.epilog if nomor == len(daftar) else None
        sesi = mulai_soal(id_soal, katalog=katalog)
        tampil_ulang = lambda n=nomor: header(n)  # noqa: E731
        if mode == "ulang":
            sesi = SesiSoalUlang(sesi.soal, katalog.daftar_tahapan_soal(id_soal))
            _kerjakan_ulang(sesi, selingan=selingan, tanya=tanya, tulis=tulis,
                            header=tampil_ulang)
            benar += 1
        else:
            benar += jalankan_soal(sesi, selingan=selingan, tanya=tanya, tulis=tulis,
                                   header=tampil_ulang).tuntas
    if daftar:
        tampilkan_penjelasan(sesi.soal, tulis=tulis)

    persen = persen_reward(benar, len(daftar))
    loot = selesaikan_challenge(event, ruangan, id_player, persen, katalog=katalog,
                                player_repo=player_repo, misi_repo=misi_repo, rng=rng)
    if loot:
        tulis(f"\nReward {persen}%: +{loot.gold} gold, +{loot.exp} exp")
        if loot.id_item:
            tulis(f"Kamu mendapat: {katalog.ambil_item(loot.id_item).name}")
    if ekspedisi is not None:
        buff = beri_buff_challenge(ekspedisi)
        tulis(f"Buff challenge: damage +{buff}% untuk battle berikutnya "
              f"(total {ekspedisi.bonus_challenge}%).")
    return loot