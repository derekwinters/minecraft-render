"""Stamp a Mason building onto another World: a city's plot, a ward, a scene.

    from blockrender.mason.stamp import stamp
    stamp(world, 'scenes/examples/mason/cottage.mason.yaml', at=(32, 0, 16), turn=1)

`stamped(path)` builds the building file (a `.mason`, a `.mason.yaml`
or a `.variant.toml`) and gives its blocks as a World of their own, in
the file's frame: x across its site, z into it, y 0 the ground the house
stands on. With `ground=False` (the default) the site's own ground is
left out: the grass and the earth under it, so the building and its yard
(paths, fences, beds) stand on whatever the World they go into has there.

`stamp(world, path, at, ...)` puts those blocks into `world`, the site's
front-left corner (its block x 0, z 0, at y 0) at `at`, after turning it
`turn` quarter turns clockwise seen from above (0 to 3) and mirroring it
first in its own x with `mirror`; the turned site keeps its corner at
`at`, its width and depth swapped by an odd turn, and the doors, stairs
and logs turn with it (export.Placement). `swaps` are more swaps after
the file's own, as `--swap` takes them ('oak planks=spruce planks').
Under y 0 each column the building reaches down into (a floor, a path,
a cellar) is dug out of `world` from its lowest block up first, so a
cellar is open and not full of the target's ground. It returns a Stamp:
the Build, the turned World, and the box it covers.

A castlekit ward stamps a Mason building onto its plots with a
placement key, `"mason": "<file>"` (scenes/greymantle/castlekit/ward.py).
"""
import os
from dataclasses import dataclass

from ..export import Placement
from ..world import World
from .load import load
from .reading import MasonError

SITE_GROUND = {'grass_block', 'dirt'}   # a flat site's own ground under y 0: the grass and the earth under it (site.py)


@dataclass
class Stamp:
    """What stamp() put down."""
    build: object          # the compiled Build
    world: World           # its blocks as put down, in the target's frame
    box: tuple             # (x0, x1, z0, z1): the site's footprint in the target's frame, turned
    size: tuple            # (wide, deep): the site in its own frame


def stamped(path, swaps=(), ground=False):
    """(World, Build): the building file's blocks in its own frame; the
    site's ground left out unless `ground`."""
    if swaps:
        from .compiler import compile_file
        from .variant import ENDING
        if path.endswith(ENDING):
            raise MasonError(f'{path}: a variant has its swaps in its file: stamp it without swaps')
        b = compile_file(path, tuple(swaps))
        b.path, b.folder = os.path.abspath(path), os.path.dirname(os.path.abspath(path))
    else:
        b = load(path)
    if not ground and b.site.ground is not None:
        raise MasonError(f"{path}: its site's ground isn't flat (a cliff or a river): stamp it with ground=True")
    out = World()
    worlds = {id(b.world): b.world, **{id(o.world): o.world for o in b.others.values()}}
    for w in worlds.values():
        for (x, y, z), blk in w.blocks.items():
            if not ground and y < 0 and blk.name in SITE_GROUND:
                continue
            out.put(x, y, z, blk.name, **blk.props)
    return out, b


def turned(world, size, turn=0, mirror=False):
    """`world` (a site `size` = (wide, deep) in its own frame) turned and
    mirrored as stamp() does, its corner back at x 0, z 0 -> (World, (wide, deep))."""
    k, wide, deep = turn % 4, *size
    if not k and not mirror:
        return world, (wide, deep)
    t = Placement(rotate=k, mirror_x=bool(mirror))
    cs = [t.pos(x, 0, z) for x in (0, wide - 1) for z in (0, deep - 1)]
    t = Placement(offset=(-min(c[0] for c in cs), 0, -min(c[2] for c in cs)), rotate=k, mirror_x=bool(mirror))
    return t.apply(world), ((deep, wide) if k % 2 else (wide, deep))


def stamp(world, path, at=(0, 0, 0), turn=0, mirror=False, swaps=(), ground=False, keep=None):
    """Put the building file at `path` into `world`, its site's front-left
    corner at `at`, turned and mirrored -> Stamp. `keep(x, y, z)`, given,
    says which of the site's blocks (in the turned site's frame, from its
    corner) go in: a ward leaves out what stands in its lanes."""
    w, b = stamped(path, swaps, ground)
    size = (b.site.width, b.site.depth)
    w, (wide, deep) = turned(w, size, turn, mirror)
    ax, ay, az = at
    low = {}                                          # each column's lowest block under y 0: a cellar, a floor
    for (x, y, z) in w.blocks:
        if y < 0 and (keep is None or keep(x, y, z)):
            low[(x, z)] = min(y, low.get((x, z), 0))
    for (x, z), y0 in low.items():                    # dug out first, so a cellar is open under the target's ground
        for y in range(y0, 0):
            if world.get(ax + x, ay + y, az + z) is not None:
                world.remove(ax + x, ay + y, az + z)
    out = World()
    for (x, y, z), blk in w.blocks.items():
        if keep is not None and not keep(x, y, z):
            continue
        out.put(ax + x, ay + y, az + z, blk.name, **blk.props)
        world.put(ax + x, ay + y, az + z, blk.name, **blk.props)
    return Stamp(b, out, (ax, ax + wide - 1, az, az + deep - 1), size)
