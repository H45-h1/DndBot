"""cogs/actions.py — !attack y !cast (Fase 4 con targeting)."""
from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from automation_engine import AutomationEngine, AttackResult, SpellResult
from data.locales import t
from data.spells_srd import resolve_spell
from data.weapons import WEAPONS, resolve_weapon
from dice_engine import Advantage, DiceEngine
from parsers.flags import parse_args
from utils.variables import evaluate_formula, resolve_braces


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


def _clean_damage_str(s: str) -> str:
    return s.replace("+ -", "- ").replace("+ +", "+ ")


def _attack_embed(char, weapon_label: str, result: AttackResult, author, target_c=None, target_note="") -> discord.Embed:
    embed = discord.Embed(
        title=f"⚔️ {char.name} — {weapon_label}" + (f" vs {target_c.name}" if target_c else ""),
        color=_color(result.hit_roll.crit),
    )
    hit = result.hit_roll
    embed.add_field(
        name="Attack",
        value=f"`{hit.expression}` → **{hit.total}**" +
              (" 🎯 **CRIT!**" if hit.crit == 1 else " 💀 **CRIT MISS**" if hit.crit == -1 else ""),
        inline=False,
    )

    if target_c:
        hit_str = "✅ **Acierta**" if hit.total >= target_c.ac else "❌ **Falla**"
        if hit.crit == 1: hit_str += " (Crítico siempre acierta)"
        embed.add_field(name="vs CA", value=f"{hit_str} (CA {target_c.ac})", inline=False)

    if result.damage_roll and (not target_c or hit.total >= target_c.ac or hit.crit == 1):
        dmg = result.damage_roll
        dmg_str = _clean_damage_str(f"`{dmg.expression}` → **{dmg.total}**")
        embed.add_field(
            name=f"Damage ({result.damage_type})",
            value=dmg_str,
            inline=False,
        )

    if target_c and target_note:
        embed.add_field(name="Resultado", value=target_note, inline=False)
    elif target_c:
        embed.add_field(name="Objetivo", value=f"HP: {target_c.hp_current}/{target_c.hp_max}", inline=False)

    meta = []
    meta.append(f"**Ability**: {result.ability_used.upper()} ({char.modifier(result.ability_used):+d})")
    if result.mastery: meta.append(f"**Mastery**: {result.mastery}")
    embed.add_field(name="Details", value=" | ".join(meta), inline=False)
    embed.set_footer(text=f"Rolled by {author.display_name}")
    return embed


def _spell_embed(char, result: SpellResult, author, target_c=None, target_note="", save_roll=None) -> discord.Embed:
    sp = result.spell
    base_level = sp["level"]
    title = f"✨ {char.name} — {sp['name']}" + (f" vs {target_c.name}" if target_c else "")
    if result.cast_at_level != base_level:
        title += f" (upcast L{result.cast_at_level})"
    embed = discord.Embed(title=title, color=_COLOR_DEFAULT)

    header = f"**Level {base_level} {sp['school']}** · `{sp['cast_time']}`"
    if result.slot_consumed == "spell":
        header += f" · consumió **L{result.cast_at_level}**"
    elif result.slot_consumed == "pact":
        header += f" · consumió **pact L{result.cast_at_level}**"
    elif result.slot_consumed == "cantrip":
        header += " · **cantrip**"
    embed.add_field(name="Info", value=header, inline=False)

    if result.attack_roll:
        ar = result.attack_roll
        line = f"`{ar.expression}` → **{ar.total}**"
        if ar.crit == 1: line += " 🎯 **CRIT!**"
        
        if target_c:
            hit_str = "✅ **Acierta**" if ar.total >= target_c.ac else "❌ **Falla**"
            if ar.crit == 1: hit_str += " (Crítico siempre acierta)"
            line += f"\n{hit_str} (CA {target_c.ac})"
            
        embed.add_field(name="Spell Attack", value=line, inline=False)

    if result.save_dc is not None and target_c:
        save_bonus = target_c.save_bonus
        save_total = save_roll.total if save_roll else 0
        passed = save_total >= result.save_dc
        save_str = f"**DC {result.save_dc}** vs `1d20{save_bonus:+d}` → **{save_total}**"
        save_str += " (✅ Pasa)" if passed else " (❌ Falla)"
        embed.add_field(name=f"Salvación ({result.save_ability.upper()})", value=save_str, inline=False)
    elif result.save_dc is not None:
        embed.add_field(name=f"Save DC ({result.save_ability.upper()})", value=f"**DC {result.save_dc}**", inline=False)

    if result.damage_roll:
        is_half = (target_c and result.save_dc and save_roll and save_total >= result.save_dc)
        final_dmg = result.damage_roll.total // 2 if is_half else result.damage_roll.total
        
        dmg_str = _clean_damage_str(f"`{result.damage_roll.expression}` → **{final_dmg}**")
        if is_half: dmg_str += " *(Mitad por salvación)*"
        
        embed.add_field(
            name=f"Damage ({sp.get('damage_type', '')})",
            value=dmg_str,
            inline=False,
        )

    if target_c and target_note:
        embed.add_field(name="Resultado", value=target_note, inline=False)
    elif target_c:
        embed.add_field(name="Objetivo", value=f"HP: {target_c.hp_current}/{target_c.hp_max}", inline=False)

    if result.condition:
        embed.add_field(name="Condición", value=result.condition, inline=False)

    embed.set_footer(text=f"Cast by {author.display_name}")
    return embed


