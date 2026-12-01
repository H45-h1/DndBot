# Avrae Clone — Phase 1

Standalone D&D 5e Discord bot. Phase 1 ships the project skeleton, SQLite
schema, CLI flag parser, sandboxed expression evaluator, and a **fully
self-contained dice engine** wired into `!roll` and `/roll`.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # then paste your DISCORD_TOKEN
python bot.pyc