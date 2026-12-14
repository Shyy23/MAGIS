"""Layar penutup demo: dipakai setelah misi terakhir selesai."""
from magis.ui.credits import jalankan_credits
from magis.ui.layar import bersihkan_layar

# (judul, narasi) - naskah penutup MAGIS, mudah diedit di satu tempat
ADEGAN = (
    (
        "Pecahan Suar Aljabar",
        "Raja Naga Persamaan tumbang. Dari debu sisiknya, Pecahan Suar Aljabar "
        "melayang ke tanganmu dan berpendar hangat. Artefak itu kini ada di inventorimu.",
    ),
    (
        "Sang Suar Menyala Kembali",
        "Kamu membawa pecahan itu ke puncak menara Aljabar dan menempatkannya pada "
        "suar kuno. Cahayanya menyebar ke seluruh negeri, dan keseimbangan angka serta "
        "persamaan pulih seperti semula.",
    ),
    (
        "Terima Kasih",
        "Terima kasih telah memainkan demo MAGIS! Perjalananmu menyelesaikan persamaan "
        "baru saja dimulai, dan petualangan berikutnya menantimu di versi selanjutnya.",
    ),
)


def jalankan_penutup(*, tanya=None, tulis=None) -> None:
    """Menampilkan adegan penutup, credits, lalu menutup permainan."""
    tanya = input if tanya is None else tanya
    tulis = print if tulis is None else tulis

    for nomor, (judul, narasi) in enumerate(ADEGAN, 1):
        bersihkan_layar()
        tulis(f"\n=== Penutup - Bagian {nomor}/{len(ADEGAN)}: {judul} ===")
        tulis(narasi)
        tanya("\n[Enter] untuk lanjut...")

    jalankan_credits(tanya=tanya, tulis=tulis)
    bersihkan_layar()
    tulis("\nTAMAT - Terima kasih telah bermain. Sampai jumpa di MAGIS!")
