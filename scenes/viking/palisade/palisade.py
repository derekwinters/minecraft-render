"""Viking palisade, gate and watchtower: one straight segment of the village's defence.

    python -m blockrender scenes/viking/palisade/palisade.py

    out/viking_palisade_iso_field.png    from the field side (front-left): logs, gate hood, tower
    out/viking_palisade_iso_inside.png   from inside (back-left): the fighting walk, open leaves, ladder
    out/viking_palisade_front.png        field-side elevation with block rulers
    out/viking_palisade_plan.png         plan from above

The field side is the front (z < 0); the palisade line is z = 0 and the
village is behind it (+z). Every dimension is an ESTIMATE.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import viking_kit as K                                        # noqa: E402
from blockrender import World, render, iso, ortho, L, Style   # noqa: E402

# ---------------------------------------------------------------- dimensions
RUN = 31             # ESTIMATE: length of the segment shown, along x
GATE_W = 4           # ESTIMATE: clear opening, wide enough for a cart
GATE_H = 4           # ESTIMATE: clear opening height (lintel at y=5)
TOWER = 5            # ESTIMATE: watchtower post square
TOWER_DECK = 8       # ESTIMATE: deck row (walking surface y=9)
TOWER_OFF = 4        # ESTIMATE: tower's left posts 4 right of the gate centre, 2 behind the palisade
LABEL_SIZE = 24      # view only
SC_ISO = 34          # view only: px per block
OUT = 'out'
STYLE = Style(label_size=LABEL_SIZE, ao=0.30)


def build():
    w = World()
    x0 = -(RUN // 2)
    x1 = x0 + RUN - 1
    K.ground(w, x0 - 2, x1 + 2, -6, 10)
    for x in range(x0 - 2, x1 + 3):           # a ditch-side strip of coarse earth outside
        for z in (-2, -1):
            w.put(x, 0, z, 'coarse_dirt')
    cells = [(x, 0) for x in range(x0, x1 + 1)]
    gaps = [(x, 0) for x in range(-(GATE_W // 2) - 1, -(GATE_W // 2) + GATE_W + 1)]
    walk = K.palisade(w, cells, inside=lambda x, z: z > 0, gaps=gaps)
    g = K.gate(w, 0, 0, width=GATE_W, height=GATE_H)
    # the road through the gate
    for x in range(g['xl'], g['xr'] + 1):
        for z in range(-6, 11):
            w.put(x, 0, z, 'dirt_path')
    # ladders up to the walk on both sides
    for lx in (x0 + 3, x1 - 3):
        for y in range(1, K.PAL_WALK_Y + 1):
            w.put(lx, y, 2, 'ladder', wall='-z')
    tx0 = TOWER_OFF
    t = K.watchtower(w, tx0, 2, size=TOWER, deck=TOWER_DECK)
    return w, {'x0': x0, 'x1': x1, 'gate': g, 'tower': (tx0, 2), 't': t, 'walk': walk}


world, info = build()


def main():
    os.makedirs(OUT, exist_ok=True)
    w, i = world, info
    g, (tx, tz) = i['gate'], i['tower']
    note = (f'Logs y=1..{K.PAL_HEIGHT} (every other log a row taller, with a fence tip), fighting walk at y={K.PAL_WALK_Y + 1}, '
            f'gate {GATE_W} x {GATE_H}, tower deck y={TOWER_DECK + 1}. All sizes ESTIMATE (design concept).')
    tm = tx + TOWER // 2
    render(w, iso('front-left', yaw=35), f'{OUT}/viking_palisade_iso_field.png', style=STYLE, scale=SC_ISO,
           title='Viking palisade and gate: from the field side', note=note, refine=True, labels=[
               L('Spruce logs, every other one taller with a sharpened tip', (i['x0'] + 4.5, 4, 0), 'left'),
               L('Cobble footing', (i['x0'] + 2.5, 0.5, 0), 'left'),
               L('Gate: dark oak posts, stripped-log lintel, gabled hood', (g['xl'] + 0.5, g['top'] + 2, -1), 'left'),
               L('Red banners on the gate posts', (g['xl'] - 0.5, g['top'] - 1.5, -0.9), 'left'),
               L('Watchtower: deck at y=%d, fence rail, hipped roof' % (TOWER_DECK + 1), (tm + 0.5, TOWER_DECK + 2, tz - 1), 'right'),
               L('Gilded finial', (tm + 0.5, TOWER_DECK + 9.5, tz + 2.5), 'right'),
               L('Plank leaves, shown swung open', (g['xr'] + 0.5, 2.5, 1.5), 'right'),
           ])
    render(w, iso('back-left', yaw=40), f'{OUT}/viking_palisade_iso_inside.png', style=STYLE, scale=SC_ISO,
           title='Viking palisade and gate: from inside', note=note, refine=True, labels=[
               L('Fighting walk: top slabs on fence posts', (i['x0'] + 8.5, K.PAL_WALK_Y + 1, 1.5), 'right'),
               L('Ladder up to the walk', (i['x0'] + 3.5, 2, 2), 'right'),
               L('Tower ladder', (tm + 0.5, 4, tz + TOWER - 1 + 1), 'left'),
               L('Gate leaves open against the palisade', (g['xl'] + 0.5, 2.5, 2.5), 'right'),
           ])
    render(w, ortho('front'), f'{OUT}/viking_palisade_front.png', style=STYLE, ruler=True, grid=True, scale=28,
           title='Viking palisade and gate: field-side elevation', note=note, labels=[
               L('Fence tips', (i['x0'] + 6.5, K.PAL_HEIGHT + 1.5, 0), 'left'),
               L('Gate opening %d x %d' % (GATE_W, GATE_H), (0, 2.5, 0), 'left'),
               L('Tower deck y=%d' % (TOWER_DECK + 1), (tx + TOWER + 0.5, TOWER_DECK + 0.5, 0), 'right'),
           ])
    render(w, ortho('top'), f'{OUT}/viking_palisade_plan.png', style=STYLE, ruler=True, grid=True,
           title='Viking palisade and gate: plan (field side at the bottom)', note=note, labels=[
               L('Palisade line', (i['x0'] + 4.5, 7, 0.5), 'left'),
               L('Walk behind it', (i['x0'] + 6.5, 7, 1.5), 'left'),
               L('Gate', (0, 7, 0.5), 'left'),
               L('Watchtower', (tm + 0.5, 14, tz + 2.5), 'right'),
           ])


if __name__ == '__main__':
    main()
