"""utils/safe_eval.py — Sandboxed arithmetic evaluator using Python's AST."""
from __future__ import annotations

import ast
import operator
from typing import Any

_BIN_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_UNARY_OPS = {
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


class SafeEvalError(ValueError):
    pass


def safe_eval(expr: str, variables: dict[str, Any] | None = None) -> float:
    variables = variables or {}
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError as exc:
        raise SafeEvalError(f"Invalid expression: {expr!r}") from exc
    return _eval(tree.body, variables)


def _eval(node, variables: dict[str, Any]):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.Name):
        if node.id not in variables:
            raise SafeEvalError(f"Unknown variable: {node.id}")
        return variables[node.id]
    if isinstance(node, ast.BinOp):
        op = _BIN_OPS.get(type(node.op))
        if op is None:
            raise SafeEvalError(f"Unsupported operator: {type(node.op).__name__}")
        return op(_eval(node.left, variables), _eval(node.right, variables))
    if isinstance(node, ast.UnaryOp):
        op = _UNARY_OPS.get(type(node.op))
        if op is None:
            raise SafeEvalError(f"Unsupported unary operator: {type(node.op).__name__}")
        return op(_eval(node.operand, variables))
    raise SafeEvalError(f"Unsupported expression node: {type(node).__name__}")