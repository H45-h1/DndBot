"""data/species.py — Especies del PHB 2024 con elecciones internas.

Estructura:
- SpeciesData: base (velocidad, visión, resistencias, rasgos)
- SpeciesChoice: override opcional por elección (linaje, legado, ascendencia)

Las especies que requieren elección según el PHB 2024:
  Dragonborn  -> 10 ascendencias dracónicas (tipo de resistencia)
  Elf         -> Drow / High / Wood (visión y velocidad varían)
  Gnome       -> Forest / Rock (rasgos mágicos)
  Goliath     -> 6 ascendencias de gigante
  Tiefling    -> Abisal / Ctónico / Infernal (resistencia y trucos)
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class SpeciesChoice:
    name_es: str
    darkvision_ft: int = 0        # 0 = hereda base
    speed_override: int = 0       # 0 = hereda base
    resistances: tuple[str, ...] = ()
    extra_traits: tuple[str, ...] = ()


@dataclass
class SpeciesData:
    name_es: str
    speed: int
    darkvision_ft: int = 0
    resistances: tuple[str, ...] = ()
    traits: tuple[str, ...] = ()
    size: str = "Medium"
    choice_label: str = ""        # "Linaje" | "Legado" | "Ascendencia"
    choices: dict[str, SpeciesChoice] = field(default_factory=dict)


# --- Dracónido: resistencias por tipo -------------------------------------
_DRAGON_ANCESTRIES = {
    "black":  ("Negro",   "acid"),
    "blue":   ("Azul",    "lightning"),
    "brass":  ("Latón",   "fire"),
    "bronze": ("Bronce",  "lightning"),
    "copper": ("Cobre",   "acid"),
    "gold":   ("Oro",     "fire"),
    "green":  ("Verde",   "poison"),
    "red":    ("Rojo",    "fire"),
    "silver": ("Plata",   "cold"),
    "white":  ("Blanco",  "cold"),
}
_DRAGONBORN_CHOICES = {
    k: SpeciesChoice(name_es=v[0], resistances=(v[1],))
    for k, v in _DRAGON_ANCESTRIES.items()
}


SPECIES: dict[str, SpeciesData] = {
    "aasimar": SpeciesData(
        "Aasimar", 30, 60,
        ("necrotic", "radiant"),
        ("Celestial Resistance", "Darkvision", "Healing Hands",
         "Light Bearer", "Celestial Revelation (nivel 3)"),
    ),
    "dragonborn": SpeciesData(
        "Dracónido", 30, 60,
        (),
        ("Draconic Ancestry", "Breath Weapon", "Damage Resistance",
         "Darkvision", "Draconic Flight"),
        choice_label="Ascendencia",
        choices=_DRAGONBORN_CHOICES,
    ),
    "dwarf": SpeciesData(
        "Enano", 30, 120, ("poison",),
        ("Darkvision", "Dwarven Resilience", "Dwarven Toughness", "Stonecunning"),
    ),
    "elf": SpeciesData(
        "Elfo", 30, 60, (),
        ("Darkvision", "Elven Lineage", "Fey Ancestry", "Keen Senses", "Trance"),
        choice_label="Linaje",
        choices={
            "drow":  SpeciesChoice("Drow", darkvision_ft=120),
            "high":  SpeciesChoice("Alto", darkvision_ft=60),
            "wood":  SpeciesChoice("De los bosques", darkvision_ft=60, speed_override=35),
        },
    ),
    "gnome": SpeciesData(
        "Gnomo", 30, 60, (),
        ("Darkvision", "Gnomish Cunning", "Gnomish Lineage"),
        size="Small",
        choice_label="Linaje",
        choices={
            "forest": SpeciesChoice("De los bosques", extra_traits=("Minor Illusion", "Speak with Small Beasts")),
            "rock":   SpeciesChoice("De las rocas", extra_traits=("Mending", "Prestidigitation", "Tinker")),
        },
    ),
    "goliath": SpeciesData(
        "Goliat", 35, 0, (),
        ("Giant Ancestry", "Large Form", "Powerful Build"),
        choice_label="Ascendencia",
        choices={
            "cloud": SpeciesChoice("De las nubes"),
            "fire":  SpeciesChoice("De fuego"),
            "frost": SpeciesChoice("De escarcha"),
            "hill":  SpeciesChoice("De las colinas"),
            "stone": SpeciesChoice("De piedra"),
            "storm": SpeciesChoice("De tormenta"),
        },
    ),
    "halfling": SpeciesData(
        "Mediano", 30, 0, (),
        ("Brave", "Halfling Nimbleness", "Luck", "Naturally Stealthy"),
        size="Small",
    ),
    "human": SpeciesData(
        "Humano", 30, 0, (),
        ("Resourceful", "Skillful", "Versatile"),
    ),
    "orc": SpeciesData(
        "Orco", 30, 120, (),
        ("Adrenaline Rush", "Darkvision", "Relentless Endurance"),
    ),
    "tiefling": SpeciesData(
        "Tiefling", 30, 60, (),
        ("Darkvision", "Fiendish Legacy", "Otherworldly Presence"),
        choice_label="Legado",
        choices={
            "abyssal":  SpeciesChoice("Abisal",  resistances=("poison",)),
            "chthonic": SpeciesChoice("Ctónico", resistances=("necrotic",)),
            "infernal": SpeciesChoice("Infernal", resistances=("fire",)),
        },
    ),
}


def resolve_species(text: str) -> str | None:
    t = text.strip().lower()
    if t in SPECIES:
        return t
    for key, data in SPECIES.items():
        if data.name_es.lower() == t:
            return key
    return None