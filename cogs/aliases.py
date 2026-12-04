"""cogs/aliases.py — Comandos personalizados y variables (Fase 5 + 8 + Snippets)."""
from __future__ import annotations
import discord
from discord.ext import commands
from db.connection import Database
from data.locales import t

class AliasManager:
    def __init__(self, db: Database) -> None:
        self.db = db

    # --- Alias ---
    async def get_alias(self, user_id: int, guild_id: int, name: str) -> str | None:
        async with self.db.conn.execute("SELECT body FROM aliases WHERE user_id=? AND guild_id=? AND name=?", (user_id, guild_id, name.lower())) as cur:
            row = await cur.fetchone()
        return row["body"] if row else None

    async def add_alias(self, user_id: int, guild_id: int, name: str, body: str) -> None:
        await self.db.conn.execute("INSERT INTO aliases (user_id, guild_id, name, body) VALUES (?, ?, ?, ?) ON CONFLICT(user_id, guild_id, name) DO UPDATE SET body=excluded.body", (user_id, guild_id, name.lower(), body))
        await self.db.conn.commit()

    async def remove_alias(self, user_id: int, guild_id: int, name: str) -> bool:
        cur = await self.db.conn.execute("DELETE FROM aliases WHERE user_id=? AND guild_id=? AND name=?", (user_id, guild_id, name.lower()))
        await self.db.conn.commit()
        return cur.rowcount > 0

    async def list_aliases(self, user_id: int, guild_id: int) -> dict[str, str]:
        async with self.db.conn.execute("SELECT name, body FROM aliases WHERE user_id=? AND guild_id=?", (user_id, guild_id)) as cur:
            rows = await cur.fetchall()
        return {row["name"]: row["body"] for row in rows}

    # --- Server Alias ---
    async def get_server_alias(self, guild_id: int, name: str) -> str | None:
        async with self.db.conn.execute("SELECT body FROM aliases WHERE user_id IS NULL AND guild_id=? AND name=?", (guild_id, name.lower())) as cur:
            row = await cur.fetchone()
        return row["body"] if row else None

    async def add_server_alias(self, guild_id: int, name: str, body: str) -> None:
        await self.db.conn.execute("INSERT INTO aliases (user_id, guild_id, name, body) VALUES (NULL, ?, ?, ?) ON CONFLICT(user_id, guild_id, name) DO UPDATE SET body=excluded.body", (guild_id, name.lower(), body))
        await self.db.conn.commit()

    async def remove_server_alias(self, guild_id: int, name: str) -> bool:
        cur = await self.db.conn.execute("DELETE FROM aliases WHERE user_id IS NULL AND guild_id=? AND name=?", (guild_id, name.lower()))
        await self.db.conn.commit()
        return cur.rowcount > 0

    async def list_server_aliases(self, guild_id: int) -> dict[str, str]:
        async with self.db.conn.execute("SELECT name, body FROM aliases WHERE user_id IS NULL AND guild_id=?", (guild_id,)) as cur:
            rows = await cur.fetchall()
        return {row["name"]: row["body"] for row in rows}

    # --- Server Vars ---
    async def get_server_vars(self, guild_id: int) -> dict[str, str]:
        async with self.db.conn.execute("SELECT name, value FROM servervars WHERE guild_id=?", (guild_id,)) as cur:
            rows = await cur.fetchall()
        return {row["name"]: row["value"] for row in rows}

    # --- Snippets ---
    async def get_snippet(self, user_id: int, guild_id: int, name: str, is_server: bool = False) -> str | None:
        if is_server:
            query = "SELECT value FROM snippets WHERE user_id IS NULL AND guild_id=? AND name=?"
            params = (guild_id, name.lower())
        else:
            query = "SELECT value FROM snippets WHERE user_id=? AND guild_id=? AND name=?"
            params = (user_id, guild_id, name.lower())
        async with self.db.conn.execute(query, params) as cur:
            row = await cur.fetchone()
        return row["value"] if row else None

    async def add_snippet(self, user_id: int | None, guild_id: int, name: str, value: str) -> None:
        await self.db.conn.execute(
            "INSERT INTO snippets (user_id, guild_id, name, value) VALUES (?, ?, ?, ?) "
            "ON CONFLICT(user_id, guild_id, name) DO UPDATE SET value=excluded.value",
            (user_id, guild_id, name.lower(), value)
        )
        await self.db.conn.commit()

    async def remove_snippet(self, user_id: int | None, guild_id: int, name: str) -> bool:
        if user_id:
            cur = await self.db.conn.execute("DELETE FROM snippets WHERE user_id=? AND guild_id=? AND name=?", (user_id, guild_id, name.lower()))
        else:
            cur = await self.db.conn.execute("DELETE FROM snippets WHERE user_id IS NULL AND guild_id=? AND name=?", (guild_id, name.lower()))
        await self.db.conn.commit()
        return cur.rowcount > 0

    async def list_snippets(self, user_id: int | None, guild_id: int) -> dict[str, str]:
        if user_id:
            query = "SELECT name, value FROM snippets WHERE user_id=? AND guild_id=?"
            params = (user_id, guild_id)
        else:
            query = "SELECT name, value FROM snippets WHERE user_id IS NULL AND guild_id=?"
            params = (guild_id,)
        async with self.db.conn.execute(query, params) as cur:
            rows = await cur.fetchall()
        return {row["name"]: row["value"] for row in rows}


