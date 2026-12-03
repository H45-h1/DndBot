"""db/connection.py — Async SQLite connection manager."""
from __future__ import annotations
import aiosqlite

_SCHEMA = """
CREATE TABLE IF NOT EXISTS characters (
    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
    character_id TEXT NOT NULL, name TEXT NOT NULL, is_active INTEGER NOT NULL DEFAULT 0,
    sheet_json TEXT NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, UNIQUE(user_id, character_id)
);
CREATE TABLE IF NOT EXISTS combats (
    channel_id INTEGER PRIMARY KEY, round INTEGER NOT NULL DEFAULT 0,
    turn_index INTEGER NOT NULL DEFAULT 0, combatants_json TEXT NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS aliases (
    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, guild_id INTEGER,
    name TEXT NOT NULL, body TEXT NOT NULL, is_server INTEGER DEFAULT 0,
    UNIQUE(user_id, guild_id, name)
);
CREATE TABLE IF NOT EXISTS cvars (
    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
    character_id TEXT NOT NULL, name TEXT NOT NULL, value TEXT NOT NULL,
    UNIQUE(user_id, character_id, name)
);
CREATE TABLE IF NOT EXISTS servervars (
    guild_id INTEGER NOT NULL, name TEXT NOT NULL, value TEXT NOT NULL,
    PRIMARY KEY (guild_id, name)
);
CREATE TABLE IF NOT EXISTS user_settings (
    user_id INTEGER PRIMARY KEY, lang TEXT NOT NULL DEFAULT 'en'
);
CREATE TABLE IF NOT EXISTS server_settings (
    guild_id INTEGER PRIMARY KEY, prefix TEXT
);
CREATE TABLE IF NOT EXISTS snippets (
    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, guild_id INTEGER,
    name TEXT NOT NULL, value TEXT NOT NULL, is_server INTEGER DEFAULT 0,
    UNIQUE(user_id, guild_id, name)
);
CREATE INDEX IF NOT EXISTS idx_characters_user ON characters(user_id, is_active);
"""

class Database:
    def __init__(self, path: str = "bot.db") -> None:
        self.path = path
        self._conn: aiosqlite.Connection | None = None
    async def connect(self) -> None:
        self._conn = await aiosqlite.connect(self.path)
        self._conn.row_factory = aiosqlite.Row
        await self._conn.executescript(_SCHEMA)
        await self._conn.commit()
    @property
    def conn(self) -> aiosqlite.Connection:
        if self._conn is None: raise RuntimeError("Database not connected; call connect() first.")
        return self._conn
    async def close(self) -> None:
        if self._conn is not None:
            await self._conn.close()
            self._conn = None