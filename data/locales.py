"""data/locales.py — Diccionarios de idiomas para el bot."""
from __future__ import annotations

STRINGS = {
    "en": {
        "roll_adv": "*Advantage*", "roll_dis": "*Disadvantage*", "roll_dice": "Dice",
        "roll_total": "Total", "roll_crit": "🎯 **CRIT!**", "roll_fumble": "💀 **CRIT MISS**",
        "roll_by": "Rolled by {author}", "check_modifier": "Modifier", "check_bonus": "Bonus",
        "check_label": "{label} Check", "save_label": "{label} Save",
        "error_generic": "❌ An unexpected error occurred.", "error_missing_arg": "❌ Missing argument: `{arg}`.",
        "error_bad_arg": "❌ Invalid argument for `{arg}`.", "error_permissions": "❌ You lack permissions.",
        "wiz_invalid_input": "❌ Invalid input. Try again or type `cancel`.", "wiz_invalid_class": "❌ Unknown class.",
        "wiz_invalid_species": "❌ Unknown species.", "wiz_invalid_bg": "❌ Unknown background.",
        "wiz_invalid_num": "❌ Enter a valid number.", "wiz_cancelled": "❌ Wizard cancelled.",
        "wiz_timeout": "⏱️ Timed out. Run `{prefix}char create` again.", "wiz_start": "🧙 **Character Creation** — type `cancel` to abort.",
        "no_active_char": "❌ No active character.", "char_not_found": "❌ Character not found.",
        "usage_attack": "Usage: `{prefix}attack <weapon> [-t <target>] [-b bonus] [-d dmg]`",
        "usage_cast": "Usage: `{prefix}cast <spell> [-l level] [-t target]`",
        "combat_started": "⚔️ **Combat started!** Add combatants with `{prefix}init add` or `{prefix}init madd`.",
        "combat_exists": "⚠️ There is already an active combat.", "no_combat": "❌ No active combat.",
        "init_roll": "🎲 Initiative for **{name}**: {init} (`1d20{mod:+d}`)", "target_not_found": "Target `{target}` not found.",
        "combat_ended": "🛑 Combat ended.", "target_condition": "✅ **{name}** now has *{effect}* (Duration: {dur}).",
        "target_hp": "💗 **{name}**: {hp}/{max_hp}", "btn_next": "Next Turn", "btn_refresh": "Refresh",
        "btn_end": "End Combat", "combat_ended_btn": "🛑 Combat ended.",
        "lang_set": "✅ Language set to English.", "lang_invalid": "❌ Invalid language.",
        
        # Help Menu
        "help_title": "📚 Help Menu", "help_desc": "Select a category below or use `{prefix}help <command>`.",
        "help_dice": "Dice & Rolls", "help_chars": "Characters", "help_combat": "Combat", "help_macros": "Macros & Vars", "help_comp": "Compendium",
        "help_dice_desc": "Commands for rolling dice.", "help_chars_desc": "Commands to manage your characters.",
        "help_combat_desc": "Commands for combat and initiative.", "help_macros_desc": "Commands for custom shortcuts.",
        "help_comp_desc": "Commands to look up game data.",
        "cmd_not_found": "❌ Command `{command}` not found.", "cmd_usage": "Usage", "cmd_desc": "Description", "cmd_aliases": "Aliases",
        "btn_back": "◀️ Back",
        "btn_select": "Select an option...",
        "page_x_y": "Page {page}/{total}",

        # Command Descriptions (for !help <command>)
        "cmd_help_roll": "Rolls dice using standard notation.", "cmd_help_attack": "Makes a weapon attack against a target.",
        "cmd_help_cast": "Casts a spell, consuming a spell slot.", "cmd_help_char": "Opens character menu.",
        "cmd_help_init": "Manages the combat tracker.", "cmd_help_monster": "Looks up a monster.",
        "cmd_help_spell": "Looks up a spell.", "cmd_help_alias": "Creates a personal shortcut.",
        "cmd_help_servalias": "Creates a server-wide shortcut.", "cmd_help_multiline": "Runs multiple commands separated by semicolons.",
        "cmd_help_check": "Rolls a skill check.", "cmd_help_save": "Rolls a saving throw.",
        "cmd_help_desc": "Sets a character description.", "cmd_help_portrait": "Sets a character portrait.",
        "cmd_help_snippet": "Creates a text snippet.", "cmd_help_cvar": "Creates a personal variable.",
        "cmd_help_item": "Looks up an item.", "cmd_help_condition": "Looks up a condition.",
        "cmd_help_multiroll": "Rolls dice multiple times.", "cmd_help_monattack": "Rolls a monster attack.",

        "char_help": "**Character Commands**\n`{prefix}char create` · `{prefix}char quick` · `{prefix}char import` / `{prefix}char export`\n`{prefix}char list` · `{prefix}char sheet` · `{prefix}char switch` · `{prefix}char delete`\n`{prefix}char hp` · `{prefix}char temp` · `{prefix}char slot` · `{prefix}char counter`\n`{prefix}char rebuild` · `{prefix}char setclass` · `{prefix}char setspecies` · `{prefix}char setbackground`\n`{prefix}char specieschoice` · `{prefix}char levelup` · `{prefix}char subclass`\n`{prefix}char atk add/remove/list` · `{prefix}char spell add/remove/list`",
        "import_usage": "Usage: `{prefix}char import <json>` or attach `.json`.", "spell_list_title": "**{label}**: {spells}",
        "cantrips": "Cantrips", "level_x": "Level {lvl}", "already_level_20": "Already level 20.",
        "levelup_msg": "⬆️ **{name}** → level **{level}**! HP max {hp}.", "subclass_prompt": "🎓 Subclass time! Options:\n{options}",
        "active_set": "✅ Active = `{id}`.", "deleted": "🗑️ Deleted `{id}`.", "no_counter": "❌ No counter `{name}`.",
        "no_spell_named": "❌ No spell named `{name}`.", "no_attack_named": "❌ No attack named `{name}`.",
        "removed_spell": "🗑️ Removed spell `{name}`.", "removed_attack": "🗑️ Removed attack `{name}`.",
        "spell_already_known": "⚠️ Spell `{name}` already known.", "attack_already_exists": "⚠️ Attack `{name}` already exists.",
        "learned_spell": "✅ Learned **{name}** ({lvl} {school}).", "added_attack": "✅ Added attack **{name}** — {dmg} {dtype}{mastery}",
        "no_spells": "No spells.", "no_attacks": "No custom attacks.",
        "wiz_name": "**1/7 · Name?**", "wiz_class": "**2/7 · Class** — one of:\n{options}", "wiz_class_prompt": "Class:",
        "wiz_species": "**3/7 · Species** — one of:\n{options}", "wiz_species_prompt": "Species:",
        "wiz_species_choice": "**3b · {label}** for {species}:\n{options}", "wiz_species_choice_prompt": "{label} (key):",
        "wiz_bg": "**4/7 · Background** — one of:\n{options}", "wiz_bg_prompt": "Background:",
        "wiz_level": "**5/7 · Level** (1–20):", "wiz_method": "**6/7 · Ability scores** — `standard`, `pointbuy`, `roll`, `manual`",
        "wiz_method_prompt": "Method:", "wiz_asi": "**7/7 · Background ASI** ({bg})\nType `+2 str +1 dex` or `+1 str +1 dex +1 con`.",
        "wiz_asi_prompt": "ASI distribution:",
        
        "sheet_hp": "HP", "sheet_ac": "AC", "sheet_speed": "Speed", "sheet_prof": "Prof.", "sheet_hit_dice": "Hit Dice",
        "sheet_darkvision": "Darkvision", "sheet_spellcasting": "Spellcasting", "sheet_abilities": "Abilities",
        "sheet_saves": "Saves (★)", "sheet_skills": "Skills (★/◆)", "sheet_slots": "Spell Slots", "sheet_pact": "Pact Magic",
        "sheet_feats": "Feats", "sheet_resist": "Resistances", "sheet_counters": "Counters", "sheet_masteries": "Weapon Masteries",
        "sheet_notes": "Notes", "sheet_active": "(active)", "sheet_desc": "Description", "sheet_image": "Portrait",
        
        "comp_not_found": "❌ `{query}` not found.", "comp_search_results": "🔍 Multiple results for `{query}`:",
        "comp_monster_title": "👹 {name}", "comp_monster_desc": "*{size} {type}, {alignment}*",
        "comp_ac": "AC", "comp_hp": "HP", "comp_speed": "Speed", "comp_stats": "STR | DEX | CON | INT | WIS | CHA",
        "comp_senses": "Senses", "comp_langs": "Languages", "comp_cr": "Challenge", "comp_traits": "Traits", "comp_actions": "Actions",
        "comp_spell_title": "✨ {name}", "comp_spell_desc": "*Level {level} {school}*", "comp_cast_time": "Casting Time",
        "comp_range": "Range", "comp_components": "Components", "comp_duration": "Duration", "comp_saves": "Saves", "comp_skills": "Skills",
        "comp_item_title": "🎒 {name}", "comp_item_type": "Type: {type} | Rarity: {rarity}",
        "comp_cond_title": "⚠️ {name}", "comp_cond_desc": "Condition",
        "comp_list_title": "🔍 Select a {type}:",
        "comp_no_results": "No results found.",
        
        "pong": "🏓 Pong! `{ms}ms`", "pong_db": "DB: `{db}ms`",
        "about_text": "**DnDBot**\nA standalone D&D 5e bot (Avrae Clone).",
        "multiline_desc": "Runs each line as a separate command.",
        "desc_set": "✅ Description updated for **{name}**.", "portrait_set": "✅ Portrait updated for **{name}**.",
        "transferred": "✅ Character **{name}** transferred to {target}.", "no_char_transfer": "❌ You don't have that character.",
        
        "sa_help": "**Server Aliases**\n`{prefix}servalias add/del/list`",
        "sa_added": "✅ Server alias `{prefix}{name}` created.", "sa_removed": "🗑️ Server alias `{prefix}{name}` removed.",
        "sa_list": "**Server Aliases:**\n{aliases}", "sa_none": "No server aliases.",
        "sv_help": "**Server Variables**\n`{prefix}servervar set/del/list`",
        "sv_set": "✅ Server variable `{{{name}}}` set to `{value}`.", "sv_removed": "🗑️ Server variable `{name}` removed.",
        "sv_list": "**Server Variables:**\n{vars}", "sv_none": "No server variables.", "sv_invalid_name": "❌ No spaces allowed in variable names.",
        "sn_help": "**Snippets**\n`{prefix}snippet add <name> <text>` · `{prefix}snippet del <name>` · `{prefix}snippet list`",
        "sn_added": "✅ Snippet `{{{name}}}` created.", "sn_removed": "🗑️ Snippet `{name}` removed.",
        "sn_list": "**Snippets:**\n{snippets}", "sn_none": "No snippets found.",
        "ssn_help": "**Server Snippets**\n`{prefix}servsnippet add <name> <text>` · `{prefix}servsnippet del <name>` · `{prefix}servsnippet list`",
        "randname_title": "🎲 Random Names for {race}", "randchar_success": "🎲 Generated random character **{name}**!"
    },
    "es": {
        "roll_adv": "*Ventaja*", "roll_dis": "*Desventaja*", "roll_dice": "Dados",
        "roll_total": "Total", "roll_crit": "🎯 **¡CRÍTICO!**", "roll_fumble": "💀 **PIFIA**",
        "roll_by": "Tirado por {author}", "check_modifier": "Modificador", "check_bonus": "Bono",
        "check_label": "Prueba de {label}", "save_label": "Salvación de {label}",
        "error_generic": "❌ Ocurrió un error inesperado.", "error_missing_arg": "❌ Falta el argumento: `{arg}`.",
        "error_bad_arg": "❌ Argumento inválido para `{arg}`.", "error_permissions": "❌ No tienes permisos.",
        "wiz_invalid_input": "❌ Entrada inválida. Inténtalo de nuevo o escribe `cancel`.", "wiz_invalid_class": "❌ Clase desconocida.",
        "wiz_invalid_species": "❌ Especie desconocida.", "wiz_invalid_bg": "❌ Trasfondo desconocido.",
        "wiz_invalid_num": "❌ Introduce un número válido.", "wiz_cancelled": "❌ Creación cancelada.",
        "wiz_timeout": "⏱️ Tiempo agotado. Usa `{prefix}char create` de nuevo.", "wiz_start": "🧙 **Creación de Personaje** — escribe `cancel` para abortar.",
        "no_active_char": "❌ No tienes personaje activo.", "char_not_found": "❌ Personaje no encontrado.",
        "usage_attack": "Uso: `{prefix}attack <arma> [-t <target>] [-b bonus] [-d dmg]`",
        "usage_cast": "Uso: `{prefix}cast <conjuro> [-l nivel] [-t target]`",
        "combat_started": "⚔️ **¡Combate iniciado!** Añade con `{prefix}init add` o `{prefix}init madd`.",
        "combat_exists": "⚠️ Ya hay un combate activo.", "no_combat": "❌ No hay combate activo.",
        "init_roll": "🎲 Iniciativa de **{name}**: {init} (`1d20{mod:+d}`)", "target_not_found": "Objetivo `{target}` no encontrado.",
        "combat_ended": "🛑 Combate terminado.", "target_condition": "✅ **{name}** tiene *{effect}* (Duración: {dur}).",
        "target_hp": "💗 **{name}**: {hp}/{max_hp}", "btn_next": "Siguiente Turno", "btn_refresh": "Actualizar",
        "btn_end": "Terminar Combate", "combat_ended_btn": "🛑 El combate ha terminado.",
        "lang_set": "✅ Idioma establecido a Español.", "lang_invalid": "❌ Idioma inválido.",
        
        "help_title": "📚 Menú de Ayuda", "help_desc": "Selecciona una categoría abajo o usa `{prefix}help <comando>`.",
        "help_dice": "Dados y Tiradas", "help_chars": "Personajes", "help_combat": "Combate", "help_macros": "Macros y Vars", "help_comp": "Compendio",
        "help_dice_desc": "Comandos para tirar dados.", "help_chars_desc": "Comandos para gestionar tus personajes.",
        "help_combat_desc": "Comandos para combate e iniciativa.", "help_macros_desc": "Comandos para atajos personalizados.",
        "help_comp_desc": "Comandos para buscar datos del juego.",
        "cmd_not_found": "❌ Comando `{command}` no encontrado.", "cmd_usage": "Uso", "cmd_desc": "Descripción", "cmd_aliases": "Alias",
        "btn_back": "◀️ Volver",
        "btn_select": "Selecciona una opción...",
        "page_x_y": "Página {page}/{total}",

        "cmd_help_roll": "Tira dados usando notación estándar.", "cmd_help_attack": "Realiza un ataque con un arma.",
        "cmd_help_cast": "Lanza un conjuro, consumiendo un espacio.", "cmd_help_char": "Abre el menú de personajes.",
        "cmd_help_init": "Gestiona el rastreador de combate.", "cmd_help_monster": "Busca un monstruo.",
        "cmd_help_spell": "Busca un conjuro.", "cmd_help_alias": "Crea un atajo personal.",
        "cmd_help_servalias": "Crea un atajo para el servidor.", "cmd_help_multiline": "Ejecuta múltiples comandos separados por punto y coma.",
        "cmd_help_check": "Tira una prueba de habilidad.", "cmd_help_save": "Tira una tirada de salvación.",
        "cmd_help_desc": "Establece una descripción del personaje.", "cmd_help_portrait": "Establece un retrato del personaje.",
        "cmd_help_snippet": "Crea un fragmento de texto.", "cmd_help_cvar": "Crea una variable personal.",
        "cmd_help_item": "Busca un objeto.", "cmd_help_condition": "Busca un estado.",
        "cmd_help_multiroll": "Tira dados varias veces.", "cmd_help_monattack": "Tira el ataque de un monstruo.",

        "char_help": "**Comandos de Personaje**\n`{prefix}char create` · `{prefix}char quick` · `{prefix}char import` / `{prefix}char export`\n`{prefix}char list` · `{prefix}char sheet` · `{prefix}char switch` · `{prefix}char delete`\n`{prefix}char hp` · `{prefix}char temp` · `{prefix}char slot` · `{prefix}char counter`\n`{prefix}char rebuild` · `{prefix}char setclass` · `{prefix}char setspecies` · `{prefix}char setbackground`\n`{prefix}char specieschoice` · `{prefix}char levelup` · `{prefix}char subclass`\n`{prefix}char atk add/remove/list` · `{prefix}char spell add/remove/list`",
        "import_usage": "Uso: `{prefix}char import <json>` o adjunta `.json`.", "spell_list_title": "**{label}**: {spells}",
        "cantrips": "Trucos", "level_x": "Nivel {lvl}", "already_level_20": "Ya eres nivel 20.",
        "levelup_msg": "⬆️ **{name}** → nivel **{level}**! PG max {hp}.", "subclass_prompt": "🎓 ¡Hora de Subclase! Opciones:\n{options}",
        "active_set": "✅ Activo = `{id}`.", "deleted": "🗑️ Eliminado `{id}`.", "no_counter": "❌ No hay contador `{name}`.",
        "no_spell_named": "❌ No hay conjuro `{name}`.", "no_attack_named": "❌ No hay ataque `{name}`.",
        "removed_spell": "🗑️ Conjuro `{name}` eliminado.", "removed_attack": "🗑️ Ataque `{name}` eliminado.",
        "spell_already_known": "⚠️ El conjuro `{name}` ya es conocido.", "attack_already_exists": "⚠️ El ataque `{name}` ya existe.",
        "learned_spell": "✅ Aprendido **{name}** ({lvl} {school}).", "added_attack": "✅ Ataque **{name}** añadido — {dmg} {dtype}{mastery}",
        "no_spells": "No hay conjuros.", "no_attacks": "No hay ataques custom.",
        "wiz_name": "**1/7 · ¿Nombre?**", "wiz_class": "**2/7 · Clase** — una de:\n{options}", "wiz_class_prompt": "Clase:",
        "wiz_species": "**3/7 · Especie** — una de:\n{options}", "wiz_species_prompt": "Especie:",
        "wiz_species_choice": "**3b · {label}** para {species}:\n{options}", "wiz_species_choice_prompt": "{label} (clave):",
        "wiz_bg": "**4/7 · Trasfondo** — uno de:\n{options}", "wiz_bg_prompt": "Trasfondo:",
        "wiz_level": "**5/7 · Nivel** (1–20):", "wiz_method": "**6/7 · Características** — `standard`, `pointbuy`, `roll`, `manual`",
        "wiz_method_prompt": "Método:", "wiz_asi": "**7/7 · ASI del Trasfondo** ({bg})\nEscribe `+2 str +1 dex` o `+1 str +1 dex +1 con`.",
        "wiz_asi_prompt": "Distribución ASI:",
        
        "sheet_hp": "PG", "sheet_ac": "CA", "sheet_speed": "Velocidad", "sheet_prof": "Comp.", "sheet_hit_dice": "Dados de Golpe",
        "sheet_darkvision": "Visión Oscuridad", "sheet_spellcasting": "Conjuración", "sheet_abilities": "Características",
        "sheet_saves": "Salvaciones (★)", "sheet_skills": "Habilidades (★/◆)", "sheet_slots": "Espacios de Conjuro", "sheet_pact": "Magia de Pacto",
        "sheet_feats": "Dotes", "sheet_resist": "Resistencias", "sheet_counters": "Contadores", "sheet_masteries": "Maestrías de Armas",
        "sheet_notes": "Notas", "sheet_active": "(activo)", "sheet_desc": "Descripción", "sheet_image": "Retrato",
        
        "comp_not_found": "❌ `{query}` no encontrado.", "comp_search_results": "🔍 Múltiples resultados para `{query}`:",
        "comp_monster_title": "👹 {name}", "comp_monster_desc": "*{size} {type}, {alignment}*",
        "comp_ac": "CA", "comp_hp": "PG", "comp_speed": "Velocidad", "comp_stats": "FUE | DES | CON | INT | SAB | CAR",
        "comp_senses": "Sentidos", "comp_langs": "Idiomas", "comp_cr": "Desafío", "comp_traits": "Rasgos", "comp_actions": "Acciones",
        "comp_spell_title": "✨ {name}", "comp_spell_desc": "*Nivel {level} {school}*", "comp_cast_time": "Tiempo de Lanzamiento",
        "comp_range": "Alcance", "comp_components": "Componentes", "comp_duration": "Duración", "comp_saves": "Salvaciones", "comp_skills": "Habilidades",
        "comp_item_title": "🎒 {name}", "comp_item_type": "Tipo: {type} | Rareza: {rarity}",
        "comp_cond_title": "⚠️ {name}", "comp_cond_desc": "Estado",
        "comp_list_title": "🔍 Selecciona un(a) {type}:",
        "comp_no_results": "No se encontraron resultados.",
        
        "pong": "🏓 ¡Pong! `{ms}ms`", "pong_db": "BD: `{db}ms`",
        "about_text": "**DnDBot**\nUn bot de D&D 5e independiente (Clon de Avrae).",
        "multiline_desc": "Ejecuta cada línea como un comando separado.",
        "desc_set": "✅ Descripción actualizada para **{name}**.", "portrait_set": "✅ Retrato actualizado para **{name}**.",
        "transferred": "✅ Personaje **{name}** transferido a {target}.", "no_char_transfer": "❌ No tienes ese personaje.",
        
        "sa_help": "**Alias de Servidor**\n`{prefix}servalias add/del/list`",
        "sa_added": "✅ Alias `{prefix}{name}` creado.", "sa_removed": "🗑️ Alias `{prefix}{name}` eliminado.",
        "sa_list": "**Alias de Servidor:**\n{aliases}", "sa_none": "No hay alias de servidor.",
        "sv_help": "**Variables de Servidor**\n`{prefix}servervar set/del/list`",
        "sv_set": "✅ Variable `{{{name}}}` establecida a `{value}`.", "sv_removed": "🗑️ Variable `{name}` eliminada.",
        "sv_list": "**Variables de Servidor:**\n{vars}", "sv_none": "No hay variables de servidor.", "sv_invalid_name": "❌ Sin espacios en el nombre.",
        "sn_help": "**Snippets**\n`{prefix}snippet add <nombre> <texto>` · `{prefix}snippet del <nombre>` · `{prefix}snippet list`",
        "sn_added": "✅ Snippet `{{{name}}}` creado.", "sn_removed": "🗑️ Snippet `{name}` eliminado.",
        "sn_list": "**Snippets:**\n{snippets}", "sn_none": "No hay snippets.",
        "ssn_help": "**Snippets de Servidor**\n`{prefix}servsnippet add <nombre> <texto>` · `{prefix}servsnippet del <nombre>` · `{prefix}servsnippet list`",
        "randname_title": "🎲 Nombres Aleatorios para {race}", "randchar_success": "🎲 ¡Personaje **{name}** generado!"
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
        "melee weapon attack": "Ataque de arma cuerpo a cuerpo", "ranged weapon attack": "Ataque de arma a distancia",
        "darkvision": "Visión en la oscuridad", "passive perception": "Percepción pasiva", "hit points": "puntos de golpe",
        "multiattack": "Ataque múltiple", "hit:": "Impacto:", "miss:": "Fallo:", "recharge": "Recarga",
        "short rest": "descanso corto", "long rest": "descanso largo", "common": "Común", "any": "Cualquiera",
        "unaligned": "Sin alineamiento", "neutral": "Neutral", "evil": "Malvado", "good": "Bueno",
        "chaotic": "Caótico", "lawful": "Legal", "small": "Pequeño", "medium": "Mediano",
        "large": "Grande", "huge": "Enorme", "gargantuan": "Gargantuesco", "fey": "Feérico",
        "beast": "Bestia", "humanoid": "Humanoide", "dragon": "Dragón"
    }
}

def translate_srd_term(lang: str, text: str) -> str:
    if lang == "en" or not text: return text
    import re
    for eng, esp in SRD_TRANSLATIONS["es"].items():
        text = re.sub(rf'\b{re.escape(eng)}\b', esp, text, flags=re.IGNORECASE)
    return text