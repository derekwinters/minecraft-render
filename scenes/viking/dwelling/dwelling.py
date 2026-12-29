"""Viking dwelling: a small family house, the village's standard home.

    python -m blockrender scenes/viking/dwelling/dwelling.py

    out/viking_dwelling_iso_front.png    from the front-left: the door gable, garden and woodpile
    out/viking_dwelling_iso_rear.png     from the back-right
    out/viking_dwelling_cutaway.png      roof lifted off: hearth, beds, stores
    out/viking_dwelling_plan.png         plan cut at row 2

The same hall builder as the longhouse (viking_kit.hall), shorter, narrower and
lower, with straight walls and one gable door. Every dimension is an ESTIMATE.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import viking_kit as K                                        # noqa: E402
from blockrender import World, render, iso, ortho, L, Style   # noqa: E402

# ---------------------------------------------------------------- dimensions
LENGTH = 11          # ESTIMATE: gable to gable, along x
WIDTH = 7            # ESTIMATE: long wall to long wall (odd: one-block ridge)
WALL_TOP = 3         # ESTIMATE: walls y=2..3 on the sill; ridge y=8
EAVE = 2             # ESTIMATE: eaves at y=2, one block above the yard
SHEER = (1, 1)       # ESTIMATE: ridge lifts 1 over the end bays and the overhang
GARDEN = (4, 5)      # ESTIMATE: fenced kitchen garden, x by z, in front of the right half
X0, Z0 = 0, 6        # left gable, front wall; the garden sits in front of it
LABEL_SIZE = 24      # view only
SC_ISO = 40          # view only: px per block
OUT = 'out'
STYLE = Style(label_size=LABEL_SIZE, ao=0.30)


def roofless(w, wall_top=WALL_TOP, eave=EAVE):
    out = World()
    for (x, y, z), b in w.items():
        if y >= wall_top - eave + 1 and b.name.endswith(('_stairs', '_slab')):
            continue
        out.blocks[(x, y, z)] = b
    return out


def place(w, x0=X0, z0=Z0, with_yard=True, garden=True, seed=0, ground=True, mirror=False):
    """Build a dwelling into `w`: left gable at x0, front wall at z0. Returns key
    points. mirror=True builds it mirrored left-right (door in the right gable)."""
    if mirror:
        tmp = World()
        h = place(tmp, x0, z0, with_yard, garden, seed, ground)
        lo, hi = x0, x0 + LENGTH - 1
        K.merge_mirrored(w, tmp, lo, hi)
        h = dict(h)
        h['door_gable_x'] = hi
        return h
    x1 = x0 + LENGTH - 1
    zc = z0 + WIDTH // 2
    if with_yard:
        if ground:
            K.ground(w, x0 - 4, x1 + 4, z0 - EAVE - GARDEN[1] - 3, z0 + WIDTH + 4)
        for x in range(x0 - 3, x1 + 3):
            for z in range(z0 - EAVE, z0 + WIDTH + EAVE):
                w.put(x, 0, z, 'coarse_dirt')
        for x in range(x0 - 4, x0):
            w.put(x, 0, zc, 'dirt_path')
    h = K.hall(w, x0, z0, LENGTH, WIDTH, wall_top=WALL_TOP, eave=EAVE, sheer=SHEER,
               gable_doors=(True, False), inner_posts=False, finials='small', seed=seed)
    h['door_gable_x'] = x0
    # hearth in the middle, a ring of slabs round one campfire
    xm = h['xm']
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            w.put(xm + dx, 0, zc + dz, 'cobblestone')
            if (dx == 0) != (dz == 0):          # a kerb slab on each side of the fire
                w.put(xm + dx, 1, zc + dz, 'cobblestone_slab')
    w.put(xm, 1, zc, 'campfire')
    # beds at the back end, a chest, a barrel, a loom
    w.bed(x1 - 2, 1, zc - 2, 'red_bed', facing='+x')
    w.bed(x1 - 2, 1, zc + 2, 'white_bed', facing='+x')
    w.put(x1 - 1, 1, zc, 'chest', facing='-x')
    w.put(x0 + 1, 1, zc + 2, 'barrel')
    w.put(x0 + 2, 1, zc + 2, 'crafting_table')
    w.put(x0 + 1, 1, zc - 2, 'loom', facing='+z')
    w.put(xm + 2, h['top'](xm + 2, zc) - 2, zc, 'lantern', hanging=True)
    if with_yard:
        # woodpile along the back wall, chopping block
        K.woodpile(w, x0 + 2, x1 - 2, z0 + WIDTH + EAVE, h=2, axis='x')
        w.put(x0 - 2, 1, zc - 3, 'chopping_block')
        K.lantern_post(w, x0 - 3, zc + 2)
        if garden:
            gx0, gz1 = x1 - GARDEN[0] - 1, z0 - EAVE - 1
            gx1, gz0 = gx0 + GARDEN[0] + 1, gz1 - GARDEN[1] - 1
            for x in range(gx0, gx1 + 1):
                for z in range(gz0, gz1 + 1):
                    if x in (gx0, gx1) or z in (gz0, gz1):
                        w.put(x, 1, z, 'spruce_fence')
                    else:
                        w.put(x, 0, z, 'farmland')
                        crop = ('wheat', 'carrots', 'beetroots')[(z - gz0) % 3]
                        w.put(x, 1, z, crop)
            w.put(gx0, 1, gz1 - 2, 'spruce_fence_gate', facing='+x')
    return h


def build():
    w = World()
    return w, place(w)


world, info = build()


def main():
    os.makedirs(OUT, exist_ok=True)
    w, h = world, info
    x0, x1, zc, xm = h['x0'], h['x1'], h['zc'], h['xm']
    top = h['top']
    note = (f'{LENGTH} x {WIDTH} walls, walls to y={WALL_TOP}, ridge y={h["ridge"]} '
            f'(+{SHEER[1]} at the gables), eaves y={WALL_TOP - EAVE + 1}. All sizes ESTIMATE (design concept).')
    render(w, iso('front-left', yaw=40), f'{OUT}/viking_dwelling_iso_front.png', style=STYLE, scale=SC_ISO,
           title='Viking dwelling: from the front-left', note=note, refine=True, labels=[
               L('Crossed horn finials', (h['xa'] + 0.5, top(h['xa'], zc) + 3.5, zc - 2.5), 'left'),
               L('Gable door with a lantern', (x0, 1.5, zc + 0.5), 'left'),
               L('Roof down to one block above the yard', (x0 + 3.5, top(x0 + 3, zc - 5) + 1, zc - 4.5), 'left'),
               L('Fenced kitchen garden: wheat, carrots, beetroot', (x1 - 2.5, 1.5, h['z0'] - EAVE - 4.5), 'right'),
               L('Smoke hole', (xm + 0.5, top(xm, zc) + 1, zc + 0.5), 'right'),
               L('Chopping block', (x0 - 1.5, 1.5, zc - 2.5), 'left'),
           ])
    render(w, iso('back-right', yaw=40), f'{OUT}/viking_dwelling_iso_rear.png', style=STYLE, scale=SC_ISO,
           title='Viking dwelling: from the back-right', note=note, refine=True, labels=[
               L('Split logs stacked under the back eave', (xm + 0.5, 2.5, h['z0'] + WIDTH + EAVE + 0.5), 'right'),
               L('Closed back gable: planks, dark oak triangle', (x1 + 1, 4.5, zc + 0.5), 'right'),
               L('Mossy cobble sill', (x1 + 1, 1.5, zc + 2.5), 'right'),
           ])
    render(roofless(w), iso('front-left', yaw=35, pitch=45), f'{OUT}/viking_dwelling_cutaway.png',
           style=STYLE, scale=SC_ISO, title='Viking dwelling: cutaway above the wall tops', note=note, refine=True,
           clip={'y': (None, WALL_TOP)},
           labels=[
               L('Hearth: one campfire in a slab kerb', (xm + 0.5, 1.5, zc + 0.5), 'right'),
               L('Beds at the back end', (x1 - 1.5, 1.5, zc + 2.5), 'right'),
               L('Chest', (x1 - 0.5, 1.5, zc + 0.5), 'right'),
               L('Barrel and crafting table (loom opposite) by the door', (x0 + 1.5, 1.5, zc + 2.5), 'left'),
           ])
    render(w, ortho('top'), f'{OUT}/viking_dwelling_plan.png', style=STYLE, ruler=True, grid=True,
           clip={'y': (None, 2)}, title='Viking dwelling: plan cut at row 2 (front at the bottom)', note=note,
           labels=[
               L('Hearth', (xm + 0.5, 2, zc + 0.5), 'right'),
               L('Beds', (x1 - 1.5, 2, zc + 2.5), 'right'),
               L('Door', (x0 + 0.5, 2, zc + 0.5), 'left'),
               L('Garden', (x1 - 2.5, 2, h['z0'] - EAVE - 4.5), 'right'),
               L('Woodpile', (xm + 0.5, 2, h['z0'] + WIDTH + EAVE + 0.5), 'left'),
           ])


if __name__ == '__main__':
    main()
