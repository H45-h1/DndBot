"""data/spells_srd.py — Catálogo de conjuros del PHB 2024 (subset común).

Cada entrada tiene los campos que el automation_engine necesita para resolver:
  level, school, cast_time, range, components, duration, concentration,
  attack_type ("attack"|"save"|"auto"|None), save_ability, damage, damage_type,
  damage_per_upcast, heal, heal_per_upcast, condition, description.
"""
from __future__ import annotations

SPELLS: dict[str, dict] = {
    # ---- Cantrips (nivel 0) --------------------------------------------
    "fire_bolt": {"name": "Fire Bolt", "level": 0, "school": "Evocation", "cast_time": "action", "range": "120 ft", "components": "V,S", "duration": "Instant", "attack_type": "attack", "damage": "1d10", "damage_type": "fire", "damage_per_upcast": None},
    "eldritch_blast": {"name": "Eldritch Blast", "level": 0, "school": "Evocation", "cast_time": "action", "range": "120 ft", "components": "V,S", "duration": "Instant", "attack_type": "attack", "damage": "1d10", "damage_type": "force", "damage_per_upcast": None, "description": "Multiple beams at higher levels — treat as separate attacks."},
    "sacred_flame": {"name": "Sacred Flame", "level": 0, "school": "Evocation", "cast_time": "action", "range": "60 ft", "components": "V,S", "duration": "Instant", "attack_type": "save", "save_ability": "dex", "damage": "1d8", "damage_type": "radiant", "damage_per_upcast": None},
    "toll_the_dead": {"name": "Toll the Dead", "level": 0, "school": "Necromancy", "cast_time": "action", "range": "60 ft", "components": "V,S", "duration": "Instant", "attack_type": "save", "save_ability": "wis", "damage": "1d8", "damage_type": "necrotic", "damage_per_upcast": None, "description": "1d12 if target is missing HP."},
    "shocking_grasp": {"name": "Shocking Grasp", "level": 0, "school": "Evocation", "cast_time": "action", "range": "Touch", "components": "V,S", "duration": "Instant", "attack_type": "attack", "damage": "1d8", "damage_type": "lightning", "damage_per_upcast": None},
    "ray_of_frost": {"name": "Ray of Frost", "level": 0, "school": "Evocation", "cast_time": "action", "range": "60 ft", "components": "V,S", "duration": "Instant", "attack_type": "attack", "damage": "1d8", "damage_type": "cold", "damage_per_upcast": None, "condition": "speed -10 ft until next turn"},
    "acid_splash": {"name": "Acid Splash", "level": 0, "school": "Conjuration", "cast_time": "action", "range": "60 ft", "components": "V,S", "duration": "Instant", "attack_type": "save", "save_ability": "dex", "damage": "1d6", "damage_type": "acid", "damage_per_upcast": None},
    "poison_spray": {"name": "Poison Spray", "level": 0, "school": "Conjuration", "cast_time": "action", "range": "30 ft", "components": "V,S", "duration": "Instant", "attack_type": "save", "save_ability": "con", "damage": "1d12", "damage_type": "poison", "damage_per_upcast": None},
    "mind_sliver": {"name": "Mind Sliver", "level": 0, "school": "Enchantment", "cast_time": "action", "range": "60 ft", "components": "V", "duration": "Instant", "attack_type": "save", "save_ability": "int", "damage": "1d6", "damage_type": "psychic", "damage_per_upcast": None, "condition": "-1d4 on next save"},
    "vicious_mockery": {"name": "Vicious Mockery", "level": 0, "school": "Enchantment", "cast_time": "action", "range": "60 ft", "components": "V", "duration": "Instant", "attack_type": "save", "save_ability": "wis", "damage": "1d6", "damage_type": "psychic", "damage_per_upcast": None, "condition": "disadvantage on next attack"},
    "guidance": {"name": "Guidance", "level": 0, "school": "Divination", "cast_time": "action", "range": "Touch", "components": "V,S", "duration": "Concentration, up to 1 minute", "concentration": True, "attack_type": "auto", "damage_per_upcast": None, "description": "Add 1d4 to one ability check."},

    # ---- Nivel 1 -------------------------------------------------------
    "magic_missile": {"name": "Magic Missile", "level": 1, "school": "Evocation", "cast_time": "action", "range": "120 ft", "components": "V,S", "duration": "Instant", "attack_type": "auto", "damage": "3d4+3", "damage_type": "force", "damage_per_upcast": "1d4+1"},
    "shield": {"name": "Shield", "level": 1, "school": "Abjuration", "cast_time": "reaction", "range": "Self", "components": "V,S", "duration": "1 round", "attack_type": "auto", "damage_per_upcast": None, "description": "+5 AC until start of next turn."},
    "healing_word": {"name": "Healing Word", "level": 1, "school": "Abjuration", "cast_time": "bonus_action", "range": "60 ft", "components": "V", "duration": "Instant", "attack_type": "auto", "heal": "2d4", "heal_per_upcast": "1d4"},
    "cure_wounds": {"name": "Cure Wounds", "level": 1, "school": "Abjuration", "cast_time": "action", "range": "Touch", "components": "V,S", "duration": "Instant", "attack_type": "auto", "heal": "2d8", "heal_per_upcast": "1d8"},
    "burning_hands": {"name": "Burning Hands", "level": 1, "school": "Evocation", "cast_time": "action", "range": "Self (15-ft cone)", "components": "V,S", "duration": "Instant", "attack_type": "save", "save_ability": "dex", "damage": "3d6", "damage_type": "fire", "damage_per_upcast": "1d6"},
    "chromatic_orb": {"name": "Chromatic Orb", "level": 1, "school": "Evocation", "cast_time": "action", "range": "90 ft", "components": "V,S,M", "duration": "Instant", "attack_type": "attack", "damage": "3d8", "damage_type": "fire", "damage_per_upcast": "1d8"},
    "thunderwave": {"name": "Thunderwave", "level": 1, "school": "Evocation", "cast_time": "action", "range": "Self (15-ft cube)", "components": "V,S", "duration": "Instant", "attack_type": "save", "save_ability": "con", "damage": "2d8", "damage_type": "thunder", "damage_per_upcast": "1d8", "condition": "pushed 10 ft"},
    "sleep": {"name": "Sleep", "level": 1, "school": "Enchantment", "cast_time": "action", "range": "90 ft", "components": "V,S,M", "duration": "1 minute", "attack_type": "auto", "damage": "5d8", "damage_type": "hp-pool", "damage_per_upcast": "2d8", "description": "HP pool; affects creatures whose total HP ≤ roll."},
    "hex": {"name": "Hex", "level": 1, "school": "Enchantment", "cast_time": "bonus_action", "range": "90 ft", "components": "V,S,M", "duration": "Concentration, up to 1 hour", "concentration": True, "attack_type": "auto", "damage": "1d6", "damage_type": "necrotic", "damage_per_upcast": None, "description": "Extra 1d6 necrotic on each hit against target."},
    "hunters_mark": {"name": "Hunter's Mark", "level": 1, "school": "Divination", "cast_time": "bonus_action", "range": "90 ft", "components": "V", "duration": "Concentration, up to 1 hour", "concentration": True, "attack_type": "auto", "damage": "1d6", "damage_type": "force", "damage_per_upcast": None},
    "bless": {"name": "Bless", "level": 1, "school": "Enchantment", "cast_time": "action", "range": "30 ft", "components": "V,S,M", "duration": "Concentration, up to 1 minute", "concentration": True, "attack_type": "auto", "damage_per_upcast": None, "description": "+1d4 to attack rolls and saves for up to 3 creatures."},
    "guiding_bolt": {"name": "Guiding Bolt", "level": 1, "school": "Evocation", "cast_time": "action", "range": "120 ft", "components": "V,S", "duration": "1 round", "attack_type": "attack", "damage": "4d6", "damage_type": "radiant", "damage_per_upcast": "1d6", "condition": "next attack has advantage"},
    "shield_of_faith": {"name": "Shield of Faith", "level": 1, "school": "Abjuration", "cast_time": "bonus_action", "range": "60 ft", "components": "V,S,M", "duration": "Concentration, up to 10 minutes", "concentration": True, "attack_type": "auto", "damage_per_upcast": None, "description": "+2 AC."},
    "faerie_fire": {"name": "Faerie Fire", "level": 1, "school": "Evocation", "cast_time": "action", "range": "60 ft", "components": "V", "duration": "Concentration, up to 1 minute", "concentration": True, "attack_type": "save", "save_ability": "dex", "damage_per_upcast": None, "condition": "attacks against target have advantage"},

    # ---- Nivel 2 -------------------------------------------------------
    "misty_step": {"name": "Misty Step", "level": 2, "school": "Conjuration", "cast_time": "bonus_action", "range": "Self", "components": "V", "duration": "Instant", "attack_type": "auto", "damage_per_upcast": None, "description": "Teleport up to 30 ft."},
    "scorching_ray": {"name": "Scorching Ray", "level": 2, "school": "Evocation", "cast_time": "action", "range": "120 ft", "components": "V,S", "duration": "Instant", "attack_type": "attack", "damage": "2d6", "damage_type": "fire", "damage_per_upcast": "1 ray", "description": "3 rays, roll attack for each."},
    "mirror_image": {"name": "Mirror Image", "level": 2, "school": "Illusion", "cast_time": "action", "range": "Self", "components": "V,S", "duration": "1 minute", "attack_type": "auto", "damage_per_upcast": None},
    "invisibility": {"name": "Invisibility", "level": 2, "school": "Illusion", "cast_time": "action", "range": "Touch", "components": "V,S,M", "duration": "Concentration, up to 1 hour", "concentration": True, "attack_type": "auto", "damage_per_upcast": None},
    "hold_person": {"name": "Hold Person", "level": 2, "school": "Enchantment", "cast_time": "action", "range": "60 ft", "components": "V,S,M", "duration": "Concentration, up to 1 minute", "concentration": True, "attack_type": "save", "save_ability": "wis", "damage_per_upcast": None, "condition": "paralyzed"},
    "web": {"name": "Web", "level": 2, "school": "Conjuration", "cast_time": "action", "range": "60 ft", "components": "V,S,M", "duration": "Concentration, up to 1 hour", "concentration": True, "attack_type": "save", "save_ability": "dex", "damage_per_upcast": None, "condition": "restrained"},
    "shatter": {"name": "Shatter", "level": 2, "school": "Evocation", "cast_time": "action", "range": "60 ft", "components": "V,S,M", "duration": "Instant", "attack_type": "save", "save_ability": "con", "damage": "3d8", "damage_type": "thunder", "damage_per_upcast": "1d8"},
    "spiritual_weapon": {"name": "Spiritual Weapon", "level": 2, "school": "Evocation", "cast_time": "bonus_action", "range": "60 ft", "components": "V,S", "duration": "1 minute", "attack_type": "attack", "damage": "1d8", "damage_type": "force", "damage_per_upcast": "1d8"},
    "aid": {"name": "Aid", "level": 2, "school": "Abjuration", "cast_time": "action", "range": "30 ft", "components": "V,S,M", "duration": "8 hours", "attack_type": "auto", "damage_per_upcast": None, "description": "+5 max HP for 3 creatures; +5 per upcast level."},
    "darkness": {"name": "Darkness", "level": 2, "school": "Evocation", "cast_time": "action", "range": "60 ft", "components": "V,M", "duration": "Concentration, up to 10 minutes", "concentration": True, "attack_type": "auto", "damage_per_upcast": None},

    # ---- Nivel 3 -------------------------------------------------------
    "fireball": {"name": "Fireball", "level": 3, "school": "Evocation", "cast_time": "action", "range": "150 ft", "components": "V,S,M", "duration": "Instant", "attack_type": "save", "save_ability": "dex", "damage": "8d6", "damage_type": "fire", "damage_per_upcast": "1d6"},
    "lightning_bolt": {"name": "Lightning Bolt", "level": 3, "school": "Evocation", "cast_time": "action", "range": "Self (100-ft line)", "components": "V,S,M", "duration": "Instant", "attack_type": "save", "save_ability": "dex", "damage": "8d6", "damage_type": "lightning", "damage_per_upcast": "1d6"},
    "counterspell": {"name": "Counterspell", "level": 3, "school": "Abjuration", "cast_time": "reaction", "range": "60 ft", "components": "S", "duration": "Instant", "attack_type": "auto", "damage_per_upcast": None},
    "dispel_magic": {"name": "Dispel Magic", "level": 3, "school": "Abjuration", "cast_time": "action", "range": "120 ft", "components": "V,S", "duration": "Instant", "attack_type": "auto", "damage_per_upcast": None},
    "fly": {"name": "Fly", "level": 3, "school": "Transmutation", "cast_time": "action", "range": "Touch", "components": "V,S,M", "duration": "Concentration, up to 10 minutes", "concentration": True, "attack_type": "auto", "damage_per_upcast": None, "description": "Fly speed 60 ft."},
    "haste": {"name": "Haste", "level": 3, "school": "Transmutation", "cast_time": "action", "range": "30 ft", "components": "V,S,M", "duration": "Concentration, up to 1 minute", "concentration": True, "attack_type": "auto", "damage_per_upcast": None},
    "hypnotic_pattern": {"name": "Hypnotic Pattern", "level": 3, "school": "Illusion", "cast_time": "action", "range": "120 ft", "components": "S,M", "duration": "Concentration, up to 1 minute", "concentration": True, "attack_type": "save", "save_ability": "wis", "damage_per_upcast": None, "condition": "charmed and incapacitated"},
    "revivify": {"name": "Revivify", "level": 3, "school": "Necromancy", "cast_time": "action", "range": "Touch", "components": "V,S,M", "duration": "Instant", "attack_type": "auto", "damage_per_upcast": None, "description": "Return to life with 1 HP."},
    "spirit_guardians": {"name": "Spirit Guardians", "level": 3, "school": "Conjuration", "cast_time": "action", "range": "Self (15-ft radius)", "components": "V,S,M", "duration": "Concentration, up to 10 minutes", "concentration": True, "attack_type": "save", "save_ability": "wis", "damage": "3d8", "damage_type": "radiant", "damage_per_upcast": "1d8", "condition": "speed halved"},
    "slow": {"name": "Slow", "level": 3, "school": "Transmutation", "cast_time": "action", "range": "120 ft", "components": "V,S,M", "duration": "Concentration, up to 1 minute", "concentration": True, "attack_type": "save", "save_ability": "wis", "damage_per_upcast": None},

    # ---- Nivel 4 -------------------------------------------------------
    "polymorph": {"name": "Polymorph", "level": 4, "school": "Transmutation", "cast_time": "action", "range": "60 ft", "components": "V,S,M", "duration": "Concentration, up to 1 hour", "concentration": True, "attack_type": "save", "save_ability": "wis", "damage_per_upcast": None},
    "greater_invisibility": {"name": "Greater Invisibility", "level": 4, "school": "Illusion", "cast_time": "action", "range": "Touch", "components": "V,S", "duration": "Concentration, up to 1 minute", "concentration": True, "attack_type": "auto", "damage_per_upcast": None},
    "dimension_door": {"name": "Dimension Door", "level": 4, "school": "Conjuration", "cast_time": "action", "range": "500 ft", "components": "V", "duration": "Instant", "attack_type": "auto", "damage_per_upcast": None},
    "banishment": {"name": "Banishment", "level": 4, "school": "Abjuration", "cast_time": "action", "range": "60 ft", "components": "V,S,M", "duration": "Concentration, up to 1 minute", "concentration": True, "attack_type": "save", "save_ability": "cha", "damage_per_upcast": None, "description": "Target banished to another plane; upcast +1 target."},
    "wall_of_fire": {"name": "Wall of Fire", "level": 4, "school": "Evocation", "cast_time": "action", "range": "120 ft", "components": "V,S,M", "duration": "Concentration, up to 1 minute", "concentration": True, "attack_type": "save", "save_ability": "dex", "damage": "5d8", "damage_type": "fire", "damage_per_upcast": "1d8"},
    "blight": {"name": "Blight", "level": 4, "school": "Necromancy", "cast_time": "action", "range": "30 ft", "components": "V,S", "duration": "Instant", "attack_type": "save", "save_ability": "con", "damage": "8d8", "damage_type": "necrotic", "damage_per_upcast": "1d8"},

    # ---- Nivel 5 -------------------------------------------------------
    "wall_of_force": {"name": "Wall of Force", "level": 5, "school": "Evocation", "cast_time": "action", "range": "120 ft", "components": "V,S,M", "duration": "Concentration, up to 10 minutes", "concentration": True, "attack_type": "auto", "damage_per_upcast": None},
    "hold_monster": {"name": "Hold Monster", "level": 5, "school": "Enchantment", "cast_time": "action", "range": "90 ft", "components": "V,S,M", "duration": "Concentration, up to 1 minute", "concentration": True, "attack_type": "save", "save_ability": "wis", "damage_per_upcast": None, "condition": "paralyzed"},
    "mass_cure_wounds": {"name": "Mass Cure Wounds", "level": 5, "school": "Abjuration", "cast_time": "action", "range": "60 ft", "components": "V,S", "duration": "Instant", "attack_type": "auto", "heal": "5d8", "heal_per_upcast": "1d8"},
    "cone_of_cold": {"name": "Cone of Cold", "level": 5, "school": "Evocation", "cast_time": "action", "range": "Self (60-ft cone)", "components": "V,S,M", "duration": "Instant", "attack_type": "save", "save_ability": "con", "damage": "8d8", "damage_type": "cold", "damage_per_upcast": "1d8"},
    "flame_strike": {"name": "Flame Strike", "level": 5, "school": "Evocation", "cast_time": "action", "range": "60 ft", "components": "V,S,M", "duration": "Instant", "attack_type": "save", "save_ability": "dex", "damage": "5d6", "damage_type": "fire+radiant", "damage_per_upcast": "1d6"},
}


def resolve_spell(text: str) -> str | None:
    t = text.strip().lower().replace(" ", "_").replace("-", "_").replace("'", "")
    if t in SPELLS:
        return t
    for key, s in SPELLS.items():
        if s["name"].lower() == text.strip().lower():
            return key
    return None