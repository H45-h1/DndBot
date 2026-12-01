"""cogs/dice.py — Dice roll command (prefix + slash)."""
from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from dice_engine import Advantage, DiceEngine
from parsers.flags import parse_args
from utils.embeds import roll_embed


def _adv_from_flags(parsed: dict) -> Advantage:
    if parsed["adv"]:
        return Advantage.ADV
    if parsed["dis"]:
        return Advantage.DIS
    return Advantage.NONE


def _build_expression(parsed: dict) -> str:
    expr = " ".join(parsed["positional"]) if parsed["positional"] else "1d20"
    bonus = parsed["flags"].get("b")
    if bonus is not None and bonus is not True:
        expr = f"({expr}) + ({bonus})"
    return expr


class Dice(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        self.engine = DiceEngine()

    # ---- Prefix: !roll ------------------------------------------------------
    @commands.command(name="roll", aliases=["r"])
    async def roll_prefix(self, ctx: commands.Context, *, args: str = "") -> None:
        parsed = parse_args(args)
        expression = _build_expression(parsed)
        adv = _adv_from_flags(parsed)
        try:
            result = self.engine.roll(expression, advantage=adv)
        except ValueError as exc:
            await ctx.reply(f"❌ {exc}")
            return
        await ctx.reply(embed=roll_embed(result, ctx.author))

    # ---- Slash: /roll -------------------------------------------------------
    @app_commands.command(name="roll", description="Roll a dice expression.")
    @app_commands.describe(
        dice="Dice expression (e.g. 1d20+5, 4d6kh3, 2d6! )",
        advantage="Roll with advantage",
        disadvantage="Roll with disadvantage",
        bonus="Extra flat modifier added to the total",
    )
    async def roll_slash(
        self,
        interaction: discord.Interaction,
        dice: str,
        advantage: bool = False,
        disadvantage: bool = False,
        bonus: str | None = None,
    ) -> None:
        adv = Advantage.ADV if advantage else (Advantage.DIS if disadvantage else Advantage.NONE)
        expression = dice
        if bonus:
            expression = f"({expression}) + ({bonus})"
        try:
            result = self.engine.roll(expression, advantage=adv)
        except ValueError as exc:
            await interaction.response.send_message(f"❌ {exc}", ephemeral=True)
            return
        await interaction.response.send_message(embed=roll_embed(result, interaction.user))


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Dice(bot))