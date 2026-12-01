"""data/weapons.py — Armas del PHB 2024 (cap. 6) con maestrías."""
from __future__ import annotations

WEAPONS: dict[str, dict] = {
    # ---- Simples cuerpo a cuerpo ----------------------------------------
    "club":         {"name": "Club", "category": "simple_melee", "damage": "1d4", "damage_type": "bludgeoning", "properties": ["light"], "mastery": "Slow"},
    "dagger":       {"name": "Dagger", "category": "simple_melee", "damage": "1d4", "damage_type": "piercing", "properties": ["finesse", "light", "thrown"], "mastery": "Nick", "range": "20/60"},
    "greatclub":    {"name": "Greatclub", "category": "simple_melee", "damage": "1d8", "damage_type": "bludgeoning", "properties": ["two-handed"], "mastery": "Push"},
    "handaxe":      {"name": "Handaxe", "category": "simple_melee", "damage": "1d6", "damage_type": "slashing", "properties": ["light", "thrown"], "mastery": "Vex", "range": "20/60"},
    "javelin":      {"name": "Javelin", "category": "simple_melee", "damage": "1d6", "damage_type": "piercing", "properties": ["thrown"], "mastery": "Slow", "range": "30/120"},
    "light_hammer": {"name": "Light Hammer", "category": "simple_melee", "damage": "1d4", "damage_type": "bludgeoning", "properties": ["light", "thrown"], "mastery": "Nick", "range": "20/60"},
    "mace":         {"name": "Mace", "category": "simple_melee", "damage": "1d6", "damage_type": "bludgeoning", "properties": [], "mastery": "Sap"},
    "quarterstaff": {"name": "Quarterstaff", "category": "simple_melee", "damage": "1d6", "damage_type": "bludgeoning", "properties": ["versatile"], "versatile_damage": "1d8", "mastery": "Topple"},
    "sickle":       {"name": "Sickle", "category": "simple_melee", "damage": "1d4", "damage_type": "slashing", "properties": ["light"], "mastery": "Nick"},
    "spear":        {"name": "Spear", "category": "simple_melee", "damage": "1d6", "damage_type": "piercing", "properties": ["thrown", "versatile"], "versatile_damage": "1d8", "mastery": "Sap", "range": "20/60"},

    # ---- Simples a distancia -------------------------------------------
    "dart":           {"name": "Dart", "category": "simple_ranged", "damage": "1d4", "damage_type": "piercing", "properties": ["finesse", "thrown"], "mastery": "Vex", "range": "20/60"},
    "light_crossbow": {"name": "Light Crossbow", "category": "simple_ranged", "damage": "1d8", "damage_type": "piercing", "properties": ["ammunition", "loading", "two-handed"], "mastery": "Slow", "range": "80/320"},
    "shortbow":       {"name": "Shortbow", "category": "simple_ranged", "damage": "1d6", "damage_type": "piercing", "properties": ["ammunition", "two-handed"], "mastery": "Vex", "range": "80/320"},
    "sling":          {"name": "Sling", "category": "simple_ranged", "damage": "1d4", "damage_type": "bludgeoning", "properties": ["ammunition"], "mastery": "Slow", "range": "30/120"},

    # ---- Marciales cuerpo a cuerpo -------------------------------------
    "battleaxe":  {"name": "Battleaxe", "category": "martial_melee", "damage": "1d8", "damage_type": "slashing", "properties": ["versatile"], "versatile_damage": "1d10", "mastery": "Topple"},
    "flail":      {"name": "Flail", "category": "martial_melee", "damage": "1d8", "damage_type": "bludgeoning", "properties": [], "mastery": "Sap"},
    "glaive":     {"name": "Glaive", "category": "martial_melee", "damage": "1d10", "damage_type": "slashing", "properties": ["heavy", "reach", "two-handed"], "mastery": "Graze"},
    "greataxe":   {"name": "Greataxe", "category": "martial_melee", "damage": "1d12", "damage_type": "slashing", "properties": ["heavy", "two-handed"], "mastery": "Cleave"},
    "greatsword": {"name": "Greatsword", "category": "martial_melee", "damage": "2d6", "damage_type": "slashing", "properties": ["heavy", "two-handed"], "mastery": "Graze"},
    "halberd":    {"name": "Halberd", "category": "martial_melee", "damage": "1d10", "damage_type": "slashing", "properties": ["heavy", "reach", "two-handed"], "mastery": "Cleave"},
    "longsword":  {"name": "Longsword", "category": "martial_melee", "damage": "1d8", "damage_type": "slashing", "properties": ["versatile"], "versatile_damage": "1d10", "mastery": "Sap"},
    "maul":       {"name": "Maul", "category": "martial_melee", "damage": "2d6", "damage_type": "bludgeoning", "properties": ["heavy", "two-handed"], "mastery": "Topple"},
    "morningstar":{"name": "Morningstar", "category": "martial_melee", "damage": "1d8", "damage_type": "piercing", "properties": [], "mastery": "Sap"},
    "pike":       {"name": "Pike", "category": "martial_melee", "damage": "1d10", "damage_type": "piercing", "properties": ["heavy", "reach", "two-handed"], "mastery": "Push"},
    "rapier":     {"name": "Rapier", "category": "martial_melee", "damage": "1d8", "damage_type": "piercing", "properties": ["finesse"], "mastery": "Vex"},
    "scimitar":   {"name": "Scimitar", "category": "martial_melee", "damage": "1d6", "damage_type": "slashing", "properties": ["finesse", "light"], "mastery": "Nick"},
    "shortsword": {"name": "Shortsword", "category": "martial_melee", "damage": "1d6", "damage_type": "piercing", "properties": ["finesse", "light"], "mastery": "Vex"},
    "trident":    {"name": "Trident", "category": "martial_melee", "damage": "1d8", "damage_type": "piercing", "properties": ["thrown", "versatile"], "versatile_damage": "1d10", "mastery": "Topple", "range": "20/60"},
    "warhammer":  {"name": "Warhammer", "category": "martial_melee", "damage": "1d8", "damage_type": "bludgeoning", "properties": ["versatile"], "versatile_damage": "1d10", "mastery": "Push"},
    "war_pick":   {"name": "War Pick", "category": "martial_melee", "damage": "1d8", "damage_type": "piercing", "properties": ["versatile"], "versatile_damage": "1d10", "mastery": "Sap"},
    "whip":       {"name": "Whip", "category": "martial_melee", "damage": "1d4", "damage_type": "slashing", "properties": ["finesse", "reach"], "mastery": "Slow"},

    # ---- Marciales a distancia ------------------------------------------
    "blowgun":       {"name": "Blowgun", "category": "martial_ranged", "damage": "1", "damage_type": "piercing", "properties": ["ammunition", "loading"], "mastery": "Vex", "range": "25/100"},
    "hand_crossbow": {"name": "Hand Crossbow", "category": "martial_ranged", "damage": "1d6", "damage_type": "piercing", "properties": ["ammunition", "light", "loading"], "mastery": "Vex", "range": "30/120"},
    "heavy_crossbow":{"name": "Heavy Crossbow", "category": "martial_ranged", "damage": "1d10", "damage_type": "piercing", "properties": ["ammunition", "heavy", "loading", "two-handed"], "mastery": "Push", "range": "100/400"},
    "longbow":       {"name": "Longbow", "category": "martial_ranged", "damage": "1d8", "damage_type": "piercing", "properties": ["ammunition", "heavy", "two-handed"], "mastery": "Slow", "range": "150/600"},
}


def resolve_weapon(text: str) -> str | None:
    t = text.strip().lower().replace(" ", "_").replace("-", "_")
    if t in WEAPONS:
        return t
    # Try matching by display name
    for key, w in WEAPONS.items():
        if w["name"].lower() == text.strip().lower():
            return key
    return None