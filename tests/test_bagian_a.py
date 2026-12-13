import sqlite3
import unittest
from pathlib import Path

from magis.contracts.models import Battle
from magis.data.repositories import (
    BattleRepositorySqlite,
    EventRepositorySqlite,
    KatalogRepositorySqlite,
    MisiRepositorySqlite,
    PlayerRepositorySqlite,
)
from magis.data.seed_loader import muat_seed

SCHEMA_PATH = Path(__file__).resolve().parents[1] / "magis" / "data" / "schema.sql"


class TestBagianA(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.db.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        muat_seed(self.db)
        self.katalog = KatalogRepositorySqlite(self.db)
        self.player_repo = PlayerRepositorySqlite(self.db, self.katalog)
        self.misi_repo = MisiRepositorySqlite(self.db, self.player_repo)
        self.event_repo = EventRepositorySqlite(self.db)
        self.battle_repo = BattleRepositorySqlite(self.db, self.player_repo, self.event_repo)

    def tearDown(self):
        self.db.close()

    def test_daftar_soal_battle_tidak_kosong(self):
        soal = self.katalog.daftar_soal_battle("T02", 3)
        self.assertTrue(len(soal) > 0)
        self.assertTrue(all(s.jenis == "battle" for s in soal))

    def test_ruangan_membaca_tema_dan_tingkat_kesulitan(self):
        ruangan_non_battle = self.misi_repo.ambil_ruangan_awal("M01")
        self.assertIsNone(ruangan_non_battle.id_tema)
        self.assertIsNone(ruangan_non_battle.tingkat_kesulitan)

        ruangan_battle = self.misi_repo.ambil_ruangan("M01", 2)
        self.assertEqual(ruangan_battle.id_tema, "T02")
        self.assertEqual(ruangan_battle.tingkat_kesulitan, 1)

    def test_skill_player_tanpa_tema_dan_tingkat_kesulitan(self):
        skill = self.katalog.ambil_skill_player("SP01")
        self.assertFalse(hasattr(skill, "id_tema"))
        self.assertFalse(hasattr(skill, "tingkat_kesulitan"))

    def test_battle_status_dan_turn_seragam(self):
        player = self.player_repo.buat_player("Tester", ["SP01"])
        for idx, status in enumerate(("victory", "lose", "fleed"), start=1):
            self.battle_repo.catat_battle(
                Battle(
                    id_battle=f"BT{idx}",
                    id_player=player.id_player,
                    id_event="E03",
                    turn=idx + 1,
                    status=status,
                )
            )

        rows = self.db.execute(
            "SELECT id_battle, turn, status FROM Battle ORDER BY id_battle"
        ).fetchall()
        self.assertEqual(rows, [("BT1", 2, "victory"), ("BT2", 3, "lose"), ("BT3", 4, "fleed")])

        for invalid in ("ongoing", "fled"):
            with self.assertRaises(sqlite3.IntegrityError):
                self.battle_repo.catat_battle(
                    Battle(
                        id_battle="BT_BAD",
                        id_player=player.id_player,
                        id_event="E03",
                        turn=1,
                        status=invalid,
                    )
                )
