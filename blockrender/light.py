"""Block light: how bright each cell of a World is from its light sources, as in the game.

A small, generic check for lit routes (no dark stairwells where mobs spawn). Block light
spreads from every light source (a lantern 15, a soul lantern 10, a candle 3 per candle...,
Bedrock Edition levels, LEVELS) and drops by 1 for every step to a neighbouring cell
(6-neighbours, so it falls off with the Manhattan distance round corners):

- An opaque full block (stone, bricks, planks; `Material.opaque` with a full shape) takes no
  light; light goes round it. A full light source (a sea lantern, glowstone) shines out of
  its own cell.
- Glass, leaves, and anything not full (lanterns, doors, ladders, walls, panes, plants) let
  light through.
- A slab or stair takes light in through its open sides but stops it at its solid faces: a
  bottom slab stops light going down through it, a top slab light coming down onto it, a
  stair also at its tall back. So a floor of slabs is not lit from the turn of a ramp below.

Sky light is left out: this is the light a closed room or a stairwell has at night.

    from blockrender.light import block_light
    lit = block_light(world, box=((x0, y0, z0), (x1, y1, z1)))
    lit.get((x, y, z), 0)        # 0..15 in that cell

A player standing on a floor at y has its feet in cell y (on a bottom slab at y + 0.5 the
slab's own cell); `feet_cell` gives it from a walk.Walker position. Hostile mobs need a dark
cell to spawn in; 8 or more is a common safe target.
"""
from __future__ import annotations

from collections import deque

from .palette import material

# Bedrock Edition light levels of the library's light sources (candles: per candle in the block)
LEVELS = {
    'lantern': 15, 'soul_lantern': 10, 'torch': 14, 'wall_torch': 14, 'soul_torch': 10,
    'soul_wall_torch': 10, 'redstone_torch': 7, 'glowstone': 15, 'sea_lantern': 15,
    'shroomlight': 15, 'beacon': 15, 'lava': 15, 'fire': 15, 'soul_fire': 10, 'campfire': 15,
    'soul_campfire': 10, 'end_rod': 14, 'jack_o_lantern': 15, 'magma_block': 3,
    'crying_obsidian': 10, 'amethyst_cluster': 5, 'lava_cauldron': 15,
    'ochre_froglight': 15, 'verdant_froglight': 15, 'pearlescent_froglight': 15,
}
CANDLE = 3                                     # per candle (1 to 4 in one block)
FACES = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
_DIR = {'+x': (1, 0, 0), '-x': (-1, 0, 0), '+z': (0, 0, 1), '-z': (0, 0, -1)}


def emission(b):
    """The light level a placed block gives out (0 for none)."""
    name = b.name
    if name.endswith('candle') or name == 'candle':
        return CANDLE * int(b.get('candles', 1)) if b.get('lit', True) not in (False, 'false') else 0
    if name == 'light':                        # the invisible light block: its level
        return int(b.get('level', 15))
    if name in ('furnace', 'smoker', 'blast_furnace'):
        return 13 if b.get('lit') in (True, 'true') else 0
    return LEVELS.get(name, 0)


def _opaque(b):
    m = material(b.name)
    shape = b.get('shape', m.shape)
    return shape == 'full' and m.opaque and not b.name.endswith('_leaves')


def _solid_faces(b):
    """The faces (unit steps out of the cell) a slab or stair closes to light."""
    m = material(b.name)
    shape = b.get('shape', m.shape)
    if shape not in ('slab', 'stairs'):
        return ()
    top = b.get('half', 'bottom') == 'top'
    faces = [(0, 1, 0) if top else (0, -1, 0)]
    if shape == 'stairs':
        faces.append(_DIR.get(b.get('facing', '+z'), (0, 0, 1)))
    return faces


def block_light(world, box=None, sources=None):
    """{(x, y, z): level} for every cell with block light above 0 inside box ((x0, y0, z0),
    (x1, y1, z1), inclusive; None: the whole world). Sources up to 15 blocks outside the box
    count too. sources: extra {(x, y, z): level} (lights not in the world)."""
    if box is not None:
        (x0, y0, z0), (x1, y1, z1) = box
        lo, hi = (x0 - 15, y0 - 15, z0 - 15), (x1 + 15, y1 + 15, z1 + 15)

        def inside(p):
            return lo[0] <= p[0] <= hi[0] and lo[1] <= p[1] <= hi[1] and lo[2] <= p[2] <= hi[2]
    else:
        def inside(p):
            return True
    blocks = world.blocks
    level = {}
    for p, b in blocks.items():
        if inside(p):
            e = emission(b)
            if e > 0:
                level[p] = max(level.get(p, 0), e)
    for p, e in (sources or {}).items():
        level[p] = max(level.get(p, 0), e)
    faces = {}

    def closed(p):
        if p not in faces:
            b = blocks.get(p)
            faces[p] = () if b is None else _solid_faces(b)
        return faces[p]
    # spread brightest first, one level at a time
    buckets = [deque() for _ in range(16)]
    for p, e in level.items():
        buckets[e].append(p)
    for e in range(15, 1, -1):
        q = buckets[e]
        while q:
            p = q.popleft()
            if level.get(p, 0) != e:
                continue
            out = closed(p)
            for d in FACES:
                if d in out:
                    continue
                n = (p[0] + d[0], p[1] + d[1], p[2] + d[2])
                if not inside(n) or level.get(n, 0) >= e - 1:
                    continue
                b = blocks.get(n)
                if b is not None and (_opaque(b) or (-d[0], -d[1], -d[2]) in closed(n)):
                    continue
                level[n] = e - 1
                buckets[e - 1].append(n)
    if box is not None:
        (x0, y0, z0), (x1, y1, z1) = box
        level = {p: v for p, v in level.items()
                 if x0 <= p[0] <= x1 and y0 <= p[1] <= y1 and z0 <= p[2] <= z1}
    return level


def feet_cell(qx, qz, h):
    """The block cell holding a player's feet at walk.Walker position (qx, qz, h): the quarter's
    cell, at floor(h / 2) (h in half blocks)."""
    return (qx // 2, h // 2, qz // 2)
