"""dice_engine.py — Standalone D&D 5e dice parser and roller."""
from __future__ import annotations
import random
import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

class Advantage(Enum):
    NONE = 0
    ADV = 1
    DIS = -1

@dataclass(eq=False)
class Die:
    size: int
    values: list[int]
    dropped: bool = False
    exploded: bool = False
    @property
    def value(self) -> int:
        return self.values[-1]

@dataclass
class DiceGroup:
    num: int
    size: int
    dice: list[Die] = field(default_factory=list)
    kh: Optional[int] = None
    kl: Optional[int] = None
    dh: Optional[int] = None
    dl: Optional[int] = None
    ro: Optional[int] = None
    rr: Optional[int] = None
    explode: int = 0
    
    @property
    def kept(self) -> list[Die]:
        return [d for d in self.dice if not d.dropped]
        
    @property
    def total(self) -> int:
        return sum(d.value for d in self.kept)

@dataclass
class RollResult:
    expression: str
    total: int
    groups: list[DiceGroup]
    advantage: Advantage = Advantage.NONE
    crit: int = 0
    
    def format_breakdown(self) -> str:
        if not self.groups: return ""
        lines: list[str] = []
        for group in self.groups:
            pieces: list[str] = []
            for d in group.dice:
                text = "→".join(str(v) for v in d.values) if len(d.values) > 1 else str(d.value)
                pieces.append(f"~~{text}~~" if d.dropped else f"**{text}**")
            notation = f"{group.num}d{group.size}"
            if group.kh is not None: notation += f"kh{group.kh}"
            if group.kl is not None: notation += f"kl{group.kl}"
            if group.dh is not None: notation += f"dh{group.dh}"
            if group.dl is not None: notation += f"dl{group.dl}"
            if group.ro is not None: notation += f"ro{group.ro}"
            if group.rr is not None: notation += f"rr{group.rr}"
            if group.explode == 1: notation += "!"
            if group.explode == 2: notation += "!!"
            lines.append(f"`{notation}` → [{', '.join(pieces)}]")
        return "\n".join(lines)

# --- Utilidades de Dados (Movidas de automation_engine) ---
_DICE_RE = re.compile(r"(\d+)d(\d+)([\+\-]\d+)?$")

def parse_dice(dice_str: str) -> tuple[int, int, int]:
    m = _DICE_RE.match(dice_str.strip())
    if not m: return (0, 0, 0)
    return (int(m.group(1)), int(m.group(2)), int(m.group(3) or 0))

def double_dice(dice_str: str) -> str:
    """Duplica TODOS los dados de la expresión (ej. '2d6 + 1d4' -> '4d6 + 2d4')."""
    return re.sub(r'(\d+)d(\d+)', lambda m: f"{int(m.group(1))*2}d{m.group(2)}", dice_str)

# --- Tokenizer ---
@dataclass
class Token:
    type: str
    value: object

_MOD_PREFIXES = ("kh", "kl", "dh", "dl", "ro", "rr")

def tokenize(expr: str) -> list[Token]:
    tokens: list[Token] = []
    i, n = 0, len(expr)
    while i < n:
        c = expr[i]
        if c.isspace():
            i += 1
            continue
        if c in "+-*/()":
            tokens.append(Token("OP", c))
            i += 1
            continue
        if c.isdigit() or c in "dD":
            start = i
            while i < n and expr[i].isdigit(): i += 1
            num_str = expr[start:i]
            if i < n and expr[i] in "dD":
                i += 1
                size_start = i
                while i < n and expr[i].isdigit(): i += 1
                size_str = expr[size_start:i]
                if not size_str: raise ValueError(f"Invalid dice notation near {i}")
                mods: list[tuple[str, int]] = []
                while i < n:
                    two = expr[i:i + 2].lower()
                    if two in _MOD_PREFIXES:
                        i += 2
                        arg_start = i
                        while i < n and expr[i].isdigit(): i += 1
                        arg = int(expr[arg_start:i]) if i > arg_start else 1
                        mods.append((two, arg))
                    elif expr[i] == "!":
                        i += 1
                        if i < n and expr[i] == "!": i += 1; mods.append(("!!", 0))
                        else: mods.append(("!", 0))
                    else: break
                count = int(num_str) if num_str else 1
                size = int(size_str)
                if not 1 <= count <= 100: raise ValueError(f"Dice count out of range: {count}")
                if not 1 <= size <= 1000: raise ValueError(f"Die size out of range: {size}")
                tokens.append(Token("DICE", (count, size, mods)))
            else:
                if not num_str: raise ValueError(f"Unexpected character: {c!r}")
                tokens.append(Token("NUMBER", int(num_str)))
            continue
        raise ValueError(f"Unexpected character: {c!r}")
    return tokens

