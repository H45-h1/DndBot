"""data/backgrounds.py — Trasfondos del PHB 2024 (cap. 4)."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class BackgroundData:
    name_es: str
    skills: tuple[str, ...]
    tool: str
    origin_feat: str
    equipment: str = ""


BACKGROUNDS: dict[str, BackgroundData] = {
    "acolyte": BackgroundData("Acólito", ("insight", "religion"), "calligrapher",
        "magic_initiate_cleric",
        "Calligrapher's supplies, Book (prayers), Holy symbol, Parchment (10), Robe"),
    "artisan": BackgroundData("Artesano", ("investigation", "persuasion"), "artisan_tool",
        "crafter", "Artisan's tools (chosen), 2 pouches, Traveler's clothes"),
    "charlatan": BackgroundData("Charlatán", ("deception", "sleight of hand"), "forgery_kit",
        "skilled", "Forgery kit, Costume, Fine clothes, 15 GP"),
    "criminal": BackgroundData("Criminal", ("sleight of hand", "stealth"), "thieves_tools",
        "alert", "Thieves' tools, Crowbar, Dark common clothes with hood, 16 GP"),
    "entertainer": BackgroundData("Animador", ("acrobatics", "performance"), "musical_instrument",
        "musician", "Musical instrument (chosen), Costume, 11 GP"),
    "farmer": BackgroundData("Campesino", ("animal handling", "nature"), "carpenter",
        "tough", "Carpenter's tools, Sickle, Traveler's clothes, 9 GP"),
    "guard": BackgroundData("Guardia", ("athletics", "perception"), "gaming_set",
        "alert", "Spear, Light crossbow (20 bolts), Gaming set, Hooded lantern, Manacles, 12 GP"),
    "guide": BackgroundData("Guía", ("stealth", "survival"), "cartographer",
        "magic_initiate_druid",
        "Cartographer's tools, Shortbow (20 arrows), Bedroll, Quiver, Tent, 3 GP"),
    "hermit": BackgroundData("Ermitaño", ("medicine", "religion"), "herbalism_kit",
        "magic_initiate_cleric",
        "Herbalism kit, Book (philosophy), Lamp, Oil (3 flasks), Blanket, 16 GP"),
    "merchant": BackgroundData("Comerciante", ("animal handling", "persuasion"), "navigator",
        "lucky", "Navigator's tools, 2 pouches, Traveler's clothes, 22 GP"),
    "noble": BackgroundData("Noble", ("history", "persuasion"), "gaming_set",
        "skilled", "Gaming set, Fine clothes, Signet ring, Scroll of pedigree, 29 GP"),
    "sage": BackgroundData("Erudito", ("arcana", "history"), "calligrapher",
        "magic_initiate_wizard",
        "Calligrapher's supplies, Book (history), Parchment (8 sheets), Robe, 8 GP"),
    "sailor": BackgroundData("Marinero", ("acrobatics", "perception"), "navigator",
        "tavern_brawler", "Navigator's tools, Dagger, Traveler's clothes, Rope (50 ft.), 20 GP"),
    "scribe": BackgroundData("Escriba", ("investigation", "perception"), "calligrapher",
        "skilled",
        "Calligrapher's supplies, Fine clothes, Lamp, Oil (3 flasks), Parchment (12 sheets), 23 GP"),
    "soldier": BackgroundData("Soldado", ("athletics", "intimidation"), "gaming_set",
        "savage_attacker",
        "Spear, Shortbow (20 arrows), Gaming set, Healer's kit, Quiver, Traveler's clothes, 14 GP"),
    "wayfarer": BackgroundData("Vagabundo", ("insight", "stealth"), "thieves_tools",
        "lucky", "Thieves' tools, Dagger (2), Gaming set, Bedroll, Traveler's clothes, 16 GP"),
}


def resolve_background(text: str) -> str | None:
    t = text.strip().lower()
    if t in BACKGROUNDS:
        return t
    for key, data in BACKGROUNDS.items():
        if data.name_es.lower() == t:
            return key
    return None