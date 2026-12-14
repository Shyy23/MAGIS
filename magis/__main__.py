"""Titik masuk: python -m magis [opsi].

Ada dua jenis perintah, dan keduanya dipisah sejak awal:

  * Utilitas (--reset, --help): dikerjakan lalu program keluar. Game, musik, dan menu
    TIDAK dimulai, jadi tidak perlu keluar dari permainan setelahnya.
  * Bermain (tanpa opsi, atau hanya --db-path): langsung memulai game.
"""
from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from magis.data.init_db import DEFAULT_DB_PATH, reset_database
from magis.ui.menu import tanya_konfirmasi


def _buat_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m magis",
        description="MAGIS - game math di terminal.",
        epilog="Tanpa opsi utilitas, game langsung dimulai.",
    )
    utilitas = parser.add_argument_group(
        "perintah utilitas", "dikerjakan lalu keluar; game tidak dimulai")
    utilitas.add_argument(
        "--reset", action="store_true",
        help="Hapus semua progres, bangun ulang database dari seed, lalu keluar.")
    utilitas.add_argument(
        "-y", "--yes", action="store_true",
        help="Lewati pertanyaan konfirmasi saat --reset.")

    umum = parser.add_argument_group("umum")
    umum.add_argument(
        "--db-path", type=Path, default=DEFAULT_DB_PATH,
        help=f"Lokasi file database SQLite (default: {DEFAULT_DB_PATH})")
    return parser


def _reset(db_path: Path, *, konfirmasi: bool, tanya, tulis) -> int:
    """Mengembalikan kode keluar: 0 berhasil atau dibatalkan, 1 gagal."""
    ada_progres = db_path.exists() or db_path.with_name("ekspedisi.json").exists()
    if konfirmasi and ada_progres:
        tulis("[Peringatan] Reset akan MENGHAPUS semua progres (karakter, inventori, misi) "
              "lalu memuat ulang data awal.")
        try:
            yakin = tanya_konfirmasi("Yakin ingin reset database? (y/n): ",
                                     tanya=tanya, tulis=tulis)
        except (EOFError, KeyboardInterrupt):
            tulis("\nReset dibatalkan (tidak ada konfirmasi). Pakai -y untuk melewati konfirmasi.")
            return 1
        if not yakin:
            tulis("Reset dibatalkan.")
            return 0

    try:
        reset_database(db_path)
    except PermissionError:
        # Windows mengunci file database selama game masih terbuka.
        print(f"[ERROR] File database sedang dipakai: {db_path}\n"
              "        Tutup game MAGIS yang masih berjalan, lalu jalankan --reset lagi.",
              file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"[ERROR] Gagal reset database: {exc}", file=sys.stderr)
        return 1
    tulis(f"Database direset dan data awal dimuat ulang: {db_path}")
    return 0


def main(argv: Sequence[str] | None = None, *, tanya=input, tulis=print) -> int:
    parser = _buat_parser()
    args = parser.parse_args(argv)
    if args.yes and not args.reset:
        parser.error("-y/--yes hanya dipakai bersama --reset")

    if args.reset:  # utilitas: selesai di sini, game tidak pernah dimulai
        return _reset(args.db_path, konfirmasi=not args.yes, tanya=tanya, tulis=tulis)

    # Diimpor di sini agar perintah utilitas tidak menyentuh pygame/musik sama sekali.
    from magis.app import jalankan
    try:
        jalankan(args.db_path)
    except KeyboardInterrupt:
        # Ctrl+C sebelum game siap (mis. saat menyiapkan database): keluar tanpa traceback.
        tulis("\nDibatalkan. Sampai jumpa di MAGIS!")
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
