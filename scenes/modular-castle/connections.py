"""Modular castle: connection rules (growth stages and a section).

Illustrates sections 1-5 of connections_and_foundations.md: 16x16 plots,
each module walls its own edge rows (two modules meet in a 2-thick seam
wall), 2-thick floors at a 6-block storey pitch, accent bands on the floor
rows, wall-walk deck top at datum + 6, reserved door slots at local 7-8
(ground door at datum, walk door at datum + 6), blind arches on unbuilt
sides, end piers on open wall ends, staked empty plots.

Datum is y = 0 in this scene (flat ground, walking surface at y = -1, so
the deepslate-brick plinth course at datum - 1 shows one row above grass).
The kit numbers (plot, floors, slots, curtain) live in connections_kit.py.

    python -m blockrender scenes/modular-castle/connections.py

Writes out/connections_growth.png (three stages side by side),
out/connections_section.png (iso cutaway) and
out/connections_section_front.png (front elevation of the cutaway, ruler).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import connections_kit as K                  # noqa: E402
from blockrender import World, render, iso, ortho, L   # noqa: E402

# ---------------------------------------------------------------- scene numbers
DATUM = 0                   # ESTIMATE: datum y (any value; 0 makes the ruler read datum-relative)
GROUND = DATUM - 1          # ESTIMATE: flat ground 1 below datum (plinth course shows)
MARGIN_X = 5                # ESTIMATE: grass beyond the outer plots
MARGIN_FRONT = 7            # ESTIMATE: grass in front of the plots
MARGIN_BACK = 3
TOWER_A = dict(storeys=3, sch=K.SCHEME_DEEPSLATE, roof_axis='x')   # ESTIMATE: tall, M1 "H"
TOWER_B = dict(storeys=2, sch=K.SCHEME_DIORITE, roof_axis='z')     # ESTIMATE: short, M1 "E"
BAY_SCH = K.SCHEME_DEEPSLATE  # ESTIMATE: bay band matches the tower it grew from
CAMERA = dict(view='front-right', yaw=25, pitch=38)   # ESTIMATE: from the growth side (+x), turned toward the front so the bay between the towers shows
STAGE_GAP = 10              # ESTIMATE: empty space between the three ground strips
STAGE_STEP_Z = 14           # ESTIMATE: each strip stepped forward (layout only)
STAGE_SCALE = 14            # px per block, same for the three stages so they compare 1:1
SECTION_CUT_Z = K.SLOT[1]   # cutaway keeps z >= 8: the cut runs through the door slots
SECTION_SCALE = 24
SECTION_FRONT_SCALE = 26      # px per block for the ortho section

P = K.PLOT
OUT = 'out'


def stage(n, w=None, ox=0, oz=0):
    """Stage n = 1 (tower alone), 2 (+ wall bay), 3 (+ second tower), built
    on its own ground strip with its first plot at x = ox."""
    w = World() if w is None else w
    nplots = NPLOTS[n]
    K.flat_ground(w, ox - MARGIN_X, ox + nplots * P - 1 + MARGIN_X, oz - MARGIN_FRONT,
                  oz + P - 1 + MARGIN_BACK, GROUND + 1)
    g = lambda x, z: GROUND + 1     # noqa: E731  walking surface of the strip
    K.tower_house(w, ox, oz, DATUM, joined='' if n == 1 else 'e', **TOWER_A)
    if n == 1:
        K.stake(w, g, ox + P, oz)
    else:
        K.wall_bay(w, ox + P, oz, DATUM, BAY_SCH, west='frame',
                   east='pier' if n == 2 else 'pier-open')
    if n == 2:
        K.stake(w, g, ox + 2 * P, oz)
    if n == 3:
        K.tower_house(w, ox + 2 * P, oz, DATUM, joined='w', **TOWER_B)
    for k in range(1, nplots):                    # seam lines on the open ground
        K.seam_mark(w, g, ox + k * P, oz - MARGIN_FRONT, oz - 1)
        K.seam_mark(w, g, ox + k * P, oz + P, oz + P - 1 + MARGIN_BACK)
    return w


NPLOTS = {1: 2, 2: 3, 3: 3}


def offsets():
    """(x, z) of each stage's first plot: side by side, each strip stepped
    forward so the three read as a staircase and label leaders stay clear."""
    out, x = {}, 0
    for n in (1, 2, 3):
        out[n] = (x, -(n - 1) * STAGE_STEP_Z)
        x += NPLOTS[n] * P + 2 * MARGIN_X + STAGE_GAP
    return out


def stage_labels(n, ox=0, oz=0):
    d = DATUM
    zo = K.CURTAIN_Z0
    top = d + K.WALK_TOP_DY

    def at(x, y, z):
        return (ox + x, y, oz + z)
    if n == 1:
        return [L('(a) Blind arch: reserved walk door, datum+6', at(P, d + 7.5, 8), 'left'),
                L('(a) Blind arch: reserved ground door', at(P, d + 1.5, 8), 'left'),
                L('(a) Seam line', at(P, d - 1, -MARGIN_FRONT + 0.5), 'left'),
                L('(a) Staked next plot', at(2 * P - 0.5, d + 1.5, 0.5), 'left')]
    if n == 2:
        return [L('(b) 2-thick seam wall: tower + bay edge rows', at(P + 0.5, top + 4, zo + 1.5),
                  'left'),
                L('(b) Curtain: deck top datum+6, parapet 2 high', at(P + 8, top + 1, zo), 'left'),
                L('(b) End pier 3x3, rises 2 above the parapet', at(2 * P - 1.5, top + 4, zo),
                  'right'),
                L('(b) Blind arches on the pier end', at(2 * P, d + 1.5, zo + 1.5), 'right'),
                L('(b) Staked next plot', at(3 * P - 0.5, d + 1.5, 0.5), 'right')]
    return [L('(c) Tower A, tall: deepslate quoins + bands', at(0, d + 9, 0), 'right'),
            L('(c) Walk deck = datum+6 enters both towers', at(P + 8, top, zo + 1), 'right'),
            L('(c) Deck band lines up with the floor bands', at(P + 10, top - 1, zo), 'right'),
            L('(c) Tower B, short: diorite quoins + bands', at(3 * P, d + 8, 0), 'right')]


def growth():
    w = World()
    labels = []
    for n, (ox, oz) in offsets().items():
        stage(n, w, ox, oz)
        labels += stage_labels(n, ox, oz)
    K.weather(w, where=lambda x, y, z: y >= DATUM - 1)
    render(w, iso(**CAMERA), f'{OUT}/connections_growth.png', labels=labels,
           scale=STAGE_SCALE,
           title='Connection rules: (a) one tower house, (b) + wall bay, (c) + second tower house',
           note='Every side finished at every stage: reserved door slots show as blind arches '
                'until a neighbour arrives; the open curtain end is capped by an end pier.')


def section_world():
    w = stage(3)
    K.weather(w, where=lambda x, y, z: y >= DATUM - 1)
    return w


def section_labels(front=False):
    d = DATUM
    z = SECTION_CUT_Z
    top = d + K.WALK_TOP_DY
    return [
        L('Storey pitch 6: floor tops at datum, +6, +12', (2, d + 12, z), 'left'),
        L('Floor 2 thick', (7, d + 5, z), 'left'),
        L('Ground slab 2 thick, top = datum', (4, d - 1, z), 'left'),
        L('Seam wall 2 thick (tower + bay edge rows)', (P, d + 3.5, z),
          'left'),
        L('Ground door slot: floor at datum, 2 wide x 3 high', (P - 0.5, d + 1.5, z),
          'left' if not front else 'right'),
        L('Walk door slot: floor at datum+6, 2 x 3', (P - 0.5, top + 1.5, z), 'right'),
        L('Walk deck: top = datum+6, 2 thick', (P + 8, top - 1, z), 'right'),
        L('Accent band on the floor rows', (3 * P - 0.5 if front else 3 * P, d + 11, z + 3),
          'right'),
        L('End pier stays, slots cut through', (2 * P - 2, top + 3.5, z), 'right'),
    ]


def section():
    w = section_world()
    render(w, iso(**CAMERA), f'{OUT}/connections_section.png', clip={'z': (SECTION_CUT_Z, None)},
           labels=section_labels(), scale=SECTION_SCALE,
           title='Section through the door slots (z = 8): floors, walk deck, seam walls')
    # front elevation of a slice z = 8..13 (back wall left out so the cut reads)
    render(w, ortho('front'), f'{OUT}/connections_section_front.png',
           clip={'z': (SECTION_CUT_Z, P - 3)}, scale=SECTION_FRONT_SCALE,
           labels=section_labels(front=True), ruler=True,
           ruler_vfmt=lambda v: f'{v - DATUM:+d}' if v != DATUM else 'datum',
           ruler_vtitle='rows above datum',
           title='Section, front elevation (slice z = 8..13): 2-thick floors at a 6-block pitch')


if __name__ == '__main__':
    what = os.environ.get('ONLY', 'growth section').split()   # ONLY=section to re-render one
    if 'growth' in what:
        growth()
    if 'section' in what:
        section()
