from magis.contracts.errors import DataTidakDitemukan
from magis.data.fake.repositories import MisiRepositoryPalsu
from magis.data.init_db import get_connection, init_db
from magis.data.repositories.player import PlayerRepositorySqlite
from magis.data.repositories.katalog import KatalogRepositorySqlite


def _uji_misi_palsu() -> None:
    repo = MisiRepositoryPalsu()
    for misi in repo.daftar():
        print(f"[{misi.id_misi}] {misi.name} ({misi.type})")

    ambil_misi = repo.ambil("M01")
    print(f"[{ambil_misi.id_misi}] {ambil_misi.name} ({ambil_misi.type})")


def _uji_player_sqlite() -> None:
    print("\n===== TEST PLAYER REPOSITORY (SQLite :memory:) =====")
    conn = get_connection(":memory:")
    try:
        init_db(conn)
        with conn:
            conn.execute("INSERT INTO Tema (id_tema, name) VALUES (?, ?)", ("T01", "Aljabar"))
            conn.execute(
                """
                INSERT INTO Item (id_item, name, effect_value, effect_type, target, description)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                ("I01", "Apel Hutan", 20, "hp", "self", "Memulihkan 20 HP."),
            )
            conn.execute(
                """
                INSERT INTO SkillPlayer (id_skill, id_tema, name, damage, price, description)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                ("SKP01", "T01", "Tebas Variabel", 25, 50, "Serangan dasar aljabar."),
            )

        repo = PlayerRepositorySqlite(conn)

        print("1. pemain_tesimpan (awal):", repo.pemain_tesimpan())

        player = repo.buat("Daffa")
        print("2. buat('Daffa'):", player)
        print("3. pemain_tesimpan (setelah buat):", repo.pemain_tesimpan())

        player.gold += 150
        player.level = 2
        player.exp = 40
        repo.simpan(player)
        hasil_ambil = repo.ambil(player.id_player)
        print("4. ambil setelah simpan:", hasil_ambil)

        repo.tambah_item(player.id_player, "I01")
        repo.tambah_item(player.id_player, "I01")
        print("5. inventori setelah tambah 2x I01:", repo.inventori(player.id_player))

        repo.kurangi_item(player.id_player, "I01")
        print("6. inventori setelah kurangi 1x I01:", repo.inventori(player.id_player))

        with conn:
            conn.execute(
                "INSERT INTO PlayerSkill (id_player, id_skill) VALUES (?, ?)",
                (player.id_player, "SKP01"),
            )
        print("7. id_skill_dimiliki:", repo.id_skill_dimiliki(player.id_player))

        try:
            repo.ambil("TIDAK_ADA")
        except DataTidakDitemukan as err:
            print("8. error id tidak ada (sesuai ekspektasi):", err)
    finally:
        conn.close()


def _uji_katalog_sqlite() -> None:
    print("\n===== TEST KATALOG REPOSITORY (SQLite :memory:) =====")
    conn = get_connection(":memory:")
    try:
        init_db(conn)
        with conn:
            conn.execute(
                "INSERT INTO Tema (id_tema, name) VALUES (?, ?)",
                ("T01", "Aljabar"),
            )
            conn.execute(
                """
                INSERT INTO Item (id_item, name, effect_value, effect_type, target, description)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                ("I01", "Apel Hutan", 20, "hp", "self", "Memulihkan 20 HP."),
            )
            conn.execute(
                """
                INSERT INTO Monster (id_monster, name, jenis, hp, mp, atk, level)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                ("MON01", "Slime Variabel", "normal", 50, 10, 8, 1),
            )
            conn.execute(
                """
                INSERT INTO Boss (id_boss, name, hp, mp, atk, level)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                ("B01", "Raja Polinomial", 300, 100, 25, 5),
            )

        repo = KatalogRepositorySqlite(conn)

        print("1. tema('T01'):", repo.tema("T01"))
        print("2. item('I01'):", repo.item("I01"))
        print("3. monster('MON01'):", repo.monster("MON01"))
        print("4. boss('B01'):", repo.boss("B01"))

        # Uji error saat ID tidak ditemukan
        for nama_uji, aksi in [
            ("tema", lambda: repo.tema("TIDAK_ADA")),
            ("item", lambda: repo.item("TIDAK_ADA")),
            ("monster", lambda: repo.monster("TIDAK_ADA")),
            ("boss", lambda: repo.boss("TIDAK_ADA")),
        ]:
            try:
                aksi()
            except DataTidakDitemukan as err:
                print(f"5. error {nama_uji} tidak ada (sesuai ekspektasi):", err)
    finally:
        conn.close()


def jalankan() -> None:
    print("===== MAGIS =====")
    _uji_misi_palsu()
    _uji_player_sqlite()
    _uji_katalog_sqlite()
