"""cogs/aliases.py — Comandos personalizados y variables (Fase 5)."""
from __future__ import annotations

import discord
from discord.ext import commands
from db.connection import Database

class AliasManager:
    def __init__(self, db: Database) -> None:
        self.db = db

    async def get_alias(self, user_id: int, guild_id: int, name: str) -> str | None:
        async with self.db.conn.execute(
            "SELECT body FROM aliases WHERE user_id=? AND guild_id=? AND name=?",
            (user_id, guild_id, name.lower())
        ) as cur:
            row = await cur.fetchone()
        return row["body"] if row else None

    async def add_alias(self, user_id: int, guild_id: int, name: str, body: str) -> None:
        await self.db.conn.execute(
            "INSERT INTO aliases (user_id, guild_id, name, body) VALUES (?, ?, ?, ?) "
            "ON CONFLICT(user_id, guild_id, name) DO UPDATE SET body=excluded.body",
            (user_id, guild_id, name.lower(), body)
        )
        await self.db.conn.commit()

    async def remove_alias(self, user_id: int, guild_id: int, name: str) -> bool:
        cur = await self.db.conn.execute(
            "DELETE FROM aliases WHERE user_id=? AND guild_id=? AND name=?",
            (user_id, guild_id, name.lower())
        )
        await self.db.conn.commit()
        return cur.rowcount > 0

    async def list_aliases(self, user_id: int, guild_id: int) -> dict[str, str]:
        async with self.db.conn.execute(
            "SELECT name, body FROM aliases WHERE user_id=? AND guild_id=?",
            (user_id, guild_id)
        ) as cur:
            rows = await cur.fetchall()
        return {row["name"]: row["body"] for row in rows}


class Aliases(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @property
    def char_manager(self):
        return self.bot.char_manager

    # ---- !cvar -------------------------------------------------------
    @commands.group(name="cvar", invoke_without_command=True)
    async def cvar_group(self, ctx: commands.Context):
        await ctx.reply("Usa `!cvar set <nombre> <valor>`, `!cvar list` o `!cvar del <nombre>`.")

    @cvar_group.command(name="set")
    async def cvar_set(self, ctx: commands.Context, name: str, *, value: str):
        ch = await self.char_manager.get_active(ctx.author.id)
        if not ch:
            await ctx.reply("❌ No tienes personaje activo.")
            return
        
        await self.bot.db.conn.execute(
            "INSERT INTO cvars (user_id, character_id, name, value) VALUES (?, ?, ?, ?) "
            "ON CONFLICT(user_id, character_id, name) DO UPDATE SET value=excluded.value",
            (ctx.author.id, ch.character_id, name.lower(), value)
        )
        await self.bot.db.conn.commit()
        
        ch.cvars[name.lower()] = value
        await ctx.reply(f"✅ Variable `{name}` establecida a `{value}` para **{ch.name}**.")

    @cvar_group.command(name="del", aliases=["remove", "delete"])
    async def cvar_del(self, ctx: commands.Context, name: str):
        ch = await self.char_manager.get_active(ctx.author.id)
        if not ch:
            await ctx.reply("❌ No tienes personaje activo.")
            return
        
        await self.bot.db.conn.execute(
            "DELETE FROM cvars WHERE user_id=? AND character_id=? AND name=?",
            (ctx.author.id, ch.character_id, name.lower())
        )
        await self.bot.db.conn.commit()
        
        if name.lower() in ch.cvars:
            del ch.cvars[name.lower()]
            
        await ctx.reply(f"🗑️ Variable `{name}` eliminada.")

    @cvar_group.command(name="list")
    async def cvar_list(self, ctx: commands.Context):
        ch = await self.char_manager.get_active(ctx.author.id)
        if not ch:
            await ctx.reply("❌ No tienes personaje activo.")
            return
        
        if not ch.cvars:
            await ctx.reply("No tienes variables personalizadas.")
            return
            
        lines = [f"`{k}` = {v}" for k, v in ch.cvars.items()]
        await ctx.reply(f"**Variables de {ch.name}:**\n" + "\n".join(lines))

    # ---- !alias ------------------------------------------------------
    @commands.group(name="alias", invoke_without_command=True)
    async def alias_group(self, ctx: commands.Context):
        await ctx.reply("Usa `!alias add <nombre> <comando>`, `!alias list` o `!alias del <nombre>`.")

    @alias_group.command(name="add")
    async def alias_add(self, ctx: commands.Context, name: str, *, body: str):
        if name.lower() in ["alias", "cvar", "init", "char", "attack", "cast", "check", "save", "roll"]:
            await ctx.reply("❌ No puedes sobrescribir un comando base del bot.")
            return

        prefix = self.bot.command_prefix
        if body.startswith(prefix):
            body = body[len(prefix):]

        await self.bot.alias_manager.add_alias(ctx.author.id, ctx.guild.id, name, body)
        await ctx.reply(f"✅ Alias `!{name}` creado. Al usarlo, ejecutará: `!{body}` (puedes añadir argumentos extra al final).")

    @alias_group.command(name="del", aliases=["remove", "delete"])
    async def alias_del(self, ctx: commands.Context, name: str):
        ok = await self.bot.alias_manager.remove_alias(ctx.author.id, ctx.guild.id, name)
        if ok:
            await ctx.reply(f"🗑️ Alias `!{name}` eliminado.")
        else:
            await ctx.reply(f"❌ No existe el alias `{name}`.")

    @alias_group.command(name="list")
    async def alias_list(self, ctx: commands.Context):
        aliases = await self.bot.alias_manager.list_aliases(ctx.author.id, ctx.guild.id)
        if not aliases:
            await ctx.reply("No tienes aliases en este servidor.")
            return
        lines = [f"`!{k}` → `!{v}`" for k, v in aliases.items()]
        await ctx.reply("**Tus Aliases:**\n" + "\n".join(lines))


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Aliases(bot))