from magis.app import jalankan

if __name__ == "__main__":
    jalankan()

"""Titik masuk: python -m magis [--reset] [-y] [--db-path FILE]."""
import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from magis.app import jalankan
from magis.data.init_db import DEFAULT_DB_PATH, reset_database
from magis.ui.menu import tanya_konfirmasi


def _buat_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m magis", description="MAGIS - game math di terminal.")
    parser.add_argument("--reset", action="store_true",
                        help="Hapus semua progres, bangun ulang database dari seed, lalu keluar.")
    parser.add_argument("-y", "--yes", action="store_true",
                        help="Lewati pertanyaan konfirmasi saat --reset.")
    parser.add_argument("--db-path", type=Path, default=DEFAULT_DB_PATH,
                        help=f"Lokasi file database SQLite (default: {DEFAULT_DB_PATH})")
    return parser


def _reset(db_path: Path, *, konfirmasi: bool, tanya, tulis) -> int:
    """Mengembalikan kode keluar: 0 berhasil atau dibatalkan, 1 gagal."""
    ada_progres = db_path.exists() or db_path.with_name("ekspedisi.json").exists()
    if konfirmasi and ada_progres:
        tulis("[Peringatan] Reset akan MENGHAPUS semua progres (karakter, inventori, misi) "
              "lalu memuat ulang data awal.")
        if not tanya_konfirmasi("Yakin ingin reset database? (y/n): ", tanya=tanya, tulis=tulis):
            tulis("Reset dibatalkan.")
            return 0

    try:
        reset_database(db_path)
    except Exception as exc:
        print(f"[ERROR] Gagal reset database: {exc}", file=sys.stderr)
        return 1
    tulis(f"Database direset dan data awal dimuat ulang: {db_path}")
    return 0


def main(argv: Sequence[str] | None = None, *, tanya=input, tulis=print) -> int:
    args = _buat_parser().parse_args(argv)
    if args.reset:
        return _reset(args.db_path, konfirmasi=not args.yes, tanya=tanya, tulis=tulis)
    jalankan(args.db_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
