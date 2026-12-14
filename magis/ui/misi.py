"""Halaman Daftar Misi (Jurnal Misi) di terminal."""
from magis.engine.misi import daftar_status_misi
from magis.ui.layar import bersihkan_layar, tunggu_enter

LABEL = {"selesai": "Selesai", "belum_dimulai": "Belum Dimulai", "terkunci": "Terkunci"}


def jalankan_daftar_misi(id_player, *, misi_repo, tanya=input, tulis=print) -> str | None:
    """Mengembalikan id_misi untuk Mulai Ekspedisi, atau None jika Kembali."""
    pesan = None
    while True:
        bersihkan_layar()
        daftar = daftar_status_misi(id_player, misi_repo=misi_repo)
        tulis("\n=== JURNAL MISI ===")
        for nomor, (misi, status, _) in enumerate(daftar, 1):
            tulis(f"[{nomor}] {misi.name} - {LABEL[status]}")
        tulis("[0] Kembali")
        if pesan:  # tampil di layar yang digambar ulang
            tulis(pesan)
            pesan = None

        pilihan = tanya("Pilih misi: ").strip()
        if pilihan == "0":
            return None
        if pilihan not in [str(n) for n in range(1, len(daftar) + 1)]:
            pesan = "Pilihan tidak valid."
            continue

        misi, status, syarat = daftar[int(pilihan) - 1]
        bersihkan_layar()  # detail misi = layar sendiri
        tulis(f"\n{misi.name} ({misi.type})")
        tulis(misi.description)
        if status == "terkunci":
            tulis(f"Terkunci: selesaikan dulu {syarat}")
            tunggu_enter(tanya, "[Enter] untuk kembali ke daftar misi...")
        elif tanya("[M] Mulai Ekspedisi  [K] Kembali : ").strip().lower() == "m":
            return misi.id_misi
