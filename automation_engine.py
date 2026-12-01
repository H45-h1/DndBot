"""automation_engine.py — Ejecuta ataques y conjuros con dados.

Fase 3 (este archivo): ejecución standalone (sin target).
Fase 4 extenderá con `-t <target>` para comparar AC, aplicar resistencias y HP.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from data.spells_srd import SPELLS
from data.weapons import WEAPONS
from dice_engine import Advantage, DiceEngine, RollResult
from models.character import Character


# ---------------------------------------------------------------------------
# Helpers de dados
# ---------------------------------------------------------------------------
_DICE_RE = re.compile(r"(\d+)d(\d+)([\+\-]\d+)?$")


def _parse_dice(s: str) -> tuple[int, int, int]:
    m = _DICE_RE.match(s.strip())
    if not m:
        return (0, 0, 0)
    n = int(m.group(1)); sides = int(m.group(2)); mod = int(m.group(3) or 0)
    return (n, sides, mod)


def _double_dice(dice: str) -> str:
    """'1d8' -> '2d8', '2d6+3' -> '4d6+3'."""
    n, sides, mod = _parse_dice(dice)
    if n == 0:
        return dice
    return f"{n*2}d{sides}{mod:+d}" if mod else f"{n*2}d{sides}"


def _scale_dice(base: str, per_level: str, levels_up: int) -> str:
    """base + per_level*levels_up. Preserves dice sides (should match)."""
    bn, bs, bm = _parse_dice(base)
    pn, ps, pm = _parse_dice(per_level)
    if bn == 0 or pn == 0:
        return base
    return f"{bn + pn*levels_up}d{bs}{bm + pm*levels_up:+d}"


def _join_dice(*parts: str) -> str:
    """Join multiple dice expressions: '1d8' + '1d6+2' -> '1d8 + 1d6+2'."""
    return " + ".join(f"({p})" for p in parts if p)


# ---------------------------------------------------------------------------
# Resultados
# ---------------------------------------------------------------------------
@dataclass
class AttackResult:
    hit_roll: RollResult
    damage_roll: RollResult | None
    damage_type: str
    mastery: str | None
    proficient: bool
    ability_used: str
    magic_bonus: int
    hit: bool | None = None           # None en Phase 3 (no target)
    target_label: str | None = None


@dataclass
class SpellResult:
    spell: dict
    cast_at_level: int
    slot_consumed: str | None        # "spell" | "pact" | "cantrip" | None
    attack_roll: RollResult | None
    damage_roll: RollResult | None
    heal_roll: RollResult | None
    save_dc: int | None
    save_ability: str | None
    concentration: bool
    condition: str | None
    notes: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Motor
# ---------------------------------------------------------------------------
class AutomationEngine:
    def __init__(self, dice: DiceEngine | None = None) -> None:
        self.dice = dice or DiceEngine()

    # ---- utilidades ---------------------------------------------------
    @staticmethod
    def _proficient_with(char: Character, category: str, weapon_name: str) -> bool:
        profs = [p.lower() for p in char.proficiencies.get("weapons", [])]
        if weapon_name.lower() in profs:
            return True
        if "simple" in profs and "simple" in category:
            return True
        if "martial" in profs and "martial" in category:
            return True
        return False

    @staticmethod
    def _attack_ability(char: Character, weapon: dict) -> str:
        props = weapon.get("properties", [])
        category = weapon.get("category", "")
        if "finesse" in props:
            return "dex" if char.abilities["dex"] >= char.abilities["str"] else "str"
        if "ranged" in category:
            return "dex"
        return "str"

    # ---- armas --------------------------------------------------------
    def execute_attack(
        self,
        char: Character,
        weapon_key_or_dict: str | dict,
        *,
        advantage: Advantage = Advantage.NONE,
        bonus_hit: int = 0,
        extra_damage: str | None = None,
        extra_damage_type: str | None = None,
        magic_bonus: int = 0,
        ability_override: str | None = None,
    ) -> AttackResult:
        if isinstance(weapon_key_or_dict, dict):
            weapon = weapon_key_or_dict
        else:
            key = weapon_key_or_dict.lower().replace(" ", "_")
            if key not in WEAPONS:
                raise ValueError(f"Unknown weapon: {weapon_key_or_dict}")
            weapon = WEAPONS[key]

        ability = ability_override or self._attack_ability(char, weapon)
        ability_mod = char.modifier(ability)
        proficient = self._proficient_with(char, weapon["category"], weapon["name"])
        prof_bonus = char.prof_bonus if proficient else 0
        magic_bonus = int(magic_bonus or 0)

        hit_bonus = ability_mod + prof_bonus + magic_bonus + bonus_hit
        hit_expr = f"1d20{hit_bonus:+d}" if hit_bonus else "1d20"
        hit_result = self.dice.roll(hit_expr, advantage=advantage)

        damage_dice = weapon["damage"]
        if hit_result.crit == 1:
            damage_dice = _double_dice(damage_dice)
        damage_mod = ability_mod + magic_bonus

        damage_parts = [damage_dice]
        if damage_mod:
            damage_parts.append(f"{damage_mod:+d}")
        if extra_damage:
            extra = _double_dice(extra_damage) if hit_result.crit == 1 else extra_damage
            damage_parts.append(extra)

        damage_expr = " + ".join(damage_parts)
        damage_result = self.dice.roll(damage_expr)

        return AttackResult(
            hit_roll=hit_result,
            damage_roll=damage_result,
            damage_type=weapon["damage_type"],
            mastery=weapon.get("mastery"),
            proficient=proficient,
            ability_used=ability,
            magic_bonus=magic_bonus,
        )

    # ---- conjuros -----------------------------------------------------
    def execute_spell(
        self,
        char: Character,
        spell_key: str,
        *,
        cast_at_level: int | None = None,
        advantage: Advantage = Advantage.NONE,
        bonus_hit: int = 0,
        bonus_damage: str | None = None,
    ) -> SpellResult:
        spell = SPELLS.get(spell_key)
        if spell is None:
            raise ValueError(f"Unknown spell: {spell_key}")

        base_level = spell["level"]
        target_level = cast_at_level if cast_at_level is not None else base_level
        if target_level < base_level:
            raise ValueError(
                f"{spell['name']} is level {base_level}; can't cast at level {target_level}."
            )

        # ---- consumo de slot ----------------------------------------
        slot_consumed: str | None = None
        if base_level == 0:
            slot_consumed = "cantrip"
        else:
            if not char.spellcasting_ability:
                raise ValueError(f"{char.name} can't cast spells (no spellcasting ability).")
            slot_key = str(target_level)
            slot = char.spell_slots.get(slot_key)

            # Try pact magic fallback for warlocks
            if (slot is None or slot["current"] <= 0) and char.pact_slots:
                if (char.pact_slots.get("current", 0) > 0
                        and char.pact_slots["level"] >= base_level):
                    char.pact_slots["current"] -= 1
                    slot_consumed = "pact"
                else:
                    raise ValueError(
                        f"No level {target_level} slots available (pact exhausted)."
                    )
            elif slot is not None and slot["current"] > 0:
                slot["current"] -= 1
                slot_consumed = "spell"
            else:
                raise ValueError(f"No level {target_level} slots available.")

        # ---- escalado de daño ---------------------------------------
        levels_up = max(0, target_level - base_level)
        damage_dice = spell.get("damage")
        if damage_dice and spell.get("damage_per_upcast") and levels_up > 0:
            damage_dice = _scale_dice(
                damage_dice, spell["damage_per_upcast"], levels_up
            )
        if bonus_damage:
            damage_dice = _join_dice(damage_dice, bonus_damage) if damage_dice else bonus_damage

        # ---- lanzamiento --------------------------------------------
        attack_roll: RollResult | None = None
        damage_roll: RollResult | None = None
        heal_roll: RollResult | None = None
        save_dc: int | None = None
        save_ability: str | None = None

        atk_type = spell.get("attack_type")

        if atk_type == "attack":
            spell_mod = char.modifier(char.spellcasting_ability)
            hit_bonus = char.prof_bonus + spell_mod + bonus_hit
            hit_expr = f"1d20{hit_bonus:+d}" if hit_bonus else "1d20"
            attack_roll = self.dice.roll(hit_expr, advantage=advantage)
            if damage_dice:
                dmg = _double_dice(damage_dice) if attack_roll.crit == 1 else damage_dice
                damage_roll = self.dice.roll(dmg)

        elif atk_type == "save":
            spell_mod = char.modifier(char.spellcasting_ability)
            save_dc = 8 + char.prof_bonus + spell_mod
            save_ability = spell.get("save_ability")
            if damage_dice:
                damage_roll = self.dice.roll(damage_dice)

        elif atk_type == "auto":
            if damage_dice:
                damage_roll = self.dice.roll(damage_dice)

        # Healing
        heal_dice = spell.get("heal")
        if heal_dice and spell.get("heal_per_upcast") and levels_up > 0:
            heal_dice = _scale_dice(heal_dice, spell["heal_per_upcast"], levels_up)
        if heal_dice:
            heal_roll = self.dice.roll(heal_dice)

        notes = []
        if spell.get("concentration"):
            notes.append("⚠️ Requires concentration.")
        if spell.get("description"):
            notes.append(spell["description"])

        return SpellResult(
            spell=spell,
            cast_at_level=target_level,
            slot_consumed=slot_consumed,
            attack_roll=attack_roll,
            damage_roll=damage_roll,
            heal_roll=heal_roll,
            save_dc=save_dc,
            save_ability=save_ability,
            concentration=bool(spell.get("concentration")),
            condition=spell.get("condition"),
            notes=notes,
        )

    # ---- helpers públicos ---------------------------------------------
    @staticmethod
    def resolve_weapon_key(text: str) -> str | None:
        from data.weapons import resolve_weapon
        return resolve_weapon(text)

    @staticmethod
    def resolve_spell_key(text: str) -> str | None:
        from data.spells_srd import resolve_spell
        return resolve_spell(text)