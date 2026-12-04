"""cogs/compendium.py — Comandos de búsqueda en el SRD local con paginación."""
from __future__ import annotations
import discord
from discord.ext import commands
from data.locales import t, translate_srd_term

def truncate(text: str, limit: int = 1020) -> str:
    """Corta un texto para que no supere el límite de Discord de 1024 chars."""
    if not text: return ""
    return text[:limit] + "..." if len(text) > limit else text

class CompendiumPaginator(discord.ui.View):
    def __init__(self, bot, ctx, items: list[dict], item_type: str, lang: str):
        super().__init__(timeout=180)
        self.bot = bot
        self.ctx = ctx
        self.items = items
        self.item_type = item_type
        self.lang = lang
        self.page = 0
        self.page_size = 20
        self.max_page = (len(items) - 1) // self.page_size

        self.select_menu = discord.ui.Select(placeholder=t(lang, "btn_select"), row=0)
        self.add_item(self.select_menu)
        self.select_menu.callback = self.select_callback

        self.update_select()

    def update_select(self):
        start = self.page * self.page_size
        end = start + self.page_size
        options = self.items[start:end]

        self.select_menu.options = [
            discord.SelectOption(label=opt["name"][:100], value=opt["name"].lower())
            for opt in options
        ]
        
        self.clear_items()
        self.add_item(self.select_menu)
        
        if self.page > 0:
            prev_btn = discord.ui.Button(label="◀️", style=discord.ButtonStyle.primary, row=1)
            prev_btn.callback = self.prev_page
            self.add_item(prev_btn)
            
        page_btn = discord.ui.Button(label=t(self.lang, "page_x_y", page=self.page+1, total=self.max_page+1), style=discord.ButtonStyle.secondary, disabled=True, row=1)
        self.add_item(page_btn)
        
        if self.page < self.max_page:
            next_btn = discord.ui.Button(label="▶️", style=discord.ButtonStyle.primary, row=1)
            next_btn.callback = self.next_page
            self.add_item(next_btn)

    async def prev_page(self, interaction: discord.Interaction):
        self.page -= 1
        self.update_select()
        await interaction.response.edit_message(view=self)

    async def next_page(self, interaction: discord.Interaction):
        self.page += 1
        self.update_select()
        await interaction.response.edit_message(view=self)

    async def select_callback(self, interaction: discord.Interaction):
        selected_name = self.select_menu.values[0]
        item = next((i for i in self.items if i["name"].lower() == selected_name), None)
        if not item: return
        
        embed = self.bot.get_cog("Compendium")._build_embed(item, self.item_type, self.lang)
        await interaction.response.send_message(embed=embed, ephemeral=False)

