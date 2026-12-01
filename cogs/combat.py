"""cogs/combat.py — Comandos de iniciativa y combate (Fase 4 + 5)."""
from __future__ import annotations

import uuid
import discord
from discord.ext import commands

from combat_tracker import Combatant, CombatState
from data.locales import t
from parsers.flags import parse_args


def _initiative_embed(state: CombatState) -> discord.Embed:
    current_idx = state.turn_index % len(state.combatants) if state.combatants else -1
    lines = []
    
    for i, c in enumerate(state.combatants):
        pointer = "➡️" if i == current_idx else "▫️"
        hp_pct = c.hp_current / c.hp_max if c.hp_max > 0 else 0
        bar = "█" * int(hp_pct * 10) + "░" * (10 - int(hp_pct * 10))
        
        cond_str = " ".join(f"*{cond['name']}*" for cond in c.conditions)
        if cond_str:
            cond_str = f" [{cond_str}]"
            
        dead = "💀" if c.hp_current <= 0 else ""
        lines.append(
            f"{pointer} **{c.initiative}** · {dead}**{c.name}** "
            f"(HP {c.hp_current}/{c.hp_max} `{bar}`){cond_str}"
        )

    embed = discord.Embed(
        title=f"⚔️ Ronda {state.round}",
        description="\n".join(lines) or "No hay combatientes.",
        color=0x5865F2
    )
    if state.combatants:
        cur = state.get_current()
        embed.set_footer(text=f"Turno de: {cur.name}" if cur else "")
    return embed


