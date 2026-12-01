"""data/spell_slots.py — Tablas de espacios de conjuro (PHB 2024)."""
from __future__ import annotations


_FULL_TABLE: dict[int, tuple[int, ...]] = {
    1:  (2,), 2:  (3,), 3:  (4, 2), 4:  (4, 3), 5:  (4, 3, 2),
    6:  (4, 3, 3), 7:  (4, 3, 3, 1), 8:  (4, 3, 3, 2),
    9:  (4, 3, 3, 3, 1), 10: (4, 3, 3, 3, 2),
    11: (4, 3, 3, 3, 2, 1), 12: (4, 3, 3, 3, 2, 1),
    13: (4, 3, 3, 3, 2, 1, 1), 14: (4, 3, 3, 3, 2, 1, 1),
    15: (4, 3, 3, 3, 2, 1, 1, 1), 16: (4, 3, 3, 3, 2, 1, 1, 1),
    17: (4, 3, 3, 3, 2, 1, 1, 1, 1), 18: (4, 3, 3, 3, 3, 1, 1, 1, 1),
    19: (4, 3, 3, 3, 3, 2, 1, 1, 1), 20: (4, 3, 3, 3, 3, 2, 2, 1, 1),
}

_HALF_TABLE: dict[int, tuple[int, ...]] = {
    1: (), 2: (2,), 3: (3,), 4: (3,), 5: (4, 2), 6: (4, 2),
    7: (4, 3), 8: (4, 3), 9: (4, 3, 2), 10: (4, 3, 2),
    11: (4, 3, 3), 12: (4, 3, 3), 13: (4, 3, 3, 1), 14: (4, 3, 3, 1),
    15: (4, 3, 3, 2), 16: (4, 3, 3, 2),
    17: (4, 3, 3, 3, 1), 18: (4, 3, 3, 3, 1),
    19: (4, 3, 3, 3, 2), 20: (4, 3, 3, 3, 2),
}

_PACT_TABLE: dict[int, tuple[int, int]] = {
    1: (1, 1), 2: (2, 1), 3: (2, 2), 4: (2, 2),
    5: (2, 3), 6: (2, 3), 7: (2, 4), 8: (2, 4),
    9: (2, 5), 10: (2, 5), 11: (3, 5), 12: (3, 5),
    13: (3, 5), 14: (3, 5), 15: (3, 5), 16: (3, 5),
    17: (4, 5), 18: (4, 5), 19: (4, 5), 20: (4, 5),
}


def _tuple_to_dict(tup: tuple[int, ...]) -> dict[str, dict[str, int]]:
    return {str(i + 1): {"current": n, "max": n} for i, n in enumerate(tup) if n > 0}


def spell_slots_for(class_key: str, level: int) -> dict[str, dict[str, int]]:
    from data.classes import CLASSES
    level = max(1, min(20, level))
    cd = CLASSES.get(class_key)
    if cd is None or cd.caster_type == "none":
        return {}
    if cd.caster_type == "full":
        return _tuple_to_dict(_FULL_TABLE[level])
    if cd.caster_type == "half":
        return _tuple_to_dict(_HALF_TABLE[level])
    if cd.caster_type == "pact":
        n, slot_lvl = _PACT_TABLE[level]
        return {str(slot_lvl): {"current": n, "max": n}}
    return {}


def pact_slots_for(class_key: str, level: int) -> dict[str, int] | None:
    from data.classes import CLASSES
    if CLASSES.get(class_key) is None:
        return None
    if CLASSES[class_key].caster_type != "pact":
        return None
    level = max(1, min(20, level))
    n, lvl = _PACT_TABLE[level]
    return {"slots": n, "level": lvl}