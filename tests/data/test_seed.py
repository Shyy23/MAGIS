import dataclasses
import json
import sqlite3
from pathlib import Path

import pytest

from magis.contracts import models
from magis.data.seed_loader import SEED_DEFAULT, URUTAN_TABEL, _muat_seed

SCHEMA = Path(__file__).resolve().parents[2] / "magis" / "data" / "schema.sql"

# nama tabel -> dataclass di models.py
KELAS = {tabel: getattr(models, tabel) for _, tabel in URUTAN_TABEL}


@pytest.fixture
def db():
    koneksi = sqlite3.connect(":memory:")
    koneksi.executescript(SCHEMA.read_text(encoding="utf-8"))
    _muat_seed(koneksi)
    yield koneksi
    koneksi.close()


def _hitung(db, tabel):
    return db.execute(f'SELECT COUNT(*) FROM "{tabel}"').fetchone()[0]


def test_seed_termuat_tanpa_galat(db):
    for _, tabel in URUTAN_TABEL:
        assert _hitung(db, tabel) > 0, f"tabel {tabel} kosong"


def test_urutan_tabel_mencakup_semua_berkas_json():
    ada = {p.stem for p in Path(SEED_DEFAULT).glob("*.json")}
    terdaftar = {nama for nama, _ in URUTAN_TABEL}
    assert ada == terdaftar


def test_tujuh_tabel_data_main_tidak_di_seed(db):
    for tabel in ("Player", "PlayerMisi", "PlayerItem", "PlayerSkill",
                  "PlayerRuangan", "Battle", "MonsterBattle"):
        assert _hitung(db, tabel) == 0


def test_kunci_json_cocok_dengan_dataclass():
    for nama_berkas, tabel in URUTAN_TABEL:
        path = Path(SEED_DEFAULT) / f"{nama_berkas}.json"
        semua = {f.name for f in dataclasses.fields(KELAS[tabel])}
        wajib = {
            f.name for f in dataclasses.fields(KELAS[tabel])
            if f.default is dataclasses.MISSING and f.default_factory is dataclasses.MISSING
        }
        for baris in json.loads(path.read_text(encoding="utf-8")):
            kunci = set(baris)
            assert wajib <= kunci, f"{nama_berkas}: kurang kunci {wajib - kunci}"
            assert kunci <= semua, f"{nama_berkas}: kunci tidak dikenal {kunci - semua}"


def test_baris_bisa_dibentuk_jadi_dataclass(db):
    for _, tabel in URUTAN_TABEL:
        kolom = [f.name for f in dataclasses.fields(KELAS[tabel])]
        daftar = ", ".join(f'"{k}"' for k in kolom)
        for baris in db.execute(f'SELECT {daftar} FROM "{tabel}"'):
            KELAS[tabel](*baris)


def test_foreign_key_tidak_ada_yang_rusak(db):
    assert db.execute("PRAGMA foreign_key_check").fetchall() == []


def test_monster_ada_15_level_1_hp_100_atk_10(db):
    baris = db.execute("SELECT jenis, hp, mp, atk, level FROM Monster").fetchall()
    assert len(baris) == 15
    assert all(b[1:] == (100, None, 10, 1) for b in baris)


def test_tiap_jenis_monster_ada_3(db):
    hasil = dict(db.execute("SELECT jenis, COUNT(*) FROM Monster GROUP BY jenis"))
    assert hasil == {"minion": 3, "standar": 3, "striker": 3, "tank": 3, "elite": 3}


def test_tujuh_tema_termuat(db):
    hasil = db.execute("SELECT id_tema FROM Tema ORDER BY id_tema").fetchall()
    assert hasil == [
        ("T01",),
        ("T02",),
        ("T03",),
        ("T04",),
        ("T05",),
        ("T06",),
        ("T07",),
    ]


def test_enam_soal_masing_masing_dua_tahap(db):
    assert _hitung(db, "Soal") == 6
    sisa = db.execute(
        "SELECT id_soal, COUNT(*) FROM TahapanSoal GROUP BY id_soal HAVING COUNT(*) != 2"
    ).fetchall()
    assert sisa == []


def test_kunci_jawaban_salah_satu_dari_abcd(db):
    salah = db.execute(
        "SELECT id_soal, no_tahap FROM TahapanSoal WHERE kunci_jawaban NOT IN ('A','B','C','D')"
    ).fetchall()
    assert salah == []


def test_ada_8_event(db):
    assert _hitung(db, "Event") == 8


def test_ruangan_dan_koneksi_mengarah_ke_ruangan_yang_ada(db):
    yatim = db.execute(
        """SELECT k.id_misi, k.no_ruangan_asal, k.no_ruangan_tujuan
           FROM KoneksiRuangan k
           WHERE NOT EXISTS (SELECT 1 FROM Ruangan r WHERE r.id_misi = k.id_misi AND r.no_ruangan = k.no_ruangan_asal)
              OR NOT EXISTS (SELECT 1 FROM Ruangan r WHERE r.id_misi = k.id_misi AND r.no_ruangan = k.no_ruangan_tujuan)"""
    ).fetchall()
    assert yatim == []


def test_muat_seed_dua_kali_ke_db_yang_sama_gagal_bersih():
    koneksi = sqlite3.connect(":memory:")
    koneksi.executescript(SCHEMA.read_text(encoding="utf-8"))
    _muat_seed(koneksi)
    with pytest.raises(sqlite3.IntegrityError):
        _muat_seed(koneksi)
    assert _hitung(koneksi, "Monster") == 15