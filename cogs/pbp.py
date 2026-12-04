"""cogs/pbp.py — Utilidades de Play-by-Post y calidad de vida."""
from __future__ import annotations
import asyncio
import discord
from discord.ext import commands
from data.locales import t

class PBP(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @commands.command(name="ping")
    async def ping(self, ctx: commands.Context):
        lang = await self.bot.get_user_lang(ctx.author.id)
        ms = round(self.bot.latency * 1000)
        await ctx.reply(t(lang, "pong", ms=ms))

    @commands.command(name="about", aliases=["info"])
    async def about(self, ctx: commands.Context):
        lang = await self.bot.get_user_lang(ctx.author.id)
        embed = discord.Embed(title="DnDBot", description=t(lang, "about_text"), color=0x5865F2)
        await ctx.reply(embed=embed)

    @commands.command(name="br", aliases=["break"])
    async def br(self, ctx: commands.Context):
        await ctx.send("--- ✦ ---")

    @commands.command(name="echo")
    async def echo(self, ctx: commands.Context, *, text: str):
        try: await ctx.message.delete()
        except discord.errors.Forbidden: pass
        await ctx.send(text)

    @commands.command(name="techo")
    async def techo(self, ctx: commands.Context, seconds: int, *, text: str):
        try: await ctx.message.delete()
        except discord.errors.Forbidden: pass
        msg = await ctx.send(text)
        await asyncio.sleep(seconds)
        try: await msg.delete()
        except discord.NotFound: pass

    @commands.command(name="embed")
    async def embed(self, ctx: commands.Context, *, args: str = ""):
        from parsers.flags import parse_args
        parsed = parse_args(args)
        title = parsed["flags"].get("title", "")
        desc = " ".join(parsed["positional"]) or parsed["flags"].get("desc", "")
        color_str = parsed["flags"].get("color", "blue")
        colors = {"blue": 0x3498DB, "red": 0xE74C3C, "green": 0x2ECC71, "gold": 0xF1C40F, "purple": 0x9B59B6}
        color = colors.get(str(color_str).lower(), 0x5865F2)
        embed = discord.Embed(title=title, description=desc, color=color)
        if parsed["flags"].get("footer"): embed.set_footer(text=parsed["flags"]["footer"])
        if parsed["flags"].get("image"): embed.set_image(url=parsed["flags"]["image"])
        try: await ctx.message.delete()
        except discord.errors.Forbidden: pass
        await ctx.send(embed=embed)

    @commands.command(name="multiline")
    async def multiline(self, ctx: commands.Context, *, text: str):
        """Ejecuta múltiples comandos separados por ; o saltos de línea."""
        lang = await self.bot.get_user_lang(ctx.author.id)
        # Separar por punto y coma o saltos de línea
        lines = [line.strip() for line in text.replace("\n", ";").split(";") if line.strip()]
        
        for line in lines:
            prefix = ctx.clean_prefix
            if line.startswith(prefix):
                line = line[len(prefix):]
            
            # Crear un nuevo mensaje con el comando y procesarlo
            msg = ctx.message
            msg.content = f"{prefix}{line}"
            await self.bot.process_commands(msg)
            await asyncio.sleep(1) # 1 segundo de delay para no saturar la API

async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(PBP(bot))