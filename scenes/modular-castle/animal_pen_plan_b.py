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
from animal_pen_common import do_render, summary, chunk_guides, notch_guides, rect_guide, CRAMMING, SPECIES  # noqa: E402

PLOT_BLOCKS = 16 * 48       # footprint 1x3 chunks = 768 blocks; two levels = 1536 block-levels (USER / derived)
DECK_OX = -30               # deck panel drawn 30 blocks west of the ground panel (CHOSEN, layout only)
DECK_H = 4                  # deck floor 4 above ground: 3 clear blocks under it + 1 deck (CHOSEN)
PEN_X = (4, 13)             # pen interior, 10 wide (CHOSEN, as option A)
SPUR_X = 2                  # 1-wide keeper spur, on both levels (CHOSEN)
YARD = (4, 13, 4, 6)        # small yard reserve 10 x 3 (CHOSEN)
STRIP = (4, 13, 44, 45)     # spare grass strip (leftover)
RAMP_X, RAMP_Z = (12, 13), (37, 41)    # animal ramp: 4 oak stairs + 1 flat run, 2 wide, climbs north (CHOSEN)
LAWN = (4, 11, 37, 42)      # ramp lawn / holding apron at the foot of the ramp (CHOSEN)
LOFT = (4, 13, 33, 35)      # hay loft on the deck, keeper storage + ramp landing (CHOSEN)
# ground: horses open air; the other three under the deck, roofed, torch-lit, straw/coarse dirt floor (no grass)
GROUND = [('horse', 4, 8, 4, 'grass_block', 'open'), ('cow', 13, 13, 7, 'coarse_dirt', 'barn'),
          ('pig', 14, 21, 7, 'coarse_dirt', 'barn'), ('chicken', 18, 29, 7, 'dirt_path', 'barn')]
# deck: grass-topped sheep pen and a plank-floored chicken loft
DECK = [('sheep', 22, 13, 11, 'grass_block', 'deck'), ('chicken', 18, 25, 7, 'oak_planks', 'deck')]
YARD_ITEMS = {(13, 4): 'water_cauldron', (13, 5): 'water_cauldron', (12, 4): 'barrel', (12, 5): 'chest',
              (11, 4): 'composter', (10, 4): 'composter', (11, 5): 'crafting_table', (13, 6): 'hay_block',
              (12, 6): 'hay_block'}


def ground():
    lay = Layout()
    lay.lane((2, 13, 2, 45))
    for x in range(NOTCH[0], NOTCH[1] + 1):
        for z in range(NOTCH[2], NOTCH[3] + 1):
            lay.cells.pop((x, z), None)
    plot_basics(lay)
    lay.fence_line(FENCE_E_X, FENCE_N_Z, FENCE_E_X, 7)
    lay.lane(YARD, 'gravel')
    for (x, z), b in YARD_ITEMS.items():
        lay.put(x, z, 1, b)
    for x in range(LAWN[0], LAWN[1] + 1):
        for z in range(LAWN[2], LAWN[3] + 1):
            lay.floor(x, z, 'grass_block')
    for x in range(STRIP[0], STRIP[1] + 1):
        for z in range(STRIP[2], STRIP[3] + 1):
            lay.floor(x, z, 'grass_block')
    lay.fence_line(3, 36, 14, 36)
    lay.fence_line(3, 43, 14, 43)
    lay.fence_line(3, 36, 3, 43)
    lay.fence_line(14, 36, 14, 43)
    lay.gate(3, 38, 'z')
    for i, (key, n, z0, rows, fl, kind) in enumerate(GROUND):
        lay.pen(key, (PEN_X[0], PEN_X[1], z0, z0 + rows - 1), n, gate=('w', 1), tall=(key == 'horse'),
                floor=fl, kind=kind, shade=(kind == 'open'))
    for x in range(RAMP_X[0], RAMP_X[1] + 1):
        for z in range(RAMP_Z[0], RAMP_Z[1] + 1):
            lay.put(x, z, 1, 'oak_stairs' if z < RAMP_Z[1] else 'oak_slab')
    for z in range(RAMP_Z[0], RAMP_Z[1] + 1):
        lay.fence.add((11, z))
    lay.lanterns += [(14, 38), (11, 41)]
    return lay


def deck():
    lay = Layout(DECK_OX)
    lay.lane((SPUR_X, SPUR_X, 13, 36), 'oak_planks')
    lay.lane(LOFT, 'oak_planks')
    for x, z in ((12, 33), (13, 33), (4, 35), (5, 35), (4, 34)):
        lay.put(x, z, 1, 'hay_block')
    lay.put(8, 34, 1, 'chest')
    lay.put(9, 34, 1, 'barrel')
    lay.fence_line(3, 32, 14, 32)
    lay.fence_line(3, 36, 11, 36)
    lay.gate(12, 36, 'x')
    lay.gate(13, 36, 'x')
    lay.fence_line(3, 32, 3, 36)
    lay.fence_line(14, 32, 14, 36)
    for i, (key, n, z0, rows, fl, kind) in enumerate(DECK):
        lay.pen(key, (PEN_X[0], PEN_X[1], z0, z0 + rows - 1), n, gate=('w', 1), floor=fl, kind=kind, num=5 + i)
    lay.lane((SPUR_X, SPUR_X, 36, 36), 'oak_planks')
    lay.lanterns += [(14, 32), (14, 36), (3, 36)]
    return lay


