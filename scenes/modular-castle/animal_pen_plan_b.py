"""Animal pens, option B: same 1x3 west plot, two levels (ground + raised deck).

Two top-down panels in one image: GROUND level (left, at the plot) and UPPER DECK (right, same plan shifted
30 blocks west). Deck floor is 4 blocks up; the ground pens under it are roofed barn pens.
Orientation, frame and source tags as animal_pen_plan.py (north/gate at the bottom, east on the left).
Run: python -m blockrender scenes/modular-castle/animal_pen_plan_b.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from blockrender import World, L                                           # noqa: E402
from animal_pen_common import *                                            # noqa: E402,F401,F403
from animal_pen_common import Layout, draw_context, place_layout, plot_basics, plot_labels  # noqa: E402
from animal_pen_common import do_render, summary, chunk_guides, notch_guides, rect_guide, CRAMMING, SPECIES, in_box  # noqa: E402

PLOT_BLOCKS = 16 * 48       # footprint 1x3 chunks = 768 blocks; two levels = 1536 block-levels (USER / derived)
DECK_OX = -30               # deck panel drawn 30 blocks west of the ground panel (CHOSEN, layout only)
DECK_H = 4                  # deck floor 4 above ground: 3 clear blocks under it + 1 deck (CHOSEN)
PEN_X = (4, 12)             # pen interior, 9 wide (CHOSEN, as option A)
SPUR_X = 2                  # 1-wide keeper spur, on both levels (CHOSEN)
OLD_TOTAL = 107              # previous round (caption only)
RAMP_X, RAMP_Z = (11, 12), (36, 40)    # animal ramp: 4 oak stairs + 1 flat run, 2 wide, climbs north (CHOSEN)
LAWN = (4, 12, 36, 44)      # ramp lawn / holding apron at the foot of the ramp (CHOSEN)
LOFT = (4, 12, 32, 34)      # hay loft on the deck, keeper storage + ramp landing (CHOSEN)
# ground: coop pen near the gate in open air (eggs are easy to collect), then two roofed, torch-lit cow barns under the deck
# (coarse dirt/straw floor, cows >=5 blocks each); the second is the calving / holding stall, stocked lighter (CHOSEN)
GROUND = [('chicken', 6, 5, 'grass_block', 'open', None), ('cow', 12, 11, 'coarse_dirt', 'barn', None),
          ('cow', 24, 11, 'coarse_dirt', 'barn', 10)]
# deck lz 11..31: grass-topped sheep pen and a smaller lamb / holding pen, both open sky (sheep >=3 blocks each)
DECK = [('sheep', 12, 11, 'grass_block', 'deck', None), ('sheep', 24, 7, 'grass_block', 'deck', None)]


def ground():
    lay = Layout()
    lay.skip = lambda x, z: in_box(x, z, NOTCH)
    lay.lane(USABLE)
    plot_basics(lay)
    for x in range(LAWN[0], LAWN[1] + 1):
        for z in range(LAWN[2], LAWN[3] + 1):
            lay.floor(x, z, 'grass_block')
    lay.fence_line(3, 35, 3, 45)
    lay.fence_line(3, 45, 13, 45)
    lay.gate(3, 38, 'z')
    for key, z0, rows, fl, kind, n in GROUND:
        lay.pen(key, (PEN_X[0], PEN_X[1], z0, z0 + rows - 1), gate=('w', 1), floor=fl, kind=kind, n=n,
                shade=False, tag='holding' if n else '')
    for x in range(RAMP_X[0], RAMP_X[1] + 1):
        for z in range(RAMP_Z[0], RAMP_Z[1] + 1):
            lay.put(x, z, 1, 'oak_stairs' if z < RAMP_Z[1] else 'oak_slab')
    for z in range(RAMP_Z[0], RAMP_Z[1] + 1):
        lay.fence.add((10, z))
    lay.lanterns += [(13, 38), (10, 38)]
    return lay


def deck():
    lay = Layout(DECK_OX)
    lay.lane((SPUR_X, SPUR_X, 12, 35), 'oak_planks')
    lay.lane(LOFT, 'oak_planks')
    for x, z in ((11, 32), (12, 32), (4, 34), (5, 34), (4, 33)):
        lay.put(x, z, 1, 'hay_block')
    lay.put(8, 33, 1, 'chest')
    lay.put(9, 33, 1, 'barrel')
    lay.fence_line(3, 35, 10, 35)
    lay.gate(11, 35, 'x')
    lay.gate(12, 35, 'x')
    lay.fence_line(13, 31, 13, 35)
    lay.fence_line(13, 35, 13, 35)
    lay.fence_line(3, 31, 3, 35)
    for i, (key, z0, rows, fl, kind, n) in enumerate(DECK):
        lay.pen(key, (PEN_X[0], PEN_X[1], z0, z0 + rows - 1), gate=('w', 1), floor=fl, kind=kind, num=4 + i)
    lay.lanterns += [(13, 35), (3, 35)]
    return lay


def labels(g, d):
    labs = []
    for p in g.pens:
        extra = {'chicken': 'open sky, coop roofed', 'cow': 'roofed barn, torch-lit'}[p['key']]
        if p['tag'] == 'holding':
            extra += ', calving / holding stall'
        labs.append(g.label_pen(p, 'GROUND, ' + extra, side='left'))
    labs.append(d.label_pen(d.pens[0], 'DECK +4, grass-topped, open sky', side='right'))
    labs.append(d.label_pen(d.pens[1], 'DECK +4, lamb / holding pen, open sky', side='right'))
    labs.append(L('Chicken coop: raised spruce hen house on stilts, slab step, 2 nest hoppers feeding an egg chest, perch, seed feeder, dust bath', g.pt(6, 4, 9), side='right'))
    labs += [
        L('GROUND level (plot at X 2640..2655)', g.pt(8, 1, 40.5), side='left'),
        L('UPPER DECK +4 (same footprint, drawn 30 blocks west)', d.pt(8, 1, 10), side='right'),
        L('Animal ramp: 4 oak stairs + slab run, 2 wide, fenced both sides; animals walk 1 block per step', g.pt(11.5, 2, 38), side='left'),
        L('Ramp top: 2-wide gate into the deck loft', d.pt(11.5, 2, 35), side='right'),
        L('Hay loft + keeper store (chest, barrel, hay)', d.pt(8, 2, 33), side='right'),
        L('Keeper stair: 1-wide spur continues up on a plank deck', d.pt(2, 1, 24), side='right'),
        L('Ramp lawn / holding apron, gate from the spur', g.pt(7, 1, 42), side='right'),
        L('Keeper spur, 1 wide (ground)', g.pt(2, 1, 12), side='right'),
        L('Entry lane (lz 3..4) under the main gate, service spot beside it', g.pt(5, 1, 3.5), side='right'),
        L('Water trough: 2 water cauldrons (every pen)', g.pt(11.5, 2, 6), side='right'),
        L('Deck edge: 2-block fence (fence + trapdoor lip) all round', d.pt(13, 2, 20), side='left'),
        L('Seam tower (west)', g.pt(-2, TOWER_H, 15.5), side='right'),
        L('West curtain wall', g.pt(-1, CURTAIN_H, 30), side='right'),
    ] + plot_labels(g)
    return labs


def main():
    g, d = ground(), deck()
    tg = summary(g.pens, 'B ground')
    td = summary(d.pens, 'B deck')
    w = World()
    draw_context(w, g, -4, 21)
    draw_context(w, d, -4, 21)
    place_layout(w, g)
    place_layout(w, d)
    # ground-level deck footprint, dashed; chunk lines on both panels
    guides = rect_guide(3, 13, 11, 35) + rect_guide(2, 13, 2, 45) + chunk_guides((0, 16)) + chunk_guides((0, 16), DECK_OX)
    guides += [((0, 5.1, cz + 6), (26, 5.1, cz + 6)) for cz in (0, 16, 32, 48)]
    guides += [((X_MAX + 1 - DECK_OX - 26 + 4, 5.1, cz + 6), (X_MAX + 1 - DECK_OX + 4, 5.1, cz + 6)) for cz in (0, 16, 32, 48)] if False else []
    gc = ', '.join(f"{SPECIES[p['key']]['name'].lower()} {p['n']}" for p in g.pens)
    dc = ', '.join(f"{SPECIES[p['key']]['name'].lower()} {p['n']}" for p in d.pens)
    note = (f'Option B, two levels on the 1x3 plot (chunks {PLOT_CHUNK_X},{PLOT_CHUNK_Z}), X {WORLD_X0}..{WORLD_X0 + 15} Z {WORLD_Z0}..{WORLD_Z0 + 47}; '
            f'paste corner {PASTE[0]}, {PASTE[1]}, {PASTE[2]}; walk Y {WALK_Y}; deck floor at Y {WALK_Y + DECK_H}. Dashed box on the ground panel = deck footprint above.\n'
            f'Total animals {tg + td} (was {OLD_TOTAL}; ground {tg}: {gc}; deck {td}: {dc}). '
            f'Everything stands inside the usable box lx 2..13, lz 2..45; the 2-block border around the plot stays clear (gravel). Plot area required: footprint 1x3 chunks = {PLOT_BLOCKS} blocks, two levels = {2 * PLOT_BLOCKS} block-levels.\n' + CRAMMING +
            ' Stacked levels do not add up: cramming counts one block volume, so each pen is judged on its own floor.\n'
            'Rule risks: animals fall 4 blocks off the deck (about 1 heart damage; chickens take none), so the deck edge needs a 2-high fence with a trapdoor lip; '
            'oak fences (1.5 collision height) stop jumping and sheep, cows and chickens cannot jump them; animals climb slabs/stairs (1 block per step) but never ladders; '
            'roofed cow barns need torches or lanterns every 5 blocks (light 8+) so hostile mobs cannot spawn; grass only stays alive under open sky, so the barn floors are coarse dirt/straw and fed by hay; start species are sheep, cows and chickens only (other animals later in a ward 3 expansion); '
            'the ruler shows the ground panel only (the deck panel is the same plan shifted 30 blocks west); keep ceilings 3 blocks clear (cobweb-free) so cows do not suffocate or get stuck.')
    do_render(w, labels(g, d), 'animal_pen_plan_b', 'Animal pens, option B: two levels on the 1x3 west plot', note, guides)


if __name__ == '__main__':
    main()
