"""Mason: compile a small plain-text build file into a blockrender World.

A Mason file is a list of lines, one fact per line: a word, a colon, then
what it says. Language reference: docs/tools/mason.md.

    site: 1x1 chunks
    box: 7 x 5, walls 4 high, stone bricks

Coordinates follow the repo: x left to right, y up, z into the build. The
site's ground is the block layer y = -1, so a box's floor is level with the
ground and its walls start at y = 0.
"""
import difflib
import os
import re
from dataclasses import dataclass

from ..palette import PALETTE
from ..world import World

CHUNK = 16                # blocks along one side of a Minecraft chunk
GROUND = 'grass_block'    # the site's ground


class MasonError(Exception):
    """A mistake in a Mason file, with the file name and line number."""


@dataclass
class Site:
    chunks_x: int
    chunks_z: int

    @property
    def width(self):
        return self.chunks_x * CHUNK

    @property
    def depth(self):
        return self.chunks_z * CHUNK


@dataclass
class Box:
    width: int            # along x
    depth: int            # along z
    height: int           # wall height in blocks, above the floor
    walls: str            # block name
    x0: int = 0           # front-left corner, set once the site is known
    z0: int = 0

    @property
    def x1(self):
        return self.x0 + self.width - 1

    @property
    def z1(self):
        return self.z0 + self.depth - 1


@dataclass
class Roof:
    style: str            # 'gable'
    block: str            # a stairs block
    ridge_y: int = 0      # y of the top roof layer, set when built
    ridge_along: str = '' # 'x' or 'z', set when built

    @property
    def cap(self):
        """The block on the ridge when the span is odd: the matching slab."""
        slab = self.block.replace('_stairs', '_slab')
        return slab if slab in PALETTE else self.block


@dataclass
class Build:
    """What a Mason file compiled to: the parts, and their blocks."""
    name: str
    site: Site
    box: Box
    world: World
    roof: Roof | None = None

    @property
    def label_at(self):
        """A point on the roof, for a label: the middle of the front slope."""
        b, r = self.box, self.roof
        return ((b.x0 + b.x1 + 1) / 2, r.ridge_y - 0.5, b.z0 + 0.5) if r.ridge_along == 'x' \
            else (b.x0 + 0.5, r.ridge_y - 0.5, (b.z0 + b.z1 + 1) / 2)


# ------------------------------------------------------------------ reading
def _err(src, n, msg):
    raise MasonError(f'{src}:{n}: {msg}')


def _block(src, n, words):
    """A block written in plain words ('stone bricks') -> its palette name."""
    name = '_'.join(words.lower().split())
    if name in PALETTE:
        return name
    near = difflib.get_close_matches(name, PALETTE, n=1)
    hint = f" Did you mean '{near[0].replace('_', ' ')}'?" if near else ''
    _err(src, n, f"there is no block called '{words}'.{hint}")


def _site(src, n, value):
    m = re.fullmatch(r'(\d+)\s*x\s*(\d+)\s+chunks?', value)
    if not m:
        _err(src, n, f"site should look like '1x1 chunks', not '{value}'")
    return Site(int(m[1]), int(m[2]))


def _box(src, n, value):
    parts = [p.strip() for p in value.split(',')]
    if len(parts) != 3:
        _err(src, n, "box should look like '7 x 5, walls 4 high, stone bricks'")
    size = re.fullmatch(r'(\d+)\s*x\s*(\d+)', parts[0])
    high = re.fullmatch(r'walls\s+(\d+)\s+high', parts[1])
    if not size:
        _err(src, n, f"box size should look like '7 x 5' (wide x deep), not '{parts[0]}'")
    if not high:
        _err(src, n, f"wall height should look like 'walls 4 high', not '{parts[1]}'")
    return Box(int(size[1]), int(size[2]), int(high[1]), _block(src, n, parts[2]))


ROOF_STYLES = ('gable',)


def _roof(src, n, value):
    parts = [p.strip() for p in value.split(',')]
    if len(parts) != 2:
        _err(src, n, "roof should look like 'gable, oak stairs'")
    if parts[0] not in ROOF_STYLES:
        _err(src, n, f"unknown roof style '{parts[0]}'. Roof styles: {', '.join(ROOF_STYLES)}")
    block = _block(src, n, parts[1])
    if PALETTE[block].shape != 'stairs':
        _err(src, n, f"a roof needs a stairs block, and '{parts[1]}' is not stairs")
    return Roof(parts[0], block)


