"""cogs/characters.py — Character sheet commands."""
from __future__ import annotations

import asyncio
import json
from io import BytesIO
from typing import Optional

import discord
from discord import app_commands
from discord.ext import commands

from models.character import (
    ABILITY_NAMES,
    Character,
    ability_modifier,
)
from utils.embeds import character_sheet_embed


WIZARD_TIMEOUT = 120


class Characters(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @property
    def manager(self):
        return self.bot.char_manager

    # ------------------------------------------------------------------
    # !char group
    # ------------------------------------------------------------------
    @commands.group(name="char", invoke_without_command=True)
    async def char_group(self, ctx: commands.Context) -> None:
        await ctx.reply(
            "**Character commands**\n"
            "`!char create [name]` — interactive wizard\n"
            "`!char quick <name> [level]` — standard array L1\n"
            "`!char import <json>` or attach a .json file\n"
            "`!char export [id]` — dump sheet JSON\n"
            "`!char list` — list your characters\n"
            "`!char sheet [id]` — show sheet\n"
            "`!char switch <id>` — set active\n"
            "`!char delete <id>` — remove character\n"
            "`!char hp [N|+N|-N]` | `!char temp N`\n"
            "`!char slot <level> [+/-N]` | `!char counter <name> [+/-N]`"
        )

    # ---- wizard ------------------------------------------------------
    async def _prompt(
        self,
        ctx: commands.Context,
        text: str,
        *,
        allow_empty: bool = False,
        default: str = "",
    ) -> Optional[str]:
        await ctx.reply(text)
        try:
            msg = await self.bot.wait_for(
                "message",
                check=lambda m: (
                    m.author == ctx.author
                    and m.channel == ctx.channel
                    and not m.author.bot
                ),
                timeout=WIZARD_TIMEOUT,
            )
        except asyncio.TimeoutError:
            await ctx.reply("⏱️ Wizard timed out. Run `!char create` again.")
            return None
        content = msg.content.strip()
        if content.lower() in ("cancel", "exit", "quit"):
            await ctx.reply("❌ Wizard cancelled.")
            return None
        if not content:
            return default if allow_empty else None
        return content

    @char_group.command(name="create")
    async def char_create(
        self, ctx: commands.Context, *, name: Optional[str] = None
    ) -> None:
        await ctx.reply(
            "🧙 **Character Creation** — type `cancel` to abort."
        )
        if not name:
            name = await self._prompt(ctx, "**1/7** Character name?")
            if not name:
                return

        while True:
            lvl = await self._prompt(
                ctx, "**2/7** Level (1–20, default 1):",
                allow_empty=True, default="1",
            )
            if lvl is None:
                return
            try:
                level = max(1, min(20, int(lvl)))
                break
            except ValueError:
                await ctx.reply("Please enter a number 1–20.")

        while True:
            await ctx.reply(
                "**3/7** Ability scores: 6 numbers in order STR DEX CON INT WIS CHA,\n"
                "or type `standard` for `15 14 13 12 10 8`."
            )
            raw = await self._prompt(ctx, "Ability scores:")
            if raw is None:
                return
            if raw.lower() == "standard":
                scores = [15, 14, 13, 12, 10, 8]
                break
            try:
                parts = raw.replace(",", " ").split()
                scores = [int(p) for p in parts]
                if len(scores) == 6 and all(1 <= s <= 30 for s in scores):
                    break
            except ValueError:
                pass
            await ctx.reply("❌ Invalid. Enter exactly 6 numbers between 1–30.")

        while True:
            ac = await self._prompt(
                ctx, "**4/7** Armor Class (default 10):",
                allow_empty=True, default="10",
            )
            if ac is None:
                return
            try:
                ac_val = int(ac)
                break
            except ValueError:
                await ctx.reply("Please enter a number.")

        while True:
            hp = await self._prompt(
                ctx, "**5/7** Max HP (default 10):",
                allow_empty=True, default="10",
            )
            if hp is None:
                return
            try:
                hp_val = max(1, int(hp))
                break
            except ValueError:
                await ctx.reply("Please enter a number.")

        skills_raw = await self._prompt(
            ctx,
            "**6/7** Skill proficiencies (comma list, blank for none):\n"
            "e.g. `athletics, perception, stealth`",
            allow_empty=True, default="",
        )
        if skills_raw is None:
            return
        skill_profs = [s.strip() for s in skills_raw.split(",") if s.strip()]

        saves_raw = await self._prompt(
            ctx,
            "**7/7** Save proficiencies (comma list, blank for none):\n"
            "e.g. `str, con`",
            allow_empty=True, default="",
        )
        if saves_raw is None:
            return
        save_profs = [s.strip() for s in saves_raw.split(",") if s.strip()]

        character = Character(
            name=name,
            level=level,
            abilities=dict(zip(ABILITY_NAMES, scores)),
            ac=ac_val,
            hp_max=hp_val,
            hp_current=hp_val,
            hit_dice_total=level,
            hit_dice_remaining=level,
            skill_proficiencies=skill_profs,
            save_proficiencies=save_profs,
        )
        try:
            await self.manager.create(ctx.author.id, character)
        except ValueError as exc:
            await ctx.reply(f"❌ {exc}")
            return
        await ctx.reply(
            f"✅ Created **{character.name}** (`{character.character_id}`) — "
            f"L{character.level}, HP {character.hp_max}, AC {character.ac}."
        )

    @char_group.command(name="quick")
    async def char_quick(
        self, ctx: commands.Context, name: str, level: int = 1
    ) -> None:
        if not 1 <= level <= 20:
            await ctx.reply("❌ Level must be 1–20.")
            return
        standard = dict(zip(ABILITY_NAMES, [15, 14, 13, 12, 10, 8]))
        con_mod = ability_modifier(standard["con"])
        hp = max(1, 8 + con_mod + (level - 1) * (5 + con_mod))
        ac = 10 + ability_modifier(standard["dex"])
        character = Character(
            name=name,
            level=level,
            abilities=standard,
            ac=ac,
            hp_max=hp,
            hp_current=hp,
            hit_dice_total=level,
            hit_dice_remaining=level,
        )
        try:
            await self.manager.create(ctx.author.id, character)
        except ValueError as exc:
            await ctx.reply(f"❌ {exc}")
            return
        await ctx.reply(
            f"✅ Created **{character.name}** (`{character.character_id}`) — "
            f"L{level}, HP {hp}, AC {ac}."
        )

    # ---- import / export --------------------------------------------
    @char_group.command(name="import")
    async def char_import(
        self, ctx: commands.Context, *, json_text: str = ""
    ) -> None:
        if ctx.message.attachments:
            att = ctx.message.attachments[0]
            if att.size > 200_000:
                await ctx.reply("❌ File too large (max 200KB).")
                return
            json_text = (await att.read()).decode("utf-8")
        elif not json_text:
            await ctx.reply(
                "Usage: `!char import <json>` or attach a `.json` file."
            )
            return

        try:
            data = json.loads(json_text)
        except json.JSONDecodeError as exc:
            await ctx.reply(f"❌ Invalid JSON: {exc}")
            return

        try:
            character = Character.from_dict(data)
        except (ValueError, KeyError, TypeError) as exc:
            await ctx.reply(f"❌ Invalid character data: {exc}")
            return

        try:
            await self.manager.create(ctx.author.id, character)
        except ValueError as exc:
            await ctx.reply(f"❌ {exc}")
            return
        await ctx.reply(
            f"✅ Imported **{character.name}** (`{character.character_id}`)."
        )

    @char_group.command(name="export")
    async def char_export(
        self, ctx: commands.Context, character_id: Optional[str] = None
    ) -> None:
        if character_id:
            char = await self.manager.get(ctx.author.id, character_id)
        else:
            char = await self.manager.get_active(ctx.author.id)
        if not char:
            await ctx.reply("❌ Character not found.")
            return
        payload = json.dumps(char.to_dict(), indent=2)
        if len(payload) + 10 < 1900:
            await ctx.reply(f"```json\n{payload}\n```")
        else:
            buf = BytesIO(payload.encode())
            await ctx.reply(
                file=discord.File(buf, filename=f"{char.character_id}.json")
            )

    # ---- list / sheet / switch / delete -----------------------------
    @char_group.command(name="list")
    async def char_list(self, ctx: commands.Context) -> None:
        entries = await self.manager.list_all(ctx.author.id)
        if not entries:
            await ctx.reply(
                "No characters yet. Try `!char quick <name>` or `!char create`."
            )
            return
        lines = [
            f"{'★' if active else ' '} `{ch.character_id}` — "
            f"**{ch.name}** (L{ch.level})"
            for ch, active in entries
        ]
        embed = discord.Embed(
            title="Your Characters",
            description="\n".join(lines),
            color=0x5865F2,
        )
        embed.set_footer(text="★ = active")
        await ctx.reply(embed=embed)

    async def _show_sheet(self, user_id: int, character_id: Optional[str]) -> Optional[discord.Embed]:
        if character_id:
            char = await self.manager.get(user_id, character_id)
            is_active = bool(
                char
                and (await self.manager.get_active(user_id))
                and (await self.manager.get_active(user_id)).character_id
                == char.character_id
            )
        else:
            char = await self.manager.get_active(user_id)
            is_active = True
        if not char:
            return None
        return character_sheet_embed(char, is_active=is_active)

    @char_group.command(name="sheet")
    async def char_sheet(
        self, ctx: commands.Context, character_id: Optional[str] = None
    ) -> None:
        embed = await self._show_sheet(ctx.author.id, character_id)
        if embed is None:
            await ctx.reply(
                "❌ Character not found. Use `!char list` to see your IDs."
            )
            return
        await ctx.reply(embed=embed)

    @char_group.command(name="switch")
    async def char_switch(
        self, ctx: commands.Context, character_id: str
    ) -> None:
        ok = await self.manager.set_active(ctx.author.id, character_id)
        if not ok:
            await ctx.reply(f"❌ No character with ID `{character_id}`.")
            return
        await ctx.reply(f"✅ Active character set to `{character_id}`.")

    @char_group.command(name="delete")
    async def char_delete(
        self, ctx: commands.Context, character_id: str
    ) -> None:
        ok = await self.manager.delete(ctx.author.id, character_id)
        if not ok:
            await ctx.reply(f"❌ No character with ID `{character_id}`.")
            return
        await ctx.reply(f"🗑️ Deleted character `{character_id}`.")

    # ---- hp / temp / slot / counter ---------------------------------
    async def _active_or_reply(self, ctx: commands.Context) -> Optional[Character]:
        char = await self.manager.get_active(ctx.author.id)
        if not char:
            await ctx.reply("❌ No active character. Use `!char switch <id>`.")
        return char

    @char_group.command(name="hp")
    async def char_hp(
        self, ctx: commands.Context, *, arg: str = ""
    ) -> None:
        char = await self._active_or_reply(ctx)
        if not char:
            return
        arg = arg.strip()
        if not arg:
            await ctx.reply(
                f"💗 **{char.name}**: {char.hp_current}/{char.hp_max}"
                + (f" (+{char.hp_temp} temp)" if char.hp_temp else "")
            )
            return
        try:
            if arg[0] in "+-":
                delta = int(arg)
                if delta < 0 and char.hp_temp > 0:
                    absorbed = min(char.hp_temp, -delta)
                    char.hp_temp -= absorbed
                    delta += absorbed
                char.hp_current = max(
                    0, min(char.hp_max, char.hp_current + delta)
                )
            else:
                char.hp_current = max(0, min(char.hp_max, int(arg)))
        except ValueError:
            await ctx.reply(
                "Usage: `!char hp` | `!char hp 35` | `!char hp -5` | `!char hp +5`"
            )
            return
        await self.manager.update(ctx.author.id, char)
        await ctx.reply(
            f"💗 **{char.name}**: {char.hp_current}/{char.hp_max}"
            + (f" (+{char.hp_temp} temp)" if char.hp_temp else "")
        )

    @char_group.command(name="temp")
    async def char_temp(
        self, ctx: commands.Context, *, arg: str = ""
    ) -> None:
        char = await self._active_or_reply(ctx)
        if not char:
            return
        arg = arg.strip()
        if not arg:
            await ctx.reply(f"🛡️ **{char.name}** temp HP: {char.hp_temp}")
            return
        try:
            char.hp_temp = max(0, int(arg))
        except ValueError:
            await ctx.reply("Usage: `!char temp 5`")
            return
        await self.manager.update(ctx.author.id, char)
        await ctx.reply(f"🛡️ **{char.name}** temp HP: {char.hp_temp}")

    @char_group.command(name="slot")
    async def char_slot(
        self, ctx: commands.Context, level: int, *, arg: str = ""
    ) -> None:
        char = await self._active_or_reply(ctx)
        if not char:
            return
        slot = char.spell_slots.get(str(level))
        if not slot:
            await ctx.reply(f"❌ No level {level} spell slots on this character.")
            return
        if arg:
            try:
                if arg[0] in "+-":
                    slot["current"] = max(
                        0, min(slot["max"], slot["current"] + int(arg))
                    )
                else:
                    slot["current"] = max(
                        0, min(slot["max"], int(arg))
                    )
            except ValueError:
                await ctx.reply("Usage: `!char slot 1` | `!char slot 1 -1`")
                return
            await self.manager.update(ctx.author.id, char)
        await ctx.reply(
            f"🔮 **{char.name}** L{level} slots: "
            f"{slot['current']}/{slot['max']}"
        )

    @char_group.command(name="counter")
    async def char_counter(
        self, ctx: commands.Context, name: str, *, arg: str = ""
    ) -> None:
        char = await self._active_or_reply(ctx)
        if not char:
            return
        found_key = next(
            (k for k in char.custom_counters if k.lower() == name.lower()),
            None,
        )
        if not found_key:
            await ctx.reply(f"❌ No counter `{name}` on this character.")
            return
        cnt = char.custom_counters[found_key]
        if arg:
            try:
                if arg[0] in "+-":
                    cnt["current"] = max(
                        0, min(cnt["max"], cnt["current"] + int(arg))
                    )
                else:
                    cnt["current"] = max(0, min(cnt["max"], int(arg)))
            except ValueError:
                await ctx.reply(
                    "Usage: `!char counter Ki` | `!char counter Ki -1`"
                )
                return
            await self.manager.update(ctx.author.id, char)
        await ctx.reply(
            f"🌀 **{char.name}** {found_key}: {cnt['current']}/{cnt['max']}"
        )

    # ------------------------------------------------------------------
    # Slash commands
    # ------------------------------------------------------------------
    @app_commands.command(
        name="sheet", description="Show your active character's sheet."
    )
    async def sheet_slash(self, interaction: discord.Interaction) -> None:
        embed = await self._show_sheet(interaction.user.id, None)
        if embed is None:
            await interaction.response.send_message(
                "❌ No active character. Use `!char create` first.",
                ephemeral=True,
            )
            return
        await interaction.response.send_message(embed=embed)

    @app_commands.command(
        name="list", description="List your characters."
    )
    async def list_slash(self, interaction: discord.Interaction) -> None:
        entries = await self.manager.list_all(interaction.user.id)
        if not entries:
            await interaction.response.send_message(
                "No characters yet.", ephemeral=True
            )
            return
        lines = [
            f"{'★' if active else ' '} `{ch.character_id}` — "
            f"**{ch.name}** (L{ch.level})"
            for ch, active in entries
        ]
        embed = discord.Embed(
            title="Your Characters",
            description="\n".join(lines),
            color=0x5865F2,
        )
        embed.set_footer(text="★ = active")
        await interaction.response.send_message(embed=embed)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Characters(bot))