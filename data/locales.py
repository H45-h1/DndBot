"""data/locales.py — Diccionarios de idiomas para el bot."""
from __future__ import annotations

STRINGS = {
    "en": {
        "roll_adv": "*Advantage*", "roll_dis": "*Disadvantage*", "roll_dice": "Dice",
        "roll_total": "Total", "roll_crit": "🎯 **CRIT!**", "roll_fumble": "💀 **CRIT MISS**",
        "roll_by": "Rolled by {author}", "check_modifier": "Modifier", "check_bonus": "Bonus",
        "check_label": "{label} Check", "save_label": "{label} Save",
        "no_active_char": "❌ No active character.", "char_not_found": "❌ Character not found.",
        "usage_attack": "Usage: `!attack <weapon> [-t <target>] [-b bonus] [-d dmg]`",
        "usage_cast": "Usage: `!cast <spell> [-l level] [-t target]`",
        "combat_started": "⚔️ **Combat started!** Add combatants with `!init add` or `!init madd`.",
        "combat_exists": "⚠️ There is already an active combat. Use `!init end` first.",
        "no_combat": "❌ No active combat.", "init_roll": "🎲 Initiative for **{name}**: {init} (`1d20{mod:+d}`)",
        "target_not_found": "Target `{target}` not found in combat.", "combat_ended": "🛑 Combat ended.",
        "target_condition": "✅ **{name}** now has condition *{effect}* (Duration: {dur} turns).",
        "target_hp": "💗 **{name}**: {hp}/{max_hp}", "btn_next": "Next Turn", "btn_refresh": "Refresh",
        "btn_end": "End Combat", "combat_ended_btn": "🛑 Combat ended.",
        "lang_set": "✅ Language set to English for you.", "lang_invalid": "❌ Invalid language. Use `en` or `es`.",
        "char_help": "**Character Commands**\n`!char create` · `!char quick` · `!char import` / `!char export`\n`!char list` · `!char sheet` · `!char switch` · `!char delete`\n`!char hp` · `!char temp` · `!char slot` · `!char counter`\n`!char rebuild` · `!char setclass` · `!char setspecies` · `!char setbackground`\n`!char specieschoice` · `!char levelup` · `!char subclass`\n`!char atk add/remove/list` · `!char spell add/remove/list`",
        "import_usage": "Usage: `!char import <json>` or attach `.json`.", "spell_list_title": "**{label}**: {spells}",
        "cantrips": "Cantrips", "level_x": "Level {lvl}", "already_level_20": "Already level 20.",
        "levelup_msg": "⬆️ **{name}** → level **{level}**! HP max {hp}, prof +{prof}.",
        "subclass_prompt": "🎓 Subclass time! Options:\n{options}\nUse `!char subclass <name>`.",
        "active_set": "✅ Active = `{id}`.", "deleted": "🗑️ Deleted `{id}`.", "no_counter": "❌ No counter `{name}`.",
        "no_spell_named": "❌ No spell named `{name}`.", "no_attack_named": "❌ No attack named `{name}`.",
        "removed_spell": "🗑️ Removed spell `{name}`.", "removed_attack": "🗑️ Removed attack `{name}`.",
        "spell_already_known": "⚠️ Spell `{name}` already known.", "attack_already_exists": "⚠️ Attack `{name}` already exists. Remove it first.",
        "learned_spell": "✅ Learned **{name}** ({lvl} {school}).", "added_attack": "✅ Added attack **{name}** — {dmg} {dtype}{mastery}",
        "no_spells": "No spells. Use `!char spell add <name>`.", "no_attacks": "No custom attacks. Use `!char atk add <weapon>`.",
        "wiz_start": "🧙 **Character Creation** — type `cancel` to abort.", "wiz_name": "**1/7 · Name?**",
        "wiz_class": "**2/7 · Class** — one of:\n{options}", "wiz_class_prompt": "Class (EN or ES):",
        "wiz_species": "**3/7 · Species** — one of:\n{options}", "wiz_species_prompt": "Species (EN or ES):",
        "wiz_species_choice": "**3b · {label}** for {species}:\n{options}", "wiz_species_choice_prompt": "{label} (key):",
        "wiz_bg": "**4/7 · Background** — one of:\n{options}", "wiz_bg_prompt": "Background (EN or ES):",
        "wiz_level": "**5/7 · Level** (1–20, default 1):", "wiz_method": "**6/7 · Ability scores** — method:\n`standard` → 15, 14, 13, 12, 10, 8\n`pointbuy` → 27 points\n`roll` → 4d6kh1 × 6\n`manual` → you type 6 numbers",
        "wiz_method_prompt": "Method:", "wiz_asi": "**7/7 · Background ASI** ({bg})\nType `+2 str +1 dex` or `+1 str +1 dex +1 con`.",
        "wiz_asi_prompt": "ASI distribution:", "wiz_cancelled": "❌ Wizard cancelled.", "wiz_timeout": "⏱️ Wizard timed out. Run `!char create` again.",
        "sheet_hp": "HP", "sheet_ac": "AC", "sheet_speed": "Speed", "sheet_prof": "Prof.", "sheet_hit_dice": "Hit Dice",
        "sheet_darkvision": "Darkvision", "sheet_spellcasting": "Spellcasting", "sheet_abilities": "Abilities",
        "sheet_saves": "Saves (★)", "sheet_skills": "Skills (★/◆)", "sheet_slots": "Spell Slots", "sheet_pact": "Pact Magic",
        "sheet_feats": "Feats", "sheet_resist": "Resistances", "sheet_counters": "Counters", "sheet_masteries": "Weapon Masteries",
        "sheet_notes": "Notes", "sheet_active": "(active)", "sheet_desc": "Description", "sheet_image": "Portrait",
        "comp_not_found": "❌ `{query}` not found in the local SRD.", "comp_search_results": "🔍 Multiple results found for `{query}`:",
        "comp_monster_title": "👹 {name}", "comp_monster_desc": "*{size} {type}, {alignment}*",
        "comp_ac": "AC", "comp_hp": "HP", "comp_speed": "Speed", "comp_stats": "STR | DEX | CON | INT | WIS | CHA",
        "comp_senses": "Senses", "comp_langs": "Languages", "comp_cr": "Challenge", "comp_traits": "Traits", "comp_actions": "Actions",
        "comp_spell_title": "✨ {name}", "comp_spell_desc": "*Level {level} {school}*", "comp_cast_time": "Casting Time",
        "comp_range": "Range", "comp_components": "Components", "comp_duration": "Duration", "comp_saves": "Saves", "comp_skills": "Skills",
        "pong": "🏓 Pong! Latency: `{ms}ms`", "pong_db": "Database: `{db}ms`",
        "about_text": "**DnDBot**\nA standalone D&D 5e bot (Avrae Clone) without external APIs.\nWritten in Python 3.11+ using discord.py.",
        "multiline_desc": "Runs each line as a separate command.",
        "desc_set": "✅ Description updated for **{name}**.", "portrait_set": "✅ Portrait updated for **{name}**.",
        "transferred": "✅ Character **{name}** transferred to {target}.", "no_char_transfer": "❌ You don't have that character."
    },
    "es": {
        "roll_adv": "*Ventaja*", "roll_dis": "*Desventaja*", "roll_dice": "Dados",
        "roll_total": "Total", "roll_crit": "🎯 **¡CRÍTICO!**", "roll_fumble": "💀 **PIFIA**",
        "roll_by": "Tirado por {author}", "check_modifier": "Modificador", "check_bonus": "Bono",
        "check_label": "Prueba de {label}", "save_label": "Salvación de {label}",
        "no_active_char": "❌ No tienes personaje activo.", "char_not_found": "❌ Personaje no encontrado.",
        "usage_attack": "Uso: `!attack <arma> [-t <target>] [-b bonus] [-d dmg]`",
        "usage_cast": "Uso: `!cast <conjuro> [-l nivel] [-t target]`",
        "combat_started": "⚔️ **¡Combate iniciado!** Añade combatientes con `!init add` o `!init madd`.",
        "combat_exists": "⚠️ Ya hay un combate activo. Usa `!init end` para terminarlo primero.",
        "no_combat": "❌ No hay combate activo.", "init_roll": "🎲 Iniciativa de **{name}**: {init} (`1d20{mod:+d}`)",
        "target_not_found": "Objetivo `{target}` no encontrado en el combate.", "combat_ended": "🛑 Combate terminado.",
        "target_condition": "✅ **{name}** ahora tiene el estado *{effect}* (Duración: {dur} turnos).",
        "target_hp": "💗 **{name}**: {hp}/{max_hp}", "btn_next": "Siguiente Turno", "btn_refresh": "Actualizar",
        "btn_end": "Terminar Combate", "combat_ended_btn": "🛑 El combate ha terminado.",
        "lang_set": "✅ Idioma establecido a Español para ti.", "lang_invalid": "❌ Idioma inválido. Usa `en` o `es`.",
        "char_help": "**Comandos de Personaje**\n`!char create` · `!char quick` · `!char import` / `!char export`\n`!char list` · `!char sheet` · `!char switch` · `!char delete`\n`!char hp` · `!char temp` · `!char slot` · `!char counter`\n`!char rebuild` · `!char setclass` · `!char setspecies` · `!char setbackground`\n`!char specieschoice` · `!char levelup` · `!char subclass`\n`!char atk add/remove/list` · `!char spell add/remove/list`",
        "import_usage": "Uso: `!char import <json>` o adjunta un archivo `.json`.", "spell_list_title": "**{label}**: {spells}",
        "cantrips": "Trucos", "level_x": "Nivel {lvl}", "already_level_20": "Ya eres nivel 20.",
        "levelup_msg": "⬆️ **{name}** → nivel **{level}**! PG max {hp}, comp +{prof}.",
        "subclass_prompt": "🎓 ¡Hora de elegir Subclase! Opciones:\n{options}\nUsa `!char subclass <nombre>`.",
        "active_set": "✅ Activo = `{id}`.", "deleted": "🗑️ Eliminado `{id}`.", "no_counter": "❌ No hay contador `{name}`.",
        "no_spell_named": "❌ No hay conjuro llamado `{name}`.", "no_attack_named": "❌ No hay ataque llamado `{name}`.",
        "removed_spell": "🗑️ Conjuro `{name}` eliminado.", "removed_attack": "🗑️ Ataque `{name}` eliminado.",
        "spell_already_known": "⚠️ El conjuro `{name}` ya es conocido.", "attack_already_exists": "⚠️ El ataque `{name}` ya existe. Elimínalo primero.",
        "learned_spell": "✅ Aprendido **{name}** ({lvl} {school}).", "added_attack": "✅ Ataque **{name}** añadido — {dmg} {dtype}{mastery}",
        "no_spells": "No hay conjuros. Usa `!char spell add <nombre>`.", "no_attacks": "No hay ataques custom. Usa `!char atk add <arma>`.",
        "wiz_start": "🧙 **Creación de Personaje** — escribe `cancel` para abortar.", "wiz_name": "**1/7 · ¿Nombre?**",
        "wiz_class": "**2/7 · Clase** — una de:\n{options}", "wiz_class_prompt": "Clase (EN o ES):",
        "wiz_species": "**3/7 · Especie** — una de:\n{options}", "wiz_species_prompt": "Especie (EN o ES):",
        "wiz_species_choice": "**3b · {label}** para {species}:\n{options}", "wiz_species_choice_prompt": "{label} (clave):",
        "wiz_bg": "**4/7 · Trasfondo** — uno de:\n{options}", "wiz_bg_prompt": "Trasfondo (EN o ES):",
        "wiz_level": "**5/7 · Nivel** (1–20, por defecto 1):", "wiz_method": "**6/7 · Características** — método:\n`standard` → 15, 14, 13, 12, 10, 8\n`pointbuy` → 27 puntos\n`roll` → 4d6kh1 × 6\n`manual` → escribes 6 números",
        "wiz_method_prompt": "Método:", "wiz_asi": "**7/7 · Ajuste de características** ({bg})\nEscribe `+2 str +1 dex` o `+1 str +1 dex +1 con`.",
        "wiz_asi_prompt": "Distribución ASI:", "wiz_cancelled": "❌ Creación cancelada.", "wiz_timeout": "⏱️ Tiempo de espera agotado. Usa `!char create` de nuevo.",
        "sheet_hp": "PG", "sheet_ac": "CA", "sheet_speed": "Velocidad", "sheet_prof": "Comp.", "sheet_hit_dice": "Dados de Golpe",
        "sheet_darkvision": "Visión Oscuridad", "sheet_spellcasting": "Conjuración", "sheet_abilities": "Características",
        "sheet_saves": "Salvaciones (★)", "sheet_skills": "Habilidades (★/◆)", "sheet_slots": "Espacios de Conjuro", "sheet_pact": "Magia de Pacto",
        "sheet_feats": "Dotes", "sheet_resist": "Resistencias", "sheet_counters": "Contadores", "sheet_masteries": "Maestrías de Armas",
        "sheet_notes": "Notas", "sheet_active": "(activo)", "sheet_desc": "Descripción", "sheet_image": "Retrato",
        "comp_not_found": "❌ `{query}` no encontrado en el SRD local.", "comp_search_results": "🔍 Múltiples resultados encontrados para `{query}`:",
        "comp_monster_title": "👹 {name}", "comp_monster_desc": "*{size} {type}, {alignment}*",
        "comp_ac": "CA", "comp_hp": "PG", "comp_speed": "Velocidad", "comp_stats": "FUE | DES | CON | INT | SAB | CAR",
        "comp_senses": "Sentidos", "comp_langs": "Idiomas", "comp_cr": "Desafío", "comp_traits": "Rasgos", "comp_actions": "Acciones",
        "comp_spell_title": "✨ {name}", "comp_spell_desc": "*Nivel {level} {school}*", "comp_cast_time": "Tiempo de Lanzamiento",
        "comp_range": "Alcance", "comp_components": "Componentes", "comp_duration": "Duración", "comp_saves": "Salvaciones", "comp_skills": "Habilidades",
        "pong": "🏓 ¡Pong! Latencia: `{ms}ms`", "pong_db": "Base de datos: `{db}ms`",
        "about_text": "**DnDBot**\nUn bot de D&D 5e independiente (Clon de Avrae) sin APIs externas.\nHecho en Python 3.11+ usando discord.py.",
        "multiline_desc": "Ejecuta cada línea como un comando separado.",
        "desc_set": "✅ Descripción actualizada para **{name}**.", "portrait_set": "✅ Retrato actualizado para **{name}**.",
        "transferred": "✅ Personaje **{name}** transferido a {target}.", "no_char_transfer": "❌ No tienes ese personaje."
    }
}

