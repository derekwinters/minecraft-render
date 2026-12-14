"""Animal pens, option A: same 1x3 west plot, flat and dense (one level).

Drops the 3x3 stalls and the 2-wide keeper path. A 1-wide keeper spur (lx 2) stays because every
pen must have a gate; pens grow to 10 wide and trade the stall space for more animals.
Orientation, frame and source tags as animal_pen_plan.py (north/gate at the bottom, east on the left).
Run: python -m blockrender scenes/modular-castle/animal_pen_plan_a.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from blockrender import World, L                                           # noqa: E402
from animal_pen_common import *                                            # noqa: E402,F401,F403
from animal_pen_common import Layout, draw_context, place_layout, plot_basics, plot_labels  # noqa: E402
from animal_pen_common import do_render, summary, chunk_guides, notch_guides, CRAMMING, SPECIES  # noqa: E402

PLOT_BLOCKS = 16 * 48       # 1x3 chunks = 768 blocks (USER)
SPUR_X = 2                  # 1-wide keeper spur, replaces the 2-wide keeper path (CHOSEN)
PEN_X = (4, 13)             # pen interior, 10 wide, full usable width minus spur and its fence (CHOSEN)
ENTRY_LANE = (2, 13, 2, 3)  # 2-wide east-west entry lane under the gate (USER, as current plan)
YARD = (4, 13, 4, 6)        # small yard reserve 10 x 3 (CHOSEN, was 10 x 4)
STRIP = (4, 13, 44, 45)     # spare grass strip, 10 x 2, for a later pen (leftover of the layout)
# (species, count, first interior lz, interior rows); fence rows sit between (CHOSEN, floor/animal from cramming rule)
PENS = [('horse', 4, 8, 4), ('chicken', 16, 13, 6), ('cow', 12, 20, 7), ('sheep', 14, 28, 7), ('pig', 12, 36, 7)]
YARD_ITEMS = {(13, 4): 'water_cauldron', (13, 5): 'water_cauldron', (12, 4): 'barrel', (12, 5): 'chest',
              (11, 4): 'composter', (10, 4): 'composter', (11, 5): 'crafting_table', (13, 6): 'hay_block',
              (12, 6): 'hay_block'}
X_MIN_DRAW = -4             # drawn lx range (CHOSEN, as the current plan)


def build():
    lay = Layout()
    lay.lane((USABLE[0], USABLE[1], USABLE[2], USABLE[3]))
    for x in range(NOTCH[0], NOTCH[1] + 1):
        for z in range(NOTCH[2], NOTCH[3] + 1):
            lay.cells.pop((x, z), None)
    plot_basics(lay)
    lay.fence_line(FENCE_E_X, FENCE_N_Z, FENCE_E_X, 7)
    lay.lane(YARD, 'gravel')
    for (x, z), b in YARD_ITEMS.items():
        lay.put(x, z, 1, b)
    for x in range(STRIP[0], STRIP[1] + 1):
        for z in range(STRIP[2], STRIP[3] + 1):
            lay.floor(x, z, 'grass_block')
    for key, n, z0, rows in PENS:
        lay.pen(key, (PEN_X[0], PEN_X[1], z0, z0 + rows - 1), n, gate=('w', 1), tall=(key == 'horse'))
    return lay


def labels(lay):
    labs = []
    for i, p in enumerate(lay.pens):
        extra = ''
        if p['key'] == 'horse':
            extra = '2-high fence (cobble wall + oak fence)'
        labs.append(lay.label_pen(p, extra, side='left'))
    p1 = lay.pens[0]
    labs += [
        L('Keeper spur, 1 wide: one 1-wide gate per pen opens onto it', lay.pt(SPUR_X, 1, 24), side='right'),
        L('Entry lane, 2 wide, under the main gate', lay.pt(11, 1, 2.5), side='right'),
        L('Yard reserve 10x3 (service spot: trough, barrel, chest, composters)', lay.pt(8, 1, 5), side='right'),
        L('Spare grass strip 10x2 (lz 44..45)', lay.pt(8, 1, 44.5), side='right'),
        L('Pen gate (1-wide fence gate on the spur side, every pen)', lay.pt(3, 2, p1['box'][2] + 1), side='right'),
        L('Water trough: 2 water cauldrons (every pen)', lay.pt(p1['box'][1] - 0.5, 2, p1['box'][2]), side='right'),
        L('Lantern on fence post (2 per pen)', lay.pt(14, 3.2, p1['box'][2] - 1), side='left'),
        L('Seam tower (west)', lay.pt(-2, TOWER_H, 15.5), side='right'),
        L('West curtain wall', lay.pt(-1, CURTAIN_H, 30), side='right'),
        L('South curtain wall', lay.pt(10, CURTAIN_H, 47.5), side='left'),
    ] + plot_labels(lay)
    return labs


def main():
    lay = build()
    tot = summary(lay.pens, 'A')
    area = sum(p['area'] for p in lay.pens)
    w = World()
    draw_context(w, lay, X_MIN_DRAW, 21)
    place_layout(w, lay)
    guides = chunk_guides((0, 16)) + [((0, 5.1, cz + 6), (26, 5.1, cz + 6)) for cz in (0, 16, 32, 48)] + notch_guides()
    cnt = ', '.join(f"{SPECIES[p['key']]['name'].lower()} {p['n']}" for p in lay.pens)
    note = (f'Option A, flat and dense, 1x3 plot (chunks 165,-11..-13), X {WORLD_X0}..{WORLD_X0 + 15} Z {WORLD_Z0}..{WORLD_Z0 + 47}; '
            f'paste corner {PASTE[0]}, {PASTE[1]}, {PASTE[2]}; walk Y {WALK_Y}. North (gate) at the bottom, east on the left.\n'
            f'Total animals {tot} ({cnt}). Plot area required: 1x3 chunks = {PLOT_BLOCKS} blocks (pen floor {area}). '
            f'The 24-mob cramming rule is stated below.\n' + CRAMMING +
            ' Horses jump 1.5 blocks: 2-high fence on their pen; all others 1.5-high oak fence. Chicken floor count includes the coop and dust bath space they use.')
    do_render(w, labels(lay), 'animal_pen_plan_a', 'Animal pens, option A: flat and dense on the 1x3 west plot', note, guides)


if __name__ == '__main__':
    main()
