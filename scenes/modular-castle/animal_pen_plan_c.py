"""Animal pens, option C: 2x3 = the 1x3 west plot plus the 1x3 chunk column directly west, outside the curtain wall.

Outside column: chunks 164,-13..-11 = X 2624..2639, Z -208..-161 (lx -16..-1). The west curtain wall
(wall_left X 2638..2641 = lx -2..1) and seam tower (X 2636..2641 = lx -4..1, lz 14..17) sit on its east
edge, corner tower corner_bl (X 2636..2643 Z -164..-157 = lx -4..3, lz 44..51) at its south-east.
Orientation, frame and source tags as animal_pen_plan.py (north/gate at the bottom, east on the left).
Run: python -m blockrender scenes/modular-castle/animal_pen_plan_c.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from blockrender import World, L                                           # noqa: E402
from animal_pen_common import *                                            # noqa: E402,F401,F403
from animal_pen_common import Layout, draw_context, place_layout, plot_basics, plot_labels  # noqa: E402
from animal_pen_common import do_render, summary, chunk_guides, notch_guides, rect_guide, CRAMMING, SPECIES  # noqa: E402
from animal_pen_plan import CURTAIN_W, SEAM_TOWER, CORNER_TOWER, in_box     # noqa: E402

PLOT_BLOCKS = 2 * 16 * 48   # 2x3 chunks = 1536 blocks (USER)
OLD_TOTAL = 151              # previous round (caption only)
OUT_X = (-16, -1)           # outside chunk column lx (X 2624..2639) (USER / MAP)
X_MIN_DRAW = -20            # drawn lx range (CHOSEN)
WALL_GATE = (-2, 1, 30, 31)  # NEW 2-wide opening through the 4-thick west curtain, lz 30..31 = Z -178..-177 (CHOSEN, needs a new gate)
OUT_USABLE = (-14, -3, 2, 45)  # pasture usable box: X 2626..2637 (group border X 2624..2625 clear; wall at lx -2) (USER rule / MAP)
OUT_FENCE_X = -14           # outer pasture fence, first usable column (CHOSEN)
OUT_LANE_X = -13            # 1-wide pasture lane along the outer fence; pen gates open onto it (CHOSEN)
OUT_X_PEN = (-11, -4)       # pasture pen interior, 8 wide; ring at lx -12 (lane side) and -3 (wall side) (CHOSEN)
DRIVE_LANE_Z = (30, 31)     # east-west drive lane from the new wall gate to the pasture lane, and inside to the plot spur (CHOSEN)
# outside pasture pens: (species, first interior lz, rows); rings at lz 2, 17, 29, 32, 45. Seam tower (lx -4..-3, lz 14..17)
# and corner tower (lz 44..45) cut a few cells and close the fence there (MAP)
OUTSIDE = [('cow', 3, 14), ('sheep', 18, 11), ('cow', 33, 12)]   # rings at lz 2, 17, 29, 32, 45


def solid(x, z):
    return any(in_box(x, z, b) for b in (CURTAIN_W, SEAM_TOWER, CORNER_TOWER))


def build():
    lay = Layout()
    lay.skip = solid
    lay.lane(USABLE)
    plot_basics(lay)
    lay.lane((2, 12, DRIVE_LANE_Z[0], DRIVE_LANE_Z[1]))
    # inside pens (plot lx 4..12)
    lay.pen('chicken', (4, 12, 6, 10), gate=('w', 1), num=1, shade=False)       # coop pen by the gate (eggs)
    lay.pen('sheep', (4, 12, 12, 20), gate=('w', 1), num=2, tag='breeding')
    lay.pen('cow', (4, 12, 22, 28), gate=('w', 1), num=3, tag='breeding')
    lay.pen('cow', (4, 8, 33, 44), gate=('w', 1), num=4, tag='breeding', shade=False)
    lay.pen('sheep', (10, 12, 33, 44), gate=('n', 1), num=5, tag='breeding', shade=False)
    # outside pasture, inside the group's own 2-block outer border
    lay.lane((OUT_LANE_X, OUT_LANE_X, 3, 44))
    lay.lane((OUT_LANE_X, -3, DRIVE_LANE_Z[0], DRIVE_LANE_Z[1]))
    lay.lane((-16, -15, 0, 45), 'gravel')               # west border of the 2x3 group, X 2624..2625
    lay.lane((-16, 1, 0, 1), 'gravel')                  # north border across the pasture
    lay.fence_line(OUT_FENCE_X, 2, OUT_FENCE_X + 1, 2)
    lay.fence_line(OUT_FENCE_X, 2, OUT_FENCE_X, 45)
    lay.fence_line(OUT_FENCE_X, 45, OUT_FENCE_X + 1, 45)
    for i, (key, z0, rows) in enumerate(OUTSIDE):
        lay.pen(key, (OUT_X_PEN[0], OUT_X_PEN[1], z0, z0 + rows - 1), gate=('w', 1),
                num=6 + i, tag='pasture')
    # new gate through the curtain wall (two leaves, drawn as fence gates), connecting the two drive lanes
    for x in (WALL_GATE[0], WALL_GATE[1]):
        for z in DRIVE_LANE_Z:
            lay.floor(x, z, 'dirt_path')
            lay.gate(x, z, 'x')
    for x in range(WALL_GATE[0] + 1, WALL_GATE[1]):
        for z in DRIVE_LANE_Z:
            lay.floor(x, z, 'dirt_path')
    return lay


def labels(lay):
    labs = []
    for p in lay.pens:
        extra = {'pasture': 'OUTSIDE pasture', 'breeding': 'holding/breeding pen'}.get(p['tag'], 'inside the wall')
        side = 'right' if p['tag'] == 'pasture' else 'left'
        labs.append(lay.label_pen(p, extra, side=side))
    labs += [
        L('Chicken coop: raised spruce hen house on stilts, slab step, 2 nest hoppers feeding an egg chest, perch, seed feeder, dust bath', lay.pt(6, 4, 9), side='left'),
        L('NEW 2-wide gate through the west curtain wall (needs a gatehouse or portcullis; wall opening 4 deep)', lay.pt(-0.5, 2, 30.5), side='right'),
        L('Pasture drive lane, 2 wide, from the new gate west to the pasture lane', lay.pt(-8, 1, 30.5), side='right'),
        L('Pasture lane, 1 wide: every pasture gate opens onto it', lay.pt(-13, 1, 22), side='right'),
        L('Outer pasture fence on the first usable column (X 2626)', lay.pt(-14, 2, 10), side='right'),
        L('2-block group border, west edge (X 2624..2625), kept clear', lay.pt(-15.5, 0.2, 20), side='right'),
        L('2-block group border, north (lz 0..1), kept clear', lay.pt(-8, 0.2, 0.5), side='right'),
        L('Central lane inside, 2 wide: continues the drive lane to the keeper spur', lay.pt(8, 1, 30.5), side='left'),
        L('Keeper spur, 1 wide: pen gates open onto it', lay.pt(2, 1, 12), side='right'),
        L('Entry lane (lz 3..4) under the main gate', lay.pt(5, 1, 3.5), side='right'),
        L('Seam tower (stays; closes the pasture fence)', lay.pt(-3, TOWER_H, 15.5), side='right'),
        L('West curtain wall (4 thick)', lay.pt(-1, CURTAIN_H, 10), side='right'),
        L('OUTSIDE chunk column 164,-13..-11 (X 2624..2639)', lay.pt(-10, 1, -3), side='right'),
        L('Water trough: 2 water cauldrons (1 in the 3-wide sheep stall)', lay.pt(-4.5, 2, 3), side='right'),
        L('Lantern on fence post (2 per pen)', lay.pt(-3, 3.2, 2), side='right'),
    ] + plot_labels(lay)
    return labs


def main():
    lay = build()
    tot = summary(lay.pens, 'C')
    out = sum(p['n'] for p in lay.pens if p['tag'] == 'pasture')
    brd = sum(p['n'] for p in lay.pens if p['tag'] == 'breeding')
    w = World()
    draw_context(w, lay, X_MIN_DRAW, 21, curtain_open=WALL_GATE)
    place_layout(w, lay)
    guides = chunk_guides((-16, 0, 16)) + notch_guides() + rect_guide(2, 13, 2, 45) + rect_guide(-14, -3, 2, 45)
    guides += [((0, 5.1, cz + 6), (X_MAX - X_MIN_DRAW + 1, 5.1, cz + 6)) for cz in (0, 16, 32, 48)]
    nm = lambda ps: ', '.join(f"{SPECIES[p['key']]['name'].lower()} {p['n']}" for p in ps)
    pc = nm([p for p in lay.pens if p['tag'] == 'pasture'])
    ic = nm([p for p in lay.pens if p['tag'] == ''])
    nb = sum(1 for p in lay.pens if p['tag'] == 'breeding')
    bc = nm([p for p in lay.pens if p['tag'] == 'breeding'])
    note = (f'Option C, 2x3 chunks: inside plot {PLOT_CHUNK_X},{PLOT_CHUNK_Z} (X {WORLD_X0}..{WORLD_X0 + 15}) plus outside column {PLOT_CHUNK_X - 1},{PLOT_CHUNK_Z} (X {WORLD_X0 - 16}..{WORLD_X0 - 1}), Z {WORLD_Z0}..{WORLD_Z0 + 47}; '
            f'paste corner {PASTE[0]}, {PASTE[1]}, {PASTE[2]}; walk Y {WALK_Y}. North (gate) at the bottom, east on the left.\n'
            f'Total animals {tot} (was {OLD_TOTAL}): pasture outside the wall {out} ({pc}), inside {tot - out - brd} ({ic}) plus {brd} in {nb} holding/breeding pens ({bc}). Group border: X 2624..2625 west, lz 0..1 north, lz 46..47 south, lx 14..15 east stay clear (gravel); the curtain wall and seam tower stay as they are; pasture usable X 2626..2637. Plot area required: 2x3 chunks = {PLOT_BLOCKS} blocks.\n' + CRAMMING +
            ' Defence: this puts the herds outside the curtain wall and needs a new gate in it; the pasture fence is a wooden line mobs can break, '
            'so light it fully and treat the wall gate as a second entrance. start species are sheep, cows and chickens only (other animals later in a ward 3 expansion), all in single oak fences (1.5 collision height stops jumping).')
    do_render(w, labels(lay), 'animal_pen_plan_c', 'Animal pens, option C: 2x3 with an outside pasture', note, guides)


if __name__ == '__main__':
    main()
