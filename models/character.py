"""models/character.py — D&D 5e character schema and helpers."""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field, asdict
from typing import Any


ABILITY_NAMES = ("str", "dex", "con", "int", "wis", "cha")

ABILITY_FULL = {
    "str": "Strength",
    "dex": "Dexterity",
    "con": "Constitution",
    "int": "Intelligence",
    "wis": "Wisdom",
    "cha": "Charisma",
}

ABILITY_ALIASES = {
    "str": "str", "strength": "str",
    "dex": "dex", "dexterity": "dex",
    "con": "con", "constitution": "con",
    "int": "int", "intelligence": "int",
    "wis": "wis", "wisdom": "wis",
    "cha": "cha", "charisma": "cha",
}

# Skill -> governing ability (lowercased, spaces for hyphens/underscores)
SKILL_ABILITY: dict[str, str] = {
    "acrobatics": "dex",
    "animal handling": "wis",
    "arcana": "int",
    "athletics": "str",
    "deception": "cha",
    "history": "int",
    "insight": "wis",
    "intimidation": "cha",
    "investigation": "int",
    "medicine": "wis",
    "nature": "int",
    "perception": "wis",
    "performance": "cha",
    "persuasion": "cha",
    "religion": "int",
    "sleight of hand": "dex",
    "stealth": "dex",
    "survival": "wis",
}


def normalize_key(text: str) -> str:
    """Lowercase, normalize separators for skills/abilities."""
    return text.strip().lower().replace("_", " ").replace("-", " ")


def normalize_ability(text: str) -> str | None:
    """Resolve 'strength' / 'str' / 'STR' -> 'str'. Returns None if unknown."""
    key = text.strip().lower()
    if key in ABILITY_ALIASES:
        return ABILITY_ALIASES[key]
    if len(key) >= 3 and key[:3] in ABILITY_ALIASES:
        return ABILITY_ALIASES[key[:3]]
    return None


def ability_modifier(score: int) -> int:
    return (score - 10) // 2


def proficiency_bonus(level: int) -> int:
    return 2 + (level - 1) // 4


@dataclass
class Character:
    name: str = "Unnamed"
    level: int = 1
    abilities: dict[str, int] = field(
        default_factory=lambda: {k: 10 for k in ABILITY_NAMES}
    )
    skill_proficiencies: list[str] = field(default_factory=list)
    skill_expertise: list[str] = field(default_factory=list)
    save_proficiencies: list[str] = field(default_factory=list)
    ac: int = 10
    speed: int = 30
    hp_current: int = 0
    hp_max: int = 0
    hp_temp: int = 0
    hit_die: str = "d8"
    hit_dice_total: int = 1
    hit_dice_remaining: int = 1
    spell_slots: dict[str, dict[str, int]] = field(default_factory=dict)
    custom_counters: dict[str, dict[str, Any]] = field(default_factory=dict)
    attacks: list[dict[str, Any]] = field(default_factory=list)
    spells: list[dict[str, Any]] = field(default_factory=list)
    proficiencies: dict[str, list[str]] = field(
        default_factory=lambda: {"armor": [], "weapons": [], "tools": [], "languages": []}
    )
    notes: str = ""
    character_id: str = ""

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
        stored = {normalize_ability(s) for s in self.save_proficiencies}
        stored.discard(None)
        if a in stored:
            mod += self.prof_bonus
        return mod

    def skill_modifier(self, skill: str) -> int:
        key = normalize_key(skill)
        if key not in SKILL_ABILITY:
            raise ValueError(f"Unknown skill: {skill}")
        ability = SKILL_ABILITY[key]
        mod = self.modifier(ability)
        stored = {normalize_key(s) for s in self.skill_proficiencies}
        if key in stored:
            mod += self.prof_bonus
        expertise = {normalize_key(s) for s in self.skill_expertise}
        if key in expertise:
            mod += self.prof_bonus
        return mod

    def resolve_variables(self) -> dict[str, Any]:
        """Variables available to `{name}` substitution in formulas."""
        variables: dict[str, Any] = {
            "level": self.level,
            "prof": self.prof_bonus,
            "proficiency": self.prof_bonus,
            "ac": self.ac,
            "speed": self.speed,
            "hp": self.hp_current,
            "hp_max": self.hp_max,
            "hp_temp": self.hp_temp,
        }
        for k in ABILITY_NAMES:
            score = self.abilities.get(k, 10)
            variables[k] = score
            variables[f"{k}Mod"] = ability_modifier(score)
            variables[f"{k}Save"] = self.save_modifier(k)
        return variables

    def to_dict(self) -> dict[str, Any]:
        if not self.character_id:
            self.character_id = uuid.uuid4().hex[:8]
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Character":
        if not isinstance(data, dict):
            raise ValueError("Character data must be an object")
        data = dict(data)
        cid = str(data.get("character_id") or uuid.uuid4().hex[:8])

        abilities_raw = data.get("abilities") or {
            k: data.get(k, 10) for k in ABILITY_NAMES
        }
        abilities = {k: int(abilities_raw.get(k, 10)) for k in ABILITY_NAMES}

        if isinstance(data.get("hp"), dict):
            hp = data["hp"]
            hp_current = int(hp.get("current", 0))
            hp_max = int(hp.get("max", hp_current))
            hp_temp = int(hp.get("temp", 0))
        else:
            hp_current = int(data.get("hp_current", 0))
            hp_max = int(data.get("hp_max", hp_current))
            hp_temp = int(data.get("hp_temp", 0))

        level = int(data.get("level", 1))

        return cls(
            name=str(data.get("name", "Unnamed")),
            level=level,
            abilities=abilities,
            skill_proficiencies=list(data.get("skill_proficiencies") or []),
            skill_expertise=list(data.get("skill_expertise") or []),
            save_proficiencies=list(data.get("save_proficiencies") or []),
            ac=int(data.get("ac", 10)),
            speed=int(data.get("speed", 30)),
            hp_current=hp_current,
            hp_max=hp_max,
            hp_temp=hp_temp,
            hit_die=str(data.get("hit_die", "d8")),
            hit_dice_total=int(data.get("hit_dice_total", level)),
            hit_dice_remaining=int(data.get("hit_dice_remaining", level)),
            spell_slots=dict(data.get("spell_slots") or {}),
            custom_counters=dict(data.get("custom_counters") or {}),
            attacks=list(data.get("attacks") or []),
            spells=list(data.get("spells") or []),
            proficiencies=dict(
                data.get("proficiencies")
                or {"armor": [], "weapons": [], "tools": [], "languages": []}
            ),
            notes=str(data.get("notes", "")),
            character_id=cid,
        )