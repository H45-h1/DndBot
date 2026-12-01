"""cogs/actions.py — !attack y !cast (Fase 3)."""
from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from automation_engine import AutomationEngine, AttackResult, SpellResult
from data.spells_srd import resolve_spell
from data.weapons import WEAPONS, resolve_weapon
from dice_engine import Advantage
from parsers.flags import parse_args
from utils.variables import evaluate_formula


_COLOR_DEFAULT = 0x5865F2
_COLOR_CRIT = 0x57F287
_COLOR_FUMBLE = 0xED4245


def _color(crit: int) -> int:
    if crit == 1: return _COLOR_CRIT
    if crit == -1: return _COLOR_FUMBLE
    return _COLOR_DEFAULT


def _advantage(parsed: dict) -> Advantage:
    if parsed["adv"]: return Advantage.ADV
    if parsed["dis"]: return Advantage.DIS
    return Advantage.NONE


def _attack_embed(
    char, weapon_label: str, result: AttackResult, author: discord.abc.User,
) -> discord.Embed:
    embed = discord.Embed(
        title=f"⚔️ {char.name} — {weapon_label}",
        color=_color(result.hit_roll.crit),
    )
    hit = result.hit_roll
    embed.add_field(
        name="Attack",
        value=f"`{hit.expression}` → **{hit.total}**" +
              (" 🎯 **CRIT!**" if hit.crit == 1 else " 💀 **CRIT MISS**" if hit.crit == -1 else ""),
        inline=False,
    )
    if hit.format_breakdown():
        embed.add_field(name="To-hit dice", value=hit.format_breakdown(), inline=False)

    if result.damage_roll:
        dmg = result.damage_roll
        embed.add_field(
            name=f"Damage ({result.damage_type})",
            value=f"`{dmg.expression}` → **{dmg.total}**",
            inline=False,
        )
        if dmg.format_breakdown():
            embed.add_field(name="Damage dice", value=dmg.format_breakdown(), inline=False)

    meta = []
    meta.append(f"**Ability**: {result.ability_used.upper()} ({char.modifier(result.ability_used):+d})")
    meta.append(f"**Proficient**: {'✅' if result.proficient else '❌'}")
    if result.magic_bonus:
        meta.append(f"**Magic**: +{result.magic_bonus}")
    if result.mastery:
        meta.append(f"**Mastery**: {result.mastery}")
    embed.add_field(name="Details", value="\n".join(meta), inline=False)
    embed.set_footer(text=f"Rolled by {author.display_name}")
    return embed


def _spell_embed(
    char, result: SpellResult, author: discord.abc.User,
) -> discord.Embed:
    sp = result.spell
    base_level = sp["level"]
    title = f"✨ {char.name} — {sp['name']}"
    if result.cast_at_level != base_level:
        title += f" (upcast L{result.cast_at_level})"
    embed = discord.Embed(title=title, color=_COLOR_DEFAULT)

    # Header: level, school, slot usage
    header = f"**Level {base_level} {sp['school']}** · `{sp['cast_time']}` · {sp['range']}"
    if result.slot_consumed == "spell":
        header += f" · consumed **L{result.cast_at_level} slot**"
    elif result.slot_consumed == "pact":
        header += f" · consumed **pact slot L{result.cast_at_level}**"
    elif result.slot_consumed == "cantrip":
        header += " · **cantrip** (no slot)"
    embed.add_field(name="Info", value=header, inline=False)

    # Attack or save
    if result.attack_roll:
        ar = result.attack_roll
        line = f"`{ar.expression}` → **{ar.total}**"
        if ar.crit == 1: line += " 🎯 **CRIT!**"
        elif ar.crit == -1: line += " 💀 **CRIT MISS**"
        embed.add_field(name="Spell Attack", value=line, inline=False)
    if result.save_dc is not None:
        embed.add_field(
            name=f"Save DC ({result.save_ability.upper()})",
            value=f"**DC {result.save_dc}** — half damage on success"
            if result.damage_roll else f"**DC {result.save_dc}**",
            inline=False,
        )

    # Damage
    if result.damage_roll:
        dr = result.damage_roll
        dtype = sp.get("damage_type", "")
        embed.add_field(
            name=f"Damage ({dtype})",
            value=f"`{dr.expression}` → **{dr.total}**",
            inline=False,
        )
        if dr.format_breakdown():
            embed.add_field(name="Damage dice", value=dr.format_breakdown(), inline=False)

    # Heal
    if result.heal_roll:
        hr = result.heal_roll
        embed.add_field(
            name="Healing",
            value=f"`{hr.expression}` → **{hr.total}** HP",
            inline=False,
        )

    if result.condition:
        embed.add_field(name="On fail", value=result.condition, inline=False)

    if result.notes:
        embed.add_field(name="Notes", value="\n".join(result.notes), inline=False)

    embed.set_footer(text=f"Cast by {author.display_name}")
    return embed