# --- Parser ---
class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0
    def peek(self) -> Optional[Token]: return self.tokens[self.pos] if self.pos < len(self.tokens) else None
    def advance(self) -> Token:
        t = self.peek()
        if t is None: raise ValueError("Unexpected end of expression")
        self.pos += 1
        return t
    def parse(self):
        if not self.tokens: raise ValueError("Empty expression")
        node = self.parse_expr()
        if self.pos != len(self.tokens): raise ValueError(f"Unexpected token: {self.tokens[self.pos]}")
        return node
    def parse_expr(self):
        node = self.parse_term()
        while True:
            t = self.peek()
            if t and t.type == "OP" and t.value in "+-":
                self.advance(); node = ("binop", t.value, node, self.parse_term())
            else: return node
    def parse_term(self):
        node = self.parse_factor()
        while True:
            t = self.peek()
            if t and t.type == "OP" and t.value in "*/":
                self.advance(); node = ("binop", t.value, node, self.parse_factor())
            else: return node
    def parse_factor(self):
        t = self.peek()
        if t is None: raise ValueError("Unexpected end of expression")
        if t.type == "OP" and t.value == "+":  # <-- Arreglo unario +
            self.advance()
            return self.parse_factor()
        if t.type == "OP" and t.value == "(":
            self.advance(); node = self.parse_expr()
            if self.peek() is None or self.peek().value != ")": raise ValueError("Missing closing parenthesis")
            self.advance(); return node
        if t.type == "OP" and t.value == "-":
            self.advance(); return ("neg", self.parse_factor())
        if t.type == "NUMBER":
            self.advance(); return ("num", t.value)
        if t.type == "DICE":
            self.advance(); return ("dice", t.value)
        raise ValueError(f"Unexpected token: {t}")

# --- Evaluator ---
def _roll_group(num: int, size: int, mods: list[tuple[str, int]], rng: random.Random) -> DiceGroup:
    dice = [Die(size=size, values=[rng.randint(1, size)]) for _ in range(num)]
    kh = kl = dh = dl = ro = rr = None
    explode = 0
    for mod_type, arg in mods:
        if mod_type == "kh": kh = arg
        elif mod_type == "kl": kl = arg
        elif mod_type == "dh": dh = arg
        elif mod_type == "dl": dl = arg
        elif mod_type == "ro": ro = arg
        elif mod_type == "rr": rr = arg
        elif mod_type == "!": explode = 1
        elif mod_type == "!!": explode = 2
    if ro is not None:
        for d in dice:
            if d.value <= ro: d.values.append(rng.randint(1, size))
    if rr is not None:
        for d in dice:
            guard = 0
            while d.value <= rr and guard < 100:
                d.values.append(rng.randint(1, size)); guard += 1
    if explode == 1:
        expanded: list[Die] = []
        for d in dice:
            expanded.append(d); guard = 0; last = d
            while last.value == size and guard < 100:
                last = Die(size=size, values=[rng.randint(1, size)], exploded=True)
                expanded.append(last); guard += 1
        dice = expanded
    elif explode == 2:
        for d in dice:
            if d.value == size:
                total = d.value; guard = 0
                while guard < 100:
                    extra = rng.randint(1, size); total += extra
                    if extra != size: break
                    guard += 1
                d.values.append(total); d.exploded = True
    if kh is not None:
        idx = sorted(range(len(dice)), key=lambda i: dice[i].value, reverse=True)
        keep = set(idx[:kh])
        for i, d in enumerate(dice):
            if i not in keep: d.dropped = True
    if kl is not None:
        idx = sorted(range(len(dice)), key=lambda i: dice[i].value)
        keep = set(idx[:kl])
        for i, d in enumerate(dice):
            if i not in keep: d.dropped = True
    if dh is not None:
        idx = sorted(range(len(dice)), key=lambda i: dice[i].value, reverse=True)
        for i in idx[:dh]: dice[i].dropped = True
    if dl is not None:
        idx = sorted(range(len(dice)), key=lambda i: dice[i].value)
        for i in idx[:dl]: dice[i].dropped = True
    return DiceGroup(num=num, size=size, dice=dice, kh=kh, kl=kl, dh=dh, dl=dl, ro=ro, rr=rr, explode=explode)

def _evaluate(node, rng: random.Random):
    kind = node[0]
    if kind == "num": return node[1], []
    if kind == "neg":
        val, groups = _evaluate(node[1], rng)
        return -val, groups
    if kind == "dice":
        num, size, mods = node[1]
        group = _roll_group(num, size, mods, rng)
        return group.total, [group]
    if kind == "binop":
        lv, lg = _evaluate(node[2], rng)
        rv, rg = _evaluate(node[3], rng)
        op = node[1]
        if op == "+": return lv + rv, lg + rg
        if op == "-": return lv - rv, lg + rg
        if op == "*": return lv * rv, lg + rg
        if op == "/":
            if rv == 0: raise ValueError("Division by zero")
            return lv // rv, lg + rg
    raise ValueError(f"Unknown AST node: {node}")

_D20_RE = re.compile(r"\b(\d*)d20\b", re.IGNORECASE)

def _apply_advantage(expr: str, advantage: Advantage) -> str:
    if advantage == Advantage.NONE: return expr
    m = _D20_RE.search(expr)
    if not m: return expr
    count = m.group(1)
    if count not in ("", "1"): return expr
    repl = "2d20kh1" if advantage == Advantage.ADV else "2d20kl1"
    return expr[:m.start()] + repl + expr[m.end():]

class DiceEngine:
    def __init__(self, rng: Optional[random.Random] = None):
        self.rng = rng or random.Random()
    def roll(self, expression: str, advantage: Advantage = Advantage.NONE) -> RollResult:
        expression = expression.strip()
        if not expression: raise ValueError("Empty dice expression")
        prepared = _apply_advantage(expression, advantage)
        tokens = tokenize(prepared)
        if len(tokens) > 200: raise ValueError("Expression too complex")
        ast = Parser(tokens).parse()
        total, groups = _evaluate(ast, self.rng)
        crit = 0
        for group in groups:
            if group.size == 20:
                for d in group.kept:
                    if d.value == 20: crit = 1
                    elif d.value == 1: crit = -1
                break
        return RollResult(expression=expression, total=total, groups=groups, advantage=advantage, crit=crit)