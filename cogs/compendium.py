"""cogs/compendium.py — Comandos de búsqueda en el SRD local (!monster, !spell, !item, !condition)."""
from __future__ import annotations

import discord
from discord.ext import commands

from data.locales import t, translate_srd_term

class Compendium(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @property
    def srd(self):
        return self.bot.srd_manager

    @commands.command(name="monster", aliases=["mon"])
    async def monster(self, ctx: commands.Context, *, query: str = ""):
        lang = await self.bot.get_user_lang(ctx.author.id)
        if not query:
            await ctx.reply("Usage: `!monster <name>`")
            return

        mon = self.srd.get_monster(query)
        if not mon:
            matches = self.srd.search_monsters(query)
            if not matches:
                await ctx.reply(t(lang, "comp_not_found", query=query))
                return
            if len(matches) == 1:
                mon = self.srd.get_monster(matches[0])
            else:
                await ctx.reply(t(lang, "comp_search_results", query=query) + "\n" + ", ".join(f"`{m}`" for m in matches))
                return

        size = translate_srd_term(lang, mon["size"])
        ctype = translate_srd_term(lang, mon["type"])
        align = translate_srd_term(lang, mon["alignment"])

        embed = discord.Embed(
            title=t(lang, "comp_monster_title", name=mon["name"]),
            description=t(lang, "comp_monster_desc", size=size, type=ctype, alignment=align),
            color=0x992D22
        )

        stats = mon["stats"]
        stats_str = f"{stats['str']} | {stats['dex']} | {stats['con']} | {stats['int']} | {stats['wis']} | {stats['cha']}"
        
        embed.add_field(name=t(lang, "comp_ac"), value=str(mon["ac"]), inline=True)
        embed.add_field(name=t(lang, "comp_hp"), value=f"{mon['hp']} ({mon['hp_dice']})", inline=True)
        embed.add_field(name=t(lang, "comp_speed"), value=translate_srd_term(lang, mon["speed"]), inline=True)
        embed.add_field(name=t(lang, "comp_stats"), value=f"`{stats_str}`", inline=False)
        
        if mon.get("saves"):
            embed.add_field(name=t(lang, "comp_saves"), value=", ".join(f"{k.upper()} {v:+d}" for k,v in mon["saves"].items()), inline=True)
        if mon.get("skills"):
            embed.add_field(name=t(lang, "comp_skills"), value=", ".join(f"{translate_srd_term(lang, k.title())} {v:+d}" for k,v in mon["skills"].items()), inline=True)
        
        embed.add_field(name=t(lang, "comp_cr"), value=mon["cr"], inline=True)
        if mon.get("senses"): 
            embed.add_field(name=t(lang, "comp_senses"), value=translate_srd_term(lang, mon["senses"]), inline=False)
        if mon.get("languages"): 
            embed.add_field(name=t(lang, "comp_langs"), value=translate_srd_term(lang, mon["languages"]), inline=False)

        if mon.get("traits"):
            traits_str = "\n\n".join(f"**{trait['name']}**: {translate_srd_term(lang, trait['desc'])}" for trait in mon["traits"])
            embed.add_field(name=t(lang, "comp_traits"), value=traits_str, inline=False)

        if mon.get("actions"):
            actions_str = []
            for act in mon["actions"]:
                act_text = f"**{act['name']}**"
                if act.get("type"):
                    act_text += f" ({translate_srd_term(lang, act['type'])})"
                if act.get("desc"):
                    act_text += f": {translate_srd_term(lang, act['desc'])}"
                elif act.get("damage"):
                    act_text += f": {act['damage']} {translate_srd_term(lang, act['damage_type'])}"
                actions_str.append(act_text)
            embed.add_field(name=t(lang, "comp_actions"), value="\n\n".join(actions_str), inline=False)

        await ctx.reply(embed=embed)

    @commands.command(name="spell", aliases=["sp"])
    async def spell(self, ctx: commands.Context, *, query: str = ""):
        lang = await self.bot.get_user_lang(ctx.author.id)
        if not query:
            await ctx.reply("Usage: `!spell <name>`")
            return

        sp = self.srd.get_spell(query)
        if not sp:
            await ctx.reply(t(lang, "comp_not_found", query=query))
            return

        embed = discord.Embed(
            title=t(lang, "comp_spell_title", name=sp["name"]),
            description=t(lang, "comp_spell_desc", level=sp["level"], school=sp["school"]),
            color=0x3498DB
        )
        
        embed.add_field(name=t(lang, "comp_cast_time"), value=translate_srd_term(lang, sp["cast_time"]), inline=True)
        embed.add_field(name=t(lang, "comp_range"), value=translate_srd_term(lang, sp["range"]), inline=True)
        embed.add_field(name=t(lang, "comp_duration"), value=translate_srd_term(lang, sp["duration"]), inline=True)
        embed.add_field(name=t(lang, "comp_components"), value=sp["components"], inline=False)
        embed.add_field(name="Descripción" if lang=="es" else "Description", value=translate_srd_term(lang, sp["desc"]), inline=False)

        await ctx.reply(embed=embed)

    @commands.command(name="item", aliases=["i"])
    async def item(self, ctx: commands.Context, *, query: str = ""):
        lang = await self.bot.get_user_lang(ctx.author.id)
        if not query:
            return await ctx.reply("Usage: `!item <name>`")

        item = self.srd.get_item(query)
        if not item:
            return await ctx.reply(t(lang, "comp_not_found", query=query))

        embed = discord.Embed(
            title=t(lang, "comp_item_title", name=item["name"]),
            description=t(lang, "comp_item_type", type=item.get("type", "Unknown"), rarity=item.get("rarity", "Unknown")),
            color=0x9B59B6
        )
        embed.add_field(name="Descripción" if lang=="es" else "Description", value=translate_srd_term(lang, item["desc"]), inline=False)
        await ctx.reply(embed=embed)

    @commands.command(name="condition", aliases=["cond"])
    async def condition(self, ctx: commands.Context, *, query: str = ""):
        lang = await self.bot.get_user_lang(ctx.author.id)
        if not query:
            return await ctx.reply("Usage: `!condition <name>`")

        cond = self.srd.get_condition(query)
        if not cond:
            return await ctx.reply(t(lang, "comp_not_found", query=query))

        embed = discord.Embed(
            title=t(lang, "comp_cond_title", name=cond["name"]),
            description=translate_srd_term(lang, cond["desc"]),
            color=0xED4245
        )
        await ctx.reply(embed=embed)

async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Compendium(bot))