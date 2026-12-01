"""models/builder.py — Reglas del PHB 2024 aplicadas al modelo."""
from __future__ import annotations

from data.classes import CLASSES, resolve_class
from data.species import SPECIES, resolve_species
from data.backgrounds import BACKGROUNDS, resolve_background
from data.feats import feat_display
from data.spell_slots import spell_slots_for, pact_slots_for
from data.constants import (
    ABILITY_NAMES, CLASS_PRIORITY, POINT_BUY_COST,
    normalize_ability, normalize_skill,
)
from models.character import Character, ability_modifier, max_hp_for


def apply_class(c: Character, class_key: str) -> None:
    key = resolve_class(class_key)
    if key is None:
        raise ValueError(f"Unknown class: {class_key}")
    cd = CLASSES[key]
    c.class_ = key
    c.hit_die = cd.hit_die
    c.hit_dice_total = max(1, c.level)
    c.hit_dice_remaining = max(1, c.level)
    c.save_proficiencies = list(cd.saves)
    c.spellcasting_ability = cd.spellcasting or ""
    c.proficiencies["armor"] = list(cd.armor)
    c.proficiencies["weapons"] = list(cd.weapons)
    bg_tools = [t for t in c.proficiencies.get("tools", []) if t.startswith("background:")]
    c.proficiencies["tools"] = list(cd.tools) + bg_tools
    c.spell_slots = spell_slots_for(key, c.level)
    new_pact = pact_slots_for(key, c.level)
    if new_pact:
        new_pact["current"] = new_pact["slots"]
    c.pact_slots = new_pact
    con_mod = ability_modifier(c.abilities.get("con", 10))
    c.hp_max = max_hp_for(c.level, c.hit_die, con_mod)
    if c.hp_current == 0:
        c.hp_current = c.hp_max


def apply_species(
    c: Character, species_key: str, choice_key: str | None = None
) -> None:
    key = resolve_species(species_key)
    if key is None:
        raise ValueError(f"Unknown species: {species_key}")
    sp = SPECIES[key]

    # Base
    c.species = key
    c.species_choice = ""
    c.speed = sp.speed
    c.darkvision = sp.darkvision_ft
    c.damage_resistances = list(sp.resistances)
    c.species_traits = list(sp.traits)

    # Elección (linaje/legado/ascendencia)
    if sp.choices:
        if choice_key:
            ck = choice_key.strip().lower()
            if ck not in sp.choices:
                opts = ", ".join(sp.choices)
                raise ValueError(
                    f"Unknown {sp.choice_label} `{choice_key}`. Valid: {opts}"
                )
            sc = sp.choices[ck]
            c.species_choice = ck
            if sc.darkvision_ft > 0:
                c.darkvision = sc.darkvision_ft
            if sc.speed_override > 0:
                c.speed = sc.speed_override
            if sc.resistances:
                c.damage_resistances = list(sc.resistances)
            if sc.extra_traits:
                c.species_traits.extend(sc.extra_traits)
    elif choice_key:
        raise ValueError(f"{sp.name_es} has no sub-choices.")


def apply_background(c: Character, bg_key: str) -> None:
    key = resolve_background(bg_key)
    if key is None:
        raise ValueError(f"Unknown background: {bg_key}")
    bg = BACKGROUNDS[key]
    c.background = key
    c.background_skills = list(bg.skills)
    c.background_tool = bg.tool
    c.origin_feat = bg.origin_feat
    c.background_equipment = bg.equipment

    merged = set(c.skill_proficiencies)
    merged.update(bg.skills)
    c.skill_proficiencies = sorted(merged)

    existing = [t for t in c.proficiencies.get("tools", []) if not t.startswith("background:")]
    existing.append(f"background:{bg.tool}")
    c.proficiencies["tools"] = existing

    if not any(f.get("name") == feat_display(bg.origin_feat) for f in c.feats):
        c.feats.append({"name": feat_display(bg.origin_feat), "level": 1})


def apply_asi_from_background(
    c: Character, distribution: list[tuple[str, int]],
) -> None:
    if not distribution:
        raise ValueError("Distribution empty")
    total = sum(n for _, n in distribution)
    if total != 3:
        raise ValueError(f"Background grants +3 total, got +{total}")
    counts = sorted((n for _, n in distribution), reverse=True)
    if counts not in ([2, 1], [1, 1, 1]):
        raise ValueError("Must be +2/+1 or +1/+1/+1")
    for ab, n in distribution:
        key = normalize_ability(ab)
        if key is None:
            raise ValueError(f"Unknown ability: {ab}")
        c.abilities[key] = min(20, c.abilities.get(key, 10) + n)


def apply_ac_default(c: Character) -> None:
    dex_mod = ability_modifier(c.abilities.get("dex", 10))
    c.ac = max(1, 10 + dex_mod)


def set_level(c: Character, level: int) -> None:
    c.level = max(1, min(20, level))
    if c.class_:
        apply_class(c, c.class_)


def full_rebuild(c: Character) -> None:
    if c.class_:
        apply_class(c, c.class_)
    if c.species:
        apply_species(c, c.species, c.species_choice or None)
    if c.background:
        apply_background(c, c.background)
    c.hp_current = min(c.hp_current if c.hp_current else c.hp_max, c.hp_max)


def assign_scores_by_priority(scores: list[int], class_key: str) -> dict[str, int]:
    order = CLASS_PRIORITY.get(class_key, list(ABILITY_NAMES))
    scores = sorted(scores, reverse=True)
    return {ab: scores[i] for i, ab in enumerate(order)}


def point_buy_cost(scores: dict[str, int]) -> int:
    total = 0
    for ab in ABILITY_NAMES:
        v = scores[ab]
        if v not in POINT_BUY_COST:
            raise ValueError(f"Score {v} out of 8-15 range for point buy")
        total += POINT_BUY_COST[v]
    return total