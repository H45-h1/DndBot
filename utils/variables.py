"""utils/variables.py — Safe `{var}` substitution on top of safe_eval."""
from __future__ import annotations

import re
from typing import Any

from utils.safe_eval import safe_eval

_VAR_RE = re.compile(r"\{([a-zA-Z_][a-zA-Z0-9_]*)\}")


def resolve_braces(expr: str, variables: dict[str, Any]) -> str:
    """Replace `{name}` with its value from `variables`."""

    def repl(match: re.Match[str]) -> str:
        name = match.group(1)
        if name not in variables:
            raise ValueError(f"Unknown variable: {{{name}}}")
        return str(variables[name])

    return _VAR_RE.sub(repl, expr)


def evaluate_formula(expr: str, variables: dict[str, Any]) -> float:
    """Substitute `{vars}` then evaluate arithmetic via safe_eval."""
    expanded = resolve_braces(expr, variables)
    return safe_eval(expanded, variables)