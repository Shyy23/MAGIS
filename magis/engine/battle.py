"""Logika battle (aturan: docs 08-battle.md)."""
from __future__ import annotations

from collections import deque
from uuid import uuid4

from magis.contracts.errors import DataTidakDitemukan, ItemTidakBerguna, MPKurang
from magis.contracts.models import Battle, Musuh
from magis.engine.ekspedisi import pulihkan
from magis.engine.loot import beri_loot, boleh_loot_ruangan, undi_loot

HUKUMAN_TAHAP_1 = 5       # HP berkurang jika salah di tahap pertama
BONUS_PER_TAHAP = 10      # persen math bonus per tahap soal yang benar
PERSEN_PER_LEVEL = 10     # kenaikan stat monster per level, persen dari stat dasar
TURN_SKILL_MONSTER = 2    # monster memakai skill di turn kelipatan ini
TURN_SKILL_BOSS = 3
TURN_AKSI_BOSS = 4        # didahulukan jika bentrok dengan turn skill


def terapkan_level(nilai: int, level: int) -> int:
    """nilai x (100 + 10 x (level - 1)) // 100. Database hanya menyimpan stat dasar."""
    return nilai * (100 + PERSEN_PER_LEVEL * (level - 1)) // 100


def acak_level(misi, jenis: str, rng) -> int:
    maks = misi.max_level or misi.min_level
    return maks if jenis == "elite" else rng.randint(misi.min_level, maks)


def hitung_damage(damage_skill: int, atk: int, *bonus_persen: int) -> int:
    """(skill + atk) x (1 + total bonus), dibulatkan ke bawah."""
    return (damage_skill + atk) * (100 + sum(bonus_persen)) // 100


def _serangan_dasar(daftar_skill):
    for skill in daftar_skill:
        if not skill.mp_cost:
            return skill
    raise DataTidakDitemukan("musuh tidak punya serangan dasar")


def _buat_musuh(name, level, hp, atk, mp, skills, is_boss=False) -> Musuh:
    _serangan_dasar(skills)  # pastikan ada sebelum battle dimulai
    return Musuh(name, level, hp, atk, list(skills), mp or 0, is_boss)


def siapkan_musuh(event, misi, *, katalog, event_repo, rng) -> list[Musuh]:
    """Antrean musuh, satu entri per ekor, urut spawn_order."""
    if event.type == "boss":
        boss = event_repo.ambil_boss_by_event(event.id_event)
        # stat boss sudah mencerminkan levelnya, tidak diskalakan lagi
        return [_buat_musuh(boss.name, boss.level, boss.hp, boss.atk, boss.mp,
                            katalog.daftar_skill_boss(boss.id_boss), is_boss=True)]

    antrean = []
    for baris in sorted(event_repo.daftar_monster_event(event.id_event),
                        key=lambda m: m.spawn_order):
        monster = katalog.ambil_monster(baris.id_monster)
        skills = katalog.daftar_skill_monster(monster.id_monster)
        for _ in range(baris.amount):
            level = acak_level(misi, monster.jenis, rng)
            # HP diskalakan di sini; ATK tetap dasar, damage-nya diskalakan di serang_player
            antrean.append(_buat_musuh(monster.name, level,
                                       terapkan_level(monster.hp, level),
                                       monster.atk, monster.mp, skills))
    if not antrean:
        raise DataTidakDitemukan(f"event {event.id_event} tidak punya monster")
    return antrean


def siapkan_aksi_boss(event, *, event_repo) -> list:
    """Aksi khusus boss (kosong untuk event monster)."""
    if event.type != "boss":
        return []
    boss = event_repo.ambil_boss_by_event(event.id_event)
    return event_repo.daftar_aksi_by_boss(boss.id_boss)


