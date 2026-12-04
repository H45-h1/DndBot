"""cogs/utility.py — Menú de ayuda interactivo, calidad de vida y generadores."""
import random
import discord
from discord.ext import commands

from data.classes import CLASSES
from data.species import SPECIES
from data.backgrounds import BACKGROUNDS
from data.constants import STANDARD_ARRAY, CLASS_PRIORITY
from data.locales import t, STRINGS  # <-- CORREGIDO AQUÍ
from dice_engine import DiceEngine
from models.builder import apply_class, apply_species, apply_background, apply_asi_from_background, apply_ac_default
from models.character import Character, ability_modifier, max_hp_for

NAMES = {
    "human": ["John", "Sarah", "Baldric", "Lyra", "Marcus", "Elena", "Tomas", "Isabel", "Arthur", "Morgan"],
    "elf": ["Legolas", "Arwen", "Elrond", "Galadriel", "Thranduil", "Luthien", "Celeborn", "Tauriel", "Haldir", "Feanor"],
    "dwarf": ["Gimli", "Thorin", "Balin", "Dwalin", "Fili", "Kili", "Bofur", "Bombur", "Dain", "Gloin"],
    "halfling": ["Bilbo", "Frodo", "Sam", "Merry", "Pippin", "Rosie", "Lobelia", "Drogo", "Primula", "Bandobras"],
    "dragonborn": ["Balasar", "Kriv", "Rhogar", "Torinn", "Ghesh", "Nala", "Sora", "Vyth", "Arava", "Bharash"],
    "tiefling": ["Zariel", "Levistus", "Dispater", "Mammon", "Belial", "Fierna", "Glasya", "Mephistopheles", "Baalzebul", "Asmodeus"],
    "orc": ["Grom", "Thrall", "Durotan", "Garrosh", "Saurfang", "Zug", "Karg", "Morg", "Gul", "Naz"],
}

class CommandDetailView(discord.ui.View):
    def __init__(self, bot, user_id, category, command_name, usage, description, prefix, lang):
        super().__init__(timeout=180)
        self.bot = bot
        self.user_id = user_id
        self.category = category
        self.command_name = command_name
        self.usage = usage
        self.description = description
        self.prefix = prefix
        self.lang = lang

        btn = discord.ui.Button(label=t(lang, "btn_back"), style=discord.ButtonStyle.secondary)
        btn.callback = self.back_callback
        self.add_item(btn)

    async def back_callback(self, interaction: discord.Interaction):
        view = CategoryDetailView(self.bot, self.user_id, self.category, self.prefix, self.lang)
        embed = discord.Embed(
            title=f"{t(self.lang, 'help_title')} - {t(self.lang, f'help_{self.category}')}",
            description=t(self.lang, f"help_{self.category}_desc"),
            color=0x5865F2
        )
        await interaction.response.edit_message(embed=embed, view=view)

