"""data/locales.py — Diccionarios de idiomas para el bot."""
from __future__ import annotations

STRINGS = {
    "en": {
        # General & Rolls
        "roll_adv": "*Advantage*", "roll_dis": "*Disadvantage*", "roll_dice": "Dice",
        "roll_total": "Total", "roll_crit": "🎯 **CRIT!**", "roll_fumble": "💀 **CRIT MISS**",
        "roll_by": "Rolled by {author}", "check_modifier": "Modifier", "check_bonus": "Bonus",
        "check_label": "{label} Check", "save_label": "{label} Save",
        
        # Errors
        "error_generic": "❌ An unexpected error occurred. The developers have been notified.",
        "error_missing_arg": "❌ You are missing a required argument: `{arg}`.",
        "error_bad_arg": "❌ Invalid argument provided for `{arg}`.",
        "error_permissions": "❌ You do not have permission to use this command.",
        "error_not_found": "❌ Command not found.",

        # Wizard
        "wiz_invalid_input": "❌ Invalid input. Please try again or type `cancel` to abort.",
        "wiz_invalid_class": "❌ Unknown class. Please try again.",
        "wiz_invalid_species": "❌ Unknown species. Please try again.",
        "wiz_invalid_bg": "❌ Unknown background. Please try again.",
        "wiz_invalid_num": "❌ Please enter a valid number.",
        "wiz_cancelled": "❌ Wizard cancelled.",
        "wiz_timeout": "⏱️ Wizard timed out. Run `{prefix}char create` again.",
        "wiz_start": "🧙 **Character Creation** — type `cancel` to abort.",
        
        # General Errors
        "no_active_char": "❌ No active character.", "char_not_found": "❌ Character not found.",
        "usage_attack": "Usage: `{prefix}attack <weapon> [-t <target>] [-b bonus] [-d dmg]`",
        "usage_cast": "Usage: `{prefix}cast <spell> [-l level] [-t target]`",

        # ... (rest of the translations from phase 9 remain the same) ...
        "combat_started": "⚔️ **Combat started!** Add combatants with `{prefix}init add` or `{prefix}init madd`.",
        "combat_exists": "⚠️ There is already an active combat. Use `{prefix}init end` first.",
        "no_combat": "❌ No active combat.", "init_roll": "🎲 Initiative for **{name}**: {init} (`1d20{mod:+d}`)",
        "target_not_found": "Target `{target}` not found in combat.", "combat_ended": "🛑 Combat ended.",
        "target_condition": "✅ **{name}** now has condition *{effect}* (Duration: {dur} turns).",
        "target_hp": "💗 **{name}**: {hp}/{max_hp}", "btn_next": "Next Turn", "btn_refresh": "Refresh",
        "btn_end": "End Combat", "combat_ended_btn": "🛑 Combat ended.",
        "lang_set": "✅ Language set to English for you.", "lang_invalid": "❌ Invalid language. Use `en` or `es`.",
        
        "help_title": "📚 Help Menu",
        "help_desc": "Select a category below or use `{prefix}help <command>` for specific details.",
        "help_dice": "Dice & Rolls", "help_chars": "Characters", "help_combat": "Combat",
        "help_macros": "Macros & Vars", "help_comp": "Compendium",
        "help_dice_desc": "**{prefix}roll** `<dice>` - Roll dice\n**{prefix}multiroll** `<n>` `<dice>` - Roll multiple times",
        "help_chars_desc": "**{prefix}char** - Manage characters\n**{prefix}check** `<skill>` - Roll a check\n**{prefix}save** `<ability>` - Roll a save\n**{prefix}desc** - Set character description\n**{prefix}portrait** - Set character image",
        "help_combat_desc": "**{prefix}init** - Combat tracker\n**{prefix}attack** `<weapon>` - Make an attack\n**{prefix}cast** `<spell>` - Cast a spell\n**{prefix}monattack** - Monster attack",
        "help_macros_desc": "**{prefix}alias** - Personal macros\n**{prefix}servalias** - Server-wide macros\n**{prefix}cvar** - Personal variables\n**{prefix}servervar** - Server-wide variables",
        "help_comp_desc": "**{prefix}monster** `<name>` - Lookup monster\n**{prefix}spell** `<name>` - Lookup spell\n**{prefix}item** `<name>` - Lookup item\n**{prefix}condition** `<name>` - Lookup condition",
        "cmd_not_found": "❌ Command `{command}` not found.",
        "cmd_usage": "Usage", "cmd_desc": "Description", "cmd_aliases": "Aliases",
        
        "cmd_help_roll": "Rolls dice using standard notation (e.g. 1d20+5, 4d6kh3).",
        "cmd_help_attack": "Makes a weapon attack against a target, calculating hit and damage.",
        "cmd_help_cast": "Casts a spell, consuming the appropriate spell slot.",
        "cmd_help_char": "Opens the character management menu (create, list, sheet, etc).",
        "cmd_help_init": "Manages the combat tracker (begin, add, next, end).",
        "cmd_help_monster": "Looks up a monster's stat block in the local SRD.",
        "cmd_help_spell": "Looks up a spell's description in the local SRD.",
        "cmd_help_alias": "Creates a custom shortcut command for your personal use.",
        "cmd_help_servalias": "Creates a custom shortcut command for the entire server.",

        "char_help": "**Character Commands**\n`{prefix}char create` · `{prefix}char quick` · `{prefix}char import` / `{prefix}char export`\n`{prefix}char list` · `{prefix}char sheet` · `{prefix}char switch` · `{prefix}char delete`\n`{prefix}char hp` · `{prefix}char temp` · `{prefix}char slot` · `{prefix}char counter`\n`{prefix}char rebuild` · `{prefix}char setclass` · `{prefix}char setspecies` · `{prefix}char setbackground`\n`{prefix}char specieschoice` · `{prefix}char levelup` · `{prefix}char subclass`\n`{prefix}char atk add/remove/list` · `{prefix}char spell add/remove/list`",
        "import_usage": "Usage: `{prefix}char import <json>` or attach `.json`.", "spell_list_title": "**{label}**: {spells}",
        "cantrips": "Cantrips", "level_x": "Level {lvl}", "already_level_20": "Already level 20.",
        "levelup_msg": "⬆️ **{name}** → level **{level}**! HP max {hp}, prof +{prof}.",
        "subclass_prompt": "🎓 Subclass time! Options:\n{options}\nUse `{prefix}char subclass <name>`.",
        "active_set": "✅ Active = `{id}`.", "deleted": "🗑️ Deleted `{id}`.", "no_counter": "❌ No counter `{name}`.",
        "no_spell_named": "❌ No spell named `{name}`.", "no_attack_named": "❌ No attack named `{name}`.",
        "removed_spell": "🗑️ Removed spell `{name}`.", "removed_attack": "🗑️ Removed attack `{name}`.",
        "spell_already_known": "⚠️ Spell `{name}` already known.", "attack_already_exists": "⚠️ Attack `{name}` already exists. Remove it first.",
        "learned_spell": "✅ Learned **{name}** ({lvl} {school}).", "added_attack": "✅ Added attack **{name}** — {dmg} {dtype}{mastery}",
        "no_spells": "No spells. Use `{prefix}char spell add <name>`.", "no_attacks": "No custom attacks. Use `{prefix}char atk add <weapon>`.",
        "wiz_name": "**1/7 · Name?**", "wiz_class": "**2/7 · Class** — one of:\n{options}", "wiz_class_prompt": "Class (EN or ES):",
        "wiz_species": "**3/7 · Species** — one of:\n{options}", "wiz_species_prompt": "Species (EN or ES):",
        "wiz_species_choice": "**3b · {label}** for {species}:\n{options}", "wiz_species_choice_prompt": "{label} (key):",
        "wiz_bg": "**4/7 · Background** — one of:\n{options}", "wiz_bg_prompt": "Background (EN or ES):",
        "wiz_level": "**5/7 · Level** (1–20, default 1):", "wiz_method": "**6/7 · Ability scores** — method:\n`standard` → 15, 14, 13, 12, 10, 8\n`pointbuy` → 27 points\n`roll` → 4d6kh1 × 6\n`manual` → you type 6 numbers",
        "wiz_method_prompt": "Method:", "wiz_asi": "**7/7 · Background ASI** ({bg})\nType `+2 str +1 dex` or `+1 str +1 dex +1 con`.",
        "wiz_asi_prompt": "ASI distribution:",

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
        "comp_item_title": "🎒 {name}", "comp_item_type": "Type: {type} | Rarity: {rarity}",
        "comp_cond_title": "⚠️ {name}", "comp_cond_desc": "Condition",

        "pong": "🏓 Pong! Latency: `{ms}ms`", "pong_db": "Database: `{db}ms`",
        "about_text": "**DnDBot**\nA standalone D&D 5e bot (Avrae Clone) without external APIs.\nWritten in Python 3.11+ using discord.py.",
        "multiline_desc": "Runs each line as a separate command.",
        "desc_set": "✅ Description updated for **{name}**.", "portrait_set": "✅ Portrait updated for **{name}**.",
        "transferred": "✅ Character **{name}** transferred to {target}.", "no_char_transfer": "❌ You don't have that character.",
        
        "sa_help": "**Server Aliases**\n`{prefix}servalias add <name> <command>` · `{prefix}servalias del <name>` · `{prefix}servalias list`",
        "sa_added": "✅ Server alias `{prefix}{name}` created.", "sa_removed": "🗑️ Server alias `{prefix}{name}` removed.",
        "sa_list": "**Server Aliases:**\n{aliases}", "sa_none": "No server aliases found.",
        "sv_help": "**Server Variables**\n`{prefix}servervar set <name> <value>` · `{prefix}servervar del <name>` · `{prefix}servervar list`",
        "sv_set": "✅ Server variable `{{{name}}}` set to `{value}`.", "sv_removed": "🗑️ Server variable `{name}` removed.",
        "sv_list": "**Server Variables:**\n{vars}", "sv_none": "No server variables found.",
        "sv_invalid_name": "❌ Variable names cannot contain spaces.",

        "randname_title": "🎲 Random Names for {race}", "randchar_success": "🎲 Generated random character **{name}**!"
    },
    "es": {
        # General & Rolls
        "roll_adv": "*Ventaja*", "roll_dis": "*Desventaja*", "roll_dice": "Dados",
        "roll_total": "Total", "roll_crit": "🎯 **¡CRÍTICO!**", "roll_fumble": "💀 **PIFIA**",
        "roll_by": "Tirado por {author}", "check_modifier": "Modificador", "check_bonus": "Bono",
        "check_label": "Prueba de {label}", "save_label": "Salvación de {label}",
        
        # Errors
        "error_generic": "❌ Ocurrió un error inesperado. Los desarrolladores han sido notificados.",
        "error_missing_arg": "❌ Te falta un argumento requerido: `{arg}`.",
        "error_bad_arg": "❌ Argumento inválido proporcionado para `{arg}`.",
        "error_permissions": "❌ No tienes permisos para usar este comando.",
        "error_not_found": "❌ Comando no encontrado.",

        # Wizard
        "wiz_invalid_input": "❌ Entrada inválida. Inténtalo de nuevo o escribe `cancel` para abortar.",
        "wiz_invalid_class": "❌ Clase desconocida. Inténtalo de nuevo.",
        "wiz_invalid_species": "❌ Especie desconocida. Inténtalo de nuevo.",
        "wiz_invalid_bg": "❌ Trasfondo desconocido. Inténtalo de nuevo.",
        "wiz_invalid_num": "❌ Por favor, introduce un número válido.",
        "wiz_cancelled": "❌ Creación cancelada.",
        "wiz_timeout": "⏱️ Tiempo de espera agotado. Usa `{prefix}char create` de nuevo.",
        "wiz_start": "🧙 **Creación de Personaje** — escribe `cancel` para abortar.",
        
        # General Errors
        "no_active_char": "❌ No tienes personaje activo.", "char_not_found": "❌ Personaje no encontrado.",
        "usage_attack": "Uso: `{prefix}attack <arma> [-t <target>] [-b bonus] [-d dmg]`",
        "usage_cast": "Uso: `{prefix}cast <conjuro> [-l nivel] [-t target]`",

        # ... (rest of the translations remain the same) ...
        "combat_started": "⚔️ **¡Combate iniciado!** Añade combatientes con `{prefix}init add` o `{prefix}init madd`.",
        "combat_exists": "⚠️ Ya hay un combate activo. Usa `{prefix}init end` para terminarlo primero.",
        "no_combat": "❌ No hay combate activo.", "init_roll": "🎲 Iniciativa de **{name}**: {init} (`1d20{mod:+d}`)",
        "target_not_found": "Objetivo `{target}` no encontrado en el combate.", "combat_ended": "🛑 Combate terminado.",
        "target_condition": "✅ **{name}** ahora tiene el estado *{effect}* (Duración: {dur} turnos).",
        "target_hp": "💗 **{name}**: {hp}/{max_hp}", "btn_next": "Siguiente Turno", "btn_refresh": "Actualizar",
        "btn_end": "Terminar Combate", "combat_ended_btn": "🛑 El combate ha terminado.",
        "lang_set": "✅ Idioma establecido a Español para ti.", "lang_invalid": "❌ Idioma inválido. Usa `en` o `es`.",

        "help_title": "📚 Menú de Ayuda",
        "help_desc": "Selecciona una categoría abajo o usa `{prefix}help <comando>` para ver detalles específicos.",
        "help_dice": "Dados y Tiradas", "help_chars": "Personajes", "help_combat": "Combate",
        "help_macros": "Macros y Vars", "help_comp": "Compendio",
        "help_dice_desc": "**{prefix}roll** `<dados>` - Tira dados\n**{prefix}multiroll** `<n>` `<dados>` - Tira varias veces",
        "help_chars_desc": "**{prefix}char** - Gestiona personajes\n**{prefix}check** `<habilidad>` - Prueba\n**{prefix}save** `<caracteristica>` - Salvación\n**{prefix}desc** - Descripción del personaje\n**{prefix}portrait** - Imagen del personaje",
        "help_combat_desc": "**{prefix}init** - Rastreador de iniciativa\n**{prefix}attack** `<arma>` - Atacar\n**{prefix}cast** `<conjuro>` - Lanzar conjuro\n**{prefix}monattack** - Ataque de monstruo",
        "help_macros_desc": "**{prefix}alias** - Macros personales\n**{prefix}servalias** - Macros del servidor\n**{prefix}cvar** - Variables personales\n**{prefix}servervar** - Variables del servidor",
        "help_comp_desc": "**{prefix}monster** `<nombre>` - Buscar monstruo\n**{prefix}spell** `<nombre>` - Buscar conjuro\n**{prefix}item** `<nombre>` - Buscar objeto\n**{prefix}condition** `<nombre>` - Buscar estado",
        "cmd_not_found": "❌ Comando `{command}` no encontrado.",
        "cmd_usage": "Uso", "cmd_desc": "Descripción", "cmd_aliases": "Alias",
        
        "cmd_help_roll": "Tira dados usando notación estándar (ej. 1d20+5, 4d6kh3).",
        "cmd_help_attack": "Realiza un ataque con un arma contra un objetivo, calculando impacto y daño.",
        "cmd_help_cast": "Lanza un conjuro, consumiendo el espacio de conjuro adecuado.",
        "cmd_help_char": "Abre el menú de gestión de personajes (crear, listar, hoja, etc).",
        "cmd_help_init": "Gestiona el rastreador de combate (iniciar, añadir, siguiente, terminar).",
        "cmd_help_monster": "Busca el bloque de estadísticas de un monstruo en el SRD local.",
        "cmd_help_spell": "Busca la descripción de un conjuro en el SRD local.",
        "cmd_help_alias": "Crea un comando de acceso rápido para tu uso personal.",
        "cmd_help_servalias": "Crea un comando de acceso rápido para todo el servidor.",

        "char_help": "**Comandos de Personaje**\n`{prefix}char create` · `{prefix}char quick` · `{prefix}char import` / `{prefix}char export`\n`{prefix}char list` · `{prefix}char sheet` · `{prefix}char switch` · `{prefix}char delete`\n`{prefix}char hp` · `{prefix}char temp` · `{prefix}char slot` · `{prefix}char counter`\n`{prefix}char rebuild` · `{prefix}char setclass` · `{prefix}char setspecies` · `{prefix}char setbackground`\n`{prefix}char specieschoice` · `{prefix}char levelup` · `{prefix}char subclass`\n`{prefix}char atk add/remove/list` · `{prefix}char spell add/remove/list`",
        "import_usage": "Uso: `{prefix}char import <json>` o adjunta un archivo `.json`.", "spell_list_title": "**{label}**: {spells}",
        "cantrips": "Trucos", "level_x": "Nivel {lvl}", "already_level_20": "Ya eres nivel 20.",
        "levelup_msg": "⬆️ **{name}** → nivel **{level}**! PG max {hp}, comp +{prof}.",
        "subclass_prompt": "🎓 ¡Hora de elegir Subclase! Opciones:\n{options}\nUsa `{prefix}char subclass <nombre>`.",
        "active_set": "✅ Activo = `{id}`.", "deleted": "🗑️ Eliminado `{id}`.", "no_counter": "❌ No hay contador `{name}`.",
        "no_spell_named": "❌ No hay conjuro llamado `{name}`.", "no_attack_named": "❌ No hay ataque llamado `{name}`.",
        "removed_spell": "🗑️ Conjuro `{name}` eliminado.", "removed_attack": "🗑️ Ataque `{name}` eliminado.",
        "spell_already_known": "⚠️ El conjuro `{name}` ya es conocido.", "attack_already_exists": "⚠️ El ataque `{name}` ya existe. Elimínalo primero.",
        "learned_spell": "✅ Aprendido **{name}** ({lvl} {school}).", "added_attack": "✅ Ataque **{name}** añadido — {dmg} {dtype}{mastery}",
        "no_spells": "No hay conjuros. Usa `{prefix}char spell add <nombre>`.", "no_attacks": "No hay ataques custom. Usa `{prefix}char atk add <arma>`.",
        "wiz_name": "**1/7 · ¿Nombre?**", "wiz_class": "**2/7 · Clase** — una de:\n{options}", "wiz_class_prompt": "Clase (EN o ES):",
        "wiz_species": "**3/7 · Especie** — una de:\n{options}", "wiz_species_prompt": "Especie (EN o ES):",
        "wiz_species_choice": "**3b · {label}** para {species}:\n{options}", "wiz_species_choice_prompt": "{label} (clave):",
        "wiz_bg": "**4/7 · Trasfondo** — uno de:\n{options}", "wiz_bg_prompt": "Trasfondo (EN o ES):",
        "wiz_level": "**5/7 · Nivel** (1–20, por defecto 1):", "wiz_method": "**6/7 · Características** — método:\n`standard` → 15, 14, 13, 12, 10, 8\n`pointbuy` → 27 puntos\n`roll` → 4d6kh1 × 6\n`manual` → escribes 6 números",
        "wiz_method_prompt": "Método:", "wiz_asi": "**7/7 · Ajuste de características** ({bg})\nEscribe `+2 str +1 dex` o `+1 str +1 dex +1 con`.",
        "wiz_asi_prompt": "Distribución ASI:",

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
        "comp_item_title": "🎒 {name}", "comp_item_type": "Tipo: {type} | Rareza: {rarity}",
        "comp_cond_title": "⚠️ {name}", "comp_cond_desc": "Estado",

        "pong": "🏓 ¡Pong! Latencia: `{ms}ms`", "pong_db": "Base de datos: `{db}ms`",
        "about_text": "**DnDBot**\nUn bot de D&D 5e independiente (Clon de Avrae) sin APIs externas.\nHecho en Python 3.11+ usando discord.py.",
        "multiline_desc": "Ejecuta cada línea como un comando separado.",
        "desc_set": "✅ Descripción actualizada para **{name}**.", "portrait_set": "✅ Retrato actualizado para **{name}**.",
        "transferred": "✅ Personaje **{name}** transferido a {target}.", "no_char_transfer": "❌ No tienes ese personaje.",

        "sa_help": "**Alias de Servidor**\n`{prefix}servalias add <nombre> <comando>` · `{prefix}servalias del <nombre>` · `{prefix}servalias list`",
        "sa_added": "✅ Alias de servidor `{prefix}{name}` creado.", "sa_removed": "🗑️ Alias de servidor `{prefix}{name}` eliminado.",
        "sa_list": "**Alias de Servidor:**\n{aliases}", "sa_none": "No hay alias de servidor.",
        "sv_help": "**Variables de Servidor**\n`{prefix}servervar set <nombre> <valor>` · `{prefix}servervar del <nombre>` · `{prefix}servervar list`",
        "sv_set": "✅ Variable de servidor `{{{name}}}` establecida a `{value}`.", "sv_removed": "🗑️ Variable de servidor `{name}` eliminada.",
        "sv_list": "**Variables de Servidor:**\n{vars}", "sv_none": "No hay variables de servidor.",
        "sv_invalid_name": "❌ El nombre de la variable no puede tener espacios.",

        "randname_title": "🎲 Nombres Aleatorios para {race}", "randchar_success": "🎲 ¡Personaje aleatorio **{name}** generado!"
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