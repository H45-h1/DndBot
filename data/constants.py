"""data/constants.py — Reglas y tablas universales del PHB 2024."""
from __future__ import annotations

ABILITY_NAMES = ("str", "dex", "con", "int", "wis", "cha")
ABILITY_FULL = {
    "str": "Strength", "dex": "Dexterity", "con": "Constitution",
    "int": "Intelligence", "wis": "Wisdom", "cha": "Charisma",
}
ABILITY_ALIASES = {
    "str": "str", "strength": "str", "fuerza": "str",
    "dex": "dex", "dexterity": "dex", "destreza": "dex",
    "con": "con", "constitution": "con", "constitucion": "con",
    "int": "int", "intelligence": "int", "inteligencia": "int",
    "wis": "wis", "wisdom": "wis", "sabiduria": "wis",
    "cha": "cha", "charisma": "cha", "carisma": "cha",
}

SKILL_ABILITY = {
    "acrobatics": "dex", "animal handling": "wis", "arcana": "int",
    "athletics": "str", "deception": "cha", "history": "int",
    "insight": "wis", "intimidation": "cha", "investigation": "int",
    "medicine": "wis", "nature": "int", "perception": "wis",
    "performance": "cha", "persuasion": "cha", "religion": "int",
    "sleight of hand": "dex", "stealth": "dex", "survival": "wis",
}
SKILL_ALIASES_ES = {
    "acrobacias": "acrobatics", "trato con animales": "animal handling",
    "arcanos": "arcana", "atletismo": "athletics",
    "engaño": "deception", "engano": "deception",
    "historia": "history", "perspicacia": "insight",
    "intimidación": "intimidation", "intimidacion": "intimidation",
    "investigación": "investigation", "investigacion": "investigation",
    "medicina": "medicine", "naturaleza": "nature",
    "percepción": "perception", "percepcion": "perception",
    "actuación": "performance", "actuacion": "performance",
    "persuasión": "persuasion", "persuasion": "persuasion",
    "religión": "religion", "religion": "religion",
    "juego de manos": "sleight of hand", "sigilo": "stealth",
    "supervivencia": "survival",
}

STANDARD_ARRAY = (15, 14, 13, 12, 10, 8)

POINT_BUY_COST = {8: 0, 9: 1, 10: 2, 11: 3, 12: 4, 13: 5, 14: 7, 15: 9}
POINT_BUY_BUDGET = 27

CLASS_PRIORITY = {
    "barbarian": ["str", "con", "dex", "wis", "cha", "int"],
    "bard":      ["cha", "dex", "con", "wis", "int", "str"],
    "cleric":    ["wis", "con", "str", "dex", "cha", "int"],
    "druid":     ["wis", "con", "dex", "int", "cha", "str"],
    "fighter":   ["str", "con", "dex", "wis", "cha", "int"],
    "monk":      ["dex", "wis", "con", "str", "cha", "int"],
    "paladin":   ["str", "cha", "con", "wis", "dex", "int"],
    "ranger":    ["dex", "wis", "con", "str", "int", "cha"],
    "rogue":     ["dex", "con", "wis", "int", "cha", "str"],
    "sorcerer":  ["cha", "con", "dex", "wis", "int", "str"],
    "warlock":   ["cha", "con", "dex", "wis", "int", "str"],
    "wizard":    ["int", "con", "dex", "wis", "cha", "str"],
}

HIT_DIE_AVG = {"d6": 4, "d8": 5, "d10": 6, "d12": 7}


def normalize_ability(text: str) -> str | None:
    t = text.strip().lower()
    return ABILITY_ALIASES.get(t)


def normalize_skill(text: str) -> str | None:
    t = text.strip().lower().replace("-", " ").replace("_", " ")
    if t in SKILL_ABILITY:
        return t
    return SKILL_ALIASES_ES.get(t)