import json
import sqlite3
from pathlib import Path

SEED_DEFAULT = Path(__file__).resolve().parent / "seed"

# Urutannya dari tabel induk ke anak (nama file json, nama tabel)
URUTAN_TABEL = (
    ("tema", "Tema"),
    ("loot", "Loot"),
    ("item", "Item"),
    ("aturan", "Aturan"),
    ("skill_monster", "SkillMonster"),
    ("monster", "Monster"),
    ("skill_player", "SkillPlayer"),
    ("item_loot", "ItemLoot"),
    ("soal", "Soal"),
    ("event", "Event"),
    ("misi", "Misi"),
    ("monster_skill", "MonsterSkill"),
    ("tahapan_soal", "TahapanSoal"),
    ("boss", "Boss"),
    ("ruangan", "Ruangan"),
    ("monster_event", "MonsterEvent"),
    ("aturan_event", "AturanEvent"),
    ("soal_event", "SoalEvent"),
    ("boss_skill", "BossSkill"),
    ("boss_action", "BossAction"),
    ("koneksi_ruangan", "KoneksiRuangan"),
)


def _baca(folder: Path, nama_berkas: str) -> list[dict]:
    path = Path(folder) / f"{nama_berkas}.json"
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def _sisip(db: sqlite3.Connection, tabel: str, baris: list[dict]) -> None:
    for data in baris:
        # nama kolom diberi tanda kutip karena "order" kata terlarang SQL
        kolom = ", ".join(f'"{k}"' for k in data)
        tanda = ", ".join(f":{k}" for k in data)
        db.execute(f'INSERT INTO "{tabel}" ({kolom}) VALUES ({tanda})', data)


def _sudah_terisi(db: sqlite3.Connection) -> bool:
    return db.execute('SELECT 1 FROM "Tema" LIMIT 1').fetchone() is not None


def muat_seed(db: sqlite3.Connection, folder: Path = SEED_DEFAULT) -> bool:
    if _sudah_terisi(db):
        return False
    with db:
        for nama_berkas, tabel in URUTAN_TABEL:
            _sisip(db, tabel, _baca(folder, nama_berkas))
        rusak = db.execute("PRAGMA foreign_key_check").fetchall()
        if rusak:  # diperiksa dulu sebelum commit, jadi seed yang rusak tidak tersimpan
            raise sqlite3.IntegrityError(f"foreign key rusak: {rusak[:5]}")
    return True


if __name__ == "__main__":
    # Tes cepat: DB sqlite di memori + schema.sql + muat_seed
    koneksi = sqlite3.connect(":memory:")
    koneksi.executescript((Path(__file__).parent / "schema.sql").read_text(encoding="utf-8"))
    muat_seed(koneksi)
    print("SEED OK")