"""data/feats.py — Dotes del PHB 2024 en 4 categorías.

Categorías: origin, general, fighting_style, epic_boon.
"""
from __future__ import annotations

ORIGIN_FEATS: dict[str, str] = {
    "alert":          "Alert",
    "crafter":        "Crafter",
    "healer":         "Healer",
    "lucky":          "Lucky",
    "magic_initiate_cleric": "Magic Initiate (Cleric)",
    "magic_initiate_druid":  "Magic Initiate (Druid)",
    "magic_initiate_wizard": "Magic Initiate (Wizard)",
    "musician":       "Musician",
    "savage_attacker":"Savage Attacker",
    "skilled":        "Skilled",
    "tavern_brawler": "Tavern Brawler",
    "tough":          "Tough",
}

GENERAL_FEATS: dict[str, str] = {
    "ability_score_improvement": "Ability Score Improvement",
    "actor": "Actor", "athlete": "Athlete", "charger": "Charger",
    "chef": "Chef", "crossbow_expert": "Crossbow Expert",
    "crusher": "Crusher", "defensive_duelist": "Defensive Duelist",
    "dual_wielder": "Dual Wielder", "durable": "Durable",
    "elemental_adept": "Elemental Adept", "fey_touched": "Fey-Touched",
    "grappler": "Grappler", "great_weapon_master": "Great Weapon Master",
    "heavily_armored": "Heavily Armored", "heavy_armor_master": "Heavy Armor Master",
    "inspiring_leader": "Inspiring Leader", "keen_mind": "Keen Mind",
    "lightly_armored": "Lightly Armored", "mage_slayer": "Mage Slayer",
    "medium_armor_master": "Medium Armor Master", "moderately_armored": "Moderately Armored",
    "mounted_combatant": "Mounted Combatant", "observant": "Observant",
    "piercer": "Piercer", "poisoner": "Poisoner",
    "polearm_master": "Polearm Master", "resilient": "Resilient",
    "ritual_caster": "Ritual Caster", "sentinel": "Sentinel",
    "shadow_touched": "Shadow-Touched", "sharpshooter": "Sharpshooter",
    "shield_master": "Shield Master", "skill_expert": "Skill Expert",
    "skulker": "Skulker", "slasher": "Slasher",
    "speedy": "Speedy", "spell_sniper": "Spell Sniper",
    "telekinetic": "Telekinetic", "telepathic": "Telepathic",
    "war_caster": "War Caster", "weapon_master": "Weapon Master",
}

# Dotes de estilo de combate (concedidas por rasgo de clase, no elegidas
# como dote general salvo regla específica).
FIGHTING_STYLE_FEATS: dict[str, str] = {
    "archery":               "Archery",
    "blind_fighting":        "Blind Fighting",
    "defense":               "Defense",
    "dueling":               "Dueling",
    "great_weapon_fighting": "Great Weapon Fighting",
    "interception":          "Interception",
    "protection":            "Protection",
    "thrown_weapon_fighting":"Thrown Weapon Fighting",
    "two_weapon_fighting":   "Two-Weapon Fighting",
    "unarmed_fighting":      "Unarmed Fighting",
}

# Dotes de don épico (nivel 19+ normalmente, según tabla de clase/dote).
EPIC_BOON_FEATS: dict[str, str] = {
    "boon_of_combat_prowess":     "Boon of Combat Prowess",
    "boon_of_dimensional_travel": "Boon of Dimensional Travel",
    "boon_of_energy_resistance":  "Boon of Energy Resistance",
    "boon_of_fate":               "Boon of Fate",
    "boon_of_irresistible_offense": "Boon of Irresistible Offense",
    "boon_of_recovery":           "Boon of Recovery",
    "boon_of_skill":              "Boon of Skill",
    "boon_of_speed":              "Boon of Speed",
    "boon_of_spell_recall":       "Boon of Spell Recall",
    "boon_of_the_night_spirit":   "Boon of the Night Spirit",
    "boon_of_truesight":          "Boon of Truesight",
}

FEAT_CATEGORIES: dict[str, dict[str, str]] = {
    "origin":         ORIGIN_FEATS,
    "general":        GENERAL_FEATS,
    "fighting_style": FIGHTING_STYLE_FEATS,
    "epic_boon":      EPIC_BOON_FEATS,
}


def feat_display(key: str) -> str:
    for cat in FEAT_CATEGORIES.values():
        if key in cat:
            return cat[key]
    return key


def feat_category(key: str) -> str | None:
    for cat_name, cat_dict in FEAT_CATEGORIES.items():
        if key in cat_dict:
            return cat_name
    return None