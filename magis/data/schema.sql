PRAGMA foreign_keys = ON;

-- =============== Tingkat 0 ======================

CREATE TABLE IF NOT EXISTS Tema (
    id_tema TEXT PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS Loot (
    id_loot TEXT PRIMARY KEY,
    gold_min INTEGER NOT NULL DEFAULT 0 CHECK (gold_min >= 0),
    gold_max INTEGER NOT NULL DEFAULT 0 CHECK (gold_max >= gold_min),
    exp INTEGER NOT NULL DEFAULT 0 CHECK (exp >= 0),
    chance_drop REAL NULL CHECK (chance_drop IS NULL OR (chance_drop >= 0.0 AND chance_drop <= 1.0)) -- [DITAMBAHKAN]
);

CREATE TABLE IF NOT EXISTS Player (
    id_player TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    level INTEGER NOT NULL DEFAULT 1 CHECK (level >= 1),
    gold INTEGER NOT NULL DEFAULT 0 CHECK (gold >= 0),
    exp INTEGER NOT NULL DEFAULT 0 CHECK (exp >= 0),
    hp INTEGER NOT NULL DEFAULT 100 CHECK (hp >= 0),
    mp INTEGER NOT NULL DEFAULT 100 CHECK (mp >= 0),
    atk INTEGER NOT NULL DEFAULT 10 CHECK (atk >= 0),
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS Item (
    id_item TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    effect_value INTEGER NOT NULL,
    effect_type TEXT NOT NULL CHECK (effect_type IN ('hp', 'mp', 'atk')),
    target TEXT NOT NULL CHECK (target IN ('self', 'enemy')),
    description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS Monster (
    id_monster TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    jenis TEXT NOT NULL DEFAULT 'standar' CHECK (jenis IN ('minion', 'standar', 'striker', 'tank', 'elite')), -- [DITAMBAHKAN]
    hp INTEGER NOT NULL DEFAULT 100 CHECK (hp >= 0),
    mp INTEGER NULL CHECK (mp IS NULL OR mp >= 0),
    atk INTEGER NOT NULL DEFAULT 10 CHECK (atk >= 0),
    level INTEGER NOT NULL DEFAULT 1 CHECK (level >= 1)
);

CREATE TABLE IF NOT EXISTS Boss (
    id_boss TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    hp INTEGER NOT NULL DEFAULT 100 CHECK (hp >= 0),
    mp INTEGER NULL CHECK (mp IS NULL OR mp >= 0),
    atk INTEGER NOT NULL DEFAULT 10 CHECK (atk >= 0),
    level INTEGER NOT NULL DEFAULT 1 CHECK (level >= 1)
);

CREATE TABLE IF NOT EXISTS Aturan (
    id_aturan TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    value INTEGER NOT NULL DEFAULT 0 CHECK (value >= 0)
);

-- ============= Tingkat 1 ===========

CREATE TABLE IF NOT EXISTS Misi (
    id_misi TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT NOT NULL,
    type TEXT NOT NULL CHECK (type IN ('eksplorasi', 'boss')),
    id_tema TEXT NOT NULL,
    id_loot TEXT NULL,
    id_prasyarat TEXT NULL,

    FOREIGN KEY (id_tema) REFERENCES Tema(id_tema)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    FOREIGN KEY (id_loot) REFERENCES Loot(id_loot)
        ON UPDATE CASCADE
        ON DELETE SET NULL,
    FOREIGN KEY (id_prasyarat) REFERENCES Misi(id_misi)
        ON UPDATE CASCADE
        ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS Soal (
    id_soal TEXT PRIMARY KEY,
    id_tema TEXT NOT NULL,
    penjelasan_lengkap TEXT NOT NULL, -- [DIUBAH] null -> NOT NULL agar sinkron dengan str di models.py
    ekspresi_soal TEXT NOT NULL,
    jenis TEXT NOT NULL CHECK (jenis IN ('event', 'skill')),
    tingkat_kesulitan INTEGER NOT NULL DEFAULT 1 CHECK (tingkat_kesulitan BETWEEN 1 AND 3), -- [DITAMBAHKAN]

    FOREIGN KEY (id_tema) REFERENCES Tema(id_tema)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS SkillPlayer (
    id_skill TEXT PRIMARY KEY,
    id_tema TEXT NOT NULL,
    name TEXT NOT NULL UNIQUE,
    damage INTEGER NOT NULL DEFAULT 0 CHECK (damage >= 0),
    price INTEGER NOT NULL DEFAULT 0 CHECK (price >= 0),
    description TEXT NOT NULL,
    level_min INTEGER NOT NULL DEFAULT 1 CHECK (level_min >= 1), -- [DITAMBAHKAN]
    tingkat_kesulitan INTEGER NOT NULL DEFAULT 1 CHECK (tingkat_kesulitan BETWEEN 1 AND 3), -- [DITAMBAHKAN]
    mp_cost INTEGER NULL CHECK (mp_cost IS NULL OR mp_cost >= 0),
    id_prasyarat TEXT NULL,

    FOREIGN KEY (id_tema) REFERENCES Tema(id_tema)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    FOREIGN KEY (id_prasyarat) REFERENCES SkillPlayer(id_skill)
        ON UPDATE CASCADE
        ON DELETE SET NULL,
    CHECK (id_prasyarat IS NULL OR id_prasyarat != id_skill)
);

CREATE TABLE IF NOT EXISTS SkillMonster (
    id_skill TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    damage INTEGER NOT NULL DEFAULT 0 CHECK (damage >= 0),
    mp_cost INTEGER NULL CHECK (mp_cost IS NULL OR mp_cost >= 0),
    description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS ItemLoot (
    id_loot TEXT NOT NULL,
    id_item TEXT NOT NULL,
    bobot REAL NOT NULL DEFAULT 1.0 CHECK (bobot > 0.0), -- [DIUBAH] menggantikan 'chance'

    PRIMARY KEY (id_loot, id_item),
    FOREIGN KEY (id_loot) REFERENCES Loot(id_loot)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    FOREIGN KEY (id_item) REFERENCES Item(id_item)
        ON UPDATE CASCADE
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS PlayerItem (
    id_player TEXT NOT NULL,
    id_item TEXT NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 1 CHECK (quantity > 0),

    PRIMARY KEY (id_player, id_item),
    FOREIGN KEY (id_player) REFERENCES Player(id_player)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    FOREIGN KEY (id_item) REFERENCES Item(id_item)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

-- ============ Tingkat 2 ===========

CREATE TABLE IF NOT EXISTS TahapanSoal (
    id_soal TEXT NOT NULL,
    no_tahap INTEGER NOT NULL CHECK (no_tahap >= 1),
    perintah TEXT NOT NULL,
    opsi_a TEXT NOT NULL,
    opsi_b TEXT NOT NULL,
    opsi_c TEXT NOT NULL,
    opsi_d TEXT NOT NULL,
    kunci_jawaban TEXT NOT NULL, -- [DIUBAH] hapus CHECK IN ('A','B','C','D') agar cocok dengan str di models.py

    PRIMARY KEY (id_soal, no_tahap),
    FOREIGN KEY (id_soal) REFERENCES Soal(id_soal)
        ON UPDATE CASCADE
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS PlayerMisi (
    id_player TEXT NOT NULL,
    id_misi TEXT NOT NULL,
    condition TEXT NOT NULL DEFAULT 'ongoing' CHECK (condition IN ('ongoing', 'selesai', 'gagal')),
    waktu_mulai TEXT NOT NULL DEFAULT (datetime('now')),
    waktu_selesai TEXT NULL,

    PRIMARY KEY (id_player, id_misi),
    FOREIGN KEY (id_player) REFERENCES Player(id_player)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    FOREIGN KEY (id_misi) REFERENCES Misi(id_misi)
        ON UPDATE CASCADE
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS PlayerSkill (
    id_player TEXT NOT NULL,
    id_skill TEXT NOT NULL,

    PRIMARY KEY (id_player, id_skill),
    FOREIGN KEY (id_player) REFERENCES Player(id_player)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    FOREIGN KEY (id_skill) REFERENCES SkillPlayer(id_skill)
        ON UPDATE CASCADE
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS MonsterSkill (
    id_monster TEXT NOT NULL,
    id_skill TEXT NOT NULL,

    PRIMARY KEY (id_monster, id_skill),
    FOREIGN KEY (id_monster) REFERENCES Monster(id_monster)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    FOREIGN KEY (id_skill) REFERENCES SkillMonster(id_skill)
        ON UPDATE CASCADE
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS BossSkill (
    id_boss TEXT NOT NULL,
    id_skill TEXT NOT NULL,

    PRIMARY KEY (id_boss, id_skill),
    FOREIGN KEY (id_boss) REFERENCES Boss(id_boss)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    FOREIGN KEY (id_skill) REFERENCES SkillMonster(id_skill)
        ON UPDATE CASCADE
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Event (
    id_event TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    prolog TEXT NOT NULL,
    epilog TEXT NOT NULL,
    type TEXT NOT NULL CHECK (type IN ('eksplorasi', 'chest', 'battle', 'boss', 'flag')),
    id_loot TEXT NULL,
    id_soal TEXT NULL,

    FOREIGN KEY (id_loot) REFERENCES Loot(id_loot)
        ON UPDATE CASCADE
        ON DELETE SET NULL,
    FOREIGN KEY (id_soal) REFERENCES Soal(id_soal)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,

    CHECK (
        (type IN ('eksplorasi', 'chest', 'boss') AND id_soal IS NOT NULL)
        OR
        (type IN ('battle', 'flag') AND id_soal IS NULL)
    )
);

-- ============ Tingkat 3 ===========

CREATE TABLE IF NOT EXISTS MonsterEvent (
    id_event TEXT NOT NULL,
    id_monster TEXT NOT NULL,
    amount INTEGER NOT NULL DEFAULT 1 CHECK (amount >= 1),

    PRIMARY KEY (id_event, id_monster),
    FOREIGN KEY (id_event) REFERENCES Event(id_event)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    FOREIGN KEY (id_monster) REFERENCES Monster(id_monster)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS BossEvent (
    id_event TEXT NOT NULL,
    id_boss TEXT NOT NULL,
    "order" INTEGER NOT NULL CHECK ("order" >= 1),

    PRIMARY KEY (id_event, id_boss),
    UNIQUE (id_event, "order"),
    FOREIGN KEY (id_event) REFERENCES Event(id_event)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    FOREIGN KEY (id_boss) REFERENCES Boss(id_boss)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS AturanEvent (
    id_event TEXT NOT NULL,
    id_aturan TEXT NOT NULL,
    condition INTEGER NOT NULL CHECK (condition IN (0, 1)), -- 0 = False, 1 = True

    PRIMARY KEY (id_event, id_aturan),
    FOREIGN KEY (id_event) REFERENCES Event(id_event)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    FOREIGN KEY (id_aturan) REFERENCES Aturan(id_aturan)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS Ruangan (
    id_misi TEXT NOT NULL,
    no_ruangan INTEGER NOT NULL CHECK (no_ruangan >= 1),
    name TEXT NOT NULL,
    id_event TEXT NOT NULL,
    lapisan INTEGER NOT NULL DEFAULT 1 CHECK (lapisan >= 1), -- [DITAMBAHKAN]

    PRIMARY KEY (id_misi, no_ruangan),
    FOREIGN KEY (id_misi) REFERENCES Misi(id_misi)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    FOREIGN KEY (id_event) REFERENCES Event(id_event)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS Battle (
    id_battle TEXT PRIMARY KEY,
    id_player TEXT NOT NULL,
    id_event TEXT NOT NULL,
    id_boss TEXT NULL,
    turn INTEGER NOT NULL DEFAULT 0 CHECK (turn >= 0),
    status INTEGER NULL CHECK (status IS NULL OR status IN (0, 1)), -- NULL = ongoing, 1 = menang, 0 = kalah

    FOREIGN KEY (id_player) REFERENCES Player(id_player)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    FOREIGN KEY (id_event) REFERENCES Event(id_event)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    FOREIGN KEY (id_boss) REFERENCES Boss(id_boss)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

-- ====================== Tingkat 4 ========================

CREATE TABLE IF NOT EXISTS KoneksiRuangan (
    id_misi TEXT NOT NULL,
    no_ruangan_asal INTEGER NOT NULL,
    no_ruangan_tujuan INTEGER NOT NULL,
    direction TEXT NOT NULL,

    PRIMARY KEY (id_misi, no_ruangan_asal, direction),
    FOREIGN KEY (id_misi, no_ruangan_asal) REFERENCES Ruangan(id_misi, no_ruangan)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    FOREIGN KEY (id_misi, no_ruangan_tujuan) REFERENCES Ruangan(id_misi, no_ruangan)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    CHECK (no_ruangan_asal != no_ruangan_tujuan)
);

CREATE TABLE IF NOT EXISTS PlayerRuangan (
    id_player TEXT NOT NULL,
    id_misi TEXT NOT NULL,
    no_ruangan INTEGER NOT NULL,
    status INTEGER NOT NULL DEFAULT 0 CHECK (status IN (0, 1)), -- 0 = gagal/belum selesai, 1 = berhasil
    waktu_mulai TEXT NOT NULL DEFAULT (datetime('now')),
    waktu_selesai TEXT NULL,

    PRIMARY KEY (id_player, id_misi, no_ruangan),
    FOREIGN KEY (id_player) REFERENCES Player(id_player)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    FOREIGN KEY (id_misi, no_ruangan) REFERENCES Ruangan(id_misi, no_ruangan)
        ON UPDATE CASCADE
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS MonsterBattle (
    id_battle TEXT NOT NULL,
    id_monster TEXT NOT NULL,
    "order" INTEGER NOT NULL CHECK ("order" >= 1),

    PRIMARY KEY (id_battle, "order"),
    FOREIGN KEY (id_battle) REFERENCES Battle(id_battle)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    FOREIGN KEY (id_monster) REFERENCES Monster(id_monster)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);