import dataclasses
import json
import sqlite3
from pathlib import Path

import pytest

from magis.contracts import models
from magis.data.seed_loader import SEED_DEFAULT, URUTAN_TABEL, muat_seed

SCHEMA = Path(__file__).resolve().parents[2] / "magis" / "data" / "schema.sql"

# nama tabel -> dataclass di models.py
KELAS = {tabel: getattr(models, tabel) for _, tabel in URUTAN_TABEL}


@pytest.fixture
def db():
    koneksi = sqlite3.connect(":memory:")
    koneksi.executescript(SCHEMA.read_text(encoding="utf-8"))
    muat_seed(koneksi)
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


def test_enam_tabel_data_player_tidak_di_seed(db):
    for tabel in ("Player", "PlayerMisi", "PlayerItem", "PlayerSkill", "PlayerRuangan", "Battle"):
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


def test_isi_game_hanya_memakai_tema_t02(db):
    # tabel Tema boleh berisi banyak tema, tapi soal fokus ke T02
    assert ("T02",) in db.execute("SELECT id_tema FROM Tema").fetchall()
    for tabel in ("Soal",):
        tema = db.execute(f'SELECT DISTINCT id_tema FROM "{tabel}"').fetchall()
        assert tema == [("T02",)], f"{tabel} memakai tema selain T02: {tema}"


# tingkat 1 = 3 soal kecil, tingkat 2 = 2 soal, tingkat 3 = 1 soal dua langkah (cari x lalu y)
JUMLAH_TAHAP = {1: 3, 2: 2, 3: 2}


def test_jumlah_tahap_soal_sesuai_tingkat(db):
    baris = db.execute(
        """SELECT s.id_soal, s.tingkat_kesulitan, COUNT(t.no_tahap)
           FROM Soal s LEFT JOIN TahapanSoal t ON t.id_soal = s.id_soal GROUP BY s.id_soal"""
    ).fetchall()
    assert baris
    for id_soal, tingkat, jumlah in baris:
        assert jumlah == JUMLAH_TAHAP[tingkat], f"{id_soal}: tingkat {tingkat} harus {JUMLAH_TAHAP[tingkat]} tahap"


def test_kunci_jawaban_salah_satu_dari_abcd(db):
    salah = db.execute(
        "SELECT id_soal, no_tahap FROM TahapanSoal WHERE kunci_jawaban NOT IN ('A','B','C','D')"
    ).fetchall()
    assert salah == []


def test_ada_15_event(db):
    assert _hitung(db, "Event") == 15


def test_ruangan_dan_koneksi_mengarah_ke_ruangan_yang_ada(db):
    yatim = db.execute(
        """SELECT k.id_misi, k.no_ruangan_asal, k.no_ruangan_tujuan
           FROM KoneksiRuangan k
           WHERE NOT EXISTS (SELECT 1 FROM Ruangan r WHERE r.id_misi = k.id_misi AND r.no_ruangan = k.no_ruangan_asal)
              OR NOT EXISTS (SELECT 1 FROM Ruangan r WHERE r.id_misi = k.id_misi AND r.no_ruangan = k.no_ruangan_tujuan)"""
    ).fetchall()
    assert yatim == []


def test_muat_seed_dua_kali_aman_dan_tidak_menggandakan():
    koneksi = sqlite3.connect(":memory:")
    koneksi.executescript(SCHEMA.read_text(encoding="utf-8"))
    assert muat_seed(koneksi) is True
    assert muat_seed(koneksi) is False  # kedua kali dilewati, tidak error
    assert _hitung(koneksi, "Monster") == 15


def test_skill_monster_ada_9_dengan_komposisi(db):
    assert _hitung(db, "SkillMonster") == 9
    # 1 serangan dasar + 3 tanpa MP = 4 skill tanpa mp_cost, sisanya 5 pakai MP
    tanpa_mp = db.execute("SELECT COUNT(*) FROM SkillMonster WHERE mp_cost IS NULL").fetchone()[0]
    assert tanpa_mp == 4
    # skill khusus boss = dipakai boss, tidak dipakai monster biasa, dan pakai MP
    khusus_boss = db.execute(
        """SELECT mp_cost FROM SkillMonster
           WHERE id_skill IN (SELECT id_skill FROM BossSkill)
             AND id_skill NOT IN (SELECT id_skill FROM MonsterSkill)"""
    ).fetchall()
    assert len(khusus_boss) == 2
    assert all(mp is not None for (mp,) in khusus_boss)


