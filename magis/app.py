import sqlite3
from pathlib import Path

from magis.contracts.errors import DataTidakDitemukan
from magis.engine.sesi import SesiGame
from magis.ui.menu import jalankan_menu

BASE_PACKAGE_DIR = Path(__file__).resolve().parent
DEFAULT_DB_PATH = BASE_PACKAGE_DIR / "save" / "magis.db"
SCHEMA_PATH = BASE_PACKAGE_DIR / "data" / "schema.sql"


def buka_koneksi(db_path=DEFAULT_DB_PATH):
    # Membuat folder save/ secara otomatis jika belum ada (kecuali mode :memory:)
    path = Path(db_path)
    if str(db_path) != ":memory:":
        path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(path)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def siapkan_database(conn):
    # Menjalankan schema.sql agar tabel MVP selaras dengan skema proyek
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    conn.executescript(schema_sql)

    # Menyisipkan referensi minimal agar foreign key PlayerSkill, PlayerMisi, PlayerRuangan valid
    with conn:
        conn.execute(
            "INSERT OR IGNORE INTO Tema (id_tema, name) VALUES (?, ?)",
            ("T02", "Sistem Persamaan Linear"),
        )
        conn.execute(
            """
            INSERT OR IGNORE INTO Event (id_event, name, prolog, epilog, type, id_loot)
            VALUES (?, ?, ?, ?, ?, NULL)
            """,
            ("E01", "Gerbang Awal", "Petualangan dimulai.", "Langkah pertama selesai.", "flag"),
        )
        conn.execute(
            """
            INSERT OR IGNORE INTO Misi (id_misi, name, description, type, id_tema, id_loot)
            VALUES (?, ?, ?, ?, ?, NULL)
            """,
            ("M01", "Hutan Persamaan", "Misi awal petualangan MAGIS.", "eksplorasi", "T02"),
        )
        conn.execute(
            """
            INSERT OR IGNORE INTO Ruangan (id_misi, no_ruangan, name, id_event, lapisan)
            VALUES (?, ?, ?, ?, ?)
            """,
            ("M01", 1, "Gerbang Hutan", "E01", 1),
        )
        conn.execute(
            """
            INSERT OR IGNORE INTO SkillPlayer (
                id_skill, id_tema, name, damage, price, description
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            ("SP01", "T02", "Tebasan Substitusi", 25, 0, "Skill awal pemain."),
        )


class PlayerRepositorySqlite:
    """Repository SQLite untuk tabel MVP: Player, PlayerSkill, PlayerMisi, PlayerRuangan."""

    def __init__(self, db):
        self._db = db
        self._db.execute("PRAGMA foreign_keys = ON;")

    def _rakit_player(self, baris):
        id_player = baris[0]

        # Mengambil daftar skill milik player dari tabel PlayerSkill
        skill_rows = self._db.execute(
            "SELECT id_skill FROM PlayerSkill WHERE id_player = ? ORDER BY id_skill",
            (id_player,),
        ).fetchall()
        skills = [row[0] for row in skill_rows]

        # Mengambil posisi misi aktif player dari tabel PlayerMisi
        misi_row = self._db.execute(
            """
            SELECT id_misi, status
            FROM PlayerMisi
            WHERE id_player = ?
            ORDER BY rowid DESC LIMIT 1
            """,
            (id_player,),
        ).fetchone()
        misi = None
        if misi_row is not None:
            misi = {"id_misi": misi_row[0], "status": misi_row[1]}

        # Mengambil posisi ruangan terakhir player dari tabel PlayerRuangan
        ruangan_row = self._db.execute(
            """
            SELECT id_misi, no_ruangan, status
            FROM PlayerRuangan
            WHERE id_player = ?
            ORDER BY rowid DESC LIMIT 1
            """,
            (id_player,),
        ).fetchone()
        ruangan = None
        if ruangan_row is not None:
            ruangan = {
                "id_misi": ruangan_row[0],
                "no_ruangan": ruangan_row[1],
                "status": ruangan_row[2],
            }

        return {
            "id_player": baris[0],
            "name": baris[1],
            "level": baris[2],
            "gold": baris[3],
            "exp": baris[4],
            "hp": baris[5],
            "mp": baris[6],
            "atk": baris[7],
            "skills": skills,
            "misi": misi,
            "ruangan": ruangan,
        }

    def pemain_tersimpan(self):
        # Mengembalikan dict player tersimpan terbaru, atau None jika database masih kosong
        baris = self._db.execute(
            """
            SELECT id_player, name, level, gold, exp, hp, mp, atk
            FROM Player
            ORDER BY rowid DESC LIMIT 1
            """
        ).fetchone()
        if baris is None:
            return None
        return self._rakit_player(baris)

    def cari_nama(self, nama):
        baris = self._db.execute(
            """
            SELECT id_player, name, level, gold, exp, hp, mp, atk
            FROM Player
            WHERE name = ?
            """,
            (nama,),
        ).fetchone()
        if baris is None:
            return None
        return self._rakit_player(baris)

    def ambil(self, id_player):
        baris = self._db.execute(
            """
            SELECT id_player, name, level, gold, exp, hp, mp, atk
            FROM Player
            WHERE id_player = ?
            """,
            (id_player,),
        ).fetchone()
        if baris is None:
            raise DataTidakDitemukan(f"Player dengan id '{id_player}' tidak ditemukan.")
        return self._rakit_player(baris)

    def buat(self, player):
        with self._db:
            self._db.execute(
                """
                INSERT INTO Player (id_player, name, level, gold, exp, hp, mp, atk)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    player["id_player"],
                    player["name"],
                    player["level"],
                    player["gold"],
                    player["exp"],
                    player["hp"],
                    player["mp"],
                    player["atk"],
                ),
            )
            self._simpan_relasi_player(player)
        return player

    def simpan(self, player):
        with self._db:
            cursor = self._db.execute(
                """
                UPDATE Player
                SET name = ?, level = ?, gold = ?, exp = ?, hp = ?, mp = ?, atk = ?
                WHERE id_player = ?
                """,
                (
                    player["name"],
                    player["level"],
                    player["gold"],
                    player["exp"],
                    player["hp"],
                    player["mp"],
                    player["atk"],
                    player["id_player"],
                ),
            )
            if cursor.rowcount == 0:
                raise DataTidakDitemukan(
                    f"Player dengan id '{player['id_player']}' tidak ditemukan."
                )

            self._simpan_relasi_player(player)

    def _simpan_relasi_player(self, player):
        id_player = player["id_player"]

        # Menyinkronkan skill player di tabel PlayerSkill
        self._db.execute("DELETE FROM PlayerSkill WHERE id_player = ?", (id_player,))
        for id_skill in player.get("skills", []):
            self._db.execute(
                "INSERT INTO PlayerSkill (id_player, id_skill) VALUES (?, ?)",
                (id_player, id_skill),
            )

        # Menyinkronkan posisi misi di tabel PlayerMisi
        self._db.execute("DELETE FROM PlayerMisi WHERE id_player = ?", (id_player,))
        misi = player.get("misi")
        if misi is not None:
            self._db.execute(
                "INSERT INTO PlayerMisi (id_player, id_misi, status) VALUES (?, ?, ?)",
                (id_player, misi["id_misi"], misi["status"]),
            )

        # Menyinkronkan posisi ruangan di tabel PlayerRuangan
        self._db.execute("DELETE FROM PlayerRuangan WHERE id_player = ?", (id_player,))
        ruangan = player.get("ruangan")
        if ruangan is not None:
            self._db.execute(
                """
                INSERT INTO PlayerRuangan (id_player, id_misi, status, no_ruangan)
                VALUES (?, ?, ?, ?)
                """,
                (id_player, ruangan["id_misi"], ruangan["status"], ruangan["no_ruangan"]),
            )

    def hapus(self, id_player):
        with self._db:
            self._db.execute("DELETE FROM Player WHERE id_player = ?", (id_player,))

    def hapus_semua(self):
        with self._db:
            self._db.execute("DELETE FROM Player")


def jalankan(db_path=DEFAULT_DB_PATH):
    conn = buka_koneksi(db_path)
    try:
        siapkan_database(conn)
        repo = PlayerRepositorySqlite(conn)
        sesi = SesiGame(repo)
        jalankan_menu(sesi)
    finally:
        # Memastikan koneksi SQLite selalu tertutup saat keluar atau terjadi error
        conn.close()


if __name__ == "__main__":
    jalankan()
