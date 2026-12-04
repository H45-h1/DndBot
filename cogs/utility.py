"""cogs/utility.py — Menú de ayuda, calidad de vida y generadores aleatorios."""
import random
import discord
from discord.ext import commands

from data.classes import CLASSES
from data.species import SPECIES
from data.backgrounds import BACKGROUNDS
from data.constants import STANDARD_ARRAY, CLASS_PRIORITY
from data.locales import t
from dice_engine import DiceEngine
from models.builder import apply_class, apply_species, apply_background, apply_asi_from_background, apply_ac_default
from models.character import Character, ability_modifier, max_hp_for

# --- Lógica de Nombres Aleatorios ---
NAMES = {
    "human": ["John", "Sarah", "Baldric", "Lyra", "Marcus", "Elena", "Tomas", "Isabel", "Arthur", "Morgan"],
    "elf": ["Legolas", "Arwen", "Elrond", "Galadriel", "Thranduil", "Luthien", "Celeborn", "Tauriel", "Haldir", "Feanor"],
    "dwarf": ["Gimli", "Thorin", "Balin", "Dwalin", "Fili", "Kili", "Bofur", "Bombur", "Dain", "Gloin"],
    "halfling": ["Bilbo", "Frodo", "Sam", "Merry", "Pippin", "Rosie", "Lobelia", "Drogo", "Primula", "Bandobras"],
    "dragonborn": ["Balasar", "Kriv", "Rhogar", "Torinn", "Ghesh", "Nala", "Sora", "Vyth", "Arava", "Bharash"],
    "tiefling": ["Zariel", "Levistus", "Dispater", "Mammon", "Belial", "Fierna", "Glasya", "Mephistopheles", "Baalzebul", "Asmodeus"],
    "orc": ["Grom", "Thrall", "Durotan", "Garrosh", "Saurfang", "Zug", "Karg", "Morg", "Gul", "Naz"],
}

# --- Lógica del Menú de Ayuda ---
class HelpView(discord.ui.View):
    def __init__(self, bot, user_id, prefix):
        super().__init__(timeout=120)
        self.bot = bot
        self.user_id = user_id
        self.prefix = prefix

    async def _update_embed(self, interaction: discord.Interaction, category: str):
        lang = await self.bot.get_user_lang(self.user_id)
        desc = t(lang, f"help_{category}_desc", prefix=self.prefix)
        embed = discord.Embed(
            title=f"{t(lang, 'help_title')} - {t(lang, f'help_{category}')}",
            description=t(lang, "help_desc", prefix=self.prefix) + "\n\n" + desc,
            color=0x5865F2
        )
        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="🎲 Dice", style=discord.ButtonStyle.primary, row=0)
    async def dice_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._update_embed(interaction, "dice")

    @discord.ui.button(label="📜 Chars", style=discord.ButtonStyle.primary, row=0)
    async def chars_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._update_embed(interaction, "chars")

    @discord.ui.button(label="⚔️ Combat", style=discord.ButtonStyle.danger, row=0)
    async def combat_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._update_embed(interaction, "combat")

    @discord.ui.button(label="🔧 Macros", style=discord.ButtonStyle.secondary, row=1)
    async def macros_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._update_embed(interaction, "macros")

    @discord.ui.button(label="📖 Compendium", style=discord.ButtonStyle.success, row=1)
    async def comp_btn(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._update_embed(interaction, "comp")


class Utility(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.dice = DiceEngine()

    @property
    def manager(self):
        return self.bot.char_manager

    # --- !help ---
    @commands.command(name="help")
    async def help_cmd(self, ctx: commands.Context, *, command_name: str = None):
        lang = await self.bot.get_user_lang(ctx.author.id)

        if command_name:
            cmd = self.bot.get_command(command_name.lower())
            if not cmd:
                return await ctx.reply(t(lang, "cmd_not_found", command=command_name))

            desc_key = f"cmd_help_{cmd.name}"
            desc = t(lang, desc_key)
            if desc == desc_key:
                desc = cmd.help or "No description available."

            usage = f"{ctx.clean_prefix}{cmd.usage or cmd.name}"
            
            embed = discord.Embed(title=f"Command: {cmd.name}", color=0x5865F2)
            embed.add_field(name=t(lang, "cmd_usage"), value=f"`{usage}`", inline=False)
            embed.add_field(name=t(lang, "cmd_desc"), value=desc, inline=False)
            
            if cmd.aliases:
                aliases_str = ", ".join(f"`{ctx.clean_prefix}{a}`" for a in cmd.aliases)
                embed.add_field(name=t(lang, "cmd_aliases"), value=aliases_str, inline=False)
                
            return await ctx.reply(embed=embed)

        embed = discord.Embed(
            title=t(lang, "help_title"),
            description=t(lang, "help_desc", prefix=ctx.clean_prefix),
            color=0x5865F2
        )
        view = HelpView(self.bot, ctx.author.id, ctx.clean_prefix)
        
        if lang == "es":
            view.dice_btn.label = "🎲 Dados"
            view.chars_btn.label = "📜 Personajes"
            view.combat_btn.label = "⚔️ Combate"
            view.macros_btn.label = "🔧 Macros"
            view.comp_btn.label = "📖 Compendio"
            
        await ctx.reply(embed=embed, view=view)

    # --- Calidad de Vida (!desc, !portrait) ---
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

        if not url.startswith("http"):
            return await ctx.reply("❌ URL inválida. Debe empezar con http.")

        ch.portrait_url = url
        await self.manager.update(ctx.author.id, ch)
        await ctx.reply(t(lang, "portrait_set", name=ch.name))

    # --- Transferencia ---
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
            await ctx.reply("❌ Error al transferir (posiblemente ya tiene ese ID).")

    # --- Generadores ---
    @commands.command(name="randname")
    async def randname(self, ctx, race: str = "human"):
        lang = await self.bot.get_user_lang(ctx.author.id)
        race = race.lower()
        pool = NAMES.get(race, NAMES["human"])
        names = random.sample(pool, min(10, len(pool)))
        
        embed = discord.Embed(
            title=t(lang, "randname_title", race=race.title()),
            description="\n".join(f"• {n}" for n in names),
            color=0x5865F2
        )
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