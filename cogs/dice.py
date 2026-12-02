"""cogs/dice.py — Dice roll command (prefix + slash)."""
from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from dice_engine import Advantage, DiceEngine
from parsers.flags import parse_args
from utils.embeds import roll_embed
from utils.variables import resolve_braces

def _adv_from_flags(parsed: dict) -> Advantage:
    if parsed["adv"]: return Advantage.ADV
    if parsed["dis"]: return Advantage.DIS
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

    async def _resolve_variables(self, author_id: int, expr: str) -> str:
        if "{" not in expr: return expr
        manager = getattr(self.bot, "char_manager", None)
        if manager is None: return expr
        char = await manager.get_active(author_id)
        if char is None:
            raise ValueError("No active character to resolve `{...}` variables. Use `!char switch <id>` first.")
        return resolve_braces(expr, char.resolve_variables())

    @commands.command(name="roll", aliases=["r"])
    async def roll_prefix(self, ctx: commands.Context, *, args: str = "") -> None:
        lang = await self.bot.get_user_lang(ctx.author.id)
        parsed = parse_args(args)
        expression = _build_expression(parsed)
        adv = _adv_from_flags(parsed)
        try:
            expression = await self._resolve_variables(ctx.author.id, expression)
            result = self.engine.roll(expression, advantage=adv)
        except ValueError as exc:
            await ctx.reply(f"❌ {exc}")
            return
        await ctx.reply(embed=roll_embed(result, ctx.author, lang))

    @commands.command(name="multiroll")
    async def multiroll(self, ctx: commands.Context, times: int, *, expression: str):
        if times < 1 or times > 20:
            return await ctx.reply("❌ Number of rolls must be between 1 and 20.")
        
        try:
            expression = await self._resolve_variables(ctx.author.id, expression)
            results = [self.engine.roll(expression) for _ in range(times)]
        except ValueError as exc:
            return await ctx.reply(f"❌ {exc}")

        embed = discord.Embed(title=f"🎲 Multiroll: {expression} × {times}", color=0x5865F2)
        
        lines = []
        total_sum = 0
        for i, r in enumerate(results, 1):
            total_sum += r.total
            lines.append(f"**{i}.** {r.total}")
        
        embed.add_field(name="Results", value=", ".join(lines), inline=False)
        embed.add_field(name="Total Sum", value=f"**{total_sum}**", inline=False)
        embed.set_footer(text=f"Rolled by {ctx.author.display_name}")
        
        await ctx.reply(embed=embed)

    @app_commands.command(name="roll", description="Roll a dice expression.")
    @app_commands.describe(dice="Dice expression (e.g. 1d20+5)", advantage="Roll with advantage", disadvantage="Roll with disadvantage", bonus="Extra flat modifier")
    async def roll_slash(
        self, interaction: discord.Interaction, dice: str, advantage: bool = False, disadvantage: bool = False, bonus: str | None = None
    ) -> None:
        lang = await self.bot.get_user_lang(interaction.user.id)
        adv = Advantage.ADV if advantage else (Advantage.DIS if disadvantage else Advantage.NONE)
        expression = dice
        if bonus: expression = f"({expression}) + ({bonus})"
        try:
            expression = await self._resolve_variables(interaction.user.id, expression)
            result = self.engine.roll(expression, advantage=adv)
        except ValueError as exc:
            await interaction.response.send_message(f"❌ {exc}", ephemeral=True)
            return
        await interaction.response.send_message(embed=roll_embed(result, interaction.user, lang))

async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Dice(bot))