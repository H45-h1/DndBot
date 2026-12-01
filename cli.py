"""cli.py — Local test harness for the dice engine.

Usage:
    python cli.py 1d20+5
    python cli.py 4d6kh3
    python cli.py 1d20 adv
    python cli.py 1d20 dis -b 3
"""
from __future__ import annotations

import sys

from dice_engine import Advantage, DiceEngine


def main() -> None:
    args = sys.argv[1:]
    adv = Advantage.NONE
    bonus: str | None = None

    # Peel adv / dis / -b off the front.
    cleaned: list[str] = []
    i = 0
    while i < len(args):
        a = args[i]
        if a.lower() in ("adv", "advantage"):
            adv = Advantage.ADV
        elif a.lower() in ("dis", "disadvantage"):
            adv = Advantage.DIS
        elif a == "-b" and i + 1 < len(args):
            bonus = args[i + 1]
            i += 1
        else:
            cleaned.append(a)
        i += 1

    expression = " ".join(cleaned) if cleaned else "1d20"
    if bonus is not None:
        expression = f"({expression}) + ({bonus})"

    engine = DiceEngine()
    result = engine.roll(expression, advantage=adv)

    print(f"Expression : {result.expression}")
    if result.advantage is not Advantage.NONE:
        print(f"Advantage  : {result.advantage.name}")
    breakdown = result.format_breakdown()
    if breakdown:
        print("Dice       :")
        for line in breakdown.splitlines():
            print("  " + line.replace("**", "").replace("~~", ""))
    print(f"Total      : {result.total}")
    if result.crit == 1:
        print("Result     : 🎯 CRITICAL (nat 20)")
    elif result.crit == -1:
        print("Result     : 💀 CRITICAL MISS (nat 1)")


if __name__ == "__main__":
    main()