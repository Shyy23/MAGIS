import json
import sqlite3
from pathlib import Path

SEED_DEFAULT = Path(__file__).resolve().parent / "seed"

URUTAN_TABEL = (
    ("tema", "Tema"),
    ("loot", "Loot"),
    ("item", "Item"),
    ("monster", "Monster"),
    ("boss", "Boss"),
    ("aturan", "Aturan"),
    ("misi", "Misi"),
    ("soal", "Soal"),
    ("skill_player", "SkillPlayer"),
    ("skill_monster", "SkillMonster"),
    ("item_loot", "ItemLoot"),
    ("tahapan_soal", "TahapanSoal"),
    ("monster_skill", "MonsterSkill"),
    ("boss_skill", "BossSkill"),
    ("event", "Event"),
    ("monster_event", "MonsterEvent"),
    ("boss_event", "BossEvent"),
    ("aturan_event", "AturanEvent"),
    ("ruangan", "Ruangan"),
    ("koneksi_ruangan", "KoneksiRuangan"),
)


def _baca(folder: Path, nama_berkas: str) -> list[dict]:
    path = Path(folder) / f"{nama_berkas}.json"
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def _sisip(db: sqlite3.Connection, tabel: str, baris: list[dict]) -> None:
    for data in baris:
        kolom = ", ".join(f'"{k}"' for k in data)
        tanda = ", ".join(f":{k}" for k in data)
        db.execute(f'INSERT INTO "{tabel}" ({kolom}) VALUES ({tanda})', data)


def _muat_seed(db: sqlite3.Connection, folder: Path = SEED_DEFAULT) -> None:
    with db:
        for nama_berkas, tabel in URUTAN_TABEL:
            _sisip(db, tabel, _baca(folder, nama_berkas))


if __name__ == "__main__":
    koneksi = sqlite3.connect(":memory:")
    koneksi.executescript((Path(__file__).parent / "schema.sql").read_text(encoding="utf-8"))
    _muat_seed(koneksi)
    print("SEED OK")