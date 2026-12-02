"""cogs/randchar.py — Generadores aleatorios de personajes y nombres."""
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

NAMES = {
    "human": ["John", "Sarah", "Baldric", "Lyra", "Marcus", "Elena", "Tomas", "Isabel", "Arthur", "Morgan"],
    "elf": ["Legolas", "Arwen", "Elrond", "Galadriel", "Thranduil", "Luthien", "Celeborn", "Tauriel", "Haldir", "Feanor"],
    "dwarf": ["Gimli", "Thorin", "Balin", "Dwalin", "Fili", "Kili", "Bofur", "Bombur", "Dain", "Gloin"],
    "halfling": ["Bilbo", "Frodo", "Sam", "Merry", "Pippin", "Rosie", "Lobelia", "Drogo", "Primula", "Bandobras"],
    "dragonborn": ["Balasar", "Kriv", "Rhogar", "Torinn", "Ghesh", "Nala", "Sora", "Vyth", "Arava", "Bharash"],
    "tiefling": ["Zariel", "Levistus", "Dispater", "Mammon", "Belial", "Fierna", "Glasya", "Mephistopheles", "Baalzebul", "Asmodeus"],
    "orc": ["Grom", "Thrall", "Durotan", "Garrosh", "Saurfang", "Zug", "Karg", "Morg", "Gul", "Naz"],
}

class RandChar(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.dice = DiceEngine()

    @commands.command(name="randname")
    async def randname(self, ctx, race: str = "human"):
        lang = await self.bot.get_user_lang(ctx.author.id)
        race = race.lower()
        
        if race in SPECIES:
            pool = NAMES.get(race, NAMES["human"])
        else:
            pool = NAMES["human"]
            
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
        
        # 1. Elegir Clase, Especie y Trasfondo al azar
        cls = random.choice(list(CLASSES.keys()))
        sp = random.choice(list(SPECIES.keys()))
        bg = random.choice(list(BACKGROUNDS.keys()))
        
        # 2. Elegir Subopción de especie si aplica (ej. Elfos, Dracónidos)
        sp_choice = None
        if SPECIES[sp].choices:
            sp_choice = random.choice(list(SPECIES[sp].choices.keys()))
            
        # 3. Nombre aleatorio
        name_pool = NAMES.get(sp, NAMES["human"])
        name = random.choice(name_pool) + " " + random.choice(["el Valiente", "el Sabio", "el Fuerte", "el Sombrío", "el Errante"])

        # 4. Tirar estadísticas (4d6kh3 x 6)
        rolls = [self.dice.roll("4d6kh3").total for _ in range(6)]
        rolls.sort(reverse=True)
        
        # Asignar usando la prioridad de la clase
        order = CLASS_PRIORITY[cls]
        abilities = dict(zip(order, rolls))

        ch = Character(name=name, level=1, abilities=abilities)
        
        try:
            apply_class(ch, cls)
            apply_species(ch, sp, sp_choice)
            apply_background(ch, bg)
            
            # Asignación de ASI aleatoria (puede ser +2/+1 o +1/+1/+1)
            asi_choice = random.choice([[(order[0], 2), (order[1], 1)], [(order[0], 1), (order[1], 1), (order[2], 1)]])
            apply_asi_from_background(ch, asi_choice)
            
            apply_ac_default(ch)
            con_mod = ability_modifier(ch.abilities["con"])
            ch.hp_max = max_hp_for(1, ch.hit_die, con_mod)
            ch.hp_current = ch.hp_max
            
            await self.bot.char_manager.create(ctx.author.id, ch)
        except Exception as e:
            return await ctx.reply(f"❌ Error generating character: {e}")

        await ctx.reply(t(lang, "randchar_success", name=ch.name))
        # Mostrar hoja usando el comando existente
        cmd = self.bot.get_command("sheet")
        if cmd:
            await ctx.invoke(cmd)

async def setup(bot):
    await bot.add_cog(RandChar(bot))