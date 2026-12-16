"""Timber covered bridge (concept): renders of the short and the long span.

    python -m blockrender scenes/greymantle/bridges/timber/timber_bridge.py

    out/timber_bridge_short_iso.png    short span (shore abutments only) over a river
    out/timber_bridge_short_side.png   short span, side elevation with rulers
    out/timber_bridge_short_land.png   short span over a dry gully (works over land too)
    out/timber_bridge_long_iso.png     long span, two piers in the water
    out/timber_bridge_long_side.png    long span, side elevation with rulers
    out/timber_bridge_compare.png      both spans side by side, same camera

All bridge dimensions are the named constants in bridge_kit.py (every one an ESTIMATE;
the user gave no numbers). The span constants are here.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bridge_kit as K                                 # noqa: E402
from blockrender import World, render, iso, ortho, L, Style   # noqa: E402

SHORT_CLEAR = 11      # ESTIMATE: short span, clear water between the abutment faces (brief: 11-15)
LONG_CLEAR = 39       # ESTIMATE: long span, clear between the abutments (deck 45, brief: 30-40 span)
LONG_PIERS = 2        # ESTIMATE (brief): two piers -> three 11-block bays
ISO_CUT_Z = -1        # ESTIMATE (view only): iso views cut the bank and river open here (front)
COMPARE_GAP = 6       # ESTIMATE (view only): bank gap between the two spans in the comparison

OUT = 'out'
LABEL_SIZE = 26       # ESTIMATE (view only): label font px
YAW = 24              # ESTIMATE (view only): turn toward the long front face
PITCH = 26            # ESTIMATE (view only): flatter than iso so the truss sides read
SC_SHORT = 40         # ESTIMATE (view only): px per block, short span views
SC_LONG = 28          # ESTIMATE (view only): px per block, long span views
SC_CMP = 20           # ESTIMATE (view only): px per block, comparison
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30)


def labels_common(i, side_view=False):
    """Labels shared by both spans. i = the build() points. The side elevation sees the
    portals edge-on and the step behind a lantern post, so it leaves those two out and
    puts every label in the right-hand column (the ruler is on the left)."""
    x0, wa = i['x0'], i['wa']
    walk = i['walk']
    out = [
        ('roof', L('Dark-oak gable roof, 1-block eaves and hood', (x0 + 2.5, i['ridge'] - 0.5, 1), 'left')),
        ('portal', L('Portal: 3 x 3 opening, braced corners, lintel', (x0, walk + 2, 1.5), 'left')),
        ('lamp', L('Lantern posts at each portal', (x0 - 1 + 0.5, K.BANK_TOP + 2.5, -0.5), 'left')),
        ('step', L('One stone step up from the bank', (x0 - 0.5, K.BANK_TOP + 0.5, 0.5), 'left')),
        ('abut', L(f'Stone abutment, cobblestone footing ({K.ABUT_LEN} long)', (wa - 1.5, -1.5, -1), 'left')),
        ('truss', L(f'Truss side: post every {K.POST_EVERY}, braced window bays',
                    (i['x1'] - 2.5, walk + 1.5, 0), 'right')),
        ('rail', L('Spruce fence sides between the posts', (i['x1'] - K.POST_EVERY - 1.5, walk + 0.5, 0.5), 'right')),
        ('edge', L('Spruce plank deck edge under the fences',
                   (i['x1'] - 5.5, K.DECK_Y + 0.7, 0), 'right')),
        ('post', L('Posts drop to the sill log', (i['x1'] - 2 * K.POST_EVERY + 0.5, K.DECK_Y + 0.5, 0), 'right')),
        ('sill', L('One long stripped-spruce sill log along the bottom',
                   (i['x1'] - 5.5, K.DECK_Y - 0.5, 0), 'right')),
    ]
    if side_view:
        # right-hand anchors so the leader lines run to the column without crossing
        x1, wb = i['x1'], i['wb']
        at = dict(lamp=(x1 + 1.5, K.BANK_TOP + 2.5, -0.5),
                  truss=(x1 - 0.5, walk + 2.5, 0),
                  post=(x1 - K.POST_EVERY + 0.5, K.DECK_Y + 0.3, 0),
                  edge=(x1 - 5.5, K.DECK_Y + 0.7, 0),
                  rail=(x1 - 6.5, walk + 0.5, 0.5),
                  abut=(wb + 2.5, -3.5, -1))
        return [L(l.text, at.get(k, l.at), 'right')
                for k, l in out if k not in ('portal', 'step', 'sill')]
    return [l for k, l in out]


def single(clear, piers, over='water'):
    w = World()
    i = K.build(w, 0, clear, piers=piers, over=over)
    return w, i


def note_for(i, piers):
    p = f'{piers} piers in the water' if piers else 'shore abutments only, no piers'
    return (f'Deck {i["L"]} x {K.DECK_W} (interior 3 wide, {K.WALL_H - 1} clear high to the '
            f'plate); clear span {i["wb"] - i["wa"] + 1}; {p}. All sizes are estimates.')


def main():
    os.makedirs(OUT, exist_ok=True)
    # ---------------------------------------------------------------- short span
    w, i = single(SHORT_CLEAR, 0)
    note = note_for(i, 0)
    labs = labels_common(i) + [
        L('River (works the same over dry land)', (i['wa'] + 4, -0.5, ISO_CUT_Z), 'left'),
        L('Deck: spruce planks, out to the posts', (i['x0'] + 13.5, i['walk'], 1.5), 'right'),
    ]
    render(w, iso('front-left', yaw=YAW, pitch=PITCH), f'{OUT}/timber_bridge_short_iso.png', style=style, clip={'z': (ISO_CUT_Z, None)}, scale=SC_SHORT,
           title='Timber covered bridge: short span (shore abutments only)', note=note,
           labels=labs)
    render(w, ortho('front'), f'{OUT}/timber_bridge_short_side.png', style=style, scale=SC_SHORT,
           ruler=True, grid=True, clip={'z': (-1, None)},
           title='Short span: side elevation (front truss)', note=note,
           labels=labels_common(i, side_view=True) + [
               L('Water surface', (i['wa'] + 2, -0.5, -1), 'right'),
               L('One long stripped-spruce sill log along the bottom; '
                 '2 clear rows under it', (i['mid'] - 1.5, K.DECK_Y - 0.5, 0), 'right'),
           ])
    wl, il = single(SHORT_CLEAR, 0, over='land')
    render(wl, iso('front-left', yaw=YAW, pitch=PITCH), f'{OUT}/timber_bridge_short_land.png', style=style, clip={'z': (ISO_CUT_Z, None)}, scale=SC_SHORT,
           title='Short span over dry land (a gully or a sunken road)', note=note_for(il, 0),
           labels=labels_common(il) + [
               L('Grass gully floor instead of water; nothing else changes',
                 (il['wa'] + 4, -K.WATER_DEPTH + 1, ISO_CUT_Z), 'left'),
           ])

    # ---------------------------------------------------------------- long span
    w, i = single(LONG_CLEAR, LONG_PIERS)
    note = note_for(i, LONG_PIERS)
    p1 = i['piers'][-1]
    labs = labels_common(i) + [
        L(f'Piers: cobblestone footing and cutwater, stone bricks, dark-oak cap; '
          f'{LONG_PIERS + 1} bays', (p1 + 1, -0.5, -1), 'right'),
        L('River', (i['wb'] - 3, -0.5, ISO_CUT_Z), 'right'),
    ]
    render(w, iso('front-left', yaw=YAW, pitch=PITCH), f'{OUT}/timber_bridge_long_iso.png', style=style, clip={'z': (ISO_CUT_Z, None)},
           title=f'Timber covered bridge: long span ({LONG_PIERS} piers in the water)',
           note=note, labels=labs, scale=SC_LONG)
    render(w, ortho('front'), f'{OUT}/timber_bridge_long_side.png', style=style,
           ruler=True, grid=True, clip={'z': (-1, None)}, scale=SC_LONG,
           title='Long span: side elevation (front truss)', note=note,
           labels=labels_common(i, side_view=True) + [
               L('Piers: cobblestone footing, stone bricks, dark-oak cap', (p1 + 1.5, 1.5, -1), 'right'),
               L('Water surface', (p1 + 6, -0.3, -1), 'right'),
           ])

    # ---------------------------------------------------------------- comparison
    w = World()
    a = K.build(w, 0, SHORT_CLEAR, piers=0)
    x0b = a['x1'] + 1 + 2 * K.APPROACH + COMPARE_GAP
    b = K.build(w, x0b, LONG_CLEAR, piers=LONG_PIERS)
    render(w, iso('front-left', yaw=YAW, pitch=PITCH), f'{OUT}/timber_bridge_compare.png', style=style, clip={'z': (ISO_CUT_Z, None)},
           scale=SC_CMP,
           title='Timber covered bridge: one family, two spans',
           note='Same deck, truss sides, portals and roof; the long span adds stone piers.',
           labels=[
               L(f'Short span: deck {a["L"]}, shore abutments only', (a['mid'], a['ridge'], 2), 'left'),
               L(f'Long span: deck {b["L"]}, {LONG_PIERS} piers', (b['mid'], b['ridge'], 2), 'right'),
           ])


main()
