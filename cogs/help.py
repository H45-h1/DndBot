"""cogs/help.py — Menú de ayuda interactivo con botones."""
import discord
from discord.ext import commands
from data.locales import t

class HelpView(discord.ui.View):
    def __init__(self, bot, user_id):
        super().__init__(timeout=120)
        self.bot = bot
        self.user_id = user_id

    async def _update_embed(self, interaction: discord.Interaction, category: str):
        lang = await self.bot.get_user_lang(self.user_id)
        
        desc = t(lang, f"help_{category}_desc")
        embed = discord.Embed(
            title=f"{t(lang, 'help_title')} - {t(lang, f'help_{category}')}",
            description=desc,
            color=0x5865F2
        )
        
        # Volvemos a añadir la descripción principal
        embed.description = t(lang, "help_desc") + "\n\n" + desc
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

class HelpCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="help")
    async def help_cmd(self, ctx: commands.Context):
        lang = await self.bot.get_user_lang(ctx.author.id)
        embed = discord.Embed(
            title=t(lang, "help_title"),
            description=t(lang, "help_desc"),
            color=0x5865F2
        )
        view = HelpView(self.bot, ctx.author.id)
        
        # Traducir los botones manualmente
        if lang == "es":
            view.dice_btn.label = "🎲 Dados"
            view.chars_btn.label = "📜 Personajes"
            view.combat_btn.label = "⚔️ Combate"
            view.macros_btn.label = "🔧 Macros"
            view.comp_btn.label = "📖 Compendio"
            
        await ctx.reply(embed=embed, view=view)

async def setup(bot):
    await bot.add_cog(HelpCog(bot))