"""The word `dock:`: a walkway on piles along a cliff's foot, with slips.

`dock: 3 wide, 46 long, 6 from left, spruce, railed, lantern posts every
12, 4 slips 3 wide, 9 long` lays a walkway of spruce planks 3 wide along
the foot of the cliff (`ground: cliff ..., water 3 deep in front`), on
the water against the face, 46 long from 6 from the site's left; at its
right end, 4 slips of water each 3 wide between finger piers 2 wide (one
more finger than slips, the last at the walkway's end), 9 long out from
the walkway (`fingers 1 wide` for narrower ones). The deck is a block
over the water; piles of the wood's logs stand under it on the bed, every
3 along the walkway's outer row and down each finger's two sides, one at
each tip. Each finger's tip has a mooring post 2 high at both corners, a
lantern on one of them (left and right in turn), and a post a block high
on both sides halfway along. `railed` runs a fence of the wood along the
walkway's water edge from its second block to 2 short of the first
finger; `lantern posts every 12` stands a lantern post on that edge at
the walkway's start, every 12 along and at the rail's end (none within 2
of it).
"""
import re
from dataclasses import dataclass, field

from ..palette import PALETTE
from .reading import _block, _err, _phrases

DOCK = 'dock: 3 wide, 46 long, 6 from left, spruce, railed, lantern posts every 12, 4 slips 3 wide, 9 long'
PILE_EVERY = 3            # blocks between piles
FINGER = 2                # a finger pier's width, unless the line says
POST_ROWS = 2             # a lantern post's or mooring post's rows


@dataclass
class Dock:
    """A walkway `wide` x `long` from `x` along a cliff's foot, and its slips."""
    wide: int
    long: int
    x: int
    block: str = ''       # '' : the theme's patio block
    railed: bool = False
    posts: int = 0        # a lantern post every so many blocks on the rail; 0 none
    slips: int = 0
    slip_wide: int = 0
    slip_long: int = 0
    finger: int = FINGER
    y: int = 0            # the deck's row, set when built
    deck: list = field(default_factory=list)      # (x, z) of each deck block, set when built
    fingers: list = field(default_factory=list)   # (x0, x1) of each finger, set when built
    water: list = field(default_factory=list)     # (x0, x1) of each slip, set when built
    piles: list = field(default_factory=list)     # (x, z) of each pile, set when built
    rail: list = field(default_factory=list)      # (x, z) of each fence block of the rail, set when built
    lanterns: list = field(default_factory=list)  # (x, z) of each lantern post and lit mooring post, set when built


def read_dock(src, n, value):
    """'3 wide, 46 long, 6 from left, spruce, railed, lantern posts every 12, 4 slips 3 wide, 9 long' -> a Dock."""
    d, slips = Dock(0, 0, -1), False
    for p in _phrases(value):
        if m := re.fullmatch(r'(\d+) slips?(?: (\d+)(?: blocks?)? wide)?', p):
            d.slips, slips = int(m[1]), True
            d.slip_wide = int(m[2]) if m[2] else d.slip_wide
        elif m := re.fullmatch(r'(?:fingers?|finger piers?) (\d+)(?: blocks?)? wide', p):
            d.finger = int(m[1])
        elif m := re.fullmatch(r'(\d+)(?: blocks?)? (wide|long)', p):
            k = int(m[1])
            if slips:
                d.slip_wide, d.slip_long = (k, d.slip_long) if m[2] == 'wide' else (d.slip_wide, k)
            else:
                d.wide, d.long = (k, d.long) if m[2] == 'wide' else (d.wide, k)
        elif m := re.fullmatch(r'(\d+)(?: blocks?)? from (?:the )?left', p):
            d.x = int(m[1])
        elif p in ('railed', 'with a rail', 'a rail', 'fenced'):
            d.railed = True
        elif m := re.fullmatch(r'lantern posts? every (\d+)', p):
            d.posts = int(m[1])
        else:
            d.block = _block(src, n, p)
    if not d.wide or not d.long or d.x < 0:
        _err(src, n, f"say how wide and long the walkway is and where it starts, like '{DOCK}'")
    if d.slips and (not d.slip_wide or not d.slip_long):
        _err(src, n, f"say how wide and long each slip is after how many, like '4 slips 3 wide, 9 long'")
    span = d.slips * (d.slip_wide + d.finger) + d.finger
    if d.slips and span > d.long:
        _err(src, n, f"{d.slips} slips and their fingers take {span} blocks: make the walkway that long or more")
    if d.posts and not d.railed:
        _err(src, n, "the lantern posts stand on the rail: add 'railed'")
    return d


