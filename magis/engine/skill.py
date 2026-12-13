"""Logika Buku Skill."""
from __future__ import annotations

from magis.contracts.errors import SkillTerkunci
from magis.contracts.models import BarisSkill


def _nilai(skill, player, dimiliki, katalog) -> BarisSkill:
    if skill.id_skill in dimiliki:
        return BarisSkill(skill, "dimiliki")

    alasan = []
    if player.level < skill.level_min:
        alasan.append(f"butuh level {skill.level_min}")
    if skill.id_prasyarat and skill.id_prasyarat not in dimiliki:
        nama = katalog.ambil_skill_player(skill.id_prasyarat).name
        alasan.append(f"buka dulu {nama}")
    if alasan:
        return BarisSkill(skill, "terkunci", tuple(alasan))

    if player.gold < skill.price:
        return BarisSkill(skill, "gold_kurang", (f"gold kurang {skill.price - player.gold}",))
    return BarisSkill(skill, "bisa_dibuka")

def daftar_buku_skill(id_player, *, katalog, player_repo) -> list[BarisSkill]:
    player = player_repo.ambil_player(id_player)
    dimiliki = player_repo.daftar_id_skill(id_player)
    return [_nilai(s, player, dimiliki, katalog) for s in katalog.daftar_skill_player()]


def buka(id_player, id_skill, *, katalog, player_repo) -> None:
    skill = katalog.ambil_skill_player(id_skill)
    player = player_repo.ambil_player(id_player)
    baris = _nilai(skill, player, player_repo.daftar_id_skill(id_player), katalog)
    if baris.status == "terkunci":
        raise SkillTerkunci(", ".join(baris.alasan))
    # gold kurang dan sudah dimiliki dicek oleh repository
    player_repo.buka_skill(id_player, id_skill, skill.price)