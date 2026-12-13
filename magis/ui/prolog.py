"""Cutscene awal (prolog) 4 bagian di terminal."""

# (judul, narasi) - teks sementara, ganti dengan naskah asli
ADEGAN = (
    ("Sang Suar", "[Narasi bagian 1]"),
    ("Judul Bagian 2", "[Narasi bagian 2]"),
    ("Judul Bagian 3", "[Narasi bagian 3]"),
    ("Judul Bagian 4", "[Narasi bagian 4]"),
)


def jalankan_prolog(*, tanya=input, tulis=print) -> bool:
    """True jika dibaca sampai akhir, False jika dilewati."""
    posisi = 0
    while posisi < len(ADEGAN):
        judul, narasi = ADEGAN[posisi]
        tulis(f"\n=== Prolog - Bagian {posisi + 1}/{len(ADEGAN)}: {judul} ===")
        tulis(narasi)

        kembali = "  [K] Kembali" if posisi > 0 else ""
        pilihan = tanya(f"[L] Lanjut{kembali}  [S] Lewati : ").strip().lower()
        if pilihan == "l":
            posisi += 1
        elif pilihan == "k" and posisi > 0:
            posisi -= 1
        elif pilihan == "s":
            return False
        else:
            tulis("Pilihan tidak valid.")
    return True
