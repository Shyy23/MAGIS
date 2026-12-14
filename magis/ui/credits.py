"""Halaman Credits di terminal (tanpa akses database).

Tata letak mengikuti desain "The Circle of Creators": judul di atas, empat nama
pembuat di kiri dan kanan, logo MAGIS di tengah, lalu tagline dan tombol kembali.
Jika terminal terlalu sempit atau tidak mendukung karakter kotak (mis. konsol
Windows lama), tampilan otomatis memakai versi yang lebih sederhana.
"""
import shutil
import sys

from magis.ui.layar import bersihkan_layar

JUDUL = "THE CIRCLE OF CREATORS"
KELOMPOK = "KELOMPOK 1"
KIRI = ("SYAHRUL", "DAFFA")
KANAN = ("NISRINA", "RIZKY BAGAS")
SUBJUDUL = "THE WORLD OF MAGIS"
TAGLINE = "Every world has its creators. Every journey leaves a legacy."


# Logo MAGIS: 5 baris, tiap huruf lebar 5 kolom.
_HURUF = {
    "M": ("#   #", "## ##", "# # #", "#   #", "#   #"),
    "A": (" ### ", "#   #", "#####", "#   #", "#   #"),
    "G": (" ####", "#    ", "#  ##", "#   #", " ####"),
    "I": ("#####", "  #  ", "  #  ", "  #  ", "#####"),
    "S": (" ####", "#    ", " ### ", "    #", "#### "),
}

LEBAR_KOTAK = 17    # kotak nama
LEBAR_SAMBUNG = 3   # garis penghubung kotak -> lingkaran
LEBAR_TENGAH = 33   # bingkai logo
LEBAR_ISI = LEBAR_KOTAK * 2 + LEBAR_SAMBUNG * 2 + LEBAR_TENGAH   # 73
LEBAR_TOTAL = LEBAR_ISI + 4                                      # + bingkai luar

_UNICODE = {
    "tl": "╔", "tr": "╗", "bl": "╚", "br": "╝", "h": "═", "v": "║",
    "ktl": "┌", "ktr": "┐", "kbl": "└", "kbr": "┘", "kh": "─", "kv": "│",
    "ltl": "╭", "ltr": "╮", "lbl": "╰", "lbr": "╯",
    "blok": "█", "bintang": "✦", "sambung": "─",
}
_ASCII = {
    "tl": "+", "tr": "+", "bl": "+", "br": "+", "h": "=", "v": "|",
    "ktl": "+", "ktr": "+", "kbl": "+", "kbr": "+", "kh": "-", "kv": "|",
    "ltl": "+", "ltr": "+", "lbl": "+", "lbr": "+",
    "blok": "#", "bintang": "*", "sambung": "-",
}


def _bisa_unicode() -> bool:
    encoding = getattr(sys.stdout, "encoding", None) or "ascii"
    try:
        "╔═║✦█─│╭".encode(encoding)
    except (UnicodeEncodeError, LookupError):
        return False
    return True


def _kotak(nama: str, k: dict) -> list[str]:
    isi = LEBAR_KOTAK - 2
    return [
        k["ktl"] + k["kh"] * isi + k["ktr"],
        k["kv"] + nama.center(isi) + k["kv"],
        k["kbl"] + k["kh"] * isi + k["kbr"],
    ]


def _logo(k: dict) -> list[str]:
    baris = [" ".join(_HURUF[h][i] for h in "MAGIS") for i in range(5)]
    baris = [b.replace("#", k["blok"]) for b in baris]
    isi = LEBAR_TENGAH - 2
    return (
        [k["ltl"] + k["kh"] * isi + k["ltr"]]
        + [k["kv"] + b.center(isi) + k["kv"] for b in baris]
        + [k["lbl"] + k["kh"] * isi + k["lbr"]]
    )


def _tata_letak_lebar(k: dict) -> list[str]:
    """Empat kotak nama mengelilingi logo, seperti pada desain."""
    tengah = _logo(k)  # 7 baris
    kosong = " " * LEBAR_KOTAK
    atas_kiri, bawah_kiri = _kotak(KIRI[0], k), _kotak(KIRI[1], k)
    atas_kanan, bawah_kanan = _kotak(KANAN[0], k), _kotak(KANAN[1], k)
    sambung = k["sambung"] * LEBAR_SAMBUNG
    spasi = " " * LEBAR_SAMBUNG

    # Baris 0-2 kotak atas, baris 4-6 kotak bawah; garis penghubung di baris tengah kotak.
    kiri = atas_kiri + [kosong] + bawah_kiri
    kanan = atas_kanan + [kosong] + bawah_kanan
    baris = []
    for i in range(len(tengah)):
        sambung_ada = i in (1, 5)
        kiri_s = sambung if sambung_ada else spasi
        baris.append(kiri[i] + kiri_s + tengah[i] + kiri_s + kanan[i])
    return baris


def susun_credits(*, lebar_terminal: int | None = None, unicode_ok: bool | None = None) -> list[str]:
    """Menyusun seluruh halaman credits sebagai daftar baris (mudah diuji)."""
    if lebar_terminal is None:
        lebar_terminal = shutil.get_terminal_size((80, 24)).columns
    if unicode_ok is None:
        unicode_ok = _bisa_unicode()
    k = _UNICODE if unicode_ok else _ASCII
    bintang = k["bintang"]

    if lebar_terminal < LEBAR_TOTAL:
        # Terminal sempit: daftar sederhana, tanpa bingkai.
        lebar = min(lebar_terminal, 60)
        return [
            "", JUDUL.center(lebar), f"{bintang} {KELOMPOK} {bintang}".center(lebar), "",
            *(n.center(lebar) for n in (*KIRI, *KANAN)), "",
            SUBJUDUL.center(lebar), TAGLINE, "", 
        ]

    lebar = LEBAR_ISI
    isi = [
        "",
        JUDUL.center(lebar),
        f"{bintang} {KELOMPOK} {bintang}".center(lebar),
        "",
        *_tata_letak_lebar(k),
        "",
        SUBJUDUL.center(lebar),
        TAGLINE.center(lebar),
        "",
    ]
    baris = [k["tl"] + k["h"] * (lebar + 2) + k["tr"]]
    baris += [k["v"] + " " + b.ljust(lebar) + " " + k["v"] for b in isi]
    baris += [k["bl"] + k["h"] * (lebar + 2) + k["br"]]
    return baris


def jalankan_credits(*, tanya=None, tulis=None) -> None:
    """Menampilkan halaman credits lalu kembali setelah user menekan Enter."""
    tanya = input if tanya is None else tanya
    tulis = print if tulis is None else tulis

    bersihkan_layar()
    for baris in susun_credits():
        tulis(baris)
    tanya("\n[Enter] KEMBALI...")
