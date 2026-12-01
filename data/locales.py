"""data/locales.py — Diccionarios de idiomas para el bot."""
from __future__ import annotations

STRINGS = {
    "en": {
        # General
        "no_active_char": "❌ No active character.",
        "char_not_found": "❌ Character not found.",
        "unknown_weapon": "❌ Unknown weapon `{query}`.",
        "unknown_spell": "❌ Unknown spell `{query}`.",
        "usage_attack": "Usage: `!attack <weapon> [-t <target>] [-b bonus] [-d dmg]`",
        "usage_cast": "Usage: `!cast <spell> [-l level] [-t target]`",
        "invalid_value": "❌ Invalid value `{raw}`: {exc}",
        
        # Combat
        "combat_started": "⚔️ **Combat started!** Add combatants with `!init add` or `!init madd`.",
        "combat_exists": "⚠️ There is already an active combat. Use `!init end` first.",
        "no_combat": "❌ No active combat.",
        "init_roll": "🎲 Initiative for **{name}**: {init} (`1d20{mod:+d}`)",
        "target_not_found": "Target `{target}` not found in combat.",
        "combat_ended": "🛑 Combat ended.",
        "target_condition": "✅ **{name}** now has condition *{effect}* (Duration: {dur} turns).",
        "target_hp": "💗 **{name}**: {hp}/{max_hp}",
        
        # Settings
        "lang_set": "✅ Language set to English for you.",
        "lang_invalid": "❌ Invalid language. Use `en` or `es`.",

        # Character Wizard
        "wiz_start": "🧙 **Character Creation** — type `cancel` to abort.",
        "wiz_name": "**1/7 · Name?**",
        "wiz_class": "**2/7 · Class** — one of:\n{options}",
        "wiz_class_prompt": "Class (EN or ES):",
        "wiz_species": "**3/7 · Species** — one of:\n{options}",
        "wiz_species_prompt": "Species (EN or ES):",
        "wiz_species_choice": "**3b · {label}** for {species}:\n{options}",
        "wiz_species_choice_prompt": "{label} (key):",
        "wiz_bg": "**4/7 · Background** — one of:\n{options}",
        "wiz_bg_prompt": "Background (EN or ES):",
        "wiz_level": "**5/7 · Level** (1–20, default 1):",
        "wiz_method": "**6/7 · Ability scores** — method:\n`standard` → 15, 14, 13, 12, 10, 8\n`pointbuy` → 27 points\n`roll` → 4d6kh1 × 6\n`manual` → you type 6 numbers",
        "wiz_method_prompt": "Method:",
        "wiz_asi": "**7/7 · Background ASI** ({bg})\nType `+2 str +1 dex` or `+1 str +1 dex +1 con`.",
        "wiz_asi_prompt": "ASI distribution:",
        "wiz_cancelled": "❌ Wizard cancelled.",
        "wiz_timeout": "⏱️ Wizard timed out. Run `!char create` again.",
        
        # Character Sheet Embed
        "sheet_hp": "HP",
        "sheet_ac": "AC",
        "sheet_speed": "Speed",
        "sheet_prof": "Prof.",
        "sheet_hit_dice": "Hit Dice",
        "sheet_darkvision": "Darkvision",
        "sheet_spellcasting": "Spellcasting",
        "sheet_abilities": "Abilities",
        "sheet_saves": "Saves (★)",
        "sheet_skills": "Skills (★/◆)",
        "sheet_slots": "Spell Slots",
        "sheet_pact": "Pact Magic",
        "sheet_feats": "Feats",
        "sheet_resist": "Resistances",
        "sheet_counters": "Counters",
        "sheet_masteries": "Weapon Masteries",
        "sheet_notes": "Notes",
        "sheet_active": "(active)",
    },
    "es": {
        # General
        "no_active_char": "❌ No tienes personaje activo.",
        "char_not_found": "❌ Personaje no encontrado.",
        "unknown_weapon": "❌ Arma `{query}` desconocida.",
        "unknown_spell": "❌ Conjuro `{query}` desconocido.",
        "usage_attack": "Uso: `!attack <arma> [-t <target>] [-b bonus] [-d dmg]`",
        "usage_cast": "Uso: `!cast <conjuro> [-l nivel] [-t target]`",
        "invalid_value": "❌ Valor inválido `{raw}`: {exc}",
        
        # Combat
        "combat_started": "⚔️ **¡Combate iniciado!** Añade combatientes con `!init add` o `!init madd`.",
        "combat_exists": "⚠️ Ya hay un combate activo. Usa `!init end` para terminarlo primero.",
        "no_combat": "❌ No hay combate activo.",
        "init_roll": "🎲 Iniciativa de **{name}**: {init} (`1d20{mod:+d}`)",
        "target_not_found": "Objetivo `{target}` no encontrado en el combate.",
        "combat_ended": "🛑 Combate terminado.",
        "target_condition": "✅ **{name}** ahora tiene el estado *{effect}* (Duración: {dur} turnos).",
        "target_hp": "💗 **{name}**: {hp}/{max_hp}",
        
        # Settings
        "lang_set": "✅ Idioma establecido a Español para ti.",
        "lang_invalid": "❌ Idioma inválido. Usa `en` o `es`.",

        # Character Wizard
        "wiz_start": "🧙 **Creación de Personaje** — escribe `cancel` para abortar.",
        "wiz_name": "**1/7 · ¿Nombre?**",
        "wiz_class": "**2/7 · Clase** — una de:\n{options}",
        "wiz_class_prompt": "Clase (EN o ES):",
        "wiz_species": "**3/7 · Especie** — una de:\n{options}",
        "wiz_species_prompt": "Especie (EN o ES):",
        "wiz_species_choice": "**3b · {label}** para {species}:\n{options}",
        "wiz_species_choice_prompt": "{label} (clave):",
        "wiz_bg": "**4/7 · Trasfondo** — uno de:\n{options}",
        "wiz_bg_prompt": "Trasfondo (EN o ES):",
        "wiz_level": "**5/7 · Nivel** (1–20, por defecto 1):",
        "wiz_method": "**6/7 · Características** — método:\n`standard` → 15, 14, 13, 12, 10, 8\n`pointbuy` → 27 puntos\n`roll` → 4d6kh1 × 6\n`manual` → escribes 6 números",
        "wiz_method_prompt": "Método:",
        "wiz_asi": "**7/7 · Ajuste de características** ({bg})\nEscribe `+2 str +1 dex` o `+1 str +1 dex +1 con`.",
        "wiz_asi_prompt": "Distribución ASI:",
        "wiz_cancelled": "❌ Creación cancelada.",
        "wiz_timeout": "⏱️ Tiempo de espera agotado. Usa `!char create` de nuevo.",
        
        # Character Sheet Embed
        "sheet_hp": "HP (Vida)",
        "sheet_ac": "CA",
        "sheet_speed": "Velocidad",
        "sheet_prof": "Comp.",
        "sheet_hit_dice": "Dados de Golpe",
        "sheet_darkvision": "Visión Oscuridad",
        "sheet_spellcasting": "Conjuración",
        "sheet_abilities": "Características",
        "sheet_saves": "Salvaciones (★)",
        "sheet_skills": "Habilidades (★/◆)",
        "sheet_slots": "Espacios de Conjuro",
        "sheet_pact": "Magia de Pacto",
        "sheet_feats": "Dotes",
        "sheet_resist": "Resistencias",
        "sheet_counters": "Contadores",
        "sheet_masteries": "Maestrías de Armas",
        "sheet_notes": "Notas",
        "sheet_active": "(activo)",
    }
}

def t(lang: str, key: str, **kwargs) -> str:
    """Obtiene un string traducido, con fallback a inglés si falta."""
    lang_dict = STRINGS.get(lang, STRINGS["en"])
    template = lang_dict.get(key) or STRINGS["en"].get(key) or key
    try:
        return template.format(**kwargs)
    except Exception:
        return template