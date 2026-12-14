"""Cutscene awal (prolog) 4 bagian di terminal."""
from magis.ui.layar import bersihkan_layar

# (judul, narasi) - naskah prolog MAGIS, mudah diedit di satu tempat
ADEGAN = (
    (
        "Sang Suar",
        "Suar kuno di menara Aljabar tiba-tiba meredup. Keseimbangan angka dan "
        "persamaan di seluruh negeri mulai goyah.",
    ),
    (
        "Jejak di Hutan Persamaan",
        "Para penjaga hutan menghilang ditelan kabut variabel. Hanya seorang "
        "petualang yang memahami logika persamaan yang mampu menembusnya.",
    ),
    (
        "Ujian Para Penjaga",
        "Monster dan penjaga gerbang kini mengunci jalan dengan teka-teki. "
        "Setiap jawaban tepat menjadi kekuatan, dan kesalahan menguras tenaga.",
    ),
    (
        "Langkah Pertama",
        "Berbekal tekad dan teknik dasar, perjalananmu dimulai dari gerbang "
        "Hutan Persamaan untuk menyalakan kembali Sang Suar.",
    ),
)


def jalankan_prolog(*, tanya=None, tulis=None) -> bool:
    """True jika dibaca sampai akhir, False jika dilewati."""
    tanya = input if tanya is None else tanya
    tulis = print if tulis is None else tulis

    posisi = 0
    pesan = None
    while posisi < len(ADEGAN):
        bersihkan_layar()
        judul, narasi = ADEGAN[posisi]
        tulis(f"\n=== Prolog - Bagian {posisi + 1}/{len(ADEGAN)}: {judul} ===")
        tulis(narasi)
        if pesan:  # tampil di layar yang digambar ulang
            tulis(pesan)
            pesan = None

        kembali = "  [K] Kembali" if posisi > 0 else ""
        pilihan = tanya(f"[L] Lanjut{kembali}  [S] Lewati : ").strip().lower()
        if pilihan == "l":
            posisi += 1
        elif pilihan == "k" and posisi > 0:
            posisi -= 1
        elif pilihan == "s":
            return False
        else:
            pesan = "Pilihan tidak valid."
    return True
