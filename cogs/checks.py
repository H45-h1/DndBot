"""cogs/checks.py — Skill checks y saving throws (PHB 2024)."""
from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from data.constants import (
    ABILITY_FULL,
    SKILL_ABILITY,
    normalize_ability,
    normalize_skill,
)
from dice_engine import Advantage, DiceEngine
from models.character import Character
from parsers.flags import parse_args
from utils.embeds import roll_embed
from utils.variables import evaluate_formula


class Checks(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        self.engine = DiceEngine()

    async def _active_character(self, user_id: int) -> Character | None:
        return await self.bot.char_manager.get_active(user_id)

    async def _resolve_bonus(self, character: Character, raw: str) -> int:
        try:
            return int(evaluate_formula(raw, character.resolve_variables()))
        except Exception as exc:
            raise ValueError(f"Invalid bonus `{raw}`: {exc}") from exc

    async def _execute(
        self,
        user: discord.abc.User,
        target: str,
        *,
        is_save: bool,
        advantage: bool,
        disadvantage: bool,
        bonus_raw: str | None,
    ) -> discord.Embed:
        character = await self._active_character(user.id)
        if character is None:
            raise ValueError(
                "No active character. Use `!char create` or `!char switch <id>`."
            )

        if is_save:
            # Tirada de salvación: solo acepta una característica.
            ability = normalize_ability(target)
            if ability is None:
                raise ValueError(
                    f"Unknown ability `{target}`. Use str/dex/con/int/wis/cha."
                )
            modifier = character.save_modifier(ability)
            label = f"{ABILITY_FULL[ability]} Save"
        else:
            # Check: primero intenta como skill, luego como ability pura.
            skill = normalize_skill(target)
            if skill is not None:
                modifier = character.skill_modifier(skill)
                label = f"{skill.title()} Check"
            else:
                ability = normalize_ability(target)
                if ability is None:
                    raise ValueError(
                        f"Unknown skill or ability `{target}`."
                    )
                modifier = character.modifier(ability)
                label = f"{ABILITY_FULL[ability]} Check"

        bonus = 0
        if bonus_raw:
            bonus = await self._resolve_bonus(character, bonus_raw)

        parts = ["1d20"]
        if modifier:
            parts.append(f"{modifier:+d}")
        if bonus:
            parts.append(f"{bonus:+d}")
        expression = "".join(parts)

        adv = (
            Advantage.ADV
            if advantage
            else (Advantage.DIS if disadvantage else Advantage.NONE)
        )
        result = self.engine.roll(expression, advantage=adv)

        embed = roll_embed(result, user)
        embed.title = f"🎲 {label} — {character.name}"
        embed.add_field(name="Modifier", value=f"{modifier:+d}", inline=True)
        embed.add_field(
            name="Bonus", value=f"{bonus:+d}" if bonus else "—", inline=True
        )
        return embed

    # ---- prefix ------------------------------------------------------
    @commands.command(name="check", aliases=["c"])
    async def check_prefix(
        self, ctx: commands.Context, *, args: str = ""
    ) -> None:
        parsed = parse_args(args)
        if not parsed["positional"]:
            await ctx.reply(
                "Usage: `!check <skill|ability> [-b bonus] [adv|dis]`"
            )
            return
        target = " ".join(parsed["positional"])
        bonus_raw = parsed["flags"].get("b")
        if bonus_raw is True:
            bonus_raw = None
        try:
            embed = await self._execute(
                ctx.author,
                target,
                is_save=False,
                advantage=parsed["adv"],
                disadvantage=parsed["dis"],
                bonus_raw=bonus_raw,
            )
        except ValueError as exc:
            await ctx.reply(f"❌ {exc}")
            return
        await ctx.reply(embed=embed)

    @commands.command(name="save", aliases=["savethrow"])
    async def save_prefix(
        self, ctx: commands.Context, *, args: str = ""
    ) -> None:
        parsed = parse_args(args)
        if not parsed["positional"]:
            await ctx.reply(
                "Usage: `!save <ability> [-b bonus] [adv|dis]`"
            )
            return
        target = " ".join(parsed["positional"])
        bonus_raw = parsed["flags"].get("b")
        if bonus_raw is True:
            bonus_raw = None
        try:
            embed = await self._execute(
                ctx.author,
                target,
                is_save=True,
                advantage=parsed["adv"],
                disadvantage=parsed["dis"],
                bonus_raw=bonus_raw,
            )
        except ValueError as exc:
            await ctx.reply(f"❌ {exc}")
            return
        await ctx.reply(embed=embed)

    # ---- slash -------------------------------------------------------
    @app_commands.command(
        name="check", description="Roll a skill or ability check."
    )
    @app_commands.describe(
        target="Skill (e.g. perception) or ability (e.g. str)",
        bonus="Extra bonus — supports formulas like {prof}",
        advantage="Roll with advantage",
        disadvantage="Roll with disadvantage",
    )
    async def check_slash(
        self,
        interaction: discord.Interaction,
        target: str,
        bonus: str | None = None,
        advantage: bool = False,
        disadvantage: bool = False,
    ) -> None:
        try:
            embed = await self._execute(
                interaction.user,
                target,
                is_save=False,
                advantage=advantage,
                disadvantage=disadvantage,
                bonus_raw=bonus,
            )
        except ValueError as exc:
            await interaction.response.send_message(
                f"❌ {exc}", ephemeral=True
            )
            return
        await interaction.response.send_message(embed=embed)

    @app_commands.command(
        name="save", description="Roll a saving throw."
    )
    @app_commands.describe(
        ability="Ability (str/dex/con/int/wis/cha)",
        bonus="Extra bonus — supports formulas like {prof}",
        advantage="Roll with advantage",
        disadvantage="Roll with disadvantage",
    )
    async def save_slash(
        self,
        interaction: discord.Interaction,
        ability: str,
        bonus: str | None = None,
        advantage: bool = False,
        disadvantage: bool = False,
    ) -> None:
        try:
            embed = await self._execute(
                interaction.user,
                ability,
                is_save=True,
                advantage=advantage,
                disadvantage=disadvantage,
                bonus_raw=bonus,
            )
        except ValueError as exc:
            await interaction.response.send_message(
                f"❌ {exc}", ephemeral=True
            )
            return
        await interaction.response.send_message(embed=embed)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Checks(bot))