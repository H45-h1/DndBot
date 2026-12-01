"""utils/embeds.py — Discord embed builders."""
from __future__ import annotations

import discord

from dice_engine import Advantage, RollResult
from models.character import (
    ABILITY_NAMES,
    SKILL_ABILITY,
    Character,
    normalize_key,
)

_COLOR_DEFAULT = 0x5865F2
_COLOR_CRIT = 0x57F287
_COLOR_FUMBLE = 0xED4245


def roll_embed(
    result: RollResult, author: discord.abc.User | None = None
) -> discord.Embed:
    if result.crit == 1:
        color = _COLOR_CRIT
    elif result.crit == -1:
        color = _COLOR_FUMBLE
    else:
        color = _COLOR_DEFAULT

    title = f"🎲 {result.expression}"
    if result.advantage == Advantage.ADV:
        title += "  · *Advantage*"
    elif result.advantage == Advantage.DIS:
        title += "  · *Disadvantage*"

    embed = discord.Embed(title=title, color=color)

    breakdown = result.format_breakdown()
    if breakdown:
        embed.add_field(name="Dice", value=breakdown, inline=False)

    total_line = f"## {result.total}"
    if result.crit == 1:
        total_line += "  🎯 **CRIT!**"
    elif result.crit == -1:
        total_line += "  💀 **CRIT MISS**"
    embed.add_field(name="Total", value=total_line, inline=False)

    if author is not None:
        embed.set_footer(text=f"Rolled by {author.display_name}")
    return embed


def _hp_bar(current: int, maximum: int, width: int = 12) -> str:
    if maximum <= 0:
        return "—"
    filled = max(0, min(width, round(width * current / maximum)))
    return "█" * filled + "░" * (width - filled)


def character_sheet_embed(
    character: Character, is_active: bool = False
) -> discord.Embed:
    title = f"📜 {character.name}"
    if is_active:
        title += " *(active)*"
    embed = discord.Embed(title=title, color=_COLOR_DEFAULT)

    hp_line = (
        f"{character.hp_current}/{character.hp_max} "
        f"`{_hp_bar(character.hp_current, character.hp_max)}`"
    )
    if character.hp_temp:
        hp_line += f"  (+{character.hp_temp} temp)"
    embed.add_field(name="HP", value=hp_line, inline=False)

    embed.add_field(name="Level", value=str(character.level), inline=True)
    embed.add_field(name="AC", value=str(character.ac), inline=True)
    embed.add_field(
        name="Speed", value=f"{character.speed} ft", inline=True
    )
    embed.add_field(
        name="Prof. Bonus", value=f"+{character.prof_bonus}", inline=True
    )
    embed.add_field(
        name="Hit Dice",
        value=f"{character.hit_dice_remaining}/{character.hit_dice_total} "
        f"({character.hit_die})",
        inline=True,
    )
    embed.add_field(
        name="ID", value=f"`{character.character_id}`", inline=True
    )

    ability_lines = []
    for ab in ABILITY_NAMES:
        score = character.abilities.get(ab, 10)
        mod = character.modifier(ab)
        ability_lines.append(f"{ab.upper():>3}  {score:>2}  ({mod:+d})")
    embed.add_field(
        name="Abilities",
        value="```\n" + "\n".join(ability_lines) + "\n```",
        inline=False,
    )

    prof_skills = {normalize_key(s) for s in character.skill_proficiencies}
    exp_skills = {normalize_key(s) for s in character.skill_expertise}
    skill_lines = []
    for skill in sorted(SKILL_ABILITY.keys()):
        mod = character.skill_modifier(skill)
        marker = "◆" if skill in exp_skills else ("★" if skill in prof_skills else " ")
        skill_lines.append(f"{marker} {skill.title():<16} {mod:+d}")
    embed.add_field(
        name="Skills (★=proficient ◆=expertise)",
        value="```\n" + "\n".join(skill_lines) + "\n```",
        inline=False,
    )

    save_lines = []
    from models.character import normalize_ability

    stored_saves = {normalize_ability(s) for s in character.save_proficiencies}
    stored_saves.discard(None)
    for ab in ABILITY_NAMES:
        mod = character.save_modifier(ab)
        marker = "★" if ab in stored_saves else " "
        save_lines.append(f"{marker} {ab.upper():>3}  {mod:+d}")
    embed.add_field(
        name="Saves (★=proficient)",
        value="```\n" + "\n".join(save_lines) + "\n```",
        inline=True,
    )

    if character.spell_slots:
        slot_lines = []
        for lvl, slot in sorted(
            character.spell_slots.items(), key=lambda kv: int(kv[0])
        ):
            cur = slot.get("current", 0)
            mx = slot.get("max", 0)
            slot_lines.append(f"L{lvl}: {cur}/{mx}")
        embed.add_field(
            name="Spell Slots",
            value="\n".join(slot_lines) or "—",
            inline=True,
        )

    if character.custom_counters:
        counter_lines = []
        for name, cnt in character.custom_counters.items():
            cur = cnt.get("current", 0)
            mx = cnt.get("max", 0)
            counter_lines.append(f"{name}: {cur}/{mx}")
        embed.add_field(
            name="Counters", value="\n".join(counter_lines), inline=True
        )

    if character.notes:
        embed.add_field(
            name="Notes", value=character.notes[:1024], inline=False
        )

    return embed