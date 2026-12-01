"""data/classes.py — Datos de las 12 clases del PHB 2024."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ClassData:
    name_es: str
    hit_die: str
    saves: tuple[str, ...]
    armor: tuple[str, ...]
    weapons: tuple[str, ...]
    tools: tuple[str, ...]
    spellcasting: str | None
    subclass_level: int
    caster_type: str


CLASSES: dict[str, ClassData] = {
    "barbarian": ClassData("Bárbaro", "d12", ("str", "con"),
        ("light", "medium", "shield"), ("simple", "martial"), (), None, 3, "none"),
    "bard": ClassData("Bardo", "d8", ("dex", "cha"),
        ("light",), ("simple",), ("musical_instrument",), "cha", 3, "full"),
    "cleric": ClassData("Clérigo", "d8", ("wis", "cha"),
        ("light", "medium", "shield"), ("simple",), (), "wis", 3, "full"),
    "druid": ClassData("Druida", "d8", ("int", "wis"),
        ("light", "medium", "shield"), ("simple",), ("herbalism_kit",), "wis", 3, "full"),
    "fighter": ClassData("Guerrero", "d10", ("str", "con"),
        ("light", "medium", "heavy", "shield"),
        ("simple", "martial"), (), None, 3, "none"),
    "monk": ClassData("Monje", "d8", ("str", "dex"),
        (), ("simple",), ("artisan_tool",), None, 3, "none"),
    "paladin": ClassData("Paladín", "d10", ("wis", "cha"),
        ("light", "medium", "heavy", "shield"),
        ("simple", "martial"), (), "cha", 3, "half"),
    "ranger": ClassData("Explorador", "d10", ("str", "dex"),
        ("light", "medium", "shield"), ("simple", "martial"), (), "wis", 3, "half"),
    "rogue": ClassData("Pícaro", "d8", ("dex", "int"),
        ("light",), ("simple",), ("thieves_tools",), None, 3, "none"),
    "sorcerer": ClassData("Hechicero", "d6", ("con", "cha"),
        (), ("simple",), (), "cha", 3, "full"),
    "warlock": ClassData("Brujo", "d8", ("wis", "cha"),
        ("light",), ("simple",), (), "cha", 3, "pact"),
    "wizard": ClassData("Mago", "d6", ("int", "wis"),
        (), ("simple",), (), "int", 3, "full"),
}


def resolve_class(text: str) -> str | None:
    t = text.strip().lower()
    if t in CLASSES:
        return t
    for key, data in CLASSES.items():
        if data.name_es.lower() == t:
            return key
    return None


def subclass_options(class_key: str) -> list[str]:
    return {
        "barbarian": ["Senda del Árbol del Mundo", "Senda del berserker",
                      "Senda del corazón salvaje", "Senda del fanático"],
        "bard": ["Colegio de la danza", "Colegio del conocimiento",
                 "Colegio del glamour", "Colegio del valor"],
        "cleric": ["Dominio de la guerra", "Dominio de la luz",
                   "Dominio de la vida", "Dominio del engaño"],
        "druid": ["Círculo de la luna", "Círculo de la tierra",
                  "Círculo de las estrellas", "Círculo del mar"],
        "fighter": ["Caballero arcano", "Campeón",
                    "Guerrero psiónico", "Maestro del combate"],
        "monk": ["Guerrero de la mano abierta", "Guerrero de la misericordia",
                 "Guerrero de la sombra", "Guerrero de los elementos"],
        "paladin": ["Juramento de entrega", "Juramento de gloria",
                    "Juramento de los antiguos", "Juramento de venganza"],
        "ranger": ["Acechador en la penumbra", "Cazador",
                   "Errante feérico", "Señor de las bestias"],
        "rogue": ["Asesino", "Embaucador arcano", "Ladrón", "Rebanaalmas"],
        "sorcerer": ["Hechicería aberrante", "Hechicería de magia salvaje",
                     "Hechicería dracónica", "Hechicería mecánica"],
        "warlock": ["Patrón celestial", "Patrón feérico",
                    "Patrón infernal", "Patrón primigenio"],
        "wizard": ["Abjurador", "Adivino", "Evocador", "Ilusionista"],
    }.get(class_key, [])