class CategoryDetailView(discord.ui.View):
    def __init__(self, bot, user_id, category, prefix, lang):
        super().__init__(timeout=180)
        self.bot = bot
        self.user_id = user_id
        self.category = category
        self.prefix = prefix
        self.lang = lang

        options = []
        if category == "dice":
            options = [
                discord.SelectOption(label="roll", value="roll", description=t(lang, "cmd_help_roll")[:100]),
                discord.SelectOption(label="multiroll", value="multiroll", description=t(lang, "cmd_help_multiroll")[:100]),
            ]
        elif category == "chars":
            options = [
                discord.SelectOption(label="char create", value="char create", description="Crea un personaje interactivamente"),
                discord.SelectOption(label="char quick", value="char quick", description="Crea un personaje rápido"),
                discord.SelectOption(label="char list", value="char list", description="Lista tus personajes"),
                discord.SelectOption(label="char sheet", value="char sheet", description="Muestra la hoja de personaje activa"),
                discord.SelectOption(label="check", value="check", description=t(lang, "cmd_help_check")[:100]),
                discord.SelectOption(label="save", value="save", description=t(lang, "cmd_help_save")[:100]),
                discord.SelectOption(label="desc", value="desc", description=t(lang, "cmd_help_desc")[:100]),
                discord.SelectOption(label="portrait", value="portrait", description=t(lang, "cmd_help_portrait")[:100]),
            ]
        elif category == "combat":
            options = [
                discord.SelectOption(label="init begin", value="init begin", description="Inicia un combate"),
                discord.SelectOption(label="init add", value="init add", description="Añade tu personaje al combate"),
                discord.SelectOption(label="init madd", value="init madd", description="Añade un monstruo/PNJ"),
                discord.SelectOption(label="init next", value="init next", description="Avanza al siguiente turno"),
                discord.SelectOption(label="attack", value="attack", description=t(lang, "cmd_help_attack")[:100]),
                discord.SelectOption(label="cast", value="cast", description=t(lang, "cmd_help_cast")[:100]),
                discord.SelectOption(label="monattack", value="monattack", description=t(lang, "cmd_help_monattack")[:100]),
            ]
        elif category == "macros":
            options = [
                discord.SelectOption(label="alias", value="alias", description=t(lang, "cmd_help_alias")[:100]),
                discord.SelectOption(label="servalias", value="servalias", description=t(lang, "cmd_help_servalias")[:100]),
                discord.SelectOption(label="snippet", value="snippet", description=t(lang, "cmd_help_snippet")[:100]),
                discord.SelectOption(label="cvar", value="cvar", description=t(lang, "cmd_help_cvar")[:100]),
                discord.SelectOption(label="multiline", value="multiline", description=t(lang, "cmd_help_multiline")[:100]),
            ]
        elif category == "comp":
            options = [
                discord.SelectOption(label="monster", value="monster", description=t(lang, "cmd_help_monster")[:100]),
                discord.SelectOption(label="spell", value="spell", description=t(lang, "cmd_help_spell")[:100]),
                discord.SelectOption(label="item", value="item", description=t(lang, "cmd_help_item")[:100]),
                discord.SelectOption(label="condition", value="condition", description=t(lang, "cmd_help_condition")[:100]),
            ]

        self.select = discord.ui.Select(placeholder=t(lang, "btn_select"), options=options)
        self.select.callback = self.select_callback
        self.add_item(self.select)

        back_btn = discord.ui.Button(label=t(lang, "btn_back"), style=discord.ButtonStyle.secondary, row=1)
        back_btn.callback = self.back_callback
        self.add_item(back_btn)

    async def select_callback(self, interaction: discord.Interaction):
        val = self.select.values[0]
        
        parts = val.split(" ")
        if len(parts) > 1:
            base_cmd = parts[0]
            sub_cmd = parts[1]
            if val == "char create":
                usage = f"{self.prefix}char create"
                desc = "Inicia el asistente paso a paso para crear un personaje (Clase, Especie, Trasfondo, Estadísticas)."
            elif val == "char quick":
                usage = f"{self.prefix}char quick <nombre> <clase> <especie> <trasfondo>"
                desc = "Crea un personaje rápidamente sin el asistente."
            elif val == "char list":
                usage = f"{self.prefix}char list"
                desc = "Muestra una lista de todos tus personajes y sus IDs."
            elif val == "char sheet":
                usage = f"{self.prefix}char sheet [ID]"
                desc = "Muestra la hoja de tu personaje activo o de uno específico."
            elif val == "init begin":
                usage = f"{self.prefix}init begin"
                desc = "Inicia el rastreador de combate en este canal."
            elif val == "init add":
                usage = f"{self.prefix}init add"
                desc = "Añade a tu personaje activo a la iniciativa."
            elif val == "init madd":
                usage = f"{self.prefix}init madd <nombre> <iniciativa> [-ac 15] [-hp 10]"
                desc = "Añade un monstruo o PNJ a la iniciativa."
            elif val == "init next":
                usage = f"{self.prefix}init next"
                desc = "Avanza al siguiente turno en el combate."
            else:
                usage = f"{self.prefix}{val}"
                desc = "Comando sin descripción."
        else:
            cmd = self.bot.get_command(val)
            usage = f"{self.prefix}{cmd.usage or cmd.name}" if cmd else f"{self.prefix}{val}"
            desc_key = f"cmd_help_{val}"
            desc = t(self.lang, desc_key) if desc_key in STRINGS[self.lang] else "Comando disponible."

        embed = discord.Embed(title=f"Command: {val}", color=0x5865F2)
        embed.add_field(name=t(self.lang, "cmd_usage"), value=f"`{usage}`", inline=False)
        embed.add_field(name=t(self.lang, "cmd_desc"), value=desc, inline=False)
        
        view = CommandDetailView(self.bot, self.user_id, self.category, val, usage, desc, self.prefix, self.lang)
        await interaction.response.edit_message(embed=embed, view=view)

    async def back_callback(self, interaction: discord.Interaction):
        view = MainHelpView(self.bot, self.user_id, self.prefix, self.lang)
        embed = discord.Embed(
            title=t(self.lang, "help_title"),
            description=t(self.lang, "help_desc", prefix=self.prefix),
            color=0x5865F2
        )
        await interaction.response.edit_message(embed=embed, view=view)

