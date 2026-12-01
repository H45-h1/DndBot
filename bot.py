"""bot.py — Discord bot entry point."""
from __future__ import annotations

import asyncio
import logging
import os

import discord
from discord.ext import commands
from dotenv import load_dotenv

from character_manager import CharacterManager
from combat_tracker import CombatTracker
from db.connection import Database
from cogs.aliases import AliasManager

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
PREFIX = os.getenv("DISCORD_PREFIX", "!")
DB_PATH = os.getenv("DATABASE_PATH", "bot.db")

INITIAL_COGS = [
    "cogs.dice", 
    "cogs.characters", 
    "cogs.checks", 
    "cogs.actions", 
    "cogs.combat", 
    "cogs.aliases",
    "cogs.settings"
]

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
log = logging.getLogger("avrae_clone")


class DnDBot(commands.Bot):
    def __init__(self) -> None:
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(command_prefix=PREFIX, intents=intents, help_command=None)
        self.db = Database(DB_PATH)
        self.char_manager: CharacterManager | None = None
        self.combat_tracker: CombatTracker | None = None
        self.alias_manager: AliasManager | None = None
        self._synced = False
        self._lang_cache: dict[int, str] = {}

    async def get_user_lang(self, user_id: int) -> str:
        """Obtiene el idioma del usuario, usando caché en memoria."""
        if user_id in self._lang_cache:
            return self._lang_cache[user_id]
        
        async with self.db.conn.execute(
            "SELECT lang FROM user_settings WHERE user_id=?", (user_id,)
        ) as cur:
            row = await cur.fetchone()
        
        lang = row["lang"] if row else "en"
        self._lang_cache[user_id] = lang
        return lang

    async def setup_hook(self) -> None:
        await self.db.connect()
        self.char_manager = CharacterManager(self.db)
        self.combat_tracker = CombatTracker(self.db)
        self.alias_manager = AliasManager(self.db)
        
        for cog in INITIAL_COGS:
            await self.load_extension(cog)
            log.info("Loaded cog: %s", cog)

    async def on_message(self, message: discord.Message) -> None:
        if message.author.bot:
            return

        # Lógica de Aliases
        if message.content.startswith(self.command_prefix):
            content = message.content[len(self.command_prefix):]
            cmd_name = content.split(" ", 1)[0].lower()
            
            guild_id = message.guild.id if message.guild else 0
            alias_body = await self.alias_manager.get_alias(message.author.id, guild_id, cmd_name)
            
            if alias_body:
                args = content.split(" ", 1)[1] if " " in content else ""
                new_content = f"{self.command_prefix}{alias_body}"
                if args:
                    new_content += f" {args}"
                message.content = new_content

        await self.process_commands(message)

    async def on_ready(self) -> None:
        log.info("Logged in as %s (id=%s)", self.user, self.user.id)
        if not self._synced:
            try:
                synced = await self.tree.sync()
                log.info("Synced %d application commands", len(synced))
                self._synced = True
            except Exception as exc:
                log.exception("Slash command sync failed: %s", exc)

    async def close(self) -> None:
        await self.db.close()
        await super().close()


async def main() -> None:
    if not TOKEN:
        raise SystemExit("DISCORD_TOKEN is not set (check your .env file).")
    bot = DnDBot()
    async with bot:
        await bot.start(TOKEN)


if __name__ == "__main__":
    asyncio.run(main())