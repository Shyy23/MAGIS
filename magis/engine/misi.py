"""Logika Daftar Misi."""


def daftar_status_misi(id_player, *, misi_repo) -> list[tuple]:
    """Daftar (Misi, status, nama_prasyarat). nama_prasyarat hanya untuk yang terkunci."""
    semua = misi_repo.daftar_misi()
    nama = {m.id_misi: m.name for m in semua}
    selesai = misi_repo.daftar_misi_selesai(id_player)

    hasil = []
    for misi in semua:
        if misi.id_misi in selesai:
            hasil.append((misi, "selesai", None))
        elif misi.id_prasyarat and misi.id_prasyarat not in selesai:
            hasil.append((misi, "terkunci", nama[misi.id_prasyarat]))
        else:
            hasil.append((misi, "belum_dimulai", None))
    return hasil
