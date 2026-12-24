"""Numbers in Mason: integer arithmetic on named dimensions, ranges and lists.

    7                       a number
    HUT_X0 + HUT_WIDTH - 1  dimensions (UPPER_CASE names) with + - * /
    -1                      negative numbers
    2..10                   an inclusive range
    4 and 6 and 8           a list (of numbers or ranges)

`*` and `/` bind tighter than `+` and `-`; there are no brackets. `/`
divides and rounds down (7 / 2 is 3, -7 / 2 is -4). Everything is a whole number, so the result never
depends on floating point.
"""
import re

from .syntax import MasonError, suggest

_TOKEN = re.compile(r'\s*(\d+|[A-Za-z_][A-Za-z0-9_]*|\.\.|//|[+\-*/])')
NAME = re.compile(r'^[A-Z][A-Z0-9_]*$')


def tokens(text):
    out, pos = [], 0
    text = text.strip()
    while pos < len(text):
        m = _TOKEN.match(text, pos)
        if not m:
            raise ValueError(f'cannot read "{text[pos:].strip()}" in "{text}"')
        if m.group(1) == '//':
            raise ValueError(f'"//" in "{text}": write "/" to divide (it rounds down), '
                             f'e.g. "HUT_DEPTH / 2"')
        out.append(m.group(1))
        pos = m.end()
    return out


class Expr:
    """Evaluate a token list against the dimensions."""

    def __init__(self, toks, dims, where=None):
        self.t, self.i, self.dims, self.where = toks, 0, dims, where

    def err(self, msg):
        if self.where is not None:
            return self.where.error(msg)
        return MasonError(msg)

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def take(self):
        tok = self.peek()
        self.i += 1
        return tok

    def atom(self):
        tok = self.take()
        if tok is None:
            raise self.err('a number is missing')
        if tok == '-':
            return -self.atom()
        if tok == '+':
            return self.atom()
        if tok.isdigit():
            return int(tok)
        if NAME.match(tok):
            if tok not in self.dims:
                e = self.err(f'unknown dimension {tok}{suggest(tok, self.dims)}; '
                             f'add it under dimensions:')
                e.needs = (tok,)                # quiet when that dimension's line failed
                raise e
            return self.dims[tok]
        raise self.err(f'expected a number or a DIMENSION, found "{tok}"')

    def term(self):
        v = self.atom()
        while self.peek() in ('*', '/'):
            op = self.take()
            r = self.atom()
            if op == '*':
                v = v * r
            else:
                if r == 0:
                    raise self.err('division by zero')
                v = v // r
        return v

    def expr(self):
        v = self.term()
        while self.peek() in ('+', '-'):
            op = self.take()
            r = self.term()
            v = v + r if op == '+' else v - r
        return v


def _toks(text, where):
    try:
        return tokens(text)
    except ValueError as e:
        raise (where.error(str(e)) if where is not None else MasonError(str(e))) from None


def number(text, dims, where=None):
    """One whole number."""
    e = Expr(_toks(text, where), dims, where)
    v = e.expr()
    if e.peek() is not None:
        raise e.err(f'"{text}" is not one number (left over: {" ".join(e.t[e.i:])})')
    return v


def items(text, dims, where=None):
    """'2..4 and 9' -> [(2, 4), (9, 9)]: inclusive ranges, in the order written."""
    e = Expr(_toks(text, where), dims, where)
    out = []
    while True:
        lo = e.expr()
        hi = lo
        if e.peek() == '..':
            e.take()
            hi = e.expr()
        out.append((lo, hi))
        if e.peek() is None:
            return out
        if e.peek() != 'and':
            raise e.err(f'expected "and", "..", or the end in "{text}", found "{e.peek()}"')
        e.take()


def span(text, dims, where=None):
    """Exactly one range (or one number) -> (lo, hi), lo <= hi."""
    its = items(text, dims, where)
    if len(its) != 1:
        raise (where.error if where is not None else MasonError)(
            f'"{text}": expected one range like 2..10, not a list')
    lo, hi = its[0]
    return (lo, hi) if lo <= hi else (hi, lo)


def values(text, dims, where=None):
    """Every whole number the items name, in order: '2..4 and 9' -> [2, 3, 4, 9]."""
    out = []
    for lo, hi in items(text, dims, where):
        step = 1 if hi >= lo else -1
        out.extend(range(lo, hi + step, step))
    return out
