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
OUT_X = (-16, -1)           # outside chunk column lx (X 2624..2639) (USER / MAP)
X_MIN_DRAW = -20            # drawn lx range (CHOSEN)
WALL_GATE = (-2, 1, 30, 31)  # NEW 2-wide opening through the 4-thick west curtain, lz 30..31 = Z -178..-177 (CHOSEN, needs a new gate)
OUT_FENCE_X, OUT_FENCE_NZ, OUT_FENCE_SZ = -16, 1, 46   # outer pasture fence at the chunk edge, north fence row, south fence row (CHOSEN)
OUT_LANE = (-15, -14)       # 2-wide drive lane along the west edge of the pasture (CHOSEN)
OUT_X_PEN = (-12, -5)       # pasture pen interior, 8 wide; ring at lx -13 (lane side) and -4 (wall side) (CHOSEN)
DRIVE_LANE_Z = (30, 31)     # east-west drive lane from the new wall gate to the west lane, and inside to the plot lane (CHOSEN)
PEN_X = (4, 13)             # inside pen interior, 10 wide (CHOSEN, as option A)
YARD = (4, 13, 4, 6)        # small yard reserve 10 x 3 (CHOSEN)
# outside pasture pens: (species, count, first interior lz, rows)
OUTSIDE = [('cow', 20, 2, 15), ('sheep', 20, 18, 11), ('horse', 6, 33, 7), ('llama', 4, 41, 5)]
# inside plot: pigs, chickens, four breeding pens around the central lane
INSIDE = [('pig', 12, 8, 7), ('chicken', 20, 16, 8)]
YARD_ITEMS = {(13, 4): 'water_cauldron', (13, 5): 'water_cauldron', (12, 4): 'barrel', (12, 5): 'chest',
              (11, 4): 'composter', (10, 4): 'composter', (11, 5): 'crafting_table', (13, 6): 'hay_block',
              (12, 6): 'hay_block'}


def solid(x, z):
    return any(in_box(x, z, b) for b in (CURTAIN_W, SEAM_TOWER, CORNER_TOWER))


