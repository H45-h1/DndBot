"""cogs/qol.py — Comandos de calidad de vida para personajes."""
from __future__ import annotations

import discord
from discord.ext import commands
from data.locales import t

class QoL(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @property
    def manager(self):
        return self.bot.char_manager

    @commands.command(name="desc")
    async def desc(self, ctx: commands.Context, *, text: str = ""):
        lang = await self.bot.get_user_lang(ctx.author.id)
        ch = await self.manager.get_active(ctx.author.id)
        if not ch:
            return await ctx.reply(t(lang, "no_active_char"))

        if not text:
            if ch.description:
                await ctx.reply(f"📝 **{ch.name}**: {ch.description}")
            else:
                await ctx.reply("No description set.")
            return

        ch.description = text[:1024]  # Límite de un field de Discord
        await self.manager.update(ctx.author.id, ch)
        await ctx.reply(t(lang, "desc_set", name=ch.name))

    @commands.command(name="portrait", aliases=["img"])
    async def portrait(self, ctx: commands.Context, url: str = ""):
        lang = await self.bot.get_user_lang(ctx.author.id)
        ch = await self.manager.get_active(ctx.author.id)
        if not ch:
            return await ctx.reply(t(lang, "no_active_char"))

        if not url:
            if ch.portrait_url:
                embed = discord.Embed(title=f"🖼️ {ch.name}", color=0x5865F2)
                embed.set_image(url=ch.portrait_url)
                await ctx.reply(embed=embed)
            else:
                await ctx.reply("No portrait set. Usage: `!portrait <url>`")
            return

        # Validación básica de URL
        if not url.startswith("http"):
            return await ctx.reply("❌ URL inválida. Debe empezar con http o https.")

        ch.portrait_url = url
        await self.manager.update(ctx.author.id, ch)
        await ctx.reply(t(lang, "portrait_set", name=ch.name))

    @commands.command(name="transferchar")
    async def transferchar(self, ctx: commands.Context, target: discord.Member, *, char_id: str = ""):
        lang = await self.bot.get_user_lang(ctx.author.id)
        
        if char_id:
            ch = await self.manager.get(ctx.author.id, char_id)
        else:
            ch = await self.manager.get_active(ctx.author.id)

        if not ch:
            return await ctx.reply(t(lang, "no_char_transfer"))

        # Crear una copia para el nuevo dueño
        ch.character_id = "" # Forzar nuevo ID
        try:
            await self.manager.create(target.id, ch)
        except ValueError:
            return await ctx.reply("❌ Error al transferir (posiblemente ya tiene ese ID).")

        await ctx.reply(t(lang, "transferred", name=ch.name, target=target.mention))

async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(QoL(bot))