"""models/character.py — Modelo de personaje fiel al PHB 2024."""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field, asdict
from typing import Any

from data.constants import (
    ABILITY_NAMES, HIT_DIE_AVG, SKILL_ABILITY,
    normalize_ability, normalize_skill,
)


def ability_modifier(score: int) -> int:
    return (score - 10) // 2


def proficiency_bonus(level: int) -> int:
    return 2 + (level - 1) // 4


def max_hp_for(level: int, hit_die: str, con_mod: int) -> int:
    die_max = int(hit_die[1:])
    per_level = max(1, HIT_DIE_AVG[hit_die] + con_mod)
    return max(1, die_max + con_mod) + (level - 1) * per_level


@dataclass
class Character:
    # Identidad
    name: str = "Unnamed"
    character_id: str = ""
    level: int = 1
    class_: str = ""
    subclass: str = ""
    species: str = ""
    species_choice: str = ""
    background: str = ""
    alignment: str = ""
    
    # Características
    abilities: dict[str, int] = field(default_factory=lambda: {k: 10 for k in ABILITY_NAMES})
    
    # Derivado de clase
    hit_die: str = "d8"
    hit_dice_total: int = 1
    hit_dice_remaining: int = 1
    save_proficiencies: list[str] = field(default_factory=list)
    proficiencies: dict[str, list[str]] = field(
        default_factory=lambda: {"armor": [], "weapons": [], "tools": [], "languages": []}
    )
    spellcasting_ability: str = ""
    spell_slots: dict[str, dict[str, int]] = field(default_factory=dict)
    pact_slots: dict[str, int] | None = None
    
    # Derivado de trasfondo
    background_skills: list[str] = field(default_factory=list)
    background_tool: str = ""
    origin_feat: str = ""
    background_equipment: str = ""
    
    # Derivado de especie
    speed: int = 30
    darkvision: int = 0
    damage_resistances: list[str] = field(default_factory=list)
    species_traits: list[str] = field(default_factory=list)
    
    # Estado de combate
    ac: int = 10
    hp_current: int = 0
    hp_max: int = 0
    hp_temp: int = 0
    
    # Elegido por el jugador
    skill_proficiencies: list[str] = field(default_factory=list)
    skill_expertise: list[str] = field(default_factory=list)
    feats: list[dict[str, Any]] = field(default_factory=list)
    attacks: list[dict[str, Any]] = field(default_factory=list)
    spells: list[dict[str, Any]] = field(default_factory=list)
    custom_counters: dict[str, dict[str, Any]] = field(default_factory=dict)
    inventory: list[dict[str, Any]] = field(default_factory=list)
    weapon_masteries: list[str] = field(default_factory=list)
    cvars: dict[str, Any] = field(default_factory=dict)
    notes: str = ""

    @property
    def prof_bonus(self) -> int:
        return proficiency_bonus(self.level)

    def modifier(self, ability: str) -> int:
        a = normalize_ability(ability)
        if a is None:
            raise ValueError(f"Unknown ability: {ability}")
        return ability_modifier(self.abilities.get(a, 10))

    def save_modifier(self, ability: str) -> int:
        a = normalize_ability(ability)
        if a is None:
            raise ValueError(f"Unknown ability: {ability}")
        mod = self.modifier(a)
        if a in self.save_proficiencies:
            mod += self.prof_bonus
        return mod

    def skill_modifier(self, skill: str) -> int:
        key = normalize_skill(skill)
        if key is None:
            raise ValueError(f"Unknown skill: {skill}")
        mod = self.modifier(SKILL_ABILITY[key])
        if key in self.skill_proficiencies:
            mod += self.prof_bonus
        if key in self.skill_expertise:
            mod += self.prof_bonus
        return mod

    def resolve_variables(self) -> dict[str, Any]:
        v: dict[str, Any] = {
            "level": self.level, "prof": self.prof_bonus,
            "proficiency": self.prof_bonus,
            "ac": self.ac, "speed": self.speed,
            "hp": self.hp_current, "hp_max": self.hp_max, "hp_temp": self.hp_temp,
        }
        for k in ABILITY_NAMES:
            score = self.abilities.get(k, 10)
            v[k] = score
            v[f"{k}Mod"] = ability_modifier(score)
            v[f"{k}Save"] = self.save_modifier(k)
            
        v.update(self.cvars)
        return v

    def to_dict(self) -> dict[str, Any]:
        if not self.character_id:
            self.character_id = uuid.uuid4().hex[:8]
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Character":
        d = dict(data)
        cid = str(d.get("character_id") or uuid.uuid4().hex[:8])
        abilities = d.get("abilities") or {k: d.get(k, 10) for k in ABILITY_NAMES}
        abilities = {k: int(abilities.get(k, 10)) for k in ABILITY_NAMES}
        return cls(
            name=str(d.get("name", "Unnamed")),
            character_id=cid,
            level=int(d.get("level", 1)),
            class_=str(d.get("class_", "")),
            subclass=str(d.get("subclass", "")),
            species=str(d.get("species", "")),
            species_choice=str(d.get("species_choice", "")),
            background=str(d.get("background", "")),
            alignment=str(d.get("alignment", "")),
            abilities=abilities,
            hit_die=str(d.get("hit_die", "d8")),
            hit_dice_total=int(d.get("hit_dice_total", d.get("level", 1))),
            hit_dice_remaining=int(d.get("hit_dice_remaining", d.get("level", 1))),
            save_proficiencies=list(d.get("save_proficiencies") or []),
            proficiencies=dict(d.get("proficiencies") or {
                "armor": [], "weapons": [], "tools": [], "languages": []
            }),
            spellcasting_ability=str(d.get("spellcasting_ability", "")),
            spell_slots=dict(d.get("spell_slots") or {}),
            pact_slots=d.get("pact_slots"),
            background_skills=list(d.get("background_skills") or []),
            background_tool=str(d.get("background_tool", "")),
            origin_feat=str(d.get("origin_feat", "")),
            background_equipment=str(d.get("background_equipment", "")),
            speed=int(d.get("speed", 30)),
            darkvision=int(d.get("darkvision", 0)),
            damage_resistances=list(d.get("damage_resistances") or []),
            species_traits=list(d.get("species_traits") or []),
            ac=int(d.get("ac", 10)),
            hp_current=int(d.get("hp_current", 0)),
            hp_max=int(d.get("hp_max", 0)),
            hp_temp=int(d.get("hp_temp", 0)),
            skill_proficiencies=list(d.get("skill_proficiencies") or []),
            skill_expertise=list(d.get("skill_expertise") or []),
            feats=list(d.get("feats") or []),
            attacks=list(d.get("attacks") or []),
            spells=list(d.get("spells") or []),
            custom_counters=dict(d.get("custom_counters") or {}),
            inventory=list(d.get("inventory") or []),
            weapon_masteries=list(d.get("weapon_masteries") or []),
            cvars=dict(d.get("cvars") or {}),
            notes=str(d.get("notes", "")),
        )