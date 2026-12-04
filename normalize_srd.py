"""normalize_srd.py — Normaliza los JSON de Open5e y los guarda para el bot."""
import json
import os

RAW_DIR = os.path.join("data", "srd", "raw")
OUT_DIR = os.path.join("data", "srd")

def load_raw(doc, endpoint):
    path = os.path.join(RAW_DIR, f"{doc}_{endpoint}.json")
    if not os.path.exists(path): return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def get_str(val):
    """Convierte diccionarios o listas anidadas de Open5e en texto plano."""
    if isinstance(val, dict):
        return str(val.get("name", val.get("key", "Unknown")))
    if isinstance(val, list):
        return ", ".join(get_str(v) for v in val)
    return str(val) if val is not None else "Unknown"

def merge_and_normalize(doc_2024, doc_2014, endpoint, normalizer_func):
    items_2024 = load_raw(doc_2024, endpoint)
    items_2014 = load_raw(doc_2014, endpoint)
    
    merged = {}
    for item in items_2014:
        merged[item["name"].lower()] = normalizer_func(item)
    for item in items_2024:
        merged[item["name"].lower()] = normalizer_func(item)
    
    return list(merged.values())

def norm_monster(m):
    speed_data = m.get("speed", {})
    if isinstance(speed_data, dict):
        speed_str = ", ".join(f"{k} {v} ft." for k, v in speed_data.items())
    else:
        speed_str = get_str(speed_data)
    
    return {
        "name": get_str(m.get("name", "Unknown")),
        "size": get_str(m.get("size", "Medium")),
        "type": get_str(m.get("type", "Unknown")),
        "alignment": get_str(m.get("alignment", "Unaligned")),
        "ac": m.get("armor_class", 10),
        "hp": m.get("hit_points", 1),
        "hp_dice": get_str(m.get("hit_dice", "1d4")),
        "speed": speed_str or "30 ft.",
        "stats": {
            "str": m.get("ability_scores", {}).get("strength", 10),
            "dex": m.get("ability_scores", {}).get("dexterity", 10),
            "con": m.get("ability_scores", {}).get("constitution", 10),
            "int": m.get("ability_scores", {}).get("intelligence", 10),
            "wis": m.get("ability_scores", {}).get("wisdom", 10),
            "cha": m.get("ability_scores", {}).get("charisma", 10)
        },
        "saves": {k[:3].lower(): v for k, v in m.get("saving_throws", {}).items() if isinstance(v, int)},
        "skills": {k.lower(): v for k, v in m.get("skills", {}).items() if isinstance(v, int)},
        "senses": get_str(m.get("senses", "")),
        "languages": get_str(m.get("languages", "")),
        "cr": get_str(m.get("challenge_rating", "0")),
        "traits": [{"name": get_str(t.get("name", "")), "desc": get_str(t.get("desc", ""))} for t in m.get("special_abilities", [])],
        "actions": [{
            "name": get_str(a.get("name", "")),
            "desc": get_str(a.get("desc", "")),
            "to_hit": a.get("attack_bonus"),
            "damage": get_str(a.get("damage_dice")),
            "damage_type": get_str(a.get("damage_type", ""))
        } for a in m.get("actions", [])]
    }

def norm_spell(s):
    return {
        "name": get_str(s.get("name", "Unknown")),
        "level": s.get("level", 0),
        "school": get_str(s.get("school", "Unknown")),
        "cast_time": get_str(s.get("casting_time", "1 action")),
        "range": get_str(s.get("range", "Self")),
        "components": get_str(s.get("components", "V, S")),
        "duration": get_str(s.get("duration", "Instantaneous")),
        "desc": get_str(s.get("desc", ""))
    }

def norm_item(i):
    return {
        "name": get_str(i.get("name", "Unknown")),
        "type": get_str(i.get("type", "Unknown")),
        "rarity": get_str(i.get("rarity", "Unknown")),
        "desc": get_str(i.get("desc", ""))
    }

def main():
    if not os.path.exists(RAW_DIR):
        print("❌ No se encontró la carpeta raw.")
        return

    monsters = merge_and_normalize("srd-2024", "srd-2014", "creatures", norm_monster)
    with open(os.path.join(OUT_DIR, "monsters.json"), "w", encoding="utf-8") as f:
        json.dump(monsters, f, indent=2, ensure_ascii=False)
    print(f"✅ Monstruos: {len(monsters)}")

    spells = merge_and_normalize("srd-2024", "srd-2014", "spells", norm_spell)
    with open(os.path.join(OUT_DIR, "spells.json"), "w", encoding="utf-8") as f:
        json.dump(spells, f, indent=2, ensure_ascii=False)
    print(f"✅ Conjuros: {len(spells)}")

    items = merge_and_normalize("srd-2024", "srd-2014", "items", norm_item)
    with open(os.path.join(OUT_DIR, "items.json"), "w", encoding="utf-8") as f:
        json.dump(items, f, indent=2, ensure_ascii=False)
    print(f"✅ Objetos: {len(items)}")

if __name__ == "__main__":
    main()