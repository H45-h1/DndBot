"""cogs/settings.py — Preferencias de usuario."""
from __future__ import annotations

import discord
from discord.ext import commands
from data.locales import t


class Settings(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @commands.command(name="lang", aliases=["language", "idioma"])
    async def set_lang(self, ctx: commands.Context, lang: str):
        lang = lang.lower()
        if lang not in ["en", "es"]:
            await ctx.reply(t("en", "lang_invalid") + "\n" + t("es", "lang_invalid"))
            return

        await self.bot.db.conn.execute(
            "INSERT INTO user_settings (user_id, lang) VALUES (?, ?) "
            "ON CONFLICT(user_id) DO UPDATE SET lang=excluded.lang",
            (ctx.author.id, lang)
        )
        await self.bot.db.conn.commit()
        
        await ctx.reply(t(lang, "lang_set"))


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Settings(bot))