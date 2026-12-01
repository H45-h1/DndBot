"""parsers/flags.py — CLI-style flag parser shared across commands.

Usage:
    parsed = parse_args('1d20+5 adv -b 3 -t "Goblin 1"')
    parsed['positional']  # ['1d20+5']
    parsed['adv']         # True
    parsed['flags']       # {'b': '3', 't': 'Goblin 1'}
    parsed['target']      # 'Goblin 1'
"""
from __future__ import annotations

import shlex
from typing import Any

# Flags known to consume the following token as their value.
VALUE_FLAGS = {
    "b", "d", "t", "rr", "l", "dc", "ac", "hp", "name", "type",
    "n", "a", "s", "i", "e", "r", "c",
}


def parse_args(arg_string: str) -> dict[str, Any]:
    result: dict[str, Any] = {
        "positional": [],
        "adv": False,
        "dis": False,
        "flags": {},
        "target": None,
    }
    if not arg_string:
        return result

    try:
        tokens = shlex.split(arg_string)
    except ValueError:
        tokens = arg_string.split()

    i = 0
    while i < len(tokens):
        t = tokens[i]
        lower = t.lower()
        if lower in ("adv", "advantage"):
            result["adv"] = True
        elif lower in ("dis", "disadvantage"):
            result["dis"] = True
        elif t.startswith("--") and len(t) > 2:
            flag = t[2:]
            if i + 1 < len(tokens):
                result["flags"][flag] = tokens[i + 1]
                i += 1
            else:
                result["flags"][flag] = True
        elif t.startswith("-") and len(t) > 1 and t[1].isalpha():
            flag = t[1:]
            if flag in VALUE_FLAGS and i + 1 < len(tokens):
                result["flags"][flag] = tokens[i + 1]
                i += 1
            else:
                result["flags"][flag] = True
        else:
            result["positional"].append(t)
        i += 1

    if "t" in result["flags"]:
        result["target"] = result["flags"]["t"]
    return result