def test_setiap_monster_dan_boss_punya_serangan_dasar_tanpa_mp(db):
    monster = db.execute(
        """SELECT m.id_monster FROM Monster m WHERE NOT EXISTS (
             SELECT 1 FROM MonsterSkill ms JOIN SkillMonster s ON s.id_skill = ms.id_skill
             WHERE ms.id_monster = m.id_monster AND s.mp_cost IS NULL)"""
    ).fetchall()
    boss = db.execute(
        """SELECT b.id_boss FROM Boss b WHERE NOT EXISTS (
             SELECT 1 FROM BossSkill bs JOIN SkillMonster s ON s.id_skill = bs.id_skill
             WHERE bs.id_boss = b.id_boss AND s.mp_cost IS NULL)"""
    ).fetchall()
    assert monster == [] and boss == []


def test_ada_5_misi_berantai_dan_misi_pertama_tanpa_prasyarat(db):
    assert _hitung(db, "Misi") == 5
    assert db.execute("SELECT id_misi FROM Misi WHERE id_prasyarat IS NULL").fetchall() == [("M01",)]
    bercabang = db.execute(
        "SELECT id_prasyarat FROM Misi WHERE id_prasyarat IS NOT NULL GROUP BY id_prasyarat HAVING COUNT(*) > 1"
    ).fetchall()
    assert bercabang == []


def test_soal_misi_tutorial_semua_tingkat_1(db):
    salah = db.execute(
        """SELECT e.id_event, s.tingkat_kesulitan FROM Ruangan r
           JOIN Event e ON e.id_event = r.id_event
           JOIN SoalEvent se ON se.id_event = e.id_event JOIN Soal s ON s.id_soal = se.id_soal
           WHERE r.id_misi = 'M01' AND s.tingkat_kesulitan != 1"""
    ).fetchall()
    assert salah == []


def test_event_memakai_soal_berjenis_event(db):
    salah = db.execute(
        "SELECT se.id_event FROM SoalEvent se JOIN Soal s ON s.id_soal = se.id_soal WHERE s.jenis != 'event'"
    ).fetchall()
    assert salah == []


def test_skill_pemain_ada_11_dan_hanya_satu_serangan_dasar(db):
    assert _hitung(db, "SkillPlayer") == 11
    # serangan dasar = tanpa MP dan tanpa prasyarat. Skill lain wajib pakai MP dan punya prasyarat
    kurang = db.execute(
        "SELECT id_skill FROM SkillPlayer WHERE mp_cost IS NULL OR id_prasyarat IS NULL"
    ).fetchall()
    assert len(kurang) == 1
    assert db.execute(
        "SELECT COUNT(*) FROM SkillPlayer WHERE mp_cost IS NULL AND id_prasyarat IS NULL"
    ).fetchone()[0] == 1


def test_ruangan_battle_punya_tema_dan_tingkat_kesulitan(db):
    kosong = db.execute(
        """SELECT r.id_misi, r.no_ruangan
           FROM Ruangan r JOIN Event e ON e.id_event = r.id_event
           WHERE e.type IN ('monster', 'boss')
             AND (r.id_tema IS NULL OR r.tingkat_kesulitan IS NULL)"""
    ).fetchall()
    assert kosong == []


def test_event_challenge_chest_boss_punya_soal_urut_dari_1(db):
    tanpa = db.execute(
        """SELECT e.id_event FROM Event e
           WHERE e.type IN ('challenge', 'chest', 'boss')
             AND NOT EXISTS (SELECT 1 FROM SoalEvent se WHERE se.id_event = e.id_event)"""
    ).fetchall()
    assert tanpa == []
    for id_event, jumlah, terbesar in db.execute(
        'SELECT id_event, COUNT(*), MAX("order") FROM SoalEvent GROUP BY id_event'
    ):
        assert terbesar == jumlah, f"{id_event}: urutan soal harus 1 sampai {jumlah}"


def test_event_monster_dan_flag_tidak_punya_soal(db):
    salah = db.execute(
        """SELECT e.id_event FROM Event e JOIN SoalEvent se ON se.id_event = e.id_event
           WHERE e.type IN ('monster', 'flag')"""
    ).fetchall()
    assert salah == []


def test_spawn_order_monster_urut_dari_1(db):
    for id_event, jumlah, terbesar in db.execute(
        "SELECT id_event, COUNT(*), MAX(spawn_order) FROM MonsterEvent GROUP BY id_event"
    ):
        assert terbesar == jumlah, f"{id_event}: spawn_order harus 1 sampai {jumlah}"


def test_boss_id_event_sama_dengan_boss_action(db):
    beda = db.execute(
        """SELECT b.id_boss FROM Boss b
           LEFT JOIN BossAction ba ON ba.id_boss = b.id_boss
           WHERE ba.id_event IS NULL OR ba.id_event != b.id_event"""
    ).fetchall()
    assert beda == []


def test_boss_punya_maksimal_3_skill(db):
    banyak = db.execute(
        "SELECT id_boss, COUNT(*) FROM BossSkill GROUP BY id_boss HAVING COUNT(*) > 3"
    ).fetchall()
    assert banyak == []