"""Halaman Event Rest di terminal."""
from magis.engine.rest import daftar_opsi_rest, istirahat

NAMA_STAT = {"hp": "HP", "mp": "MP"}


def jalankan_rest(event, ruangan, ekspedisi, *, event_repo, misi_repo, tanya=input, tulis=print):
    """Mengembalikan HasilRest. Pemain harus memilih HP atau MP."""
    opsi = daftar_opsi_rest(event, event_repo=event_repo)

    tulis(f"\n=== {event.name} ===")
    tulis(event.prolog)
    tulis(f"HP {ekspedisi.hp}/{ekspedisi.hp_maks}   MP {ekspedisi.mp}/{ekspedisi.mp_maks}")
    for nomor, o in enumerate(opsi, 1):
        tulis(f"[{nomor}] Pulihkan {NAMA_STAT[o.stat]} (+{o.persen}%)")

    while True:  # opsi tampil sekali; salah input cukup ditanya ulang (layar tidak menumpuk)
        pilihan = tanya("Pilih: ").strip()
        if pilihan in {str(n) for n in range(1, len(opsi) + 1)}:
            break
        tulis("Pilihan tidak valid.")

    o = opsi[int(pilihan) - 1]
    hasil = istirahat(event, ruangan, ekspedisi, o.pilihan,
                      event_repo=event_repo, misi_repo=misi_repo)

    tulis(f"{NAMA_STAT[hasil.stat]} +{hasil.dipulihkan} ({hasil.sebelum} -> {hasil.sesudah})")
    tulis(event.epilog)
    return hasil  # jeda Enter sebelum layar berganti ditangani ruangan._proses_ruangan
