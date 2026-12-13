"""Larger bell tower with an enchanting room at the top: cutaways and plans.

USER request: a larger bell tower that fits a full enchanting setup at the
top, diorite and purple glass with amethyst accents. The shell is a
STAND-IN (PROPOSAL for the exterior thread): octagon 11 x 11, chamfer 3,
24 wall rows = 4 storeys on the 6-row standard, open belfry lantern and
slate spire on top. Builder: bell_tower.py; INTERIORS.md explains it.

    python -m blockrender scenes/modular-castle/interiors_bell_tower.py

Writes out/interiors_bell_tower_<view>.png:
    cut          cutaway of all storeys (near half of the walls off)
    enchanting   close-up of the enchanting storey, cut above the room
    plan_<room>  one plan per storey, plus the belfry deck
    plans        all plans side by side
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bell_tower as B                       # noqa: E402
import interiors as I                        # noqa: E402
from interiors_tower_house import sheet      # noqa: E402
from blockrender import World, render, iso, ortho, L, Style  # noqa: E402

X0, Z0 = 0, 0               # footprint front-left corner (scene placement only)
G = 1                       # ground-floor walking level (scene placement only)
PAD = 3                     # ESTIMATE: grass pad margin
CUT_PITCH = 20              # cutaway camera pitch (degrees)
ENCH_PITCH = 38             # close-up: steeper, so the shelf ring reads from above
ENCH_YAW = 30               # close-up: turned toward the front, so the entrance gap shows
ENCH_CUT_UP = 3             # close-up cut at floor + 3 (just under the deck)
PLAN_CUT = 2                # plans cut at floor + 2
DECK_CUT = 4                # belfry plan cut under the ring beam (bell at deck + 4)
PLAN_SCALE = 90
OUT = 'out/interiors_bell_tower'
STYLE = Style(label_size=22)
NOTE = ('Shell is a STAND-IN proposal for the exterior thread (octagon 11 x 11, chamfer 3, '
        '24 rows). Floors 2 thick (USER), storey 6 (catalog); fit-out ESTIMATE.')


def build(cut=False):
    w = World()
    I.pad(w, X0 - PAD, X0 + B.SHELL_W - 1 + PAD, Z0 - PAD, Z0 + B.SHELL_W - 1 + PAD, G)
    info = B.bell_tower(w, X0, Z0, G)
    if cut:
        B.cut_open(w, info['t'])
    return w, info


def P(t, lx, y, lz):
    return (t.x0 + lx + .5, y, t.z0 + lz + .5)


def floor_name(info, k):
    t = info['t']
    return f'{B.ROOM_NAMES[info["rooms"][k]]}, floor +{t.floors[k] - t.g}'


def cut_view(w, info):
    t = info['t']
    f = t.floors
    labels = []
    room_pts = {0: (6, 0, 6), 1: (5, 0, 6), 2: (5, 0, 8), 3: (2, 0, 5)}
    for k in range(len(f)):
        lx, dy, lz = room_pts[k]
        labels.append(L(floor_name(info, k), P(t, lx, f[k] + dy, lz), 'left'))
    labels += [
        L('Belfry deck, floor +24 (2-block slab)', P(t, 8, t.deck - 0.5, 4), 'left'),
        L('Open belfry lantern + bell',
          (t.x0 + t.bell[0] + .5, t.bell[1] + .5, t.z0 + t.bell[2] + .5), 'right'),
        L('Slate spire', P(t, 6, t.spire_top - 5, 6), 'right'),
        L('Purple stained-glass windows', (t.x0 + 4.5, f[3] + 2, t.z0 + 10), 'right'),
        L('Amethyst panels + sills', P(t, 9, f[3] + 2, 2), 'right'),
        L('Enchanting table', P(t, 5, f[3] + .8, 5), 'right'),
        L('Bookshelf ring (15)', P(t, 7, f[3] + 1, 6), 'right'),
        L('2-block floor', (t.x0 + 6.5, f[2] - 1, t.z0 + 1), 'right'),
        L('Stair along the wall (6 rises per storey)', P(t, 3, f[2] + 3, 2), 'right'),
        L('Door to the chapel (-x side)', (t.x0 + .5, f[0] + 1, t.z0 + 5.5), 'left'),
    ]
    render(w, iso('front-left', pitch=CUT_PITCH), f'{OUT}_cut.png', labels=labels,
           title='Bell tower (stand-in shell) with an enchanting room: cutaway, near walls off',
           style=STYLE, min_long_side=1900, note=NOTE)


def enchanting_view(w, info):
    t = info['t']
    F = t.floors[3]
    clip = {'y': (F - 2, F + ENCH_CUT_UP)}
    labels = [
        L('Enchanting table (centre)', P(t, 5, F + .8, 5), 'right'),
        L('15 bookshelves, 2 out from the table', P(t, 7, F + 1, 6), 'right'),
        L('Air between table and shelves', P(t, 6, F, 5), 'right'),
        L('Entrance gap in the ring', P(t, B.SHELF_GAP[0], F, B.SHELF_GAP[1]), 'right'),
        L('Stair lands outside the ring', P(t, 5, F, 1), 'left'),
        L('Stair opening (from below)', P(t, 3, F - 1, 1), 'left'),
        L('Purple stained-glass windows', P(t, 10, F + 2, 5), 'right'),
        L('Amethyst cluster on the ring', P(t, 7, F + 1.5, 5), 'right'),
        L('Amethyst panels on the chamfers', P(t, 9, F + 2, 9), 'right'),
        L('Amethyst plinth + cluster', P(t, 8, F + 1, 8), 'right'),
        L('Lectern', P(t, 1, F + 1, 5), 'left'),
        L('Candles on the ring corners', P(t, 3, F + 1.3, 7), 'left'),
    ]
    render(w, iso('front-left', yaw=ENCH_YAW, pitch=ENCH_PITCH), f'{OUT}_enchanting.png', clip=clip,
           labels=labels, style=STYLE, min_long_side=1800,
           title=f'Enchanting room, floor +{F - t.g}: 15 shelves round the table '
                 f'(cut at floor +{ENCH_CUT_UP})', note=NOTE)


PLAN_LABELS = {   # room -> [(text, (lx, height above the floor finish, lz))]
    'vestry': [('Door to the chapel', (0, 1, 5)), ('Vestment chests', (3, 1, 1)),
               ('Vestment press', (7, 2, 1)), ('Bench', (9, 1, 4)), ('Runner', (4, 0, 5)),
               ('Stair foot', (7, 0, 8)), ('Stone rail', (4, 1, 8))],
    'library': [('Bookshelves', (9, 3, 3)), ('Bookshelves ', (3, 3, 1)), ('Lectern', (5, 1, 4)),
                ('Reading desk', (5, 1, 6)), ('Archive chest', (9, 1, 5)),
                ('Stair landing', (3, 0, 8))],
    'ringers': [("Ringers' bench", (5, 1, 9)), ('Barrels', (9, 2, 6)), ('Hay', (8, 2, 8)),
                ('Chests', (7, 1, 1)), ('Stair landing (2 cells)', (1, 0, 3))],
    'enchanting': [('Enchanting table', (5, 1, 5)), ('Bookshelf ring (15)', (7, 1, 6)),
                   ('Entrance gap', (5, 0, 3)), ('Stair landing', (5, 0, 1)),
                   ('Lectern', (1, 1, 5)), ('Lapis chest', (9, 1, 5)),
                   ('Amethyst plinths', (8, 1, 2)), ('Purple windows', (10, 2, 5))],
}


def plans(w, info):
    t = info['t']
    out = []
    levels = list(enumerate(info['rooms'])) + [(4, 'deck')]
    for k, room in levels:
        F = t.floors[k] if k < 4 else t.deck
        cut = PLAN_CUT if k < 4 else DECK_CUT
        clip = {'x': (t.x0, t.x1), 'z': (t.z0, t.z1), 'y': (F - 2, F + cut)}
        labels = []
        for text, (lx, dy, lz) in PLAN_LABELS.get(room, []):
            side = 'left' if lx < 5 else 'right'
            labels.append(L(text.strip(), P(t, lx, F - 1 + dy, lz), side))
        if k < 4:
            up = [(c, s) for (c, s, kind) in info['path'] if kind == 'step' and s == F + 1]
            if up:
                c, s = up[0]
                labels.append(L('Stair up', (c[0] + .5, s, c[1] + .5), 'right'))
            dn = [(c, s) for (c, s, kind) in info['path'] if kind == 'step' and s == F - 1]
            if dn:
                c, s = dn[0]
                labels.append(L('Stair down (opening)', (c[0] + .5, s, c[1] + .5), 'left'))
            caption = floor_name(info, k)
        else:
            labels += [L('Bell', (t.x0 + t.bell[0] + .5, t.bell[1] + .8, t.z0 + t.bell[2] + .5),
                         'right'),
                       L('Lantern posts', P(t, 7, F + 4, 3), 'right'),
                       L('Slate skirt', P(t, 9, F + 1, 7), 'right')]
            caption = f'Belfry deck, floor +{F - t.g}'
        p = f'{OUT}_plan_{room}.png'
        render(w, ortho('top'), p, clip=clip, ruler=True, grid=True, labels=labels,
               title=f'Plan: {caption} (cut at floor +{cut})', style=STYLE, scale=PLAN_SCALE)
        out.append((p, caption))
    return out


def main():
    w, info = build()
    print('\n'.join(B.check(w, info)))
    print('\n'.join(B.check_enchanting(w, info)))
    sheet(plans(w, info), 'Bell tower with enchanting room (stand-in shell, octagon 11 x 11): '
          'plans of every storey (front at the bottom)', f'{OUT}_plans.png')
    wc, infoc = build(cut=True)
    cut_view(wc, infoc)
    enchanting_view(wc, infoc)


if __name__ == '__main__':
    main()
