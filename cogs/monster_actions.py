"""cogs/monster_actions.py — Automatización de tiradas de monstruos."""
from __future__ import annotations

import discord
from discord.ext import commands

from data.locales import t
from dice_engine import Advantage, DiceEngine

class MonsterActions(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        self.dice = DiceEngine()

    @property
    def srd(self):
        return self.bot.srd_manager

    @commands.command(name="monattack")
    async def monattack(self, ctx: commands.Context, monster_name: str, *, attack_name: str):
        lang = await self.bot.get_user_lang(ctx.author.id)
        
        mon = self.srd.get_monster(monster_name)
        if not mon:
            await ctx.reply(t(lang, "comp_not_found", query=monster_name))
            return

        attack = None
        for act in mon.get("actions", []):
            if act["name"].lower() == attack_name.lower():
                attack = act
                break
        
        if not attack or "to_hit" not in attack:
            await ctx.reply(t(lang, "mon_attack_not_found", attack=attack_name, monster=mon["name"]))
            return

        to_hit = attack["to_hit"]
        hit_roll = self.dice.roll(f"1d20{to_hit:+d}")
        
        embed = discord.Embed(
            title=f"👹 {mon['name']} — {attack['name']}",
            color=0xED4245 if hit_roll.crit == 1 else (0x57F287 if hit_roll.crit == -1 else 0x992D22)
        )
        
        embed.add_field(
            name="Ataque", 
            value=f"`{hit_roll.expression}` → **{hit_roll.total}**" + (" 🎯" if hit_roll.crit == 1 else ""),
            inline=False
        )

        if "damage" in attack:
            dmg_expr = attack["damage"]
            if hit_roll.crit == 1:
                # Duplicar dados en crítico
                n, sides, mod = self.dice._parse_dice(dmg_expr)
                dmg_expr = f"{n*2}d{sides}{mod:+d}" if mod else f"{n*2}d{sides}"
            
            dmg_roll = self.dice.roll(dmg_expr)
            embed.add_field(
                name=f"Daño ({attack.get('damage_type', '')})",
                value=f"`{dmg_roll.expression}` → **{dmg_roll.total}**",
                inline=False
            )
            
        if attack.get("desc"):
            embed.add_field(name="Efecto Adicional", value=attack["desc"], inline=False)

        await ctx.reply(embed=embed)

    @commands.command(name="moncheck")
    async def moncheck(self, ctx: commands.Context, monster_name: str, *, skill: str):
        lang = await self.bot.get_user_lang(ctx.author.id)
        mon = self.srd.get_monster(monster_name)
        if not mon: return await ctx.reply(t(lang, "comp_not_found", query=monster_name))

        skill = skill.lower()
        bonus = 0
        
        if skill in mon.get("skills", {}):
            bonus = mon["skills"][skill]
        elif skill in mon.get("stats", {}):
            mod = (mon["stats"][skill] - 10) // 2
            bonus = mod
        else:
            return await ctx.reply(f"❌ Habilidad/Característica `{skill}` no encontrada.")
        
        res = self.dice.roll(f"1d20{bonus:+d}")
        await ctx.reply(f"👹 **{mon['name']}** — {skill.title()} Check\n`{res.expression}` → **{res.total}**")

    @commands.command(name="monsave")
    async def monsave(self, ctx: commands.Context, monster_name: str, *, ability: str):
        lang = await self.bot.get_user_lang(ctx.author.id)
        mon = self.srd.get_monster(monster_name)
        if not mon: return await ctx.reply(t(lang, "comp_not_found", query=monster_name))

        ability = ability.lower()[:3] 
        bonus = 0
        
        if ability in mon.get("saves", {}):
            bonus = mon["saves"][ability]
        elif ability in mon.get("stats", {}):
            mod = (mon["stats"][ability] - 10) // 2
            bonus = mod
        else:
            return await ctx.reply(f"❌ Característica `{ability}` no encontrada.")
        
        res = self.dice.roll(f"1d20{bonus:+d}")
        await ctx.reply(f"👹 **{mon['name']}** — {ability.upper()} Save\n`{res.expression}` → **{res.total}**")

async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(MonsterActions(bot))