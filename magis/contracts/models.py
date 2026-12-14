from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

TipeMisi = Literal['eksplorasi', 'boss']
TipeEvent = Literal["challenge", "chest", "monster", "boss", "action", "flag", "rest"]
JenisSoal = Literal['event', 'battle']
StatusBattle = Literal['victory', 'lose', 'fleed']
EffectType= Literal['hp','mp','atk']
TargetItem = Literal['self','enemy']
JenisMonster = Literal['minion', 'standar', 'striker', 'tank', 'elite']

# ------------- Soal ----------------
@dataclass(frozen=True)
class Tema:
    id_tema: str
    name: str

@dataclass(frozen=True)
class Soal:
    id_soal: str
    id_tema: str
    penjelasan_lengkap: str
    ekspresi_soal: str
    jenis: JenisSoal
    tingkat_kesulitan: int = 1

@dataclass(frozen=True)
class TahapanSoal:
    id_soal: str
    no_tahap: int
    perintah: str
    opsi_a: str
    opsi_b: str
    opsi_c: str
    opsi_d: str
    kunci_jawaban: str

# ------------- Misi & Ruangan ----------------
@dataclass(frozen=True)
class Misi:
    id_misi: str
    name: str
    description: str
    type: TipeMisi
    min_level: int = 1
    max_level: int | None = None
    id_loot: str | None = None
    id_prasyarat: str | None = None # None = misi pertama

@dataclass
class PlayerMisi:
    id_player: str
    id_misi:str
    status: int

# ------------- Item dan Loot ----------------
@dataclass(frozen=True)
class Item:
    id_item : str
    name : str
    effect_value : int
    effect_type : EffectType
    target : TargetItem
    description : str

@dataclass(frozen=True)
class Loot:
    id_loot : str
    gold_min : int
    gold_max : int
    exp : int
    chance_drop: float | None = None

@dataclass(frozen=True)
class ItemLoot:
    id_loot: str
    id_item: str
    bobot: float

@dataclass
class PlayerItem:
    id_player: str
    id_item: str
    quantity: int


# ------------- Karakter ----------------
@dataclass
class Player:
    id_player: str
    name: str
    gold: int = 0
    level: int = 1
    exp: int = 0
    hp: int = 100
    mp: int = 100
    atk: int = 10

@dataclass(frozen=True)
class Monster:
    id_monster : str
    name : str
    jenis: JenisMonster = 'standar'
    hp : int = 100
    mp : int | None = None
    atk : int = 10
    level : int = 1

@dataclass(frozen=True)
class Boss:
    id_boss: str
    id_event: str
    name : str
    hp : int = 100
    mp : int | None = None
    atk : int = 10
    level : int = 1

# ------------- Skill ----------------
@dataclass(frozen=True)
class SkillPlayer:
    id_skill: str
    name: str
    damage: int
    price: int
    description: str 
    level_min: int = 1
    mp_cost: int | None = None
    id_prasyarat: str | None = None

@dataclass
class PlayerSkill:
    id_player: str
    id_skill: str #reference dari skill player

@dataclass(frozen=True)
class SkillMonster:
    id_skill: str
    name: str
    damage: int
    description: str
    mp_cost: int | None = None

@dataclass(frozen=True)
class MonsterSkill:
    id_monster: str
    id_skill : str #reference dari skill monster


@dataclass(frozen=True)
class BossSkill:
    id_boss: str
    id_skill: str #reference dari skill monster

# ------------- Event & Aturan ----------------
@dataclass(frozen=True)
class Event:
    id_event:str
    name : str
    prolog: str
    epilog: str
    type: TipeEvent
    id_loot: str | None = None

@dataclass(frozen=True)
class SoalEvent:
    id_event: str
    id_soal: str
    order: int

@dataclass(frozen=True)
class Aturan:
    id_aturan : str
    name : str
    value : int
    effect_type : EffectType

@dataclass(frozen=True)
class MonsterEvent:
    id_event: str
    id_monster: str
    amount: int
    spawn_order: int

@dataclass(frozen=True)
class AturanEvent:
    id_event: str
    id_aturan: str
    condition: bool

@dataclass(frozen=True)
class Ruangan:
    id_misi: str
    no_ruangan: int
    name: str
    id_event: str 
    lapisan: int
    id_tema: str | None = None
    tingkat_kesulitan: int | None = None

@dataclass(frozen=True)
class KoneksiRuangan:
    id_misi: str
    no_ruangan_asal: int
    no_ruangan_tujuan: int
    direction: str

@dataclass
class PlayerRuangan:
    id_player: str
    id_misi : str
    no_ruangan: int
    status: bool

@dataclass
class Battle:
    id_battle: str
    id_player: str
    id_event: str
    turn: int = 0
    status: StatusBattle = 'victory'

@dataclass(frozen=True)
class BossAction:
    id_event: str
    id_boss: str
    order: int

# ------------- Hasil dari engine (tidak disimpan di database) ----------------
@dataclass(frozen=True)
class HasilLoot:
    gold: int
    exp : int
    id_item: str | None = None

@dataclass(frozen=True)
class HasilChest:
    loot: HasilLoot | None #None gadikasih loot kalo udah pernah selesai
    nama_item: str | None = None

@dataclass(frozen=True)
class BarisSkill:
    skill: object  # SkillPlayer
    status: str    # "dimiliki", "terkunci", "gold_kurang", "bisa_dibuka"
    alasan: tuple[str, ...] = ()

@dataclass
class Ekspedisi:
    id_player: str
    id_misi: str
    no_ruangan: int
    hp: int
    mp: int
    hp_maks: int
    mp_maks: int
    bonus_challenge: int = 0  # persen damage dari Challenge, berlaku sampai misi selesai

@dataclass(frozen=True)
class OpsiRest:
    pilihan: int      # 0 = HP, 1 = MP (sama dengan condition di AturanEvent)
    stat: str         # "hp" / "mp"
    persen: int


@dataclass(frozen=True)
class HasilRest:
    stat: str
    persen: int
    dipulihkan: int   # yang benar-benar bertambah
    sebelum: int
    sesudah: int

@dataclass(frozen=True)
class HasilTahap:
    benar: bool
    huruf_kunci: str
    teks_kunci: str
    selesai: bool  # True bila soal sudah berakhir (tahap terakhir, atau gagal)


@dataclass(frozen=True)
class HasilSoal:
    id_soal: str
    tahap_benar: int
    total_tahap: int

    @property
    def tuntas(self) -> bool:
        return self.tahap_benar == self.total_tahap

# ------------- Battle (hanya di memori) ----------------
@dataclass
class Musuh:
    name: str
    level: int
    hp: int
    atk: int
    skills: list[SkillMonster]
    mp: int = 0
    is_boss: bool = False
    debuff: int = 0   # persen pengurang damage akhir