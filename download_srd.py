"""download_srd.py — Descarga y formatea los datos del SRD de código abierto."""
import urllib.request
import ssl
import json
import os

def format_speed(speed_dict):
    if isinstance(speed_dict, str): return speed_dict
    parts = []
    for k, v in speed_dict.items():
        if k == "walk": parts.insert(0, f"{v} ft.")
        else: parts.append(f"{k} {v} ft.")
    return ", ".join(parts)

def fetch_all(url):
    results = []
    # Creamos un contexto SSL que no verifica el certificado para esta descarga.
    # Es seguro aquí porque son datos públicos del SRD, no información sensible.
    context = ssl._create_unverified_context()

    while url:
        print(f"Descargando: {url}")
        req = urllib.request.Request(url, headers={'User-Agent': 'DnDBot/1.0'})
        # Pasamos el contexto al abrir la URL
        with urllib.request.urlopen(req, context=context) as response:
            data = json.loads(response.read().decode())
            results.extend(data['results'])
            url = data.get('next')
    return results

def main():
    if not os.path.exists("data/srd"):
        os.makedirs("data/srd")
        print("Carpeta data/srd creada.")

    # 1. DESCARGAR MONSTRUOS
    print("Iniciando descarga de Monstruos...")
    monsters_raw = fetch_all("https://api.open5e.com/monsters/?limit=500&format=json")
    monsters = []
    
    for m in monsters_raw:
        mon = {
            "name": m.get("name") or "Unknown",
            "size": m.get("size") or "Medium",
            "type": m.get("type") or "Unknown",
            "alignment": m.get("alignment") or "Unaligned",
            "ac": m.get("armor_class") if m.get("armor_class") is not None else 10,
            "hp": m.get("hit_points") if m.get("hit_points") is not None else 1,
            "hp_dice": m.get("hit_dice") or "1d4",
            "speed": format_speed(m.get("speed") or {}),
            "stats": {
                "str": m.get("strength") if m.get("strength") is not None else 10,
                "dex": m.get("dexterity") if m.get("dexterity") is not None else 10,
                "con": m.get("constitution") if m.get("constitution") is not None else 10,
                "int": m.get("intelligence") if m.get("intelligence") is not None else 10,
                "wis": m.get("wisdom") if m.get("wisdom") is not None else 10,
                "cha": m.get("charisma") if m.get("charisma") is not None else 10,
            },
            "saves": {},
            "skills": m.get("skills") or {},
            "senses": m.get("senses") or "",
            "languages": m.get("languages") or "",
            "cr": str(m.get("challenge_rating") if m.get("challenge_rating") is not None else "0"),
            "traits": m.get("special_abilities") or [],
            "actions": []
        }
        
        for stat in ["str", "dex", "con", "int", "wis", "cha"]:
            save_key = f"{stat}_save"
            if m.get(save_key) is not None:
                mon["saves"][stat] = m[save_key]
        
        for a in m.get("actions") or []:
            action = {"name": a.get("name"), "desc": a.get("desc", "")}
            if a.get("attack_bonus") is not None:
                action["to_hit"] = a["attack_bonus"]
                action["type"] = "Ataque"
            if a.get("damage_dice"):
                action["damage"] = a["damage_dice"]
                action["damage_type"] = "" 
            mon["actions"].append(action)
        monsters.append(mon)

    with open("data/srd/monsters.json", "w", encoding="utf-8") as f:
        json.dump(monsters, f, indent=2, ensure_ascii=False)
    print(f"✅ ¡Se guardaron {len(monsters)} monstruos!")

    # 2. DESCARGAR CONJUROS
    print("\nIniciando descarga de Conjuros...")
    spells_raw = fetch_all("https://api.open5e.com/spells/?limit=500&format=json")
    spells = []

    for s in spells_raw:
        spell = {
            "name": s.get("name", "Unknown"),
            "level": s.get("level_int", 0),
            "school": s.get("school", "Unknown"),
            "cast_time": s.get("casting_time", "1 action"),
            "range": s.get("range", "Self"),
            "components": s.get("components", "V, S"),
            "duration": s.get("duration", "Instantaneous"),
            "desc": s.get("desc", "")
        }
        spells.append(spell)

    with open("data/srd/spells.json", "w", encoding="utf-8") as f:
        json.dump(spells, f, indent=2, ensure_ascii=False)
    print(f"✅ ¡Se guardaron {len(spells)} conjuros!")

if __name__ == "__main__":
    main()