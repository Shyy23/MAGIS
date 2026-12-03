PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS Tema (
    id_tema TEXT PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS Loot (
    id_loot TEXT PRIMARY KEY,
    gold_min INTEGER NOT NULL DEFAULT 0 CHECK (gold_min >= 0),
    gold_max INTEGER NOT NULL DEFAULT 0 CHECK (gold_max >= gold_min),
    exp_dasar INTEGER NOT NULL DEFAULT 0 CHECK (exp_dasar >= 0)
);

CREATE TABLE IF NOT EXISTS Misi (
    id_misi TEXT PRIMARY KEY,
    name TEXT NOT NULL,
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

CREATE TABLE IF NOT EXISTS Players (
    id_player TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    level INTEGER NOT NULL DEFAULT 1 CHECK (level >= 1),
    gold INTEGER NOT NULL DEFAULT 0 CHECK (gold >= 0),
    exp INTEGER NOT NULL DEFAULT 0 CHECK (exp >= 0),
    stat_hp INTEGER NOT NULL DEFAULT 100 CHECK (stat_hp >= 0),
    stat_mp INTEGER NOT NULL DEFAULT 100 CHECK (stat_mp >= 0),
    stat_atk INTEGER NOT NULL DEFAULT 10 CHECK (stat_atk >= 0),
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS Item (
    id_item : TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    effect_value INTEGER NOT NULL,
    effect_type TEXT NOT NULL CHECK (effect_type IN ('hp', 'mp', 'atk')),
    target TEXT NOT NULL CHECK (target IN ('self', 'enemy')),
    deskripsi TEXT NULL
);

CREATE TABLE IF NOT EXISTS Monster (
    id_monster TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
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

CREATE TABLE IF NOT EXISTS Soal (
    id_soal TEXT PRIMARY KEY,
    id_tema TEXT NOT NULL,
    penjelasan_lengkap TEXT null,
    ekspresi_soal TEXT NOT NULL,
    jenis TEXT NOT NULL CHECK (jenis IN ('event', 'skill')),

    FOREIGN KEY (id_tema) REFERENCES Tema(id_tema)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS Skill (
    id_skill TEXT PRIMARY KEY,
    id_tema TEXT NOT NULL,
    name TEXT NOT NULL UNIQUE,
    demage INTEGER NOT NULL,
    price INTEGER NOT NULL DEFAULT 0 CHECK (price >= 0),
    mp_cost INTEGER NULL,
    description TEXT NULL,

    FOREIGN KEY (id_tema) REFERENCES Tema(id_tema)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS Item_Loot (
    id_loot TEXT NOT NULL,
    id_item TEXT NOT NULL,
    chance REAL NOT NULL DEFAULT 1.0,

    PRIMARY KEY (id_loot, id_item),
    FOREIGN KEY (id_loot) REFERENCES Loot(id_loot)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    FOREIGN KEY (id_item) REFERENCES Item(id_item)
        ON UPDATE CASCADE
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Player_Item (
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

CREATE TABLE IF NOT EXISTS Tahapan_Soal (
    id_soal TEXT NOT NULL,
    no_tahap INTEGER NOT NULL CHECK (no_tahap >= 1),
    perintah TEXT NOT NULL,
    opsi_a TEXT NOT NULL,
    opsi_b TEXT NOT NULL,
    opsi_c TEXT NOT NULL,
    opsi_d TEXT NOT NULL,
    kunci_jawaban TEXT NOT NULL CHECK (kunci_jawaban IN ('A', 'B', 'C', 'D')),

    PRIMARY KEY (id_soal, no_tahap),
    FOREIGN KEY (id_soal) REFERENCES Soal(id_soal)
        ON UPDATE CASCADE
        ON DELETE CASCADE
);