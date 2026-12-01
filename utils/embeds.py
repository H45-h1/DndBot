"""utils/embeds.py — Discord embed builders."""
from __future__ import annotations

import discord

from dice_engine import Advantage, RollResult

_COLOR_DEFAULT = 0x5865F2
_COLOR_CRIT = 0x57F287
_COLOR_FUMBLE = 0xED4245


def roll_embed(result: RollResult, author: discord.abc.User | None = None) -> discord.Embed:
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