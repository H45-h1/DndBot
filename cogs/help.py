"""cogs/help.py — Menú de ayuda interactivo con botones."""
import discord
from discord.ext import commands
from data.locales import t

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
            description=desc,
            color=0x5865F2
        )
        
        embed.description = t(lang, "help_desc", prefix=self.prefix) + "\n\n" + desc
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
    async def help_cmd(self, ctx: commands.Context, *, command_name: str = None):
        lang = await self.bot.get_user_lang(ctx.author.id)

        # Lógica para !help <comando>
        if command_name:
            cmd = self.bot.get_command(command_name.lower())
            if not cmd:
                return await ctx.reply(t(lang, "cmd_not_found", command=command_name))

            # Buscar descripción traducida
            desc_key = f"cmd_help_{cmd.name}"
            desc = t(lang, desc_key)
            if desc == desc_key: 
                desc = cmd.help or "No description available."

            # Construir el uso correcto (ej. dnd!attack <arma>)
            usage = f"{ctx.clean_prefix}{cmd.usage or cmd.name}"
            
            embed = discord.Embed(title=f"Command: {cmd.name}", color=0x5865F2)
            embed.add_field(name=t(lang, "cmd_usage"), value=f"`{usage}`", inline=False)
            embed.add_field(name=t(lang, "cmd_desc"), value=desc, inline=False)
            
            if cmd.aliases:
                aliases_str = ", ".join(f"`{ctx.clean_prefix}{a}`" for a in cmd.aliases)
                embed.add_field(name=t(lang, "cmd_aliases"), value=aliases_str, inline=False)
                
            return await ctx.reply(embed=embed)

        # Lógica para el menú de botones (!help sin argumentos)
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


async def setup(bot):
    await bot.add_cog(HelpCog(bot))