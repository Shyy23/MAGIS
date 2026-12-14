"""Halaman Event Challenge di terminal."""
from magis.engine.challenge import (SesiSoalUlang, beri_buff_challenge, mode_event,
                                    persen_reward, selesaikan_challenge)
from magis.engine.soal import HURUF, daftar_id_soal_event, mulai_soal, opsi_tahap
from magis.ui.soal import jalankan_soal, tampilkan_penjelasan
from magis.ui.layar import bersihkan_layar

def _tampilkan_tahap_ulang(sesi, tahap, tulis) -> None:
    tulis(f"\n--- Tahap {sesi.nomor_tahap}/{sesi.total_tahap} ---")
    ekspresi = sesi.ekspresi_tampil()
    if ekspresi:
        tulis(ekspresi)
    tulis(tahap.perintah)
    for huruf, teks in opsi_tahap(tahap).items():
        coret = " (sudah dicoba, salah)" if huruf in sesi.dicoret else ""
        tulis(f"  {huruf}. {teks}{coret}")


def _kerjakan_ulang(sesi, *, selingan=None, tanya, tulis) -> None:
    while not sesi.selesai:
        tahap = sesi.tahap_sekarang
        if selingan and sesi.nomor_tahap == sesi.total_tahap:
            tulis(f"\n{selingan}")
            selingan = None  # cukup sekali, walau tahap diulang

        _tampilkan_tahap_ulang(sesi, tahap, tulis)

        jawaban = tanya("Jawaban (A/B/C/D): ").strip().upper()
        if jawaban not in HURUF or jawaban in sesi.dicoret:
            tulis("Pilihan tidak bisa dipilih.")
            continue
        tulis("Benar!" if sesi.jawab(jawaban).benar else "Belum tepat, coba lagi.")

def jalankan_challenge(event, ruangan, id_player, *, katalog, player_repo, misi_repo,
                       event_repo, rng, ekspedisi=None, mode=None, tanya=input, tulis=print):
    """Urutan: prolog, soal awal, epilog, soal terakhir, penjelasan, loot, buff."""
    mode = mode or mode_event(event.id_event)
    daftar = daftar_id_soal_event(event.id_event, event_repo=event_repo)
    benar = 0


    tulis(f"\n=== {event.name} ===")
    tulis(event.prolog)
    for nomor, id_soal in enumerate(daftar, 1):
        # epilog disisipkan sebelum tahap terakhir dari soal terakhir
        selingan = event.epilog if nomor == len(daftar) else None
        sesi = mulai_soal(id_soal, katalog=katalog)
        tulis(f"\nSoal {nomor}/{len(daftar)}")
        if mode == "ulang":
            sesi = SesiSoalUlang(sesi.soal, katalog.daftar_tahapan_soal(id_soal))
            _kerjakan_ulang(sesi, selingan=selingan, tanya=tanya, tulis=tulis)
            benar += 1
        else:
            benar += jalankan_soal(sesi, selingan=selingan, tanya=tanya,
                                   tulis=tulis).tuntas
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
    tanya("[Enter] untuk lanjut...")
    return loot