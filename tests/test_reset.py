"""Perintah utilitas CLI (--reset, --help) terpisah dari perintah bermain."""
import os
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

from magis.__main__ import main


@pytest.fixture
def game_tidak_boleh_jalan(monkeypatch):
    """Gagalkan test bila perintah utilitas sampai memulai game."""
    def terlarang(*_a, **_k):
        raise AssertionError("game dimulai oleh perintah utilitas")
    monkeypatch.setattr("magis.app.jalankan", terlarang)


def _jumlah_player(db):
    conn = sqlite3.connect(db)
    try:
        return conn.execute("SELECT COUNT(*) FROM player").fetchone()[0]
    finally:
        conn.close()


def _db_berisi_progres(tmp_path):
    """Database hasil reset yang sudah diberi satu player (progres yang harus bisa dihapus)."""
    db = tmp_path / "magis.db"
    assert main(["--reset", "-y", "--db-path", str(db)]) == 0
    conn = sqlite3.connect(db)
    try:
        kolom = [r[1] for r in conn.execute("PRAGMA table_info(player)")]
        conn.execute(
            f"INSERT INTO player ({', '.join(kolom)}) VALUES ({', '.join('?' * len(kolom))})",
            [_nilai_contoh(c, t) for c, t in
             [(r[1], r[2]) for r in conn.execute("PRAGMA table_info(player)")]])
        conn.commit()
    finally:
        conn.close()
    assert _jumlah_player(db) == 1
    return db


def _nilai_contoh(kolom, tipe):
    return 1 if "INT" in tipe.upper() else f"x-{kolom}"


def test_reset_yes_tidak_memulai_game(tmp_path, game_tidak_boleh_jalan):
    db = tmp_path / "magis.db"
    assert main(["--reset", "-y", "--db-path", str(db)]) == 0
    assert db.exists()


def test_reset_minta_konfirmasi_dan_batal_menjaga_database(tmp_path, game_tidak_boleh_jalan):
    db = _db_berisi_progres(tmp_path)
    ukuran = db.stat().st_size
    keluaran: list[str] = []
    kode = main(["--reset", "--db-path", str(db)],
                tanya=lambda _p: "n", tulis=keluaran.append)
    assert kode == 0
    assert any("dibatalkan" in k for k in keluaran)
    assert db.stat().st_size == ukuran


def test_reset_konfirmasi_ya_membangun_ulang(tmp_path, game_tidak_boleh_jalan):
    db = _db_berisi_progres(tmp_path)
    (tmp_path / "ekspedisi.json").write_text("{}")
    keluaran: list[str] = []
    kode = main(["--reset", "--db-path", str(db)],
                tanya=lambda _p: "y", tulis=keluaran.append)
    assert kode == 0
    assert _jumlah_player(db) == 0
    assert not (tmp_path / "ekspedisi.json").exists()


def test_reset_tanpa_stdin_dibatalkan_bukan_crash(tmp_path, game_tidak_boleh_jalan):
    db = _db_berisi_progres(tmp_path)

    def eof(_p):
        raise EOFError
    assert main(["--reset", "--db-path", str(db)], tanya=eof, tulis=lambda _t: None) == 1
    assert db.exists()


def test_yes_tanpa_reset_ditolak(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["-y"])
    assert exc.value.code == 2
    assert "--reset" in capsys.readouterr().err


def test_tanpa_opsi_memulai_game(monkeypatch, tmp_path):
    dipanggil = []
    monkeypatch.setattr("magis.app.jalankan", lambda path: dipanggil.append(path))
    assert main(["--db-path", str(tmp_path / "x.db")]) == 0
    assert dipanggil == [tmp_path / "x.db"]


def test_python_m_magis_reset_nyata_tidak_masuk_game(tmp_path):
    """Regresi: baris lama di __main__.py membuat --reset malah memulai game."""
    db = tmp_path / "magis.db"
    akar = Path(__file__).resolve().parents[1]
    hasil = subprocess.run(
        [sys.executable, "-m", "magis", "--reset", "-y", "--db-path", str(db)],
        capture_output=True, text=True, timeout=60, input="", cwd=akar,
        env={**os.environ, "PYTHONPATH": str(akar)},
    )
    assert hasil.returncode == 0, hasil.stderr
    assert "Pilih menu" not in hasil.stdout
    assert "Database direset" in hasil.stdout