def labels(g, d):
    labs = []
    for p in g.pens:
        extra = {'horse': '2-high fence, open sky', 'cow': 'roofed barn, torch-lit', 'pig': 'roofed barn, torch-lit',
                 'chicken': 'roofed barn, torch-lit'}[p['key']]
        labs.append(g.label_pen(p, 'GROUND, ' + extra, side='left'))
    labs.append(d.label_pen(d.pens[0], 'DECK +4, grass-topped, open sky', side='right'))
    labs.append(d.label_pen(d.pens[1], 'DECK +4, plank loft, roofed + torches', side='right'))
    labs += [
        L('GROUND level (plot at X 2640..2655)', g.pt(8, 1, 46.5), side='left'),
        L('UPPER DECK +4 (same footprint, drawn 30 blocks west)', d.pt(8, 1, 10), side='right'),
        L('Animal ramp: 4 oak stairs + slab run, 2 wide, fenced both sides; animals walk 1 block per step', g.pt(12.5, 2, 39), side='left'),
        L('Ramp top: 2-wide gate into the deck loft', d.pt(12.5, 2, 36), side='right'),
        L('Hay loft + keeper store (chest, barrel, hay)', d.pt(8, 2, 34), side='right'),
        L('Keeper stair: 1-wide spur continues up on a plank deck', d.pt(2, 1, 24), side='right'),
        L('Ramp lawn / holding apron, gate from the spur', g.pt(7, 1, 40), side='right'),
        L('Keeper spur, 1 wide (ground)', g.pt(2, 1, 12), side='right'),
        L('Entry lane under the main gate; yard reserve 10x3 above it', g.pt(8, 1, 2.5), side='right'),
        L('Spare grass strip 10x2', g.pt(8, 1, 44.5), side='right'),
        L('Water trough: 2 water cauldrons (every pen)', g.pt(12.5, 2, 8), side='right'),
        L('Deck edge: 2-block fence (fence + trapdoor lip) all round', d.pt(14, 2, 20), side='left'),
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
    guides = rect_guide(3, 14, 12, 36) + chunk_guides((0, 16)) + chunk_guides((0, 16), DECK_OX)
    guides += [((0, 5.1, cz + 6), (26, 5.1, cz + 6)) for cz in (0, 16, 32, 48)]
    guides += [((X_MAX + 1 - DECK_OX - 26 + 4, 5.1, cz + 6), (X_MAX + 1 - DECK_OX + 4, 5.1, cz + 6)) for cz in (0, 16, 32, 48)] if False else []
    chickens = sum(p['n'] for p in g.pens + d.pens if p['key'] == 'chicken')
    note = (f'Option B, two levels on the 1x3 plot (chunks 165,-11..-13), X {WORLD_X0}..{WORLD_X0 + 15} Z {WORLD_Z0}..{WORLD_Z0 + 47}; '
            f'paste corner {PASTE[0]}, {PASTE[1]}, {PASTE[2]}; walk Y {WALK_Y}; deck floor at Y {WALK_Y + DECK_H}. Dashed box on the ground panel = deck footprint above.\n'
            f'Total animals {tg + td} (ground {tg}: horses 4, cows 13, pigs 14, chickens 18; deck {td}: sheep 22, chickens 18; chickens {chickens} in all). '
            f'Plot area required: footprint 1x3 chunks = {PLOT_BLOCKS} blocks, two levels = {2 * PLOT_BLOCKS} block-levels.\n' + CRAMMING +
            ' Stacked levels do not add up: cramming counts one block volume, so each pen is judged on its own floor.\n'
            'Rule risks: animals fall 4 blocks off the deck (about 1 heart damage; chickens take none), so the deck edge needs a 2-high fence with a trapdoor lip; '
            'fences are 1.5 high and sheep, cows, pigs and chickens cannot jump them; animals climb slabs/stairs (1 block per step) but never ladders; '
            'roofed barn and loft pens need torches or lanterns every 5 blocks (light 8+) so hostile mobs cannot spawn; grass only stays alive under open sky, so the barn floors are coarse dirt/straw and fed by hay; '
            'the ruler shows the ground panel only (the deck panel is the same plan shifted 30 blocks west); keep ceilings 3 blocks clear (cobweb-free) so cows and horses do not suffocate or get stuck.')
    do_render(w, labels(g, d), 'animal_pen_plan_b', 'Animal pens, option B: two levels on the 1x3 west plot', note, guides)


if __name__ == '__main__':
    main()
