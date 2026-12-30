"""Viking jetty and longship: the village's landing on the water.

    python -m blockrender scenes/viking/jetty/jetty.py

    out/viking_jetty_iso.png         from the shore side (front-left): the jetty and the longship moored at its head
    out/viking_jetty_iso_sea.png     from the water (back-right): the dragon prow, shields and sail
    out/viking_jetty_ship_side.png   the longship's side elevation with block rulers
    out/viking_jetty_plan.png        plan from above

Here the shore is at the back (+z) and the water in front (z < 0), so the
first view looks at the ship broadside. Every dimension is an ESTIMATE.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import viking_kit as K                                        # noqa: E402
from blockrender import World, render, iso, ortho, L, Style   # noqa: E402

# ---------------------------------------------------------------- dimensions
JETTY_LEN = 14       # ESTIMATE: from the shore out to the T-head, along -z
JETTY_W = 3          # ESTIMATE: walkway width
HEAD = (11, 3)       # ESTIMATE: T-head, x by z
SHIP_LEN = 23        # ESTIMATE: hull length (plus stem and stern posts)
SHIP_BEAM = 7        # ESTIMATE: beam amidships
WATER_DEPTH = 3      # ESTIMATE: water rows y=-3..-1 over a sand bed
SHORE = 6            # ESTIMATE: beach and grass shown behind the jetty
LABEL_SIZE = 24      # view only
SC_ISO = 30          # view only: px per block
OUT = 'out'
STYLE = Style(label_size=LABEL_SIZE, ao=0.30)


def water(w, x0, x1, z0, z1, depth=WATER_DEPTH):
    w.fill(x0, -depth - 1, z0, x1, -depth - 1, z1, 'sand')
    w.fill(x0, -depth, z0, x1, -1, z1, 'water')


def place(w, xc=0, zs=0, ship=True, with_shore=True):
    """The jetty from the shoreline zs out toward -z, centred on x = xc, with the
    longship moored along the outer face of its T-head. Returns key points."""
    jx0 = xc - JETTY_W // 2
    jx1 = jx0 + JETTY_W - 1
    zh1 = zs - JETTY_LEN                  # T-head inner row
    zh0 = zh1 - HEAD[1] + 1               # T-head outer row
    hx0 = xc - HEAD[0] // 2
    hx1 = hx0 + HEAD[0] - 1
    if with_shore:
        water(w, hx0 - 10, hx1 + 12, zh0 - SHIP_BEAM - 4, zs - 1)
        w.fill(hx0 - 10, 0, zs, hx1 + 12, 0, zs + 1, 'sand')
        K.ground(w, hx0 - 10, hx1 + 12, zs + 2, zs + SHORE)
    for x in range(jx0, jx1 + 1):        # the jetty runs up onto the beach
        w.put(x, 0, zs, 'spruce_planks'); w.put(x, 0, zs + 1, 'dirt_path')
    K.jetty(w, jx0, jx1, zs - 1, zh1 + 1)
    K.jetty(w, hx0, hx1, zh0, zh1)
    # mooring posts with lanterns at the head corners, a coil of rope (barrel), a bollard
    for x in (hx0, hx1):
        K.lantern_post(w, x, zh1, h=2)
    w.put(xc + 2, 1, zh1, 'barrel')
    info = {'jx0': jx0, 'jx1': jx1, 'zh0': zh0, 'zh1': zh1, 'hx0': hx0, 'hx1': hx1, 'zs': zs}
    if ship:
        zc = zh0 - 1 - SHIP_BEAM // 2
        xs = xc - SHIP_LEN // 2
        info['ship'] = K.longship(w, xs, zc, length=SHIP_LEN, beam=SHIP_BEAM, oars=(-1,))  # oars shipped on the jetty side
        info['ship'].update({'zc': zc, 'xs': xs})
        # a gangplank from the head down onto the gunwale
        w.put(xc - 3, 1, zh0 - 1, 'spruce_slab')
    return info


def build():
    w = World()
    return w, place(w)


world, info = build()


def main():
    os.makedirs(OUT, exist_ok=True)
    w, i = world, info
    s = i['ship']
    zc, deck = s['zc'], s['deck']
    note = (f'Jetty {JETTY_W} wide, {JETTY_LEN} out to a {HEAD[0]} x {HEAD[1]} head, deck flush with the yard (y=0); '
            f'longship {SHIP_LEN} long (+ stem and stern), beam {SHIP_BEAM}, mast to y={deck + 11}. '
            'All sizes ESTIMATE (design concept).')
    hb = SHIP_BEAM // 2
    render(w, iso('back-left', yaw=35), f'{OUT}/viking_jetty_iso.png', style=STYLE, scale=SC_ISO,
           title='Viking jetty and longship: from the shore', note=note, refine=True, labels=[
               L('Jetty: spruce deck on log piles', (i['jx0'] + 0.5, 0.5, i['zs'] - 5.5), 'left'),
               L('T-head with lantern posts', (i['hx1'] + 0.5, 3, i['zh1'] + 0.5), 'left'),
               L('Striped sail with a red border, on a yard', (s['mid'] + 1.5, deck + 7, zc - 1.5), 'right'),
               L('Dragon-head prow, gilded eye, red tongue', (s['bow'] + 2.5, deck + 6.5, zc + 0.5), 'left'),
               L('Steering oar on the starboard quarter', (i['ship']['xs'] + 2.5, deck + 1.5, zc + hb + 1.5), 'right'),
               L('Benches across the beam, deck on cross beams', (s['mid'] - 3.5, deck + 1.5, zc + 0.5), 'right'),
           ])
    render(w, iso('front-right', yaw=35), f'{OUT}/viking_jetty_iso_sea.png', style=STYLE, scale=SC_ISO,
           title='Viking jetty and longship: from the water', note=note, refine=True, labels=[
               L('Shield row: red, yellow, white, black', (s['mid'] - 4.5, deck + 1.5, zc - hb), 'left'),
               L('Oars run out between the shields', (s['mid'] - 2.5, deck + 0.2, zc - hb - 2.5), 'left'),
               L('Clinker hull, dark oak, tapering to both ends', (s['mid'] - 7.5, deck + 0.5, zc - hb + 1), 'left'),
               L('Stern post rolled into a scroll, gilded boss', (s['stern'] - 2.5, deck + 7.5, zc + 0.5), 'left'),
               L('Dragon-head prow', (s['bow'] + 2.5, deck + 6.5, zc + 0.5), 'right'),
               L('Mast and yard', (s['mid'] + 0.5, deck + 11.5, zc + hb + 1.5), 'right'),
           ])
    side = w.clipped(z=(None, i['zh0'] - 1))
    render(side, ortho('front'), f'{OUT}/viking_jetty_ship_side.png', style=STYLE, ruler=True, grid=True, scale=30,
           title='Viking longship: side elevation', note=note, labels=[
               L('Sheer rising to stem and stern posts', (s['bow'] - 2.5, deck + 3.5, zc), 'right'),
               L('Dragon head', (s['bow'] + 3.5, deck + 6.5, zc), 'right'),
               L('Shield row along the gunwale', (s['mid'] - 4.5, deck + 1.5, zc - hb), 'left'),
               L('Oars', (s['mid'] - 2.5, deck + 0.1, zc - hb - 2), 'left'),
               L('Stern scroll', (s['stern'] - 3.5, deck + 7.5, zc), 'left'),
               L('Waterline (water surface y=0)', (s['stern'] + 3, -0.5, zc), 'left'),
               L('Sail: %d wide, 7 deep, red border' % (SHIP_BEAM + 2), (s['mid'] + 1.5, deck + 7, zc), 'right'),
           ])
    render(w, ortho('top'), f'{OUT}/viking_jetty_plan.png', style=STYLE, ruler=True, grid=True,
           title='Viking jetty and longship: plan (water at the bottom)', note=note, labels=[
               L('Jetty', (i['jx0'] + 1.5, 1, i['zs'] - 6.5), 'left'),
               L('T-head', (i['hx0'] + 1.5, 1, i['zh1'] - 0.5), 'left'),
               L('Longship', (s['mid'] + 5.5, 2, zc + 0.5), 'right'),
               L('Prow', (s['bow'] + 2.5, 6, zc + 0.5), 'right'),
               L('Beach', (i['hx1'] + 6.5, 1, i['zs'] + 0.5), 'right'),
           ])


if __name__ == '__main__':
    main()