class Aliases(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @property
    def char_manager(self): return self.bot.char_manager

    # ---- !cvar -------------------------------------------------------
    @commands.group(name="cvar", invoke_without_command=True)
    async def cvar_group(self, ctx: commands.Context):
        await ctx.reply("Usa `{ctx.clean_prefix}cvar set <nombre> <valor>`, `list` o `del <nombre>`.")

    @cvar_group.command(name="set")
    async def cvar_set(self, ctx: commands.Context, name: str, *, value: str):
        ch = await self.char_manager.get_active(ctx.author.id)
        if not ch: return await ctx.reply("❌ No tienes personaje activo.")
        await self.bot.db.conn.execute("INSERT INTO cvars (user_id, character_id, name, value) VALUES (?, ?, ?, ?) ON CONFLICT(user_id, character_id, name) DO UPDATE SET value=excluded.value", (ctx.author.id, ch.character_id, name.lower(), value))
        await self.bot.db.conn.commit()
        ch.cvars[name.lower()] = value
        await ctx.reply(f"✅ Variable `{name}` = `{value}` para **{ch.name}**.")

    @cvar_group.command(name="del", aliases=["remove", "delete"])
    async def cvar_del(self, ctx: commands.Context, name: str):
        ch = await self.char_manager.get_active(ctx.author.id)
        if not ch: return await ctx.reply("❌ No tienes personaje activo.")
        await self.bot.db.conn.execute("DELETE FROM cvars WHERE user_id=? AND character_id=? AND name=?", (ctx.author.id, ch.character_id, name.lower()))
        await self.bot.db.conn.commit()
        if name.lower() in ch.cvars: del ch.cvars[name.lower()]
        await ctx.reply(f"🗑️ Variable `{name}` eliminada.")

    @cvar_group.command(name="list")
    async def cvar_list(self, ctx: commands.Context):
        ch = await self.char_manager.get_active(ctx.author.id)
        if not ch: return await ctx.reply("❌ No tienes personaje activo.")
        if not ch.cvars: return await ctx.reply("No tienes variables personalizadas.")
        await ctx.reply(f"**Variables de {ch.name}:**\n" + "\n".join(f"`{k}` = {v}" for k, v in ch.cvars.items()))

    # ---- !alias ------------------------------------------------------
    @commands.group(name="alias", invoke_without_command=True)
    async def alias_group(self, ctx: commands.Context):
        await ctx.reply("Usa `{ctx.clean_prefix}alias add <nombre> <comando>`, `list` o `del <nombre>`.")

    @alias_group.command(name="add")
    async def alias_add(self, ctx: commands.Context, name: str, *, body: str):
        if name.lower() in ["alias", "cvar", "init", "char", "attack", "cast", "check", "save", "roll"]:
            return await ctx.reply("❌ No puedes sobrescribir un comando base.")
        prefix = ctx.clean_prefix
        if body.startswith(prefix): body = body[len(prefix):]
        body = body.strip('"\'')
        await self.bot.alias_manager.add_alias(ctx.author.id, ctx.guild.id, name, body)
        await ctx.reply(f"✅ Alias `{prefix}{name}` creado: `{prefix}{body}`.")

    @alias_group.command(name="del", aliases=["remove", "delete"])
    async def alias_del(self, ctx: commands.Context, name: str):
        ok = await self.bot.alias_manager.remove_alias(ctx.author.id, ctx.guild.id, name)
        await ctx.reply(f"🗑️ Alias `{name}` eliminado." if ok else f"❌ No existe el alias `{name}`.")

    @alias_group.command(name="list")
    async def alias_list(self, ctx: commands.Context):
        aliases = await self.bot.alias_manager.list_aliases(ctx.author.id, ctx.guild.id)
        if not aliases: return await ctx.reply("No tienes aliases.")
        await ctx.reply("**Tus Aliases:**\n" + "\n".join(f"`{ctx.clean_prefix}{k}` → `{ctx.clean_prefix}{v}`" for k, v in aliases.items()))

    # ---- !servalias --------------------------------------------------
    @commands.group(name="servalias", invoke_without_command=True)
    @commands.has_guild_permissions(manage_guild=True)
    async def servalias_group(self, ctx: commands.Context):
        lang = await self.bot.get_user_lang(ctx.author.id)
        await ctx.reply(t(lang, "sa_help", prefix=ctx.clean_prefix))

    @servalias_group.command(name="add")
    @commands.has_guild_permissions(manage_guild=True)
    async def servalias_add(self, ctx: commands.Context, name: str, *, body: str):
        lang = await self.bot.get_user_lang(ctx.author.id)
        prefix = ctx.clean_prefix
        if body.startswith(prefix): body = body[len(prefix):]
        body = body.strip('"\'')
        await self.bot.alias_manager.add_server_alias(ctx.guild.id, name, body)
        await ctx.reply(t(lang, "sa_added", prefix=prefix, name=name))

    @servalias_group.command(name="del", aliases=["remove", "delete"])
    @commands.has_guild_permissions(manage_guild=True)
    async def servalias_del(self, ctx: commands.Context, name: str):
        lang = await self.bot.get_user_lang(ctx.author.id)
        ok = await self.bot.alias_manager.remove_server_alias(ctx.guild.id, name)
        await ctx.reply(t(lang, "sa_removed", prefix=ctx.clean_prefix, name=name) if ok else "❌ Alias no encontrado.")

    @servalias_group.command(name="list")
    @commands.has_guild_permissions(manage_guild=True)
    async def servalias_list(self, ctx: commands.Context):
        lang = await self.bot.get_user_lang(ctx.author.id)
        aliases = await self.bot.alias_manager.list_server_aliases(ctx.guild.id)
        if not aliases: return await ctx.reply(t(lang, "sa_none"))
        await ctx.reply(t(lang, "sa_list", aliases="\n".join(f"`{ctx.clean_prefix}{k}` → `{ctx.clean_prefix}{v}`" for k, v in aliases.items())))

    # ---- !servervar --------------------------------------------------
    @commands.group(name="servervar", invoke_without_command=True)
    @commands.has_guild_permissions(manage_guild=True)
    async def servervar_group(self, ctx: commands.Context):
        lang = await self.bot.get_user_lang(ctx.author.id)
        await ctx.reply(t(lang, "sv_help", prefix=ctx.clean_prefix))

    @servervar_group.command(name="set")
    @commands.has_guild_permissions(manage_guild=True)
    async def servervar_set(self, ctx: commands.Context, name: str, *, value: str):
        lang = await self.bot.get_user_lang(ctx.author.id)
        if " " in name: return await ctx.reply(t(lang, "sv_invalid_name"))
        await self.bot.db.conn.execute("INSERT INTO servervars (guild_id, name, value) VALUES (?, ?, ?) ON CONFLICT(guild_id, name) DO UPDATE SET value=excluded.value", (ctx.guild.id, name.lower(), value))
        await self.bot.db.conn.commit()
        await ctx.reply(t(lang, "sv_set", name=name, value=value))

    @servervar_group.command(name="del", aliases=["remove", "delete"])
    @commands.has_guild_permissions(manage_guild=True)
    async def servervar_del(self, ctx: commands.Context, name: str):
        lang = await self.bot.get_user_lang(ctx.author.id)
        cur = await self.bot.db.conn.execute("DELETE FROM servervars WHERE guild_id=? AND name=?", (ctx.guild.id, name.lower()))
        await self.bot.db.conn.commit()
        await ctx.reply(t(lang, "sv_removed", name=name) if cur.rowcount > 0 else "❌ Variable no encontrada.")

    @servervar_group.command(name="list")
    @commands.has_guild_permissions(manage_guild=True)
    async def servervar_list(self, ctx: commands.Context):
        lang = await self.bot.get_user_lang(ctx.author.id)
        svars = await self.bot.alias_manager.get_server_vars(ctx.guild.id)
        if not svars: return await ctx.reply(t(lang, "sv_none"))
        await ctx.reply(t(lang, "sv_list", vars="\n".join(f"`{{{k}}}` = {v}" for k, v in svars.items())))

    # ---- !snippet ----------------------------------------------------
    @commands.group(name="snippet", invoke_without_command=True)
    async def snippet_group(self, ctx: commands.Context):
        lang = await self.bot.get_user_lang(ctx.author.id)
        await ctx.reply(t(lang, "sn_help", prefix=ctx.clean_prefix))

    @snippet_group.command(name="add")
    async def snippet_add(self, ctx: commands.Context, name: str, *, value: str):
        lang = await self.bot.get_user_lang(ctx.author.id)
        await self.bot.alias_manager.add_snippet(ctx.author.id, ctx.guild.id, name, value)
        await ctx.reply(t(lang, "sn_added", name=name))

    @snippet_group.command(name="del", aliases=["remove", "delete"])
    async def snippet_del(self, ctx: commands.Context, name: str):
        lang = await self.bot.get_user_lang(ctx.author.id)
        ok = await self.bot.alias_manager.remove_snippet(ctx.author.id, ctx.guild.id, name)
        await ctx.reply(t(lang, "sn_removed", name=name) if ok else "❌ Snippet no encontrado.")

    @snippet_group.command(name="list")
    async def snippet_list(self, ctx: commands.Context):
        lang = await self.bot.get_user_lang(ctx.author.id)
        snips = await self.bot.alias_manager.list_snippets(ctx.author.id, ctx.guild.id)
        if not snips: return await ctx.reply(t(lang, "sn_none"))
        await ctx.reply(t(lang, "sn_list", snippets="\n".join(f"`{{{k}}}` = {v}" for k, v in snips.items())))

    # ---- !servsnippet ------------------------------------------------
    @commands.group(name="servsnippet", invoke_without_command=True)
    @commands.has_guild_permissions(manage_guild=True)
    async def servsnippet_group(self, ctx: commands.Context):
        lang = await self.bot.get_user_lang(ctx.author.id)
        await ctx.reply(t(lang, "ssn_help", prefix=ctx.clean_prefix))

    @servsnippet_group.command(name="add")
    @commands.has_guild_permissions(manage_guild=True)
    async def servsnippet_add(self, ctx: commands.Context, name: str, *, value: str):
        lang = await self.bot.get_user_lang(ctx.author.id)
        await self.bot.alias_manager.add_snippet(None, ctx.guild.id, name, value)
        await ctx.reply(t(lang, "sn_added", name=name))

    @servsnippet_group.command(name="del", aliases=["remove", "delete"])
    @commands.has_guild_permissions(manage_guild=True)
    async def servsnippet_del(self, ctx: commands.Context, name: str):
        lang = await self.bot.get_user_lang(ctx.author.id)
        ok = await self.bot.alias_manager.remove_snippet(None, ctx.guild.id, name)
        await ctx.reply(t(lang, "sn_removed", name=name) if ok else "❌ Snippet no encontrado.")

    @servsnippet_group.command(name="list")
    @commands.has_guild_permissions(manage_guild=True)
    async def servsnippet_list(self, ctx: commands.Context):
        lang = await self.bot.get_user_lang(ctx.author.id)
        snips = await self.bot.alias_manager.list_snippets(None, ctx.guild.id)
        if not snips: return await ctx.reply(t(lang, "sn_none"))
        await ctx.reply(t(lang, "sn_list", snippets="\n".join(f"`{{{k}}}` = {v}" for k, v in snips.items())))


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Aliases(bot))