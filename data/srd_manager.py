"""data/srd_manager.py — Gestor de datos del Compendio SRD local."""
from __future__ import annotations

import json
import os
from typing import Optional

class SRDManager:
    def __init__(self) -> None:
        self.monsters: dict[str, dict] = {}
        self.spells: dict[str, dict] = {}
        self.items: dict[str, dict] = {} 
        self.conditions: dict[str, dict] = {}

    def load_all(self) -> None:
        base_dir = os.path.join("data", "srd")
        
        self.monsters = self._load_file(os.path.join(base_dir, "monsters.json"))
        self.spells = self._load_file(os.path.join(base_dir, "spells.json"))
        self.items = self._load_file(os.path.join(base_dir, "items.json"))
        self.conditions = self._load_file(os.path.join(base_dir, "conditions.json"))

    def _load_file(self, path: str) -> dict:
        if not os.path.exists(path):
            return {}
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return {item["name"].lower(): item for item in data}

    def get_monster(self, name: str) -> Optional[dict]:
        return self.monsters.get(name.lower())

    def get_spell(self, name: str) -> Optional[dict]:
        return self.spells.get(name.lower())

    def get_item(self, name: str) -> Optional[dict]:
        return self.items.get(name.lower())

    def get_condition(self, name: str) -> Optional[dict]:
        return self.conditions.get(name.lower())

    def search_monsters(self, query: str) -> list[str]:
        q = query.lower()
        return [m["name"] for k, m in self.monsters.items() if q in k]