class CombatView(discord.ui.View):
    def __init__(self, tracker, channel_id: int):
        super().__init__(timeout=None)
        self.tracker = tracker
        self.channel_id = channel_id

    async def _update_message(self, interaction: discord.Interaction):
        state = await self.tracker.get_state(self.channel_id)
        if not state:
            for child in self.children:
                child.disabled = True
            await interaction.response.edit_message(
                content="🛑 El combate ha terminado.", embed=None, view=self
            )
            return
        await interaction.response.edit_message(embed=_initiative_embed(state), view=self)

    @discord.ui.button(label="Siguiente Turno", style=discord.ButtonStyle.primary, emoji="➡️")
    async def btn_next(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.tracker.next_turn(self.channel_id)
        await self._update_message(interaction)

    @discord.ui.button(label="Actualizar", style=discord.ButtonStyle.secondary, emoji="🔄")
    async def btn_refresh(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._update_message(interaction)

    @discord.ui.button(label="Terminar Combate", style=discord.ButtonStyle.danger, emoji="🛑")
    async def btn_end(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.tracker.end_combat(self.channel_id)
        await self._update_message(interaction)


class Combat(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @property
    def tracker(self):
        return self.bot.combat_tracker

    @commands.group(name="init", invoke_without_command=True)
    async def init_group(self, ctx: commands.Context):
        await ctx.reply(
            "**Combat Commands**\n"
            "`!init begin` — inicia un combate\n"
            "`!init add [init]` — añade tu personaje\n"
            "`!init madd <nombre> <init> [-ac 15] [-hp 10] [-sb 2]` — añade enemigo\n"
            "`!init next` — avanza turno\n"
            "`!init effect <target> <name> <duration>` — añade estado\n"
            "`!init hp <target> [+N|-N]` — ajusta HP\n"
            "`!init show` — muestra el rastreador\n"
            "`!init end` — termina el combate"
        )

    @init_group.command(name="begin")
    async def init_begin(self, ctx: commands.Context):
        lang = await self.bot.get_user_lang(ctx.author.id)
        state = await self.tracker.get_state(ctx.channel.id)
        if state:
            await ctx.reply(t(lang, "combat_exists"))
            return
        
        new_state = CombatState(ctx.channel.id, round=1, turn_index=0, combatants=[])
        await self.tracker.save_state(new_state)
        await ctx.reply(
            t(lang, "combat_started"),
            embed=_initiative_embed(new_state), 
            view=CombatView(self.tracker, ctx.channel.id)
        )

    @init_group.command(name="add")
    async def init_add(self, ctx: commands.Context, initiative: int | None = None):
        lang = await self.bot.get_user_lang(ctx.author.id)
        char = await self.bot.char_manager.get_active(ctx.author.id)
        if not char:
            await ctx.reply(t(lang, "no_active_char"))
            return
        
        if initiative is None:
            dex_mod = char.modifier("dex")
            res = self.tracker.dice.roll(f"1d20{dex_mod:+d}")
            initiative = res.total
            await ctx.reply(t(lang, "init_roll", name=char.name, init=initiative, mod=dex_mod))
        
        c = Combatant(
            id=char.character_id,
            name=char.name,
            initiative=initiative,
            ac=char.ac,
            hp_current=char.hp_current,
            hp_max=char.hp_max,
            hp_temp=char.hp_temp,
            resistances=char.damage_resistances,
            is_player=True,
            user_id=ctx.author.id
        )
        state = await self.tracker.add_combatant(ctx.channel.id, c)
        await ctx.reply(embed=_initiative_embed(state), view=CombatView(self.tracker, ctx.channel.id))

    @init_group.command(name="madd")
    async def init_madd(self, ctx: commands.Context, name: str, initiative: int, *, args: str = ""):
        parsed = parse_args(args)
        
        ac = int(parsed["flags"].get("ac", 10))
        hp = int(parsed["flags"].get("hp", 10))
        sb = int(parsed["flags"].get("sb", 0))
        
        res = parsed["flags"].get("res")
        res_list = [r.strip() for r in res.split(",")] if res and res is not True else []
        
        c = Combatant(
            id=uuid.uuid4().hex[:8],
            name=name,
            initiative=initiative,
            ac=ac,
            hp_current=hp,
            hp_max=hp,
            resistances=res_list,
            save_bonus=sb,
            is_player=False
        )
        state = await self.tracker.add_combatant(ctx.channel.id, c)
        await ctx.reply(embed=_initiative_embed(state), view=CombatView(self.tracker, ctx.channel.id))

    @init_group.command(name="next")
    async def init_next(self, ctx: commands.Context):
        lang = await self.bot.get_user_lang(ctx.author.id)
        state = await self.tracker.next_turn(ctx.channel.id)
        if not state:
            await ctx.reply(t(lang, "no_combat"))
            return
        await ctx.reply(embed=_initiative_embed(state), view=CombatView(self.tracker, ctx.channel.id))

    @init_group.command(name="show")
    async def init_show(self, ctx: commands.Context):
        lang = await self.bot.get_user_lang(ctx.author.id)
        state = await self.tracker.get_state(ctx.channel.id)
        if not state:
            await ctx.reply(t(lang, "no_combat"))
            return
        await ctx.reply(embed=_initiative_embed(state), view=CombatView(self.tracker, ctx.channel.id))

    @init_group.command(name="end")
    async def init_end(self, ctx: commands.Context):
        lang = await self.bot.get_user_lang(ctx.author.id)
        await self.tracker.end_combat(ctx.channel.id)
        await ctx.reply(t(lang, "combat_ended"))

    @init_group.command(name="effect")
    async def init_effect(self, ctx: commands.Context, target: str, effect_name: str, duration: int):
        lang = await self.bot.get_user_lang(ctx.author.id)
        c, err = await self.tracker.add_effect(ctx.channel.id, target, effect_name, duration)
        if err:
            await ctx.reply(t(lang, "target_not_found", target=target))
            return
        await ctx.reply(t(lang, "target_condition", name=c.name, effect=effect_name, dur=duration))

    @init_group.command(name="hp")
    async def init_hp(self, ctx: commands.Context, target: str, amount: int):
        lang = await self.bot.get_user_lang(ctx.author.id)
        c, err = await self.tracker.apply_healing(ctx.channel.id, target, amount)
        if err:
            await ctx.reply(t(lang, "target_not_found", target=target))
            return
        await ctx.reply(t(lang, "target_hp", name=c.name, hp=c.hp_current, max_hp=c.hp_max))


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Combat(bot))