class MainHelpView(discord.ui.View):
    def __init__(self, bot, user_id, prefix, lang):
        super().__init__(timeout=180)
        self.bot = bot
        self.user_id = user_id
        self.prefix = prefix
        self.lang = lang

    async def _show_category(self, interaction: discord.Interaction, category: str):
        view = CategoryDetailView(self.bot, self.user_id, category, self.prefix, self.lang)
        embed = discord.Embed(
            title=f"{t(self.lang, 'help_title')} - {t(self.lang, f'help_{category}')}",
            description=t(self.lang, f"help_{category}_desc") + "\n\nSelecciona un comando del menú desplegable.",
            color=0x5865F2
        )
        await interaction.response.edit_message(embed=embed, view=view)

    @discord.ui.button(label="🎲 Dice", style=discord.ButtonStyle.primary, row=0)
    async def dice_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._show_category(interaction, "dice")

    @discord.ui.button(label="📜 Chars", style=discord.ButtonStyle.primary, row=0)
    async def chars_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._show_category(interaction, "chars")

    @discord.ui.button(label="⚔️ Combat", style=discord.ButtonStyle.danger, row=0)
    async def combat_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._show_category(interaction, "combat")

    @discord.ui.button(label="🔧 Macros", style=discord.ButtonStyle.secondary, row=1)
    async def macros_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._show_category(interaction, "macros")

    @discord.ui.button(label="📖 Compendium", style=discord.ButtonStyle.success, row=1)
    async def comp_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._show_category(interaction, "comp")