WORDS = {'site': _site, 'box': _box, 'roof': _roof}


def parse(text, src='<text>'):
    """Read Mason text into {word: (line number, value)}."""
    facts = {}
    for n, line in enumerate(text.splitlines(), 1):
        line = line.split('#', 1)[0].strip()
        if not line:
            continue
        word, colon, value = line.partition(':')
        word, value = word.strip().lower(), value.strip()
        if not colon:
            _err(src, n, f"'{line}' needs a colon, like 'box: ...'")
        if word not in WORDS:
            near = difflib.get_close_matches(word, WORDS, n=1)
            hint = f" Did you mean '{near[0]}'?" if near else ''
            _err(src, n, f"unknown word '{word}'.{hint} Words Mason knows: {', '.join(WORDS)}")
        if word in facts:
            _err(src, n, f"'{word}' is already set on line {facts[word][0]}")
        if not value:
            _err(src, n, f"'{word}:' needs something after the colon")
        facts[word] = (n, WORDS[word](src, n, value.lower()))
    return facts


# ----------------------------------------------------------------- building
def compile_text(text, src='<text>'):
    """Compile Mason text into a Build (the parts and a World of blocks)."""
    facts = parse(text, src)
    for need in ('site', 'box'):
        if need not in facts:
            raise MasonError(f"{src}: needs a '{need}:' line")
    site, (bn, box) = facts['site'][1], facts['box']
    if box.width > site.width or box.depth > site.depth:
        _err(src, bn, f'the box ({box.width} x {box.depth}) does not fit on the site '
                      f'({site.width} x {site.depth} blocks)')
    box.x0 = (site.width - box.width) // 2          # centred on the site
    box.z0 = (site.depth - box.depth) // 2

    w = World()
    w.fill(0, -1, 0, site.width - 1, -1, site.depth - 1, GROUND)
    w.fill(box.x0, -1, box.z0, box.x1, -1, box.z1, box.walls)            # floor
    w.hollow(box.x0, 0, box.z0, box.x1, box.height - 1, box.z1, box.walls)
    w.clear(box.x0 + 1, 0, box.z0 + 1, box.x1 - 1, box.height - 1, box.z1 - 1)
    roof = facts['roof'][1] if 'roof' in facts else None
    if roof:
        _gable(w, box, roof)
    return Build(src, site, box, w, roof)


def _gable(w, box, roof):
    """A gable roof with a one-block overhang all round.

    The ridge runs along the box's longer side (along x when it is square).
    Each slope is a row of stairs climbing one block per block inward; the
    lowest row hangs beside the top of the wall, so the next row sits on it.
    An odd span gets a slab along the ridge. The triangle under each end of
    the roof is filled with the wall block.
    """
    along_x = box.width >= box.depth
    roof.ridge_along = 'x' if along_x else 'z'
    # u runs along the ridge, v across it (from the low front side up).
    u0, u1 = (box.x0, box.x1) if along_x else (box.z0, box.z1)
    v0, v1 = (box.z0, box.z1) if along_x else (box.x0, box.x1)
    up, down = ('+z', '-z') if along_x else ('+x', '-x')

    def put(u, y, v, name, **props):
        w.put(*((u, y, v) if along_x else (v, y, u)), name, **props)

    lo, hi, y = v0 - 1, v1 + 1, box.height - 1
    while lo <= hi:
        for u in range(u0 - 1, u1 + 2):
            if lo == hi:
                put(u, y, lo, roof.cap)
            else:
                put(u, y, lo, roof.block, facing=up)
                put(u, y, hi, roof.block, facing=down)
        for v in (lo, hi):                         # gable ends, under this row
            if v0 <= v <= v1:
                for yy in range(box.height, y):
                    put(u0, yy, v, box.walls)
                    put(u1, yy, v, box.walls)
        roof.ridge_y = y
        lo, hi, y = lo + 1, hi - 1, y + 1


def compile_file(path):
    """Compile a .mason file; errors name the file and line."""
    with open(path, encoding='utf-8') as f:
        return compile_text(f.read(), os.path.basename(path))
