"""bot.py — Discord bot entry point."""
from __future__ import annotations
import asyncio
import logging
import os
import re
import discord
from discord.ext import commands
from dotenv import load_dotenv

from character_manager import CharacterManager
from combat_tracker import CombatTracker
from db.connection import Database
from cogs.aliases import AliasManager
from data.srd_manager import SRDManager

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
PREFIX = os.getenv("DISCORD_PREFIX", "dnd!")
PREFIX = PREFIX.strip("\"'")
DB_PATH = os.getenv("DATABASE_PATH", "bot.db")

INITIAL_COGS = [
    "cogs.dice", "cogs.characters", "cogs.checks", "cogs.actions",
    "cogs.combat", "cogs.aliases", "cogs.settings", "cogs.compendium",
    "cogs.monster_actions", "cogs.pbp", "cogs.utility", "cogs.errors"
]

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
log = logging.getLogger("avrae_clone")

class DnDBot(commands.Bot):
    def __init__(self) -> None:
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(
            command_prefix=self.get_prefix, 
            intents=intents, 
            help_command=None,
            allowed_mentions=discord.AllowedMentions.none()
        )
        self.db = Database(DB_PATH)
        self.char_manager: CharacterManager | None = None
        self.combat_tracker: CombatTracker | None = None
        self.alias_manager: AliasManager | None = None
        self.srd_manager: SRDManager | None = None
        self._synced = False
        self._lang_cache: dict[int, str] = {}

    async def get_prefix(self, message: discord.Message) -> str:
        if not message.guild: return commands.when_mentioned_or(PREFIX)(self, message)
        try:
            async with self.db.conn.execute("SELECT prefix FROM server_settings WHERE guild_id=?", (message.guild.id,)) as cur:
                row = await cur.fetchone()
            if row and row["prefix"]: return commands.when_mentioned_or(row["prefix"])(self, message)
        except Exception: pass
        return commands.when_mentioned_or(PREFIX)(self, message)

    async def get_user_lang(self, user_id: int) -> str:
        if user_id in self._lang_cache: return self._lang_cache[user_id]
        try:
            async with self.db.conn.execute("SELECT lang FROM user_settings WHERE user_id=?", (user_id,)) as cur:
                row = await cur.fetchone()
            lang = row["lang"] if row else "en"
        except Exception: lang = "en"
        self._lang_cache[user_id] = lang
        return lang

    async def setup_hook(self) -> None:
        log.info(f"USING DEFAULT PREFIX: '{PREFIX}'")
        await self.db.connect()
        self.char_manager = CharacterManager(self.db)
        self.combat_tracker = CombatTracker(self.db)
        self.alias_manager = AliasManager(self.db)
        self.srd_manager = SRDManager()
        self.srd_manager.load_all()
        log.info("Loaded local SRD data.")
        
        for cog in INITIAL_COGS:
            try:
                await self.load_extension(cog)
                log.info("Loaded cog: %s", cog)
            except Exception as e:
                log.error(f"FAILED to load {cog}: {e}")

    async def on_message(self, message: discord.Message) -> None:
        if message.author.bot: return

        current_prefix = await self.get_prefix(message)
        prefix_str = next((p for p in current_prefix if isinstance(p, str)), PREFIX) if isinstance(current_prefix, list) else current_prefix

        if message.content.lower().startswith(prefix_str.lower()):
            content = message.content[len(prefix_str):]
            cmd_name = content.split(" ", 1)[0].lower()
            guild_id = message.guild.id if message.guild else 0

            try:
                # 1. Resolver Snippets y Variables de Servidor
                if "{" in message.content and "}" in message.content:
                    # Buscar todos los bloques {nombre}
                    matches = re.findall(r"\{([a-zA-Z0-9_]+)\}", message.content)
                    for name in set(matches):
                        replacement = None
                        
                        # Buscar Snippet Personal
                        if hasattr(self, 'alias_manager'):
                            snippet = await self.alias_manager.get_snippet(message.author.id, guild_id, name)
                            if snippet: replacement = snippet
                            
                            # Buscar Snippet de Servidor (si no hay personal)
                            if not replacement and guild_id:
                                snippet = await self.alias_manager.get_snippet(None, guild_id, name, is_server=True)
                                if snippet: replacement = snippet
                            
                            # Buscar Variable de Servidor (si no hay snippet)
                            if not replacement and guild_id:
                                svars = await self.alias_manager.get_server_vars(guild_id)
                                if name in svars: replacement = svars[name]

                        if replacement:
                            message.content = message.content.replace(f"{{{name}}}", replacement)

                # 2. Resolver Alias
                if hasattr(self, 'alias_manager'):
                    alias_body = await self.alias_manager.get_alias(message.author.id, guild_id, cmd_name)
                    if not alias_body and guild_id:
                        alias_body = await self.alias_manager.get_server_alias(guild_id, cmd_name)

                    if alias_body:
                        alias_body = alias_body.strip('"\'')
                        args = content.split(" ", 1)[1] if " " in content else ""
                        new_content = f"{prefix_str}{alias_body}"
                        if args: new_content += f" {args}"
                        message.content = new_content
            except Exception as e:
                log.error(f"Error procesando macros: {e}")

        # 3. Procesar el comando
        await self.process_commands(message)

    async def on_ready(self) -> None:
        log.info("Logged in as %s (id=%s)", self.user, self.user.id)
        if not self._synced:
            try:
                synced = await self.tree.sync()
                log.info("Synced %d application commands", len(synced))
                self._synced = True
            except Exception as exc: log.exception("Slash command sync failed: %s", exc)

    async def close(self) -> None:
        await self.db.close()
        await super().close()

async def main() -> None:
    if not TOKEN: raise SystemExit("DISCORD_TOKEN is not set.")
    bot = DnDBot()
    async with bot:
        await bot.start(TOKEN)

if __name__ == "__main__":
    asyncio.run(main())