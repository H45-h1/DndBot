"""cogs/errors.py — Manejo global de errores para los comandos."""
import discord
from discord.ext import commands
from data.locales import t

class Errors(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @commands.Cog.listener()
    async def on_command_error(self, ctx: commands.Context, error: commands.CommandError) -> None:
        # Si el comando no existe, lo ignoramos para no molestar con spam
        if isinstance(error, commands.CommandNotFound):
            return
            
        lang = await self.bot.get_user_lang(ctx.author.id)

        # El usuario olvidó un argumento (ej. dnd!attack sin arma)
        if isinstance(error, commands.MissingRequiredArgument):
            await ctx.reply(t(lang, "error_missing_arg", arg=error.param.name))
            
        # El usuario puso un argumento inválido (ej. texto donde iba un número)
        elif isinstance(error, (commands.BadArgument, commands.BadLiteralArgument)):
            await ctx.reply(t(lang, "error_bad_arg", arg=str(error)))
            
        # El usuario intentó usar un comando de administrador sin serlo
        elif isinstance(error, commands.MissingPermissions):
            await ctx.reply(t(lang, "error_permissions"))
            
        # Error genérico de Python (ValueError, etc.)
        elif isinstance(error, commands.CommandInvokeError):
            # Imprimimos el error real en la consola para debugging
            import traceback
            traceback.print_exception(type(error.original), error.original, error.original.__traceback__)
            await ctx.reply(t(lang, "error_generic"))
            
        # Cualquier otro error de discord.py
        else:
            await ctx.reply(t(lang, "error_generic"))

async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Errors(bot))