# 🐉 DnDBot — Standalone D&D 5e Discord Bot

A fully standalone clone of Avrae for Dungeons & Dragons 5th Edition (2014 and 2024 rules), written in Python using `discord.py 2.x` and `aiosqlite`. **Does not require D&D Beyond** or any external character-sheet API — all data lives in your local SQLite database and SRD-derived JSON files.

## ✨ Features

- **Dice Engine:** Custom AST parser supporting `XdY`, keep/drop (`kh/kl`), reroll (`ro/rr`), exploding dice, advantage/disadvantage, and critical hit detection.
- **Character Sheets:** Full 2024 PHB character creation (Wizard, point-buy, standard array, or rolled stats), skill/save tracking, spell slots, and custom counters.
- **Combat Tracker:** Initiative tracker with interactive UI buttons, HP/damage tracking, resistances, vulnerabilities, and condition durations.
- **Spellcasting:** Cast spells from the local SRD, with upcasting, spell attacks, saving throws, and concentration tracking.
- **Compendium:** Look up monsters, spells, items, and conditions from a local SRD dataset (~300 monsters, ~300 spells). Paginated search with fuzzy matching.
- **Macros:** `!alias`, `!servalias`, `!snippet`, `!servsnippet`, `!cvar`, `!servervar`, `!multiline`.
- **Bilingual:** Spanish and English UI (`!lang es` / `!lang en`).
- **Quality of Life:** Character descriptions, portraits, transfers, and random character/name generators.

## 📋 Requirements

- Python 3.11+
- A Discord bot token ([create one here](https://discord.com/developers/applications))
- `git` (to clone the repository)

## 🚀 Installation

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/DnDBot.git
cd DnDBot