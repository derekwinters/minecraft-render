"""Animal pens, option A: same 1x3 west plot, flat and dense (one level).

Drops the 3x3 stalls and the 2-wide keeper path. A 1-wide keeper spur (lx 2) stays because every
pen must have a gate. All fences stand in the usable box lx 2..13, lz 2..45 (2-block border clear); no yard reserve.
Orientation, frame and source tags as animal_pen_plan.py (north/gate at the bottom, east on the left).
Run: python -m blockrender scenes/modular-castle/animal_pen_plan_a.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from blockrender import World, L                                           # noqa: E402
from animal_pen_common import *                                            # noqa: E402,F401,F403
from animal_pen_common import Layout, draw_context, place_layout, plot_basics, plot_labels  # noqa: E402
from animal_pen_common import do_render, summary, chunk_guides, notch_guides, rect_guide, CRAMMING, SPECIES, in_box  # noqa: E402

PLOT_BLOCKS = 16 * 48       # 1x3 chunks = 768 blocks (USER)
SPUR_X = 2                  # 1-wide keeper spur, replaces the 2-wide keeper path (CHOSEN)
PEN_X = (4, 12)             # pen interior, 9 wide: usable lx 2..13 minus spur, west fence lx 3 and east fence lx 13 (CHOSEN)
# (species, first interior lz, interior rows); fence rows sit between, first at lz 5, last at lz 45; chicken run 7 rows (was 5), sheep 11 (was 12), ONE continuous cow pen of 19 rows (the two cow pens merged, fence row between them removed) (CHOSEN, USER: one pen, continuous grass, one trough).
# Counts are the most each pen holds at its per-animal floor minimum (cramming rule); yard rows now pen floor.
# Start species only: chicken coop pen at the gate (eggs), then sheep, then cows; any later species come in a later expansion.
PENS = [('chicken', 6, 7), ('sheep', 14, 11), ('cow', 26, 19)]
CHICKENS = 12               # chickens kept roomy (~3.9 blocks each), below the 15 the floor minimum would allow (CHOSEN)
X_MIN_DRAW = -4             # drawn lx range (CHOSEN, as the current plan)
OLD_TOTAL = 69              # previous round, for the caption (USER-visible history)


def build():
    lay = Layout()
    lay.skip = lambda x, z: in_box(x, z, NOTCH)
    lay.lane(USABLE)
    plot_basics(lay)
    for key, z0, rows in PENS:
        lay.pen(key, (PEN_X[0], PEN_X[1], z0, z0 + rows - 1), gate=('w', 0), vest=True, shade=(key != 'chicken'), n=CHICKENS if key == 'chicken' else None)
    return lay


def labels(lay):
    labs = []
    for i, p in enumerate(lay.pens):
        labs.append(lay.label_pen(p, '', side='left'))
    p1 = lay.pens[0]
    labs += [
        L('Keeper spur, 1 wide: each pen has a double-gate airlock off it', lay.pt(SPUR_X, 1, 24), side='right'),
        L('Entry lane, 2 wide (lz 3..4), under the main gate', lay.pt(5, 1, 3.5), side='right'),
        L('Chicken coop: raised spruce hen house on stilts, slab step, 2 nest hoppers feeding an egg chest, 2 perches, seed feeder, large dust bath', lay.pt(6, 4, 9), side='right'),
        L('Double-gate airlock: close the outer gate before opening the inner', lay.pt(5, 2, p1['box'][2] + 0.5), side='right'),
        L('Outer pen gate from the spur (every pen); inner gate is offset in the vestibule south wall', lay.pt(3, 2, p1['box'][2] + 0.5), side='right'),
        L('Double-gate airlock: close the outer gate before opening the inner', lay.pt(5, 2, lay.pens[1]['box'][2] + 0.5), side='right'),
        L('Double-gate airlock: close the outer gate before opening the inner', lay.pt(5, 2, lay.pens[2]['box'][2] + 0.5), side='right'),
        L('Main-gate airlock: 2nd 2-wide gate; keep the main gate shut while this one is open', lay.pt(AIRLOCK_X, 2, 4), side='right'),
        L('Water trough: 2 water cauldrons (every pen)', lay.pt(p1['box'][1] - 0.5, 2, p1['box'][2]), side='right'),
        L('Lantern on fence post (2 per pen)', lay.pt(13, 3.2, p1['box'][2] - 1), side='left'),
        L('Seam tower (west)', lay.pt(-2, TOWER_H, 15.5), side='right'),
        L('West curtain wall (its 2 outer blocks of the plot are the west border)', lay.pt(-1, CURTAIN_H, 30), side='right'),
        L('South curtain wall (south border)', lay.pt(10, CURTAIN_H, 47.5), side='left'),
    ] + plot_labels(lay)
    return labs


def main():
    lay = build()
    tot = summary(lay.pens, 'A')
    area = sum(p['area'] for p in lay.pens)
    w = World()
    draw_context(w, lay, X_MIN_DRAW, 21)
    place_layout(w, lay)
    guides = chunk_guides((0, 16)) + [((0, 5.1, cz + 6), (26, 5.1, cz + 6)) for cz in (0, 16, 32, 48)] + notch_guides() + rect_guide(2, 13, 2, 45)
    cnt = ', '.join(f"{SPECIES[p['key']]['name'].lower()} {p['n']}" for p in lay.pens)
    note = (f'Option A, flat and dense, 1x3 plot (chunks {PLOT_CHUNK_X},{PLOT_CHUNK_Z}), X {WORLD_X0}..{WORLD_X0 + 15} Z {WORLD_Z0}..{WORLD_Z0 + 47}; '
            f'paste corner {PASTE[0]}, {PASTE[1]}, {PASTE[2]}; walk Y {WALK_Y}. North (gate) at the bottom, east on the left.\n'
            f'Total animals {tot} ({cnt}; was {OLD_TOTAL}). Everything stands inside the usable box lx 2..13, lz 2..45; the 2-block border around the plot stays clear (gravel). Plot area required: 1x3 chunks = {PLOT_BLOCKS} blocks (pen floor {area}). '
            f'The 24-mob cramming rule is stated below.\n' + CRAMMING +
            ' Start species are sheep, cows and chickens only (no pigs, horses or llamas): other animals come later in an expansion. Every pen fence is a single oak fence (1.5 collision height stops jumping) and every gate a single oak gate; each pen has a double-gate airlock (2x1 vestibule in its north-west corner) and the main gate has a second 2-wide gate.')
    do_render(w, labels(lay), 'animal_pen_plan_a', 'Animal pens, option A: flat and dense on the 1x3 west plot', note, guides)


if __name__ == '__main__':
    main()