class Compendium(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @property
    def srd(self): return self.bot.srd_manager

    def _build_embed(self, data: dict, item_type: str, lang: str) -> discord.Embed:
        if item_type == "monster":
            size = translate_srd_term(lang, data["size"])
            ctype = translate_srd_term(lang, data["type"])
            align = translate_srd_term(lang, data["alignment"])
            embed = discord.Embed(title=t(lang, "comp_monster_title", name=data["name"]), description=t(lang, "comp_monster_desc", size=size, type=ctype, alignment=align), color=0x992D22)
            stats = data["stats"]
            
            embed.add_field(name=t(lang, "comp_ac"), value=str(data["ac"]), inline=True)
            embed.add_field(name=t(lang, "comp_hp"), value=f"{data['hp']} ({data['hp_dice']})", inline=True)
            embed.add_field(name=t(lang, "comp_speed"), value=translate_srd_term(lang, data["speed"]), inline=True)
            embed.add_field(name=t(lang, "comp_stats"), value=f"`{stats['str']} | {stats['dex']} | {stats['con']} | {stats['int']} | {stats['wis']} | {stats['cha']}`", inline=False)
            
            if data.get("saves"): 
                embed.add_field(name=t(lang, "comp_saves"), value=", ".join(f"{k.upper()} {v:+d}" for k,v in data["saves"].items()), inline=True)
            if data.get("skills"): 
                embed.add_field(name=t(lang, "comp_skills"), value=", ".join(f"{translate_srd_term(lang, k.title())} {v:+d}" for k,v in data["skills"].items()), inline=True)
                
            embed.add_field(name=t(lang, "comp_cr"), value=str(data["cr"]), inline=True)
            
            if data.get("senses"): 
                embed.add_field(name=t(lang, "comp_senses"), value=truncate(translate_srd_term(lang, data["senses"])), inline=False)
            if data.get("languages"): 
                embed.add_field(name=t(lang, "comp_langs"), value=truncate(translate_srd_term(lang, data["languages"])), inline=False)
                
            if data.get("traits"):
                traits_str = "\n\n".join(f"**{trait['name']}**: {translate_srd_term(lang, trait['desc'])}" for trait in data["traits"])
                embed.add_field(name=t(lang, "comp_traits"), value=truncate(traits_str), inline=False)
                
            if data.get("actions"):
                actions_str = "\n\n".join(f"**{act['name']}**: {act.get('desc', act.get('damage', ''))}" for act in data["actions"])
                embed.add_field(name=t(lang, "comp_actions"), value=truncate(actions_str), inline=False)
                
            return embed
            
        elif item_type == "spell":
            embed = discord.Embed(title=t(lang, "comp_spell_title", name=data["name"]), description=t(lang, "comp_spell_desc", level=data["level"], school=data["school"]), color=0x3498DB)
            embed.add_field(name=t(lang, "comp_cast_time"), value=translate_srd_term(lang, data["cast_time"]), inline=True)
            embed.add_field(name=t(lang, "comp_range"), value=translate_srd_term(lang, data["range"]), inline=True)
            embed.add_field(name=t(lang, "comp_duration"), value=translate_srd_term(lang, data["duration"]), inline=True)
            embed.add_field(name=t(lang, "comp_components"), value=truncate(data["components"]), inline=False)
            embed.add_field(name="Descripción" if lang=="es" else "Description", value=truncate(translate_srd_term(lang, data["desc"])), inline=False)
            return embed
            
        elif item_type == "item":
            embed = discord.Embed(title=t(lang, "comp_item_title", name=data["name"]), description=t(lang, "comp_item_type", type=data.get("type", "Unknown"), rarity=data.get("rarity", "Unknown")), color=0x9B59B6)
            embed.add_field(name="Descripción" if lang=="es" else "Description", value=truncate(translate_srd_term(lang, data["desc"])), inline=False)
            return embed
            
        elif item_type == "condition":
            return discord.Embed(title=t(lang, "comp_cond_title", name=data["name"]), description=truncate(translate_srd_term(lang, data["desc"])), color=0xED4245)

    async def _lookup(self, ctx: commands.Context, query: str, item_type: str):
        lang = await self.bot.get_user_lang(ctx.author.id)
        if not query:
            return await ctx.reply(f"Usage: `{ctx.clean_prefix}{item_type} <name>`")

        if item_type == "monster": exact = self.srd.get_monster(query)
        elif item_type == "spell": exact = self.srd.get_spell(query)
        elif item_type == "item": exact = self.srd.get_item(query)
        elif item_type == "condition": exact = self.srd.get_condition(query)
        else: return

        if exact:
            return await ctx.reply(embed=self._build_embed(exact, item_type, lang))

        all_items = []
        if item_type == "monster": all_items = list(self.srd.monsters.values())
        elif item_type == "spell": all_items = list(self.srd.spells.values())
        elif item_type == "item": all_items = list(self.srd.items.values())
        elif item_type == "condition": all_items = list(self.srd.conditions.values())

        matches = [i for i in all_items if query.lower() in i["name"].lower()]

        if not matches:
            return await ctx.reply(t(lang, "comp_not_found", query=query))

        embed = discord.Embed(title=t(lang, "comp_list_title", type=item_type), description=t(lang, "comp_search_results", query=query), color=0x5865F2)
        view = CompendiumPaginator(self.bot, ctx, matches, item_type, lang)
        await ctx.reply(embed=embed, view=view)

    @commands.command(name="monster", aliases=["mon"])
    async def monster(self, ctx: commands.Context, *, query: str = ""):
        if not query:
            lang = await self.bot.get_user_lang(ctx.author.id)
            all_monsters = list(self.srd.monsters.values())
            if not all_monsters: return await ctx.reply("No monsters found.")
            embed = discord.Embed(title=t(lang, "comp_list_title", type="monster"), description=t(lang, "comp_search_results", query="Todos" if lang=="es" else "All"), color=0x5865F2)
            view = CompendiumPaginator(self.bot, ctx, all_monsters, "monster", lang)
            return await ctx.reply(embed=embed, view=view)
        await self._lookup(ctx, query, "monster")

    @commands.command(name="spell", aliases=["sp"])
    async def spell(self, ctx: commands.Context, *, query: str = ""):
        if not query:
            lang = await self.bot.get_user_lang(ctx.author.id)
            all_spells = list(self.srd.spells.values())
            if not all_spells: return await ctx.reply("No spells found.")
            embed = discord.Embed(title=t(lang, "comp_list_title", type="spell"), description=t(lang, "comp_search_results", query="Todos" if lang=="es" else "All"), color=0x5865F2)
            view = CompendiumPaginator(self.bot, ctx, all_spells, "spell", lang)
            return await ctx.reply(embed=embed, view=view)
        await self._lookup(ctx, query, "spell")

    @commands.command(name="item", aliases=["i"])
    async def item(self, ctx: commands.Context, *, query: str = ""):
        if not query:
            lang = await self.bot.get_user_lang(ctx.author.id)
            all_items = list(self.srd.items.values())
            if not all_items: return await ctx.reply("No items found.")
            embed = discord.Embed(title=t(lang, "comp_list_title", type="item"), description=t(lang, "comp_search_results", query="Todos" if lang=="es" else "All"), color=0x5865F2)
            view = CompendiumPaginator(self.bot, ctx, all_items, "item", lang)
            return await ctx.reply(embed=embed, view=view)
        await self._lookup(ctx, query, "item")

    @commands.command(name="condition", aliases=["cond"])
    async def condition(self, ctx: commands.Context, *, query: str = ""):
        if not query:
            lang = await self.bot.get_user_lang(ctx.author.id)
            all_conds = list(self.srd.conditions.values())
            if not all_conds: return await ctx.reply("No conditions found.")
            embed = discord.Embed(title=t(lang, "comp_list_title", type="condition"), description=t(lang, "comp_search_results", query="Todos" if lang=="es" else "All"), color=0x5865F2)
            view = CompendiumPaginator(self.bot, ctx, all_conds, "condition", lang)
            return await ctx.reply(embed=embed, view=view)
        await self._lookup(ctx, query, "condition")

async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Compendium(bot))