class SesiBattle:
    """Satu pertarungan yang sedang berjalan. HP player disimpan di Ekspedisi."""

    def __init__(self, ekspedisi, atk_player: int, antrean: list[Musuh],
                 aksi_boss=()) -> None:
        self.ekspedisi = ekspedisi
        self.atk_player = atk_player
        self.buff_atk = 0
        self.antrean = deque(antrean)
        self.aksi_boss = list(aksi_boss)
        self.math_bonus = 0
        self.turn = 0

    @property
    def musuh(self) -> Musuh | None:
        return self.antrean[0] if self.antrean else None

    @property
    def bonus_total(self) -> int:
        """Persen bonus damage: math bonus battle ini + buff challenge misi ini."""
        return self.math_bonus + self.ekspedisi.bonus_challenge

    def skill_terjangkau(self, daftar_skill) -> list:
        """Skill yang MP-nya cukup sekarang."""
        return [s for s in daftar_skill if (s.mp_cost or 0) <= self.ekspedisi.mp]

    @property
    def status(self) -> str | None:
        """None selama masih berlangsung."""
        if not self.antrean:
            return "victory"
        return "lose" if self.ekspedisi.hp <= 0 else None

    def mulai_turn(self) -> None:
        self.turn += 1

    @property
    def aksi_turn_ini(self):
        """BossAction jika turn ini giliran aksi khusus, selain itu None."""
        if not (self.aksi_boss and self.musuh.is_boss) or self.turn % TURN_AKSI_BOSS:
            return None
        return self.aksi_boss[(self.turn // TURN_AKSI_BOSS - 1) % len(self.aksi_boss)]

    def catat_jawaban(self, hasil_soal) -> int:
        """Fase Soal acak. Mengembalikan HP yang hilang karena hukuman."""
        self.math_bonus += BONUS_PER_TAHAP * hasil_soal.tahap_benar
        if hasil_soal.tuntas or hasil_soal.tahap_benar > 0:
            return 0  # salah di tahap 2/3: hanya tidak dapat bonus lanjutan
        hukuman = min(HUKUMAN_TAHAP_1, self.ekspedisi.hp)
        self.ekspedisi.hp -= hukuman
        return hukuman

    def _lukai_musuh(self, damage: int) -> None:
        musuh = self.musuh
        musuh.hp = max(musuh.hp - damage, 0)
        if musuh.hp == 0:
            self.antrean.popleft()

    def serang(self, skill) -> int:
        biaya = skill.mp_cost or 0
        if biaya > self.ekspedisi.mp:
            raise MPKurang(f"MP tidak cukup (butuh {biaya})")
        self.ekspedisi.mp -= biaya
        damage = hitung_damage(skill.damage, self.atk_player + self.buff_atk,
                               self.math_bonus, self.ekspedisi.bonus_challenge)
        self._lukai_musuh(damage)
        return damage

    def pakai_item(self, item, *, player_repo) -> str:
        """Terapkan efek item lalu kurangi stoknya. Mengembalikan keterangan."""
        nilai = item.effect_value
        if item.target == "self" and item.effect_type in ("hp", "mp"):
            stat = item.effect_type
            if getattr(self.ekspedisi, stat) >= getattr(self.ekspedisi, f"{stat}_maks"):
                raise ItemTidakBerguna(f"{stat.upper()} sudah penuh")
        player_repo.kurangi_item(self.ekspedisi.id_player, item.id_item)

        if item.target == "self":
            if item.effect_type == "atk":
                self.buff_atk += nilai  # berlaku sampai battle selesai
                return f"ATK +{nilai}"
            tambah = pulihkan(self.ekspedisi, item.effect_type, nilai)
            return f"{item.effect_type.upper()} +{tambah}"
        if item.effect_type == "hp":
            keterangan = f"{self.musuh.name} -{nilai} HP"
            self._lukai_musuh(nilai)
            return keterangan
        if item.effect_type == "atk":
            # nilai = persen; tidak ditumpuk, berlaku sampai musuh itu kalah
            self.musuh.debuff = min(max(self.musuh.debuff, nilai), 100)
            return f"Damage {self.musuh.name} -{self.musuh.debuff}%"
        return "Tidak ada efek pada musuh."

    def _pilih_skill(self, rng):
        musuh = self.musuh
        jeda = TURN_SKILL_BOSS if musuh.is_boss else TURN_SKILL_MONSTER
        if self.turn % jeda:
            return _serangan_dasar(musuh.skills)
        return rng.choice([s for s in musuh.skills if (s.mp_cost or 0) <= musuh.mp])

    def _kena(self, damage: int) -> int:
        """Terapkan debuff lalu kurangi HP player."""
        damage = damage * (100 - self.musuh.debuff) // 100
        self.ekspedisi.hp = max(self.ekspedisi.hp - damage, 0)
        return damage

    def serang_player(self, rng) -> tuple[str, int]:
        """Serangan musuh di turn biasa: (nama skill, damage)."""
        skill = self._pilih_skill(rng)
        self.musuh.mp -= skill.mp_cost or 0
        return skill.name, self._kena(self._damage_serangan(skill))

    def _damage_serangan(self, skill) -> int:
        """(damage skill + ATK) diskalakan level musuh. Boss tidak diskalakan."""
        total = skill.damage + self.musuh.atk
        return total if self.musuh.is_boss else terapkan_level(total, self.musuh.level)

    def aksi_khusus(self, benar: bool, aturan) -> int:
        """Aksi boss. Benar: menghindar (damage x 0). Salah: ikut aturan (persen)."""
        if benar:
            return 0
        nilai = {}
        for a in aturan:
            nilai[a.effect_type] = nilai.get(a.effect_type, 0) + a.value
        dasar = _serangan_dasar(self.musuh.skills).damage + self.musuh.atk
        if "mp" in nilai:
            kurang = self.ekspedisi.mp_maks * nilai["mp"] // 100
            self.ekspedisi.mp = max(self.ekspedisi.mp - kurang, 0)
        if "atk" in nilai:
            self.atk_player = max(self.atk_player * (100 - nilai["atk"]) // 100, 0)
        return self._kena(dasar * nilai.get("hp", 100) // 100)


def akhiri_battle(sesi: SesiBattle, status: str, event, ruangan, *, katalog, player_repo,
                  misi_repo, battle_repo, rng):
    """Catat riwayat. Jika menang: beri loot (sekali) dan catat ruangan selesai."""
    id_player = sesi.ekspedisi.id_player
    battle_repo.catat_battle(Battle(uuid4().hex, id_player, event.id_event,
                                    turn=sesi.turn, status=status))
    if status != "victory":
        return None
    loot = None
    if event.id_loot and boleh_loot_ruangan(misi_repo, id_player, ruangan):
        loot = undi_loot(katalog, event.id_loot, rng)
        beri_loot(player_repo, id_player, loot, katalog=katalog)
    misi_repo.catat_ruangan_selesai(id_player, ruangan.id_misi, ruangan.no_ruangan)
    return loot
