import sqlite3

from magis.contracts.errors import (
    DataTidakDitemukan,
    GoldKurang,
    ItemKurang,
    MagisError,
    SaveSudahAda,
    SkillSudahTerbuka,
    ValidasiNamaError,
)
from magis.contracts.repositories import (
    BattleRepository,
    EventRepository,
    KatalogRepository,
    MisiRepository,
    PlayerRepository,
)
from magis.data.repositories import (
    BattleRepositorySqlite,
    EventRepositorySqlite,
    KatalogRepositorySqlite,
    MisiRepositorySqlite,
    PlayerRepositorySqlite,
)


def test_galat_kontrak_turunan_magis_error():
    for err_cls in (
        DataTidakDitemukan,
        ItemKurang,
        GoldKurang,
        SkillSudahTerbuka,
        ValidasiNamaError,
        SaveSudahAda,
    ):
        assert issubclass(err_cls, MagisError)


def test_semua_repository_sqlite_memenuhi_protocol():
    conn = sqlite3.connect(":memory:")
    try:
        katalog = KatalogRepositorySqlite(conn)
        player = PlayerRepositorySqlite(conn, katalog)
        misi = MisiRepositorySqlite(conn, player)
        event = EventRepositorySqlite(conn)
        battle = BattleRepositorySqlite(conn, player, event)

        assert isinstance(katalog, KatalogRepository)
        assert isinstance(player, PlayerRepository)
        assert isinstance(misi, MisiRepository)
        assert isinstance(event, EventRepository)
        assert isinstance(battle, BattleRepository)
    finally:
        conn.close()
