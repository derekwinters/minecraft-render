"""A battered foot: `walls: ..., battered` and `tower: ..., battered`.

A batter is a sloped foot a block out of the wall, from the ground: full
rows of the foot's block (the walls' when there is no foot), then a row
of its stairs on top, their tall backs to the wall, so the foot reads as
a slope. `battered` is 2 rows (a full row and the stair, the greymantle
watch tower's and the curtain's plinth), `battered 3 high` 3 (the
barracks' base), `battered 1 high` the stair alone (a corner tower's
ring). It goes round a box's walls, along a wall run's field face (a
block clear of each tower), and round each tower whose line says so.
It leaves out any cell already taken (a step, a buttress, a pilaster)
and any in front of a doorway or a passage.

How it is read is in walls.py (`BATTER`, `battered_rows`); this file
builds it.
"""
from ..palette import PALETTE, STAIRS_FOR

TO_WALL = {(0, -1): '+z', (0, 1): '-z', (-1, 0): '+x', (1, 0): '-x'}   # a stair's facing, its back to the wall


def lay(w, cells, rows, block, base=0, keep_out=lambda x, z: False):
    """Each (x, z, (dx, dz) the way out) of `cells`: `rows` - 1 full rows
    of `block` from `base`, its stair on top facing the wall; a cell with
    anything at `base` already, or kept out, is left as it is."""
    stairs = STAIRS_FOR.get(block, block + '_stairs')
    done = []
    for x, z, out in cells:
        if keep_out(x, z) or w.get(x, base, z) is not None:
            continue
        if rows > 1:
            w.fill(x, base, z, x, base + rows - 2, z, block)
        if stairs in PALETTE:
            w.put(x, base + rows - 1, z, stairs, facing=TO_WALL[out], half='bottom')
        else:
            w.put(x, base + rows - 1, z, block)
        done.append((x, z))
    return done


def ring(x0, x1, z0, z1):
    """The cells a block out round x0..x1, z0..z1 -> [(x, z, the way out)]:
    the front and back rows run to the corners."""
    return ([(x, z0 - 1, (0, -1)) for x in range(x0 - 1, x1 + 2)] +
            [(x, z1 + 1, (0, 1)) for x in range(x0 - 1, x1 + 2)] +
            [(x0 - 1, z, (-1, 0)) for z in range(z0, z1 + 1)] +
            [(x1 + 1, z, (1, 0)) for z in range(z0, z1 + 1)])


def openings(doors, passage, base):
    """The (x, z) of each doorway on the ground and each passage column:
    nothing battered in front of them -> a keep-out test on (x, z)."""
    ways = {(x, z) for x, y, z in doors if y == base} | set((passage.cells or []) if passage else [])
    near = {(x + dx, z + dz) for x, z in ways for dx, dz in TO_WALL}
    return lambda x, z: (x, z) in near


def batter_box(w, box, doors=(), passage=None):
    """Round a box's walls from the ground (round its plinth when raised)."""
    keep = openings(doors, passage, box.base)
    return lay(w, ring(box.x0, box.x1, box.z0, box.z1), box.batter, box.foot or box.walls, 0, keep)


def batter_towers(w, towers, block, keep_out=lambda x, z: False):
    """Round each tower box `towers` [(Box, Tower)] whose line is battered."""
    done = []
    for tb, tower in towers:
        if tower.batter:
            done += lay(w, ring(tb.x0, tb.x1, tb.z0, tb.z1), tower.batter, block, 0, keep_out)
    return done


def batter_run(w, box, run, towers, passage=None):
    """Along a wall run's field face, a block out, a block clear of each tower."""
    from .wallrun import faces, outward
    out, _ = faces(box, run, 1)
    near_tower = lambda x, z: any(tb.x0 - 1 <= x <= tb.x1 + 1 and tb.z0 - 1 <= z <= tb.z1 + 1   # noqa: E731
                                  for tb, _ in towers)
    keep = openings((), passage, 0)
    cells = [(x, z, outward(box, run, x, z)) for x, z in out]
    if run.ring:                                        # the ring's corners: a step out of each side
        cells = [(x, z, o) for x, z, o in cells if not (x in (box.x0 - 1, box.x1 + 1) and z in (box.z0 - 1, box.z1 + 1))]
    return lay(w, cells, box.batter, box.foot or box.walls, 0, lambda x, z: near_tower(x, z) or keep(x, z))
