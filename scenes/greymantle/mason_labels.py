"""Labels for the greymantle Mason module scenes (*_mason.py).

A label quotes its line of the .mason file word for word; a long line
(the tavern's walls line is 150 letters) would make the label column,
and so the picture, very wide. `wrap` breaks a long label at its commas
into a few labels under one another, all at the same point, so a render
stays near 1800 to 2600 px wide and readable on a phone.
"""
from blockrender import L

LONGEST = 52            # ESTIMATE (view only): letters in one label before it wraps


def wrap(labs, longest=LONGEST):
    """Each label longer than `longest` as several at its point: the line in
    pieces broken after a comma, then what Mason worked out (the part in
    brackets), each piece no longer than `longest` where the commas allow."""
    out = []
    for lb in labs:
        said, gap, fact = lb.text.partition('  (')
        pieces, cur = [], ''
        for part in said.split(', '):
            nxt = f'{cur}, {part}' if cur else part
            if cur and len(nxt) > longest:
                pieces.append(cur + ',')
                cur = part
            else:
                cur = nxt
        pieces.append(cur)
        if gap:
            fact = fact[:-1]
            if len(pieces[-1]) + len(fact) + 4 <= longest:
                pieces[-1] += f'  ({fact})'
            else:
                pieces.append(fact[:1].upper() + fact[1:])
        out += [L(p, lb.at, side=lb.side) for p in pieces]
    return out


def canvas(labs):
    """The image's long side: room for both label columns and the house between."""
    widest = [max([len(lb.text) for lb in labs if lb.side == s] or [0]) for s in ('left', 'right')]
    return max(1800, 18 * sum(widest))