class Actions(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        self.engine = AutomationEngine()
        self.dice = DiceEngine()

    async def _active(self, ctx_or_user):
        return await self.bot.char_manager.get_active(ctx_or_user.id)

    def _eval_bonus(self, char, raw) -> int:
        if raw is None or raw is True: return 0
        try:
            return int(evaluate_formula(str(raw), char.resolve_variables()))
        except Exception as exc:
            raise ValueError(f"Valor inválido `{raw}`: {exc}")

    @commands.command(name="attack", aliases=["a", "atk"])
    async def attack(self, ctx: commands.Context, *, args: str = "") -> None:
        lang = await self.bot.get_user_lang(ctx.author.id)
        char = await self._active(ctx.author)
        if not char:
            await ctx.reply(t(lang, "no_active_char"))
            return

        parsed = parse_args(args)
        if not parsed["positional"]:
            await ctx.reply(t(lang, "usage_attack"))
            return

        query = " ".join(parsed["positional"])
        query = resolve_braces(query, char.resolve_variables()) # <-- ARREGLO DE CVARS
        
        weapon_dict, label = None, query

        for atk in char.attacks:
            if atk.get("name", "").lower() == query.lower():
                weapon_dict, label = atk, atk["name"]
                break
        if weapon_dict is None:
            key = resolve_weapon(query)
            if key is None:
                await ctx.reply(t(lang, "unknown_weapon", query=query))
                return
            weapon_dict, label = WEAPONS[key], WEAPONS[key]["name"]

        try:
            bonus_hit = self._eval_bonus(char, parsed["flags"].get("b"))
            extra_dmg = parsed["flags"].get("d")
            if extra_dmg is True: extra_dmg = None
            extra_type = parsed["flags"].get("dtype") or weapon_dict["damage_type"]
            magic = int(parsed["flags"].get("magic") or weapon_dict.get("magic_bonus") or 0)
            ability = parsed["flags"].get("ability")
            if ability in (True, None): ability = None
        except Exception as exc:
            await ctx.reply(t(lang, "invalid_value", raw=parsed["flags"].get("b"), exc=str(exc)))
            return

        try:
            result = self.engine.execute_attack(
                char, weapon_dict,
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

        target_c, target_note = None, ""
        target_name = parsed["target"] or parsed["flags"].get("t")
        
        if target_name:
            if result.hit_roll.total >= (await self._get_ac(ctx.channel.id, target_name) or 99) or result.hit_roll.crit == 1:
                target_c, target_note = await self.bot.combat_tracker.resolve_damage(
                    ctx.channel.id, target_name, result.damage_roll.total, result.damage_type
                )
            else:
                state = await self.bot.combat_tracker.get_state(ctx.channel.id)
                if state:
                    target_c = state.get_by_name(target_name)
                target_note = "❌ **Falla** (No supera CA)."

        await ctx.reply(embed=_attack_embed(char, label, result, ctx.author, target_c, target_note))

    async def _get_ac(self, channel_id: int, target_name: str) -> int | None:
        state = await self.bot.combat_tracker.get_state(channel_id)
        if not state: return None
        c = state.get_by_name(target_name)
        return c.ac if c else None

    @commands.command(name="cast")
    async def cast(self, ctx: commands.Context, *, args: str = "") -> None:
        lang = await self.bot.get_user_lang(ctx.author.id)
        char = await self._active(ctx.author)
        if not char:
            await ctx.reply(t(lang, "no_active_char"))
            return

        parsed = parse_args(args)
        if not parsed["positional"]:
            await ctx.reply(t(lang, "usage_cast"))
            return

        query = " ".join(parsed["positional"])
        query = resolve_braces(query, char.resolve_variables()) # <-- ARREGLO DE CVARS
        
        spell_key = None
        for sp in char.spells:
            if sp.get("name", "").lower() == query.lower():
                spell_key = sp.get("key") or sp.get("name").lower().replace(" ", "_")
                break
        if spell_key is None:
            spell_key = resolve_spell(query)
            
        if not spell_key:
            await ctx.reply(t(lang, "unknown_spell", query=query))
            return

        try:
            level_raw = parsed["flags"].get("l")
            cast_at = int(level_raw) if level_raw and level_raw is not True else None
            bonus_hit = self._eval_bonus(char, parsed["flags"].get("b"))
        except Exception as exc:
            await ctx.reply(t(lang, "invalid_value", raw=parsed["flags"].get("l"), exc=str(exc)))
            return

        try:
            result = self.engine.execute_spell(
                char, spell_key,
                cast_at_level=cast_at,
                advantage=_advantage(parsed),
                bonus_hit=bonus_hit,
            )
            await self.bot.char_manager.update(ctx.author.id, char)
        except ValueError as exc:
            await ctx.reply(f"❌ {exc}")
            return

        target_c, target_note, save_roll = None, "", None
        target_name = parsed["target"] or parsed["flags"].get("t")

        if target_name:
            state = await self.bot.combat_tracker.get_state(ctx.channel.id)
            if state:
                target_c = state.get_by_name(target_name)

            if target_c:
                is_hit = True
                if result.attack_roll:
                    is_hit = result.attack_roll.total >= target_c.ac or result.attack_roll.crit == 1
                    if not is_hit: target_note = "❌ **Falla** (Ataque de conjuro no supera CA)."
                
                elif result.save_dc:
                    save_roll = self.dice.roll(f"1d20{target_c.save_bonus:+d}")
                    passed = save_roll.total >= result.save_dc
                    if result.damage_roll:
                        dmg = result.damage_roll.total if not passed else result.damage_roll.total // 2
                        target_c, target_note = await self.bot.combat_tracker.resolve_damage(
                            ctx.channel.id, target_name, dmg, result.spell.get("damage_type", "")
                        )
                    else:
                        target_note = "✅ Pasa la salvación." if passed else "❌ Falla la salvación."

                elif result.damage_roll:
                    target_c, target_note = await self.bot.combat_tracker.resolve_damage(
                        ctx.channel.id, target_name, result.damage_roll.total, result.spell.get("damage_type", "")
                    )

                if result.condition and not (result.save_dc and save_roll and save_roll.total >= result.save_dc):
                    await self.bot.combat_tracker.add_effect(
                        ctx.channel.id, target_name, result.condition, 1
                    )
                    target_note += f"\n*Condición aplicada: {result.condition}*"

        await ctx.reply(embed=_spell_embed(char, result, ctx.author, target_c, target_note, save_roll))


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Actions(bot))