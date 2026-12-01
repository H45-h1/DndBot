"""bot.py — Discord bot entry point."""
from __future__ import annotations

import asyncio
import logging
import os

import discord
from discord.ext import commands
from dotenv import load_dotenv

from character_manager import CharacterManager
from db.connection import Database

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
PREFIX = os.getenv("DISCORD_PREFIX", "!")
DB_PATH = os.getenv("DATABASE_PATH", "bot.db")

INITIAL_COGS = ["cogs.dice", "cogs.characters", "cogs.checks", "cogs.actions"]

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
        self._synced = False

    async def setup_hook(self) -> None:
        await self.db.connect()
        self.char_manager = CharacterManager(self.db)
        for cog in INITIAL_COGS:
            await self.load_extension(cog)
            log.info("Loaded cog: %s", cog)

    async def on_ready(self) -> None:
        log.info("Logged in as %s (id=%s)", self.user, self.user.id)
        if not self._synced:
            try:
                synced = await self.tree.sync()
                log.info("Synced %d application commands", len(synced))
                self._synced = True
            except Exception as exc:  # pragma: no cover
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