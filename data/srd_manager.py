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
        self.classes: dict[str, dict] = {}
        self.races: dict[str, dict] = {}

    def load_all(self) -> None:
        """Carga todos los archivos JSON del SRD en memoria."""
        base_dir = os.path.join("data", "srd")
        
        self.monsters = self._load_file(os.path.join(base_dir, "monsters.json"))
        self.spells = self._load_file(os.path.join(base_dir, "spells.json"))
        # Aquí se añadirían items.json, conditions.json, etc. en el futuro

    def _load_file(self, path: str) -> dict:
        if not os.path.exists(path):
            return {}
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        # Convertimos a diccionario usando el nombre en minúsculas como clave
        return {item["name"].lower(): item for item in data}

    def get_monster(self, name: str) -> Optional[dict]:
        return self.monsters.get(name.lower())

    def get_spell(self, name: str) -> Optional[dict]:
        return self.spells.get(name.lower())

    def search_monsters(self, query: str) -> list[str]:
        """Devuelve nombres de monstruos que coincidan parcialmente con la búsqueda."""
        q = query.lower()
        return [m["name"] for k, m in self.monsters.items() if q in k]