class Utility(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.dice = DiceEngine()

    @property
    def manager(self): return self.bot.char_manager

    @commands.command(name="help")
    async def help_cmd(self, ctx: commands.Context, *, command_name: str = None):
        lang = await self.bot.get_user_lang(ctx.author.id)

        if command_name:
            cmd = self.bot.get_command(command_name.lower())
            if not cmd: return await ctx.reply(t(lang, "cmd_not_found", command=command_name))
            
            desc_key = f"cmd_help_{cmd.name}"
            desc = t(lang, desc_key) if desc_key in STRINGS[lang] else (cmd.help or "No description.")
            usage = f"{ctx.clean_prefix}{cmd.usage or cmd.name}"
            
            embed = discord.Embed(title=f"Command: {cmd.name}", color=0x5865F2)
            embed.add_field(name=t(lang, "cmd_usage"), value=f"`{usage}`", inline=False)
            embed.add_field(name=t(lang, "cmd_desc"), value=desc, inline=False)
            if cmd.aliases:
                embed.add_field(name=t(lang, "cmd_aliases"), value=", ".join(f"`{ctx.clean_prefix}{a}`" for a in cmd.aliases), inline=False)
            return await ctx.reply(embed=embed)

        embed = discord.Embed(
            title=t(lang, "help_title"),
            description=t(lang, "help_desc", prefix=ctx.clean_prefix),
            color=0x5865F2
        )
        view = MainHelpView(self.bot, ctx.author.id, ctx.clean_prefix, lang)
        
        if lang == "es":
            view.dice_btn.label = "🎲 Dados"
            view.chars_btn.label = "📜 Personajes"
            view.combat_btn.label = "⚔️ Combate"
            view.macros_btn.label = "🔧 Macros"
            view.comp_btn.label = "📖 Compendio"
            
        await ctx.reply(embed=embed, view=view)

    @commands.command(name="desc")
    async def desc(self, ctx: commands.Context, *, text: str = ""):
        lang = await self.bot.get_user_lang(ctx.author.id)
        ch = await self.manager.get_active(ctx.author.id)
        if not ch: return await ctx.reply(t(lang, "no_active_char"))
        if not text:
            if ch.description: await ctx.reply(f"📝 **{ch.name}**: {ch.description}")
            else: await ctx.reply("No description set.")
            return
        ch.description = text[:1024]
        await self.manager.update(ctx.author.id, ch)
        await ctx.reply(t(lang, "desc_set", name=ch.name))

    @commands.command(name="portrait", aliases=["img"])
    async def portrait(self, ctx: commands.Context, url: str = ""):
        lang = await self.bot.get_user_lang(ctx.author.id)
        ch = await self.manager.get_active(ctx.author.id)
        if not ch: return await ctx.reply(t(lang, "no_active_char"))
        if not url:
            if ch.portrait_url:
                embed = discord.Embed(title=f"🖼️ {ch.name}", color=0x5865F2)
                embed.set_image(url=ch.portrait_url)
                await ctx.reply(embed=embed)
            else: await ctx.reply("No portrait set. Usage: `!portrait <url>`")
            return
        if not url.startswith("http"): return await ctx.reply("❌ URL inválida.")
        ch.portrait_url = url
        await self.manager.update(ctx.author.id, ch)
        await ctx.reply(t(lang, "portrait_set", name=ch.name))

    @commands.command(name="transferchar")
    async def transferchar(self, ctx: commands.Context, target: discord.Member, *, char_id: str = ""):
        lang = await self.bot.get_user_lang(ctx.author.id)
        if char_id: ch = await self.manager.get(ctx.author.id, char_id)
        else: ch = await self.manager.get_active(ctx.author.id)
        if not ch: return await ctx.reply(t(lang, "no_char_transfer"))
        ch.character_id = ""
        try:
            await self.manager.create(target.id, ch)
            await ctx.reply(t(lang, "transferred", name=ch.name, target=target.mention))
        except ValueError:
            await ctx.reply("❌ Error al transferir.")

    @commands.command(name="randname")
    async def randname(self, ctx, race: str = "human"):
        lang = await self.bot.get_user_lang(ctx.author.id)
        race = race.lower()
        pool = NAMES.get(race, NAMES["human"])
        names = random.sample(pool, min(10, len(pool)))
        embed = discord.Embed(title=t(lang, "randname_title", race=race.title()), description="\n".join(f"• {n}" for n in names), color=0x5865F2)
        await ctx.reply(embed=embed)

    @commands.command(name="randchar")
    async def randchar(self, ctx):
        lang = await self.bot.get_user_lang(ctx.author.id)
        cls = random.choice(list(CLASSES.keys()))
        sp = random.choice(list(SPECIES.keys()))
        bg = random.choice(list(BACKGROUNDS.keys()))
        sp_choice = random.choice(list(SPECIES[sp].choices.keys())) if SPECIES[sp].choices else None
        name = random.choice(NAMES.get(sp, NAMES["human"])) + " " + random.choice(["el Valiente", "el Sabio", "el Fuerte", "el Sombrío"])
        
        rolls = [self.dice.roll("4d6kh3").total for _ in range(6)]
        rolls.sort(reverse=True)
        abilities = dict(zip(CLASS_PRIORITY[cls], rolls))

        ch = Character(name=name, level=1, abilities=abilities)
        try:
            apply_class(ch, cls)
            apply_species(ch, sp, sp_choice)
            apply_background(ch, bg)
            asi = random.choice([[(CLASS_PRIORITY[cls][0], 2), (CLASS_PRIORITY[cls][1], 1)], [(CLASS_PRIORITY[cls][0], 1), (CLASS_PRIORITY[cls][1], 1), (CLASS_PRIORITY[cls][2], 1)]])
            apply_asi_from_background(ch, asi)
            apply_ac_default(ch)
            ch.hp_max = max_hp_for(1, ch.hit_die, ability_modifier(ch.abilities["con"]))
            ch.hp_current = ch.hp_max
            await self.manager.create(ctx.author.id, ch)
        except Exception as e:
            return await ctx.reply(f"❌ Error generating character: {e}")

        await ctx.reply(t(lang, "randchar_success", name=ch.name))
        cmd = self.bot.get_command("sheet")
        if cmd: await ctx.invoke(cmd)

async def setup(bot):
    await bot.add_cog(Utility(bot))