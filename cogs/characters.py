"""cogs/characters.py — Comandos de hoja (PHB 2024 + wizard tolerante a errores)."""
from __future__ import annotations
import asyncio
import json
import re
from io import BytesIO
from typing import Optional
import discord
from discord import app_commands
from discord.ext import commands

from data.classes import CLASSES, resolve_class, subclass_options
from data.species import SPECIES, resolve_species
from data.backgrounds import BACKGROUNDS, resolve_background
from data.constants import ABILITY_NAMES, CLASS_PRIORITY, POINT_BUY_BUDGET, STANDARD_ARRAY, normalize_ability
from data.locales import t
from dice_engine import DiceEngine
from models.builder import apply_ac_default, apply_asi_from_background, apply_background, apply_class, apply_species, assign_scores_by_priority, full_rebuild, point_buy_cost, set_level
from models.character import Character, ability_modifier, max_hp_for
from utils.embeds import character_sheet_embed

WIZARD_TIMEOUT = 180

class Characters(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        self.dice = DiceEngine()

    @property
    def manager(self): return self.bot.char_manager

    @commands.group(name="char", invoke_without_command=True)
    async def char_group(self, ctx: commands.Context) -> None:
        lang = await self.bot.get_user_lang(ctx.author.id)
        await ctx.reply(t(lang, "char_help", prefix=ctx.clean_prefix))

    async def _prompt(self, ctx, text, *, allow_empty=False, default=""):
        lang = await self.bot.get_user_lang(ctx.author.id)
        await ctx.reply(text)
        try:
            msg = await self.bot.wait_for(
                "message",
                check=lambda m: m.author == ctx.author and m.channel == ctx.channel and not m.author.bot,
                timeout=WIZARD_TIMEOUT,
            )
        except asyncio.TimeoutError:
            await ctx.reply(t(lang, "wiz_timeout", prefix=ctx.clean_prefix))
            return None
        content = msg.content.strip()
        if content.lower() in ("cancel", "cancelar", "exit", "quit"):
            await ctx.reply(t(lang, "wiz_cancelled"))
            return None
        if not content:
            return default if allow_empty else None
        return content

    @staticmethod
    def _list_choices(items: dict) -> str:
        return ", ".join(f"`{k}`" for k in items.keys())

    @char_group.command(name="create")
    async def char_create(self, ctx, *, name: Optional[str] = None):
        lang = await self.bot.get_user_lang(ctx.author.id)
        await ctx.reply(t(lang, "wiz_start"))

        if not name:
            name = await self._prompt(ctx, t(lang, "wiz_name"))
            if not name: return

        # 1. Clase (Bucle hasta que sea válida)
        while True:
            await ctx.reply(t(lang, "wiz_class", options=self._list_choices(CLASSES)))
            raw = await self._prompt(ctx, t(lang, "wiz_class_prompt"))
            if not raw: return
            cls = resolve_class(raw)
            if cls: break
            await ctx.reply(t(lang, "wiz_invalid_class"))

        # 2. Especie (Bucle)
        while True:
            await ctx.reply(t(lang, "wiz_species", options=self._list_choices(SPECIES)))
            raw = await self._prompt(ctx, t(lang, "wiz_species_prompt"))
            if not raw: return
            sp = resolve_species(raw)
            if sp: break
            await ctx.reply(t(lang, "wiz_invalid_species"))

        # 3. Elección de especie si aplica (Bucle)
        species_choice = ""
        sp_data = SPECIES[sp]
        if sp_data.choices:
            while True:
                options = ", ".join(f"`{k}` ({v.name_es})" for k, v in sp_data.choices.items())
                await ctx.reply(t(lang, "wiz_species_choice", label=sp_data.choice_label, species=sp_data.name_es, options=options))
                raw = await self._prompt(ctx, t(lang, "wiz_species_choice_prompt", label=sp_data.choice_label))
                if not raw: return
                raw = raw.strip().lower()
                if raw in sp_data.choices:
                    species_choice = raw
                    break
                await ctx.reply(t(lang, "wiz_invalid_input"))

        # 4. Trasfondo (Bucle)
        while True:
            await ctx.reply(t(lang, "wiz_bg", options=self._list_choices(BACKGROUNDS)))
            raw = await self._prompt(ctx, t(lang, "wiz_bg_prompt"))
            if not raw: return
            bg = resolve_background(raw)
            if bg: break
            await ctx.reply(t(lang, "wiz_invalid_bg"))

        # 5. Nivel (Bucle)
        while True:
            raw = await self._prompt(ctx, t(lang, "wiz_level"), allow_empty=True, default="1")
            if raw is None: return
            try:
                level = max(1, min(20, int(raw)))
                break
            except ValueError:
                await ctx.reply(t(lang, "wiz_invalid_num"))

        # 6. Método de características (Bucle)
        while True:
            await ctx.reply(t(lang, "wiz_method"))
            method = await self._prompt(ctx, t(lang, "wiz_method_prompt"))
            if not method: return
            method = method.lower()
            if method in ["standard", "pointbuy", "roll", "manual"]: break
            await ctx.reply(t(lang, "wiz_invalid_input"))

        abilities: dict[str, int] = {}
        if method == "standard":
            await ctx.reply(f"Assign `{STANDARD_ARRAY}` to `{' '.join(CLASS_PRIORITY[cls])}` (class order). Type `default` or six abilities `str dex con int wis cha`.")
            order_raw = await self._prompt(ctx, "Order:", allow_empty=True, default="default")
            if order_raw is None: return
            abilities = assign_scores_by_priority(list(STANDARD_ARRAY), cls)
            if order_raw.lower() != "default":
                abilities = self._apply_custom_order(order_raw, list(STANDARD_ARRAY))
                if not abilities: return
        elif method == "pointbuy":
            while True:
                await ctx.reply("Enter six scores STR DEX CON INT WIS CHA, each 8–15, total cost ≤ 27.")
                raw = await self._prompt(ctx, "Six scores (e.g. `15 14 13 12 10 8`):")
                if not raw: return
                try:
                    nums = [int(x) for x in raw.replace(",", " ").split()]
                    if len(nums) != 6: raise ValueError
                    abilities = dict(zip(ABILITY_NAMES, nums))
                    cost = point_buy_cost(abilities)
                    if cost > POINT_BUY_BUDGET:
                        await ctx.reply(f"❌ Cost {cost} > {POINT_BUY_BUDGET}. Try again.")
                        continue
                    break
                except (ValueError, TypeError):
                    await ctx.reply(t(lang, "wiz_invalid_num"))
        elif method == "roll":
            rolls = [self.dice.roll("4d6kh1").total for _ in range(6)]
            await ctx.reply(f"🎲 Rolled: **{sorted(rolls, reverse=True)}**")
            order_raw = await self._prompt(ctx, "Order (`default` or 6 abilities):", allow_empty=True, default="default")
            if order_raw is None: return
            abilities = assign_scores_by_priority(rolls, cls)
            if order_raw.lower() != "default":
                abilities = self._apply_custom_order(order_raw, rolls)
                if not abilities: return
        elif method == "manual":
            while True:
                raw = await self._prompt(ctx, "Six scores STR DEX CON INT WIS CHA (3–18, `16 14 13 12 10 8`):")
                if not raw: return
                try:
                    nums = [int(x) for x in raw.replace(",", " ").split()]
                    if len(nums) != 6 or any(not (3 <= n <= 18) for n in nums): raise ValueError
                    abilities = dict(zip(ABILITY_NAMES, nums))
                    break
                except ValueError:
                    await ctx.reply(t(lang, "wiz_invalid_input"))

        # 7. ASI (Bucle)
        bg_data = BACKGROUNDS[bg]
        while True:
            await ctx.reply(t(lang, "wiz_asi", bg=bg_data.name_es))
            asi_raw = await self._prompt(ctx, t(lang, "wiz_asi_prompt"))
            if not asi_raw: return
            dist = self._parse_asi(asi_raw)
            if dist is not None:
                try:
                    # Validar que la suma sea 3 y el formato correcto
                    test_ch = Character(abilities=abilities.copy())
                    apply_asi_from_background(test_ch, dist)
                    break
                except ValueError:
                    pass
            await ctx.reply(t(lang, "wiz_invalid_input"))

        # Construir
        ch = Character(name=name, level=level, abilities=abilities)
        try:
            apply_class(ch, cls)
            apply_species(ch, sp, species_choice or None)
            apply_background(ch, bg)
            apply_asi_from_background(ch, dist)
            apply_ac_default(ch)
            con_mod = ability_modifier(ch.abilities["con"])
            ch.hp_max = max_hp_for(level, ch.hit_die, con_mod)
            ch.hp_current = ch.hp_max
        except ValueError as exc:
            return await ctx.reply(f"❌ {exc}")

        try:
            await self.manager.create(ctx.author.id, ch)
        except ValueError as exc:
            return await ctx.reply(f"❌ {exc}")
        await ctx.reply(embed=character_sheet_embed(ch, is_active=True, lang=lang))

    def _parse_asi(self, raw: str) -> list[tuple[str, int]] | None:
        pattern = re.compile(r"([+-]?\d+)\s*([a-zA-Z]+)")
        out = []
        for m in pattern.finditer(raw):
            n, ab = int(m.group(1)), normalize_ability(m.group(2))
            if ab is None: return None
            out.append((ab, n))
        return out or None

    def _apply_custom_order(self, raw: str, scores: list[int]) -> dict[str, int] | None:
        parts = [p.strip().lower() for p in raw.replace(",", " ").split()]
        if len(parts) != 6: return None
        order = [normalize_ability(p) for p in parts]
        if any(o is None for o in order) or len(set(order)) != 6: return None
        return dict(zip(order, scores))
    # ------------------------------------------------------------------
    @char_group.command(name="quick")
    async def char_quick(self, ctx, name: str, class_key: str, species_key: str, bg_key: str, level: int = 1):
        lang = await self.bot.get_user_lang(ctx.author.id)
        cls = resolve_class(class_key); sp = resolve_species(species_key); bg = resolve_background(bg_key)
        if not cls or not sp or not bg:
            await ctx.reply("❌ Unknown class, species, or background.")
            return
        abilities = assign_scores_by_priority(list(STANDARD_ARRAY), cls)
        ch = Character(name=name, level=max(1, min(20, level)), abilities=abilities)
        sp_choice = next(iter(SPECIES[sp].choices)) if SPECIES[sp].choices else None
        try:
            apply_class(ch, cls)
            apply_species(ch, sp, sp_choice)
            apply_background(ch, bg)
            order = CLASS_PRIORITY[cls]
            apply_asi_from_background(ch, [(order[0], 2), (order[1], 1)])
            apply_ac_default(ch)
            ch.hp_max = max_hp_for(ch.level, ch.hit_die, ability_modifier(ch.abilities["con"]))
            ch.hp_current = ch.hp_max
            await self.manager.create(ctx.author.id, ch)
        except ValueError as exc:
            await ctx.reply(f"❌ {exc}")
            return
        sp_disp = SPECIES[sp].name_es
        if sp_choice:
            sp_disp += f" ({SPECIES[sp].choices[sp_choice].name_es})"
        await ctx.reply(
            f"✅ **{ch.name}** — {CLASSES[cls].name_es} {ch.level} · {sp_disp} · "
            f"{BACKGROUNDS[bg].name_es}. `{ch.character_id}` (HP {ch.hp_max}, AC {ch.ac})"
        )

    # ------------------------------------------------------------------
    @char_group.command(name="import")
    async def char_import(self, ctx, *, json_text: str = ""):
        lang = await self.bot.get_user_lang(ctx.author.id)
        if ctx.message.attachments:
            att = ctx.message.attachments[0]
            if att.size > 200_000:
                await ctx.reply("❌ File too large (max 200KB).")
                return
            json_text = (await att.read()).decode("utf-8")
        elif not json_text:
            await ctx.reply("Usage: `!char import <json>` or attach `.json`.")
            return
        try:
            data = json.loads(json_text)
        except json.JSONDecodeError as exc:
            await ctx.reply(f"❌ Invalid JSON: {exc}")
            return
        try:
            ch = Character.from_dict(data)
            if ch.class_ and ch.species and ch.background:
                full_rebuild(ch)
            await self.manager.create(ctx.author.id, ch)
        except (ValueError, KeyError, TypeError) as exc:
            await ctx.reply(f"❌ Invalid character data: {exc}")
            return
        await ctx.reply(f"✅ Imported **{ch.name}** (`{ch.character_id}`).")

    @char_group.command(name="export")
    async def char_export(self, ctx, character_id: Optional[str] = None):
        lang = await self.bot.get_user_lang(ctx.author.id)
        ch = await (self.manager.get(ctx.author.id, character_id) if character_id
                    else self.manager.get_active(ctx.author.id))
        if not ch:
            await ctx.reply(t(lang, "char_not_found"))
            return
        payload = json.dumps(ch.to_dict(), indent=2, ensure_ascii=False)
        if len(payload) + 10 < 1900:
            await ctx.reply(f"```json\n{payload}\n```")
        else:
            buf = BytesIO(payload.encode())
            await ctx.reply(file=discord.File(buf, filename=f"{ch.character_id}.json"))

    @char_group.command(name="list")
    async def char_list(self, ctx):
        lang = await self.bot.get_user_lang(ctx.author.id)
        entries = await self.manager.list_all(ctx.author.id)
        if not entries:
            await ctx.reply("No characters yet. Try `!char create`.")
            return
        lines = []
        for ch, active in entries:
            cls = CLASSES.get(ch.class_)
            cls_name = cls.name_es if cls else "?"
            sp = SPECIES.get(ch.species)
            sp_disp = sp.name_es if sp else "?"
            if sp and ch.species_choice and ch.species_choice in sp.choices:
                sp_disp += f" ({sp.choices[ch.species_choice].name_es})"
            lines.append(
                f"{'★' if active else ' '} `{ch.character_id}` — "
                f"**{ch.name}** ({cls_name} {ch.level} · {sp_disp})"
            )
        embed = discord.Embed(title="Your Characters", description="\n".join(lines), color=0x5865F2)
        embed.set_footer(text="★ = active")
        await ctx.reply(embed=embed)

    async def _show_sheet(self, user_id: int, cid: Optional[str]) -> Optional[discord.Embed]:
        lang = await self.bot.get_user_lang(user_id)
        if cid:
            ch = await self.manager.get(user_id, cid)
            active = await self.manager.get_active(user_id)
            is_active = bool(ch and active and ch.character_id == active.character_id)
        else:
            ch = await self.manager.get_active(user_id)
            is_active = True
        return character_sheet_embed(ch, is_active=is_active, lang=lang) if ch else None

    @char_group.command(name="sheet")
    async def char_sheet(self, ctx, character_id: Optional[str] = None):
        lang = await self.bot.get_user_lang(ctx.author.id)
        embed = await self._show_sheet(ctx.author.id, character_id)
        if embed is None:
            await ctx.reply(t(lang, "char_not_found"))
            return
        await ctx.reply(embed=embed)

    @char_group.command(name="switch")
    async def char_switch(self, ctx, character_id: str):
        ok = await self.manager.set_active(ctx.author.id, character_id)
        await ctx.reply(f"✅ Active = `{character_id}`." if ok
                        else f"❌ No character `{character_id}`.")

    @char_group.command(name="delete")
    async def char_delete(self, ctx, character_id: str):
        ok = await self.manager.delete(ctx.author.id, character_id)
        await ctx.reply(f"🗑️ Deleted `{character_id}`." if ok
                        else f"❌ No character `{character_id}`.")

    # ------------------------------------------------------------------
    async def _active_or_reply(self, ctx) -> Optional[Character]:
        lang = await self.bot.get_user_lang(ctx.author.id)
        ch = await self.manager.get_active(ctx.author.id)
        if not ch:
            await ctx.reply(t(lang, "no_active_char"))
        return ch

    @char_group.command(name="hp")
    async def char_hp(self, ctx, *, arg: str = ""):
        ch = await self._active_or_reply(ctx)
        if not ch: return
        arg = arg.strip()
        if arg:
            try:
                if arg[0] in "+-":
                    delta = int(arg)
                    if delta < 0 and ch.hp_temp > 0:
                        absorbed = min(ch.hp_temp, -delta); ch.hp_temp -= absorbed; delta += absorbed
                    ch.hp_current = max(0, min(ch.hp_max, ch.hp_current + delta))
                else:
                    ch.hp_current = max(0, min(ch.hp_max, int(arg)))
                await self.manager.update(ctx.author.id, ch)
            except ValueError:
                await ctx.reply("Usage: `!char hp` | `!char hp 35` | `!char hp -5`")
                return
        extra = f" (+{ch.hp_temp} temp)" if ch.hp_temp else ""
        await ctx.reply(f"💗 **{ch.name}**: {ch.hp_current}/{ch.hp_max}{extra}")

    @char_group.command(name="temp")
    async def char_temp(self, ctx, *, arg: str = ""):
        ch = await self._active_or_reply(ctx)
        if not ch: return
        arg = arg.strip()
        if arg:
            try:
                ch.hp_temp = max(0, int(arg))
                await self.manager.update(ctx.author.id, ch)
            except ValueError:
                await ctx.reply("Usage: `!char temp 5`")
                return
        await ctx.reply(f"🛡️ **{ch.name}** temp HP: {ch.hp_temp}")

    @char_group.command(name="slot")
    async def char_slot(self, ctx, level: int, *, arg: str = ""):
        ch = await self._active_or_reply(ctx)
        if not ch: return
        slot = ch.spell_slots.get(str(level))
        if not slot:
            await ctx.reply(f"❌ No level {level} slots.")
            return
        if arg:
            try:
                if arg[0] in "+-":
                    slot["current"] = max(0, min(slot["max"], slot["current"] + int(arg)))
                else:
                    slot["current"] = max(0, min(slot["max"], int(arg)))
                await self.manager.update(ctx.author.id, ch)
            except ValueError:
                await ctx.reply("Usage: `!char slot 1` | `!char slot 1 -1`")
                return
        await ctx.reply(f"🔮 **{ch.name}** L{level}: {slot['current']}/{slot['max']}")

    @char_group.command(name="counter")
    async def char_counter(self, ctx, name: str, *, arg: str = ""):
        ch = await self._active_or_reply(ctx)
        if not ch: return
        key = next((k for k in ch.custom_counters if k.lower() == name.lower()), None)
        if not key:
            await ctx.reply(f"❌ No counter `{name}`.")
            return
        cnt = ch.custom_counters[key]
        if arg:
            try:
                if arg[0] in "+-":
                    cnt["current"] = max(0, min(cnt["max"], cnt["current"] + int(arg)))
                else:
                    cnt["current"] = max(0, min(cnt["max"], int(arg)))
                await self.manager.update(ctx.author.id, ch)
            except ValueError:
                await ctx.reply("Usage: `!char counter Ki` | `!char counter Ki -1`")
                return
        await ctx.reply(f"🌀 **{ch.name}** {key}: {cnt['current']}/{cnt['max']}")

    # ------------------------------------------------------------------
    @char_group.command(name="rebuild")
    async def char_rebuild(self, ctx):
        ch = await self._active_or_reply(ctx)
        if not ch: return
        full_rebuild(ch)
        await self.manager.update(ctx.author.id, ch)
        await self.char_sheet(ctx)

    @char_group.command(name="setclass")
    async def char_setclass(self, ctx, *, raw: str):
        ch = await self._active_or_reply(ctx)
        if not ch: return
        try:
            apply_class(ch, raw)
            apply_ac_default(ch)
            ch.hp_current = min(ch.hp_current or ch.hp_max, ch.hp_max)
            await self.manager.update(ctx.author.id, ch)
        except ValueError as exc:
            await ctx.reply(f"❌ {exc}")
            return
        await ctx.reply(f"✅ Class → **{CLASSES[ch.class_].name_es}**.")

    @char_group.command(name="setspecies")
    async def char_setspecies(self, ctx, *, raw: str):
        ch = await self._active_or_reply(ctx)
        if not ch: return
        try:
            sp_key = resolve_species(raw)
            if sp_key is None:
                raise ValueError(f"Unknown species: {raw}")
            keep_choice = ch.species_choice if ch.species_choice in SPECIES[sp_key].choices else None
            apply_species(ch, sp_key, keep_choice)
            await self.manager.update(ctx.author.id, ch)
        except ValueError as exc:
            await ctx.reply(f"❌ {exc}")
            return
        msg = f"✅ Species → **{SPECIES[ch.species].name_es}**."
        if SPECIES[ch.species].choices and not ch.species_choice:
            msg += f"\n⚠️ This species needs a **{SPECIES[ch.species].choice_label}**. Use `!char specieschoice <key>`."
        await ctx.reply(msg)

    @char_group.command(name="setbackground")
    async def char_setbackground(self, ctx, *, raw: str):
        ch = await self._active_or_reply(ctx)
        if not ch: return
        try:
            apply_background(ch, raw)
            await self.manager.update(ctx.author.id, ch)
        except ValueError as exc:
            await ctx.reply(f"❌ {exc}")
            return
        await ctx.reply(f"✅ Background → **{BACKGROUNDS[ch.background].name_es}**.")

    @char_group.command(name="specieschoice")
    async def char_specieschoice(self, ctx, *, raw: str = ""):
        ch = await self._active_or_reply(ctx)
        if not ch: return
        if not ch.species:
            await ctx.reply("❌ No species set. Use `!char setspecies` first.")
            return
        sp = SPECIES[ch.species]
        if not sp.choices:
            await ctx.reply(f"**{sp.name_es}** has no sub-choices.")
            return
        if not raw:
            current = f"`{ch.species_choice}` ({sp.choices[ch.species_choice].name_es})" if ch.species_choice else "(none)"
            options = ", ".join(f"`{k}` ({v.name_es})" for k, v in sp.choices.items())
            await ctx.reply(f"**{sp.name_es} {sp.choice_label}**: {current}\nOptions: {options}")
            return
        raw = raw.strip().lower()
        if raw not in sp.choices:
            await ctx.reply(f"❌ Invalid. Valid: {', '.join(sp.choices)}")
            return
        try:
            apply_species(ch, ch.species, raw)
            await self.manager.update(ctx.author.id, ch)
        except ValueError as exc:
            await ctx.reply(f"❌ {exc}")
            return
        await ctx.reply(f"✅ {sp.choice_label} → **{sp.choices[raw].name_es}**.")

    @char_group.command(name="levelup")
    async def char_levelup(self, ctx):
        ch = await self._active_or_reply(ctx)
        if not ch: return
        if ch.level >= 20:
            await ctx.reply("Already level 20.")
            return
        set_level(ch, ch.level + 1)
        ch.hit_dice_remaining = ch.hit_dice_total
        await self.manager.update(ctx.author.id, ch)
        await ctx.reply(f"⬆️ **{ch.name}** → level **{ch.level}**! HP max {ch.hp_max}, prof +{ch.prof_bonus}.")
        if ch.class_ and CLASSES[ch.class_].subclass_level == ch.level and not ch.subclass:
            options = subclass_options(ch.class_)
            if options:
                await ctx.reply("🎓 Subclass time! Options:\n" + "\n".join(f"• {o}" for o in options) + "\nUse `!char subclass <name>`.")

    @char_group.command(name="subclass")
    async def char_subclass(self, ctx, *, name: str):
        ch = await self._active_or_reply(ctx)
        if not ch or not ch.class_:
            await ctx.reply("❌ No active character or class.")
            return
        options = subclass_options(ch.class_)
        match = next((o for o in options if o.lower() == name.lower()), None)
        if not match:
            await ctx.reply(f"❌ Options: {', '.join(options) or 'none'}")
            return
        ch.subclass = match
        await self.manager.update(ctx.author.id, ch)
        await ctx.reply(f"✅ Subclass → **{match}**.")

    # ------------------------------------------------------------------
    # !char atk  (attack builder)
    # ------------------------------------------------------------------
    @char_group.group(name="atk", invoke_without_command=True)
    async def char_atk(self, ctx):
        await ctx.reply(
            "**Attack builder**\n"
            "`!char atk add <weapon>` — add a weapon (auto-fills from SRD)\n"
            "`!char atk add <name> --damage 1d8 --type slashing --ability str --magic 1`\n"
            "`!char atk remove <name>`\n"
            "`!char atk list`"
        )

    @char_atk.command(name="add")
    async def char_atk_add(self, ctx, *, args: str = ""):
        from data.weapons import WEAPONS, resolve_weapon
        from parsers.flags import parse_args

        ch = await self._active_or_reply(ctx)
        if not ch: return

        parsed = parse_args(args)
        if not parsed["positional"]:
            await ctx.reply("Usage: `!char atk add <weapon> [--damage ...] [--type ...]`")
            return
        query = " ".join(parsed["positional"])

        base = None
        key = resolve_weapon(query)
        if key:
            base = dict(WEAPONS[key])
        else:
            base = {
                "name": query,
                "category": "martial_melee",
                "damage": "1d6",
                "damage_type": "bludgeoning",
                "properties": [],
                "mastery": None,
            }

        if "damage" in parsed["flags"]: base["damage"] = parsed["flags"]["damage"]
        if "type" in parsed["flags"]: base["damage_type"] = parsed["flags"]["type"]
        if "ability" in parsed["flags"]: base["_forced_ability"] = parsed["flags"]["ability"]
        if "magic" in parsed["flags"]: base["magic_bonus"] = int(parsed["flags"]["magic"])
        if "mastery" in parsed["flags"]: base["mastery"] = parsed["flags"]["mastery"]

        base.pop("_forced_ability", None)

        for a in ch.attacks:
            if a.get("name", "").lower() == base["name"].lower():
                await ctx.reply(f"⚠️ Attack `{base['name']}` already exists. Remove it first.")
                return

        ch.attacks.append(base)
        await self.manager.update(ctx.author.id, ch)
        await ctx.reply(f"✅ Added attack **{base['name']}** — {base['damage']} {base['damage_type']}" + (f" · mastery {base['mastery']}" if base.get("mastery") else ""))

    @char_atk.command(name="remove")
    async def char_atk_remove(self, ctx, *, name: str):
        ch = await self._active_or_reply(ctx)
        if not ch: return
        before = len(ch.attacks)
        ch.attacks = [a for a in ch.attacks if a.get("name", "").lower() != name.lower()]
        if len(ch.attacks) == before:
            await ctx.reply(f"❌ No attack named `{name}`.")
            return
        await self.manager.update(ctx.author.id, ch)
        await ctx.reply(f"🗑️ Removed attack `{name}`.")

    @char_atk.command(name="list")
    async def char_atk_list(self, ctx):
        ch = await self._active_or_reply(ctx)
        if not ch: return
        if not ch.attacks:
            await ctx.reply("No custom attacks. Use `!char atk add <weapon>`.")
            return
        lines = []
        for a in ch.attacks:
            line = f"• **{a.get('name')}** — {a.get('damage')} {a.get('damage_type')}"
            if a.get("mastery"): line += f" · {a['mastery']}"
            if a.get("magic_bonus"): line += f" · +{a['magic_bonus']}"
            lines.append(line)
        await ctx.reply("\n".join(lines))

    # ------------------------------------------------------------------
    # !char spell  (spell builder)
    # ------------------------------------------------------------------
    @char_group.group(name="spell", invoke_without_command=True)
    async def char_spell(self, ctx):
        await ctx.reply(
            "**Spell builder**\n"
            "`!char spell add <name>` — add from SRD\n"
            "`!char spell add <name> --level 2 --damage 4d6 --type fire --save dex` — custom\n"
            "`!char spell remove <name>` · `!char spell list`"
        )

    @char_spell.command(name="add")
    async def char_spell_add(self, ctx, *, args: str = ""):
        from data.spells_srd import SPELLS, resolve_spell
        from parsers.flags import parse_args

        ch = await self._active_or_reply(ctx)
        if not ch: return

        parsed = parse_args(args)
        if not parsed["positional"]:
            await ctx.reply("Usage: `!char spell add <name> [--level N] [--damage 1d8] ...`")
            return
        query = " ".join(parsed["positional"])

        key = resolve_spell(query)
        if key:
            spell = dict(SPELLS[key])
            spell["key"] = key
        else:
            spell = {
                "name": query,
                "key": query.lower().replace(" ", "_"),
                "level": int(parsed["flags"].get("level", 1)),
                "school": parsed["flags"].get("school", "Evocation"),
                "cast_time": parsed["flags"].get("cast", "action"),
                "range": parsed["flags"].get("range", "60 ft"),
                "components": parsed["flags"].get("components", "V,S"),
                "duration": parsed["flags"].get("duration", "Instant"),
                "concentration": bool(parsed["flags"].get("concentration")),
                "attack_type": None,
                "save_ability": None,
                "damage": None,
                "damage_type": parsed["flags"].get("type"),
                "damage_per_upcast": parsed["flags"].get("upcast"),
                "heal": None,
                "heal_per_upcast": None,
                "condition": parsed["flags"].get("condition"),
                "description": parsed["flags"].get("desc", ""),
            }
            if "damage" in parsed["flags"]: spell["damage"] = parsed["flags"]["damage"]
            if "heal" in parsed["flags"]: spell["heal"] = parsed["flags"]["heal"]
            if "save" in parsed["flags"]:
                spell["attack_type"] = "save"
                spell["save_ability"] = parsed["flags"]["save"]
            elif "attack" in parsed["flags"]:
                spell["attack_type"] = "attack"
            elif spell["damage"]:
                spell["attack_type"] = "auto"

        for existing in ch.spells:
            if existing.get("name", "").lower() == spell["name"].lower():
                await ctx.reply(f"⚠️ Spell `{spell['name']}` already known.")
                return

        ch.spells.append(spell)
        await self.manager.update(ctx.author.id, ch)
        lvl = spell["level"]
        lvl_txt = "cantrip" if lvl == 0 else f"L{lvl}"
        await ctx.reply(f"✅ Learned **{spell['name']}** ({lvl_txt} {spell['school']}).")

    @char_spell.command(name="remove")
    async def char_spell_remove(self, ctx, *, name: str):
        ch = await self._active_or_reply(ctx)
        if not ch: return
        before = len(ch.spells)
        ch.spells = [s for s in ch.spells if s.get("name", "").lower() != name.lower()]
        if len(ch.spells) == before:
            await ctx.reply(f"❌ No spell named `{name}`.")
            return
        await self.manager.update(ctx.author.id, ch)
        await ctx.reply(f"🗑️ Removed spell `{name}`.")

    @char_spell.command(name="list")
    async def char_spell_list(self, ctx):
        ch = await self._active_or_reply(ctx)
        if not ch: return
        if not ch.spells:
            await ctx.reply("No spells. Use `!char spell add <name>`.")
            return
        by_level: dict[int, list[str]] = {}
        for s in ch.spells:
            by_level.setdefault(s.get("level", 0), []).append(s.get("name", "?"))
        lines = []
        for lvl in sorted(by_level):
            label = "Cantrips" if lvl == 0 else f"Level {lvl}"
            lines.append(f"**{label}**: " + ", ".join(by_level[lvl]))
        await ctx.reply("\n".join(lines))

    # ------------------------------------------------------------------
    @app_commands.command(name="sheet", description="Show your active character.")
    async def sheet_slash(self, interaction: discord.Interaction):
        embed = await self._show_sheet(interaction.user.id, None)
        if embed is None:
            lang = await self.bot.get_user_lang(interaction.user.id)
            await interaction.response.send_message(t(lang, "no_active_char"), ephemeral=True)
            return
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="list", description="List your characters.")
    async def list_slash(self, interaction: discord.Interaction):
        entries = await self.manager.list_all(interaction.user.id)
        if not entries:
            await interaction.response.send_message("No characters yet.", ephemeral=True)
            return
        lines = []
        for ch, active in entries:
            cls = CLASSES.get(ch.class_)
            cls_name = cls.name_es if cls else "?"
            sp = SPECIES.get(ch.species)
            sp_disp = sp.name_es if sp else "?"
            if sp and ch.species_choice and ch.species_choice in sp.choices:
                sp_disp += f" ({sp.choices[ch.species_choice].name_es})"
            lines.append(f"{'★' if active else ' '} `{ch.character_id}` — **{ch.name}** ({cls_name} {ch.level} · {sp_disp})")
        embed = discord.Embed(title="Your Characters", description="\n".join(lines), color=0x5865F2)
        embed.set_footer(text="★ = active")
        await interaction.response.send_message(embed=embed)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Characters(bot))