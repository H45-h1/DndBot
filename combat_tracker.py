"""combat_tracker.py — Rastreador de combate y resolución de daño (Fase 4)."""
from __future__ import annotations

import json
import uuid
from dataclasses import dataclass, field, asdict
from typing import Optional

from db.connection import Database
from dice_engine import DiceEngine
from models.character import Character


@dataclass
class Combatant:
    id: str
    name: str
    initiative: int
    ac: int
    hp_current: int
    hp_max: int
    hp_temp: int = 0
    resistances: list[str] = field(default_factory=list)
    vulnerabilities: list[str] = field(default_factory=list)
    immunities: list[str] = field(default_factory=list)
    conditions: list[dict] = field(default_factory=list)  # [{"name": "Prone", "duration": 2}]
    is_player: bool = False
    user_id: Optional[int] = None
    save_bonus: int = 0  # Para tiradas de salvación de enemigos

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Combatant":
        return cls(**data)

    @property
    def is_dead(self) -> bool:
        return self.hp_current <= 0


@dataclass
class CombatState:
    channel_id: int
    round: int
    turn_index: int
    combatants: list[Combatant]

    def get_current(self) -> Optional[Combatant]:
        if not self.combatants:
            return None
        return self.combatants[self.turn_index % len(self.combatants)]

    def get_by_name(self, name: str) -> Optional[Combatant]:
        for c in self.combatants:
            if c.name.lower() == name.lower():
                return c
        return None


class CombatTracker:
    def __init__(self, db: Database) -> None:
        self.db = db
        self.dice = DiceEngine()

    async def get_state(self, channel_id: int) -> Optional[CombatState]:
        async with self.db.conn.execute(
            "SELECT * FROM combats WHERE channel_id=?", (channel_id,)
        ) as cur:
            row = await cur.fetchone()
        if not row:
            return None
        data = json.loads(row["combatants_json"])
        combatants = [Combatant.from_dict(c) for c in data]
        return CombatState(
            channel_id=channel_id,
            round=row["round"],
            turn_index=row["turn_index"],
            combatants=combatants,
        )

    async def save_state(self, state: CombatState) -> None:
        data = [c.to_dict() for c in state.combatants]
        await self.db.conn.execute(
            "INSERT INTO combats (channel_id, round, turn_index, combatants_json, updated_at) "
            "VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP) "
            "ON CONFLICT(channel_id) DO UPDATE SET "
            "round=excluded.round, turn_index=excluded.turn_index, "
            "combatants_json=excluded.combatants_json, updated_at=CURRENT_TIMESTAMP",
            (state.channel_id, state.round, state.turn_index, json.dumps(data)),
        )
        await self.db.conn.commit()

    async def end_combat(self, channel_id: int) -> None:
        await self.db.conn.execute("DELETE FROM combats WHERE channel_id=?", (channel_id,))
        await self.db.conn.commit()

    async def add_combatant(self, channel_id: int, combatant: Combatant) -> CombatState:
        state = await self.get_state(channel_id)
        if not state:
            state = CombatState(channel_id, round=1, turn_index=0, combatants=[])
        state.combatants.append(combatant)
        # Ordenar por iniciativa (descendente)
        state.combatants.sort(key=lambda c: c.initiative, reverse=True)
        await self.save_state(state)
        return state

    async def next_turn(self, channel_id: int) -> Optional[CombatState]:
        state = await self.get_state(channel_id)
        if not state or not state.combatants:
            return None

        current = state.get_current()
        # Tick down conditions for the combatant whose turn just ended
        if current:
            new_conds = []
            for cond in current.conditions:
                cond["duration"] -= 1
                if cond["duration"] > 0:
                    new_conds.append(cond)
            current.conditions = new_conds

        state.turn_index += 1
        if state.turn_index >= len(state.combatants):
            state.turn_index = 0
            state.round += 1

        await self.save_state(state)
        return state

    async def resolve_damage(
        self, channel_id: int, target_name: str, damage: int, dtype: str
    ) -> tuple[Optional[Combatant], str]:
        state = await self.get_state(channel_id)
        if not state:
            return None, "No hay combate activo en este canal."
        
        target = state.get_by_name(target_name)
        if not target:
            return None, f"Objetivo `{target_name}` no encontrado en el combate."

        dtype = dtype.lower()
        note = ""

        # 1. Inmunidad
        if dtype in target.immunities:
            note = "🛡️ **Inmune** (0 daño)."
            damage = 0
        # 2. Resistencia (redondeo hacia abajo)
        elif dtype in target.resistances:
            damage = damage // 2
            note = "🛡️ **Resistente** (daño a la mitad)."
        # 3. Vulnerabilidad
        elif dtype in target.vulnerabilities:
            damage = damage * 2
            note = "💥 **Vulnerable** (daño duplicado)."

        if damage > 0:
            # Absorber con HP temporal
            if target.hp_temp > 0:
                absorbed = min(target.hp_temp, damage)
                target.hp_temp -= absorbed
                damage -= absorbed
                if absorbed > 0:
                    note += f" ({absorbed} absorbido por HP temporal)."
            
            target.hp_current = max(0, target.hp_current - damage)
            if target.hp_current == 0:
                note += " 💀 **¡Ha caído a 0 HP!**"

        await self.save_state(state)
        return target, note

    async def apply_healing(self, channel_id: int, target_name: str, amount: int) -> tuple[Optional[Combatant], str]:
        state = await self.get_state(channel_id)
        if not state:
            return None, "No hay combate activo."
        target = state.get_by_name(target_name)
        if not target:
            return None, f"Objetivo `{target_name}` no encontrado."
            
        target.hp_current = min(target.hp_max, target.hp_current + amount)
        await self.save_state(state)
        return target, ""

    async def add_effect(self, channel_id: int, target_name: str, effect_name: str, duration: int) -> tuple[Optional[Combatant], str]:
        state = await self.get_state(channel_id)
        if not state:
            return None, "No hay combate activo."
        target = state.get_by_name(target_name)
        if not target:
            return None, f"Objetivo `{target_name}` no encontrado."
        
        target.conditions.append({"name": effect_name, "duration": duration})
        await self.save_state(state)
        return target, ""