def build():
    lay = Layout()
    lay.skip = solid
    lay.lane((2, 13, 2, 45))
    for x in range(NOTCH[0], NOTCH[1] + 1):
        for z in range(NOTCH[2], NOTCH[3] + 1):
            lay.cells.pop((x, z), None)
    plot_basics(lay)
    lay.fence_line(FENCE_E_X, FENCE_N_Z, FENCE_E_X, 7)
    lay.lane(YARD, 'gravel')
    for (x, z), b in YARD_ITEMS.items():
        lay.put(x, z, 1, b)
    lay.lane((2, 13, DRIVE_LANE_Z[0], DRIVE_LANE_Z[1]))
    # inside pens
    for key, n, z0, rows in INSIDE:
        lay.pen(key, (4, 13, z0, z0 + rows - 1), n, gate=('w', 1))
    lay.pen('cow', (4, 8, 25, 28), 3, gate=('w', 1), num=3, tag='breeding')
    lay.pen('sheep', (10, 13, 25, 28), 3, gate=('s', 1), num=4, tag='breeding', shade=False)
    lay.pen('horse', (4, 8, 33, 43), 3, gate=('w', 1), tall=True, num=5, tag='breeding', shade=False)
    lay.pen('llama', (10, 13, 33, 43), 3, gate=('n', 1), num=6, tag='breeding', shade=False)
    lay.fence_line(FENCE_E_X, 7, FENCE_E_X, 43)
    # outside pasture
    lay.lane((OUT_LANE[0], OUT_LANE[1], 2, 45))
    lay.lane((OUT_LANE[0], -3, DRIVE_LANE_Z[0], DRIVE_LANE_Z[1]))
    lay.fence_line(OUT_FENCE_X, OUT_FENCE_NZ, -3, OUT_FENCE_NZ)
    lay.fence_line(OUT_FENCE_X, OUT_FENCE_NZ, OUT_FENCE_X, OUT_FENCE_SZ)
    lay.fence_line(OUT_FENCE_X, OUT_FENCE_SZ, -5, OUT_FENCE_SZ)
    for i, (key, n, z0, rows) in enumerate(OUTSIDE):
        lay.pen(key, (OUT_X_PEN[0], OUT_X_PEN[1], z0, z0 + rows - 1), n, gate=('w', 1),
                tall=(key in ('horse', 'llama')), num=7 + i, tag='pasture')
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
        extra = {'pasture': 'OUTSIDE pasture', 'breeding': 'breeding pen (pair + baby)'}.get(p['tag'], 'inside the wall')
        if p['key'] in ('horse', 'llama'):
            extra += ', 2-high fence'
        side = 'right' if p['tag'] == 'pasture' else 'left'
        labs.append(lay.label_pen(p, extra, side=side))
    p9 = [p for p in lay.pens if p['tag'] == 'pasture'][0]
    labs += [
        L('NEW 2-wide gate through the west curtain wall (needs a gatehouse or portcullis; wall opening 4 deep)', lay.pt(-0.5, 2, 30.5), side='right'),
        L('Pasture drive lane, 2 wide, from the new gate west to the lane along the pasture edge', lay.pt(-8, 1, 30.5), side='right'),
        L('Pasture lane, 2 wide: every pasture gate opens onto it', lay.pt(-14.5, 1, 22), side='right'),
        L('Outer pasture fence on the chunk line (X 2624)', lay.pt(-16, 2, 10), side='right'),
        L('Central lane inside, 2 wide: continues the drive lane to the keeper spur', lay.pt(8, 1, 30.5), side='left'),
        L('Keeper spur, 1 wide: pen gates open onto it', lay.pt(2, 1, 12), side='right'),
        L('Entry lane under the main gate; yard reserve 10x3 above it', lay.pt(8, 1, 2.5), side='left'),
        L('Seam tower (stays; closes the pasture fence)', lay.pt(-3, TOWER_H, 15.5), side='right'),
        L('Corner tower; its 2x2 notch stays empty', lay.pt(2.5, 1, 44.5), side='right'),
        L('West curtain wall (4 thick)', lay.pt(-1, CURTAIN_H, 10), side='right'),
        L('Wall-side strip 1 wide (outside the wall)', lay.pt(-3, 1, 8), side='right'),
        L('OUTSIDE chunk column 164,-13..-11 (X 2624..2639)', lay.pt(-10, 1, -3), side='right'),
        L('Water trough: 2 water cauldrons (every pen)', lay.pt(-5.5, 2, 2), side='right'),
        L('Lantern on fence post (2 per pen)', lay.pt(-4, 3.2, 1), side='right'),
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
    guides = chunk_guides((-16, 0, 16)) + notch_guides()
    guides += [((0, 5.1, cz + 6), (X_MAX - X_MIN_DRAW + 1, 5.1, cz + 6)) for cz in (0, 16, 32, 48)]
    note = (f'Option C, 2x3 chunks: inside plot 165,-11..-13 (X {WORLD_X0}..{WORLD_X0 + 15}) plus outside column 164,-13..-11 (X {WORLD_X0 - 16}..{WORLD_X0 - 1}), Z {WORLD_Z0}..{WORLD_Z0 + 47}; '
            f'paste corner {PASTE[0]}, {PASTE[1]}, {PASTE[2]}; walk Y {WALK_Y}. North (gate) at the bottom, east on the left.\n'
            f'Total animals {tot}: pasture outside the wall {out} (cows 20, sheep 20, horses 6, llamas 4), inside {tot - out - brd} (pigs 12, chickens 20) plus {brd} in four breeding pens '
            f'(pair + baby). Plot area required: 2x3 chunks = {PLOT_BLOCKS} blocks. Llamas are drawn as dark sheep stand-ins.\n' + CRAMMING +
            ' Defence: this puts the herds outside the curtain wall and needs a new gate in it; the pasture fence is a wooden line mobs can break, '
            'so light it fully and treat the wall gate as a second entrance. Horses and llamas get a 2-high fence.')
    do_render(w, labels(lay), 'animal_pen_plan_c', 'Animal pens, option C: 2x3 with an outside pasture', note, guides)


if __name__ == '__main__':
    main()
