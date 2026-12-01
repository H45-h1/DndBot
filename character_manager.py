"""character_manager.py — Async CRUD for character sheets in SQLite."""
from __future__ import annotations

import json
from typing import Optional

from db.connection import Database
from models.character import Character


class CharacterManager:
    def __init__(self, db: Database) -> None:
        self.db = db

    async def _load_cvars(self, user_id: int, character_id: str) -> dict[str, str]:
        async with self.db.conn.execute(
            "SELECT name, value FROM cvars WHERE user_id=? AND character_id=?",
            (user_id, character_id)
        ) as cur:
            rows = await cur.fetchall()
        return {row["name"]: row["value"] for row in rows}

    async def create(self, user_id: int, character: Character) -> Character:
        if not character.character_id:
            character.character_id = Character().to_dict()["character_id"]

        async with self.db.conn.execute(
            "SELECT 1 FROM characters WHERE user_id=? AND character_id=?",
            (user_id, character.character_id),
        ) as cur:
            if await cur.fetchone():
                raise ValueError(
                    f"Character ID `{character.character_id}` already exists "
                    f"for this user."
                )

        async with self.db.conn.execute(
            "SELECT COUNT(*) AS c FROM characters WHERE user_id=?", (user_id,)
        ) as cur:
            row = await cur.fetchone()
        is_active = 1 if row["c"] == 0 else 0

        await self.db.conn.execute(
            "INSERT INTO characters "
            "(user_id, character_id, name, is_active, sheet_json) "
            "VALUES (?, ?, ?, ?, ?)",
            (
                user_id,
                character.character_id,
                character.name,
                is_active,
                json.dumps(character.to_dict()),
            ),
        )
        await self.db.conn.commit()
        return character

    async def list_all(self, user_id: int) -> list[tuple[Character, bool]]:
        async with self.db.conn.execute(
            "SELECT sheet_json, is_active FROM characters "
            "WHERE user_id=? ORDER BY created_at",
            (user_id,),
        ) as cur:
            rows = await cur.fetchall()
        result: list[tuple[Character, bool]] = []
        for row in rows:
            ch = Character.from_dict(json.loads(row["sheet_json"]))
            result.append((ch, bool(row["is_active"])))
        return result

    async def get(self, user_id: int, character_id: str) -> Optional[Character]:
        async with self.db.conn.execute(
            "SELECT sheet_json FROM characters "
            "WHERE user_id=? AND character_id=?",
            (user_id, character_id),
        ) as cur:
            row = await cur.fetchone()
        if not row: return None
        ch = Character.from_dict(json.loads(row["sheet_json"]))
        ch.cvars = await self._load_cvars(user_id, character_id)
        return ch

    async def get_active(self, user_id: int) -> Optional[Character]:
        async with self.db.conn.execute(
            "SELECT character_id, sheet_json FROM characters "
            "WHERE user_id=? AND is_active=1",
            (user_id,),
        ) as cur:
            row = await cur.fetchone()
        if not row: return None
        ch = Character.from_dict(json.loads(row["sheet_json"]))
        ch.cvars = await self._load_cvars(user_id, row["character_id"])
        return ch

    async def set_active(self, user_id: int, character_id: str) -> bool:
        async with self.db.conn.execute(
            "SELECT 1 FROM characters WHERE user_id=? AND character_id=?",
            (user_id, character_id),
        ) as cur:
            if not await cur.fetchone():
                return False
        await self.db.conn.execute(
            "UPDATE characters SET is_active=0 WHERE user_id=?", (user_id,)
        )
        await self.db.conn.execute(
            "UPDATE characters SET is_active=1 "
            "WHERE user_id=? AND character_id=?",
            (user_id, character_id),
        )
        await self.db.conn.commit()
        return True

    async def update(self, user_id: int, character: Character) -> None:
        await self.db.conn.execute(
            "UPDATE characters SET name=?, sheet_json=?, "
            "updated_at=CURRENT_TIMESTAMP "
            "WHERE user_id=? AND character_id=?",
            (
                character.name,
                json.dumps(character.to_dict()),
                user_id,
                character.character_id,
            ),
        )
        await self.db.conn.commit()

    async def delete(self, user_id: int, character_id: str) -> bool:
        async with self.db.conn.execute(
            "SELECT is_active FROM characters "
            "WHERE user_id=? AND character_id=?",
            (user_id, character_id),
        ) as cur:
            row = await cur.fetchone()
        if not row:
            return False
        was_active = bool(row["is_active"])
        await self.db.conn.execute(
            "DELETE FROM characters WHERE user_id=? AND character_id=?",
            (user_id, character_id),
        )
        if was_active:
            await self.db.conn.execute(
                "UPDATE characters SET is_active=1 WHERE user_id=? "
                "AND rowid=(SELECT MIN(rowid) FROM characters WHERE user_id=?)",
                (user_id, user_id),
            )
        await self.db.conn.commit()
        return True