def t(lang: str, key: str, **kwargs) -> str:
    lang_dict = STRINGS.get(lang, STRINGS["en"])
    template = lang_dict.get(key) or STRINGS["en"].get(key) or key
    try:
        return template.format(**kwargs)
    except Exception:
        return template

SRD_TRANSLATIONS = {
    "en": {},
    "es": {
        "melee weapon attack": "Ataque de arma cuerpo a cuerpo",
        "ranged weapon attack": "Ataque de arma a distancia",
        "darkvision": "Visión en la oscuridad",
        "passive perception": "Percepción pasiva",
        "hit points": "puntos de golpe",
        "multiattack": "Ataque múltiple",
        "hit:": "Impacto:",
        "miss:": "Fallo:",
        "recharge": "Recarga",
        "short rest": "descanso corto",
        "long rest": "descanso largo",
        "common": "Común",
        "any": "Cualquiera",
        "unaligned": "Sin alineamiento",
        "neutral": "Neutral",
        "evil": "Malvado",
        "good": "Bueno",
        "chaotic": "Caótico",
        "lawful": "Legal",
        "small": "Pequeño",
        "medium": "Mediano",
        "large": "Grande",
        "huge": "Enorme",
        "gargantuan": "Gargantuesco",
        "fey": "Feérico",
        "beast": "Bestia",
        "humanoid": "Humanoide",
        "dragon": "Dragón"
    }
}

def translate_srd_term(lang: str, text: str) -> str:
    if lang == "en" or not text:
        return text
    import re
    for eng, esp in SRD_TRANSLATIONS["es"].items():
        text = re.sub(rf'\b{re.escape(eng)}\b', esp, text, flags=re.IGNORECASE)
    return text