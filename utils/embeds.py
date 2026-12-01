"""utils/embeds.py — Embeds de Discord."""
from __future__ import annotations

import discord

from dice_engine import Advantage, RollResult
from data.classes import CLASSES
from data.species import SPECIES
from data.backgrounds import BACKGROUNDS
from data.constants import ABILITY_NAMES, SKILL_ABILITY
from data.locales import t
from models.character import Character

_COLOR_DEFAULT = 0x5865F2
_COLOR_CRIT = 0x57F287
_COLOR_FUMBLE = 0xED4245


def roll_embed(result: RollResult, author: discord.abc.User | None = None) -> discord.Embed:
    color = _COLOR_CRIT if result.crit == 1 else (_COLOR_FUMBLE if result.crit == -1 else _COLOR_DEFAULT)
    title = f"🎲 {result.expression}"
    if result.advantage == Advantage.ADV:  title += "  · *Advantage*"
    elif result.advantage == Advantage.DIS: title += "  · *Disadvantage*"
    embed = discord.Embed(title=title, color=color)
    if result.format_breakdown():
        embed.add_field(name="Dice", value=result.format_breakdown(), inline=False)
    line = f"## {result.total}"
    if result.crit == 1:  line += "  🎯 **CRIT!**"
    elif result.crit == -1: line += "  💀 **CRIT MISS**"
    embed.add_field(name="Total", value=line, inline=False)
    if author is not None:
        embed.set_footer(text=f"Rolled by {author.display_name}")
    return embed


def _hp_bar(current: int, maximum: int, width: int = 12) -> str:
    if maximum <= 0: return "—"
    filled = max(0, min(width, round(width * current / maximum)))
    return "█" * filled + "░" * (width - filled)


def _species_display(character: Character) -> str:
    sp = SPECIES.get(character.species)
    if not sp:
        return "?"
    label = sp.name_es
    if character.species_choice and character.species_choice in sp.choices:
        label += f" ({sp.choices[character.species_choice].name_es})"
    return label


def character_sheet_embed(character: Character, is_active: bool = False, lang: str = "en") -> discord.Embed:
    title = f"📜 {character.name}"
    if is_active: 
        title += f" *{t(lang, 'sheet_active')}*"
    embed = discord.Embed(title=title, color=_COLOR_DEFAULT)

    cls = CLASSES.get(character.class_)
    bg = BACKGROUNDS.get(character.background)
    ident_bits = []
    if cls:
        cls_bit = f"**{cls.name_es} {character.level}**"
        if character.subclass:
            cls_bit += f" *({character.subclass})*"
        ident_bits.append(cls_bit)
    if character.species:
        ident_bits.append(_species_display(character))
    if bg:
        ident_bits.append(bg.name_es)
    if ident_bits:
        embed.description = " · ".join(ident_bits)
    if character.alignment:
        embed.description = (embed.description or "") + f"\n*{character.alignment}*"

    hp_line = f"{character.hp_current}/{character.hp_max} `{_hp_bar(character.hp_current, character.hp_max)}`"
    if character.hp_temp: hp_line += f" (+{character.hp_temp} temp)"
    embed.add_field(name=t(lang, "sheet_hp"), value=hp_line, inline=False)

    embed.add_field(name=t(lang, "sheet_ac"), value=str(character.ac), inline=True)
    embed.add_field(name=t(lang, "sheet_speed"), value=f"{character.speed} ft", inline=True)
    embed.add_field(name=t(lang, "sheet_prof"), value=f"+{character.prof_bonus}", inline=True)
    
    if character.hit_die:
        embed.add_field(
            name=t(lang, "sheet_hit_dice"),
            value=f"{character.hit_dice_remaining}/{character.hit_dice_total} ({character.hit_die})",
            inline=True,
        )
    if character.darkvision:
        embed.add_field(name=t(lang, "sheet_darkvision"), value=f"{character.darkvision} ft", inline=True)
    if character.spellcasting_ability:
        ab = character.spellcasting_ability.upper()
        mod = character.modifier(character.spellcasting_ability)
        dc = 8 + character.prof_bonus + mod
        embed.add_field(
            name=t(lang, "sheet_spellcasting"),
            value=f"{ab} · mod {mod:+d} · DC {dc}",
            inline=True,
        )

    ab_lines = []
    for ab in ABILITY_NAMES:
        s = character.abilities.get(ab, 10)
        m = character.modifier(ab)
        ab_lines.append(f"{ab.upper():>3}  {s:>2}  ({m:+d})")
    embed.add_field(name=t(lang, "sheet_abilities"), value="```\n" + "\n".join(ab_lines) + "\n```", inline=False)

    save_lines = []
    for ab in ABILITY_NAMES:
        m = character.save_modifier(ab)
        marker = "★" if ab in character.save_proficiencies else " "
        save_lines.append(f"{marker} {ab.upper():>3}  {m:+d}")
    embed.add_field(name=t(lang, "sheet_saves"), value="```\n" + "\n".join(save_lines) + "\n```", inline=True)

    skill_lines = []
    for skill in sorted(SKILL_ABILITY.keys()):
        m = character.skill_modifier(skill)
        marker = "◆" if skill in character.skill_expertise else ("★" if skill in character.skill_proficiencies else " ")
        skill_lines.append(f"{marker} {skill.title():<16} {m:+d}")
    embed.add_field(name=t(lang, "sheet_skills"), value="```\n" + "\n".join(skill_lines) + "\n```", inline=True)

    if character.spell_slots:
        slot_lines = [f"L{lvl}: {s.get('current',0)}/{s.get('max',0)}"
                      for lvl, s in sorted(character.spell_slots.items(), key=lambda kv: int(kv[0]))]
        embed.add_field(name=t(lang, "sheet_slots"), value="\n".join(slot_lines), inline=True)
    if character.pact_slots:
        embed.add_field(
            name=t(lang, "sheet_pact"),
            value=f"{character.pact_slots['slots']} × L{character.pact_slots['level']}",
            inline=True,
        )

    if character.feats:
        embed.add_field(
            name=t(lang, "sheet_feats"),
            value=", ".join(f.get("name", "?") for f in character.feats),
            inline=False,
        )
    if character.damage_resistances:
        embed.add_field(
            name=t(lang, "sheet_resist"),
            value=", ".join(character.damage_resistances), inline=True,
        )
    if character.custom_counters:
        cnt = "\n".join(f"{k}: {v.get('current',0)}/{v.get('max',0)}"
                        for k, v in character.custom_counters.items())
        embed.add_field(name=t(lang, "sheet_counters"), value=cnt, inline=True)
    if character.weapon_masteries:
        embed.add_field(name=t(lang, "sheet_masteries"),
                        value=", ".join(character.weapon_masteries), inline=True)
    if character.notes:
        embed.add_field(name=t(lang, "sheet_notes"), value=character.notes[:1024], inline=False)

    return embed