def build_dock(src, n, w, site, d, block, level):
    """The walkway, the fingers, the piles under them, the posts and the rail."""
    g = site.ground
    if not g or not g.water or g.river:
        _err(src, n, "a dock stands on water at a cliff's foot: say so on the ground line, like "
                     "'ground: cliff 7 high, 16 back from the front, water 3 deep in front'")
    if d.wide >= g.back:
        _err(src, n, f"the walkway is wider than the water in front of the cliff ({g.back}): make it narrower")
    x0, x1 = d.x, d.x + d.long - 1
    if x1 >= site.width:
        _err(src, n, f"the dock runs off the site at x = {site.width}: make it shorter or start it further left")
    out = g.back - d.wide                               # the walkway's outer row
    tip = out - d.slip_long
    if d.slips and tip < 0:
        _err(src, n, f"the slips run off the site's front: make them {out} long or less")
    d.y = y = level(site, x0, out)                      # a block over the water's top row
    bed = y - g.water                                   # the lowest pile block, on the bed
    wood = block.removesuffix('_planks')
    log, fence = wood + '_log', wood + '_fence'
    log, fence = (log if log in PALETTE else 'oak_log'), (fence if fence in PALETTE else 'oak_fence')
    d.deck = [(x, z) for x in range(x0, x1 + 1) for z in range(out, g.back)]
    pitch = d.slip_wide + d.finger
    first = x1 - (d.slips * pitch + d.finger) + 1
    d.fingers = [(first + i * pitch, first + i * pitch + d.finger - 1) for i in range(d.slips + 1)] if d.slips else []
    d.water = [(a + d.finger, a + d.finger + d.slip_wide - 1) for a, _ in d.fingers[:-1]]
    d.deck += [(x, z) for a, b in d.fingers for x in range(a, b + 1) for z in range(tip, out)]
    for x, z in d.deck:
        w.put(x, y, z, block)

    def pile(x, z):
        w.fill(x, bed, z, x, y - 1, z, log)
        d.piles.append((x, z))
    for x in range(x0, x1 + 1, PILE_EVERY):
        pile(x, out)
    for a, b in d.fingers:
        for z in list(range(out - 1, tip, -PILE_EVERY)) + [tip]:
            pile(a, z)
            if b != a:
                pile(b, z)
    mid = out - d.slip_long // 2 - 1
    for i, (a, b) in enumerate(d.fingers):              # mooring posts at the tip, a lantern on one
        for x in {a, b}:
            w.fill(x, y + 1, tip, x, y + POST_ROWS, tip, fence)
            w.put(x, y + 1, mid, fence)
        lit = b if i % 2 else a
        w.put(lit, y + POST_ROWS + 1, tip, 'lantern')
        d.lanterns.append((lit, tip))
    if d.railed:                                        # along the water edge, short of the first finger
        end = (d.fingers[0][0] - 2) if d.fingers else x1 - 1
        d.rail = [(x, out) for x in range(x0 + 1, end + 1)]
        for x, z in d.rail:
            w.put(x, y + 1, z, fence)
        if d.posts:
            xs = [x for x in range(x0, end + 1, d.posts) if end - x > 2] + [end]   # none within 2 of the end's
            for x in xs:
                w.fill(x, y + 1, out, x, y + POST_ROWS, out, fence)
                w.put(x, y + POST_ROWS + 1, out, 'lantern')
                d.lanterns.append((x, out))
