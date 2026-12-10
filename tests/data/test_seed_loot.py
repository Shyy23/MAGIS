"""Tes konsistensi seed Loot terhadap Panduan Loot (khusus stage 1, tema T02)."""
import sqlite3
from pathlib import Path

import pytest

from magis.data.seed_loader import _muat_seed

SCHEMA = Path(__file__).resolve().parents[2] / "magis" / "data" / "schema.sql"

# pengali jenis monster, dikali 10 supaya hitungannya bilangan bulat
PENGALI_X10 = {"minion": 6, "standar": 10, "striker": 10, "tank": 12, "elite": 25}


def _bulat_naik(x10):
    """x10 = nilai dikali 10. 0,5 ke atas dibulatkan naik."""
    return (x10 + 5) // 10


def exp_dari_monster(db, id_event):
    total_x10 = 0
    for jenis, level, jumlah in db.execute(
        """SELECT m.jenis, m.level, me.amount
           FROM MonsterEvent me JOIN Monster m ON m.id_monster = me.id_monster
           WHERE me.id_event = ?""",
        (id_event,),
    ):
        total_x10 += (8 + 4 * level) * PENGALI_X10[jenis] * jumlah
    return _bulat_naik(total_x10)


def peluang_menurut_rasio(exp_total):
    """Batas stage 1 dari Panduan Loot bagian 5 (pembagi 16)."""
    if exp_total < 12:
        return 0.15
    if exp_total <= 24:
        return 0.25
    return 0.35


@pytest.fixture
def db():
    koneksi = sqlite3.connect(":memory:")
    koneksi.executescript(SCHEMA.read_text(encoding="utf-8"))
    _muat_seed(koneksi)
    yield koneksi
    koneksi.close()


def _loot_event(db, tipe):
    """Daftar (id_event, id_loot, gold_min, gold_max, exp, chance) untuk satu tipe event."""
    return db.execute(
        """SELECT e.id_event, e.id_loot, l.gold_min, l.gold_max, l.exp, l.chance_drop
           FROM Event e LEFT JOIN Loot l ON l.id_loot = e.id_loot
           WHERE e.type = ?""",
        (tipe,),
    ).fetchall()


def _punya_elite(db, id_event):
    return db.execute(
        """SELECT COUNT(*) FROM MonsterEvent me JOIN Monster m ON m.id_monster = me.id_monster
           WHERE me.id_event = ? AND m.jenis = 'elite'""",
        (id_event,),
    ).fetchone()[0] > 0


def test_event_eksplorasi_chest_battle_boss_punya_loot(db):
    kosong = db.execute(
        "SELECT id_event FROM Event WHERE type IN ('eksplorasi','chest','battle','boss') AND id_loot IS NULL"
    ).fetchall()
    assert kosong == []


def test_event_flag_tanpa_loot(db):
    ada = db.execute("SELECT id_event FROM Event WHERE type = 'flag' AND id_loot IS NOT NULL").fetchall()
    assert ada == []


def test_loot_eksplorasi_stage1(db):
    for id_event, _, gmin, gmax, exp, chance in _loot_event(db, "eksplorasi"):
        assert (exp, gmin, gmax, chance) == (10, 4, 6, 0.1), id_event


def test_loot_chest_stage1(db):
    for id_event, _, gmin, gmax, exp, chance in _loot_event(db, "chest"):
        assert (exp, gmin, gmax, chance) == (20, 8, 12, 1.0), id_event


def test_loot_bonus_misi_stage1(db):
    baris = db.execute(
        """SELECT m.id_misi, l.exp, l.gold_min, l.gold_max, l.chance_drop
           FROM Misi m JOIN Loot l ON l.id_loot = m.id_loot WHERE m.type = 'eksplorasi'"""
    ).fetchall()
    assert baris, "belum ada misi eksplorasi yang punya loot bonus"
    for id_misi, exp, gmin, gmax, chance in baris:
        assert (exp, gmin, gmax) == (40, 16, 24), id_misi
        assert chance in (None, 0.0), id_misi


def test_exp_loot_battle_sama_dengan_jumlah_exp_monster(db):
    for id_event, _, _, _, exp, _ in _loot_event(db, "battle"):
        assert exp == exp_dari_monster(db, id_event), id_event


def test_peluang_item_battle_biasa_menurut_rasio_exp(db):
    for id_event, _, _, _, exp, chance in _loot_event(db, "battle"):
        if _punya_elite(db, id_event):
            continue
        assert round(chance, 2) == peluang_menurut_rasio(exp), id_event


def test_elit_tunggal_dan_peluang_100(db):
    for id_event, _, _, _, _, chance in _loot_event(db, "battle"):
        if not _punya_elite(db, id_event):
            continue
        baris = db.execute("SELECT amount FROM MonsterEvent WHERE id_event = ?", (id_event,)).fetchall()
        assert baris == [(1,)], f"{id_event}: Elit harus tunggal tanpa pendamping"
        assert chance == 1.0, id_event


def test_boss_peluang_100_dan_tepat_satu_item(db):
    for id_event, id_loot, _, _, _, chance in _loot_event(db, "boss"):
        assert chance == 1.0, id_event
        jumlah = db.execute("SELECT COUNT(*) FROM ItemLoot WHERE id_loot = ?", (id_loot,)).fetchone()[0]
        assert jumlah == 1, id_event


def test_gold_dihitung_dari_exp(db):
    for id_loot, exp, gmin, gmax in db.execute("SELECT id_loot, exp, gold_min, gold_max FROM Loot"):
        assert gmin == _bulat_naik(4 * exp), id_loot
        assert gmax == _bulat_naik(6 * exp), id_loot


def test_loot_dengan_peluang_wajib_punya_item(db):
    salah = db.execute(
        """SELECT l.id_loot FROM Loot l
           WHERE l.chance_drop > 0
             AND NOT EXISTS (SELECT 1 FROM ItemLoot il WHERE il.id_loot = l.id_loot)"""
    ).fetchall()
    assert salah == []


def test_lapisan_chest_elit_flag_hanya_satu_ruangan(db):
    baris = db.execute(
        """SELECT r.id_misi, r.lapisan, e.id_event, e.type
           FROM Ruangan r JOIN Event e ON e.id_event = r.id_event"""
    ).fetchall()
    for id_misi, lapisan, id_event, tipe in baris:
        khusus = tipe in ("chest", "flag") or (tipe == "battle" and _punya_elite(db, id_event))
        if not khusus:
            continue
        isi = db.execute(
            "SELECT COUNT(*) FROM Ruangan WHERE id_misi = ? AND lapisan = ?", (id_misi, lapisan)
        ).fetchone()[0]
        assert isi == 1, f"{id_misi} lapisan {lapisan} ({tipe}) harus satu ruangan"