class Actions(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        self.engine = AutomationEngine()

    async def _active(self, ctx_or_user):
        user_id = ctx_or_user.id
        return await self.bot.char_manager.get_active(user_id)

    def _eval_bonus(self, char, raw) -> int:
        if raw is None or raw is True:
            return 0
        try:
            return int(evaluate_formula(str(raw), char.resolve_variables()))
        except Exception as exc:
            raise ValueError(f"Invalid value `{raw}`: {exc}")

    # ---- !attack -----------------------------------------------------
    @commands.command(name="attack", aliases=["a", "atk"])
    async def attack(self, ctx: commands.Context, *, args: str = "") -> None:
        char = await self._active(ctx.author)
        if not char:
            await ctx.reply("❌ No active character. Use `!char switch <id>`.")
            return

        parsed = parse_args(args)
        if not parsed["positional"]:
            await ctx.reply(
                "Usage: `!attack <weapon> [-b bonus] [-d extra_dmg] "
                "[--dtype type] [--magic N] [--ability str|dex] [adv|dis]`\n"
                "Example: `!attack longsword -b 2 -d 1d6 --dtype fire`"
            )
            return

        # Match weapon: first on character.attacks, then global WEAPONS
        query = " ".join(parsed["positional"])
        weapon_dict: dict | None = None
        label = query

        # Custom attack on character sheet
        for atk in char.attacks:
            if atk.get("name", "").lower() == query.lower():
                weapon_dict = atk
                label = atk["name"]
                break

        if weapon_dict is None:
            key = resolve_weapon(query)
            if key is None:
                await ctx.reply(
                    f"❌ Unknown weapon `{query}`. "
                    f"Use `!char atk add \"{query}\"` to define a custom one."
                )
                return
            weapon_dict = WEAPONS[key]
            label = weapon_dict["name"]

        # Parse optional args
        try:
            bonus_hit = self._eval_bonus(char, parsed["flags"].get("b"))
            extra_dmg = parsed["flags"].get("d")
            if extra_dmg is True:
                extra_dmg = None
            extra_type = parsed["flags"].get("dtype") or weapon_dict["damage_type"]
            magic = int(parsed["flags"].get("magic") or weapon_dict.get("magic_bonus") or 0)
            ability = parsed["flags"].get("ability")
            if ability in (True, None):
                ability = None
        except (ValueError, int) as exc:
            await ctx.reply(f"❌ {exc}")
            return

        try:
            result = self.engine.execute_attack(
                char,
                weapon_dict,
                advantage=_advantage(parsed),
                bonus_hit=bonus_hit,
                extra_damage=extra_dmg,
                extra_damage_type=extra_type,
                magic_bonus=magic,
                ability_override=ability,
            )
        except ValueError as exc:
            await ctx.reply(f"❌ {exc}")
            return

        await ctx.reply(embed=_attack_embed(char, label, result, ctx.author))

    # ---- !cast -------------------------------------------------------
    @commands.command(name="cast")
    async def cast(self, ctx: commands.Context, *, args: str = "") -> None:
        char = await self._active(ctx.author)
        if not char:
            await ctx.reply("❌ No active character. Use `!char switch <id>`.")
            return

        parsed = parse_args(args)
        if not parsed["positional"]:
            await ctx.reply(
                "Usage: `!cast <spell> [-l level] [-b bonus] [-d extra_dmg] [adv|dis]`\n"
                "Example: `!cast fireball -l 3` · `!cast fire bolt adv`"
            )
            return

        query = " ".join(parsed["positional"])

        # Match on character.spells first, then SRD
        spell_key: str | None = None
        for sp in char.spells:
            if sp.get("name", "").lower() == query.lower() or sp.get("key") == query.lower():
                spell_key = sp.get("key") or sp.get("name", "").lower().replace(" ", "_")
                break
        if spell_key is None:
            spell_key = resolve_spell(query)

        if spell_key is None:
            await ctx.reply(
                f"❌ Unknown spell `{query}`. "
                f"Use `!char spell add \"{query}\"` to define one."
            )
            return

        try:
            level_raw = parsed["flags"].get("l")
            cast_at = int(level_raw) if level_raw and level_raw is not True else None
            bonus_hit = self._eval_bonus(char, parsed["flags"].get("b"))
            extra_dmg = parsed["flags"].get("d")
            if extra_dmg is True:
                extra_dmg = None
        except (ValueError, TypeError) as exc:
            await ctx.reply(f"❌ {exc}")
            return

        try:
            result = self.engine.execute_spell(
                char,
                spell_key,
                cast_at_level=cast_at,
                advantage=_advantage(parsed),
                bonus_hit=bonus_hit,
                bonus_damage=extra_dmg,
            )
            # Persist slot consumption
            await self.bot.char_manager.update(ctx.author.id, char)
        except ValueError as exc:
            await ctx.reply(f"❌ {exc}")
            return

        await ctx.reply(embed=_spell_embed(char, result, ctx.author))

    # ---- slash variants ---------------------------------------------
    @app_commands.command(name="attack", description="Attack with a weapon.")
    @app_commands.describe(
        weapon="Weapon name (e.g. longsword, shortbow, or a custom attack)",
        bonus="Extra to-hit bonus (supports formulas like {prof})",
        extra_damage="Extra damage dice (e.g. 1d6)",
        advantage="Roll with advantage",
        disadvantage="Roll with disadvantage",
    )
    async def attack_slash(
        self,
        interaction: discord.Interaction,
        weapon: str,
        bonus: str | None = None,
        extra_damage: str | None = None,
        advantage: bool = False,
        disadvantage: bool = False,
    ) -> None:
        char = await self._active(interaction.user)
        if not char:
            await interaction.response.send_message(
                "❌ No active character.", ephemeral=True
            )
            return
        weapon_dict = None
        label = weapon
        for atk in char.attacks:
            if atk.get("name", "").lower() == weapon.lower():
                weapon_dict = atk
                label = atk["name"]
                break
        if weapon_dict is None:
            key = resolve_weapon(weapon)
            if key is None:
                await interaction.response.send_message(
                    f"❌ Unknown weapon `{weapon}`.", ephemeral=True
                )
                return
            weapon_dict = WEAPONS[key]
            label = weapon_dict["name"]

        try:
            bonus_hit = self._eval_bonus(char, bonus)
            result = self.engine.execute_attack(
                char,
                weapon_dict,
                advantage=Advantage.ADV if advantage else (Advantage.DIS if disadvantage else Advantage.NONE),
                bonus_hit=bonus_hit,
                extra_damage=extra_damage,
                extra_damage_type=weapon_dict["damage_type"],
                magic_bonus=weapon_dict.get("magic_bonus", 0),
            )
        except ValueError as exc:
            await interaction.response.send_message(f"❌ {exc}", ephemeral=True)
            return
        await interaction.response.send_message(
            embed=_attack_embed(char, label, result, interaction.user)
        )

    @app_commands.command(name="cast", description="Cast a spell.")
    @app_commands.describe(
        spell="Spell name (e.g. fireball, cure wounds)",
        level="Cast at level (for upcasting)",
        bonus="Extra attack bonus",
        advantage="Roll with advantage",
        disadvantage="Roll with disadvantage",
    )
    async def cast_slash(
        self,
        interaction: discord.Interaction,
        spell: str,
        level: int | None = None,
        bonus: str | None = None,
        advantage: bool = False,
        disadvantage: bool = False,
    ) -> None:
        char = await self._active(interaction.user)
        if not char:
            await interaction.response.send_message(
                "❌ No active character.", ephemeral=True
            )
            return
        spell_key = None
        for sp in char.spells:
            if sp.get("name", "").lower() == spell.lower():
                spell_key = sp.get("key") or sp.get("name", "").lower().replace(" ", "_")
                break
        if spell_key is None:
            spell_key = resolve_spell(spell)
        if spell_key is None:
            await interaction.response.send_message(
                f"❌ Unknown spell `{spell}`.", ephemeral=True
            )
            return
        try:
            bonus_hit = self._eval_bonus(char, bonus)
            result = self.engine.execute_spell(
                char, spell_key,
                cast_at_level=level,
                advantage=Advantage.ADV if advantage else (Advantage.DIS if disadvantage else Advantage.NONE),
                bonus_hit=bonus_hit,
            )
            await self.bot.char_manager.update(interaction.user.id, char)
        except ValueError as exc:
            await interaction.response.send_message(f"❌ {exc}", ephemeral=True)
            return
        await interaction.response.send_message(
            embed=_spell_embed(char, result, interaction.user)
        )


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Actions(bot))