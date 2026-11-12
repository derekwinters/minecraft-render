"""Concept 4: lakeside fishing hamlet.

A spruce boardwalk on log stilts runs along the shore with a pier out
into the lake, a boathouse standing over the water and two small fishing
huts on stilts. A lantern-lit path comes down the terraces from the upper
meadow. The existing house gets a spruce roof and log corners to match.
All dimensions are ESTIMATE (proposal); the site comes from meadow_site.py.

    python -m blockrender scenes/lucas_meadow/concept4_lakeside_docks.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from blockrender import L  # noqa: E402
import meadow_site as S  # noqa: E402

# ---------------------------------------------------------------- docks (all ESTIMATE, proposal)
DECK_Y = S.LAKE_SURFACE       # deck blocks sit just above the water (top flush with shore grass)
BOARDWALK_X = (16, 46)        # ESTIMATE: boardwalk along the shore
BOARDWALK_W = 2               # ESTIMATE: two blocks wide, on the first water rows
PIERS = [(29, 30)]            # ESTIMATE: pier x ranges
PIER_END = 53                 # ESTIMATE: piers run out to z 53
BOATHOUSE = (38, 44, 46, 52)  # ESTIMATE: 7x7 over the water, open lake side
HUTS = [(25, 27, 48, 50), (32, 34, 45, 47)]   # ESTIMATE: 3x3 fishing huts on stilts
LANTERN_EVERY = 6             # ESTIMATE

DECK = 'spruce_planks'
POST = 'spruce_log'


def shore(x):
    """First lake row (smallest z under water) in column x."""
    return next(z for z in range(S.SITE_Z[0], S.SITE_Z[1] + 1) if S.natural_ground(x, z) is None)


def deck(w, x, z):
    if S.natural_ground(x, z) is None:
        w.put(x, DECK_Y, z, DECK)
        if (x + z) % 3 == 0:
            w.put(x, DECK_Y - 1, z, POST)   # stilt showing in the water


def hut(w, x0, x1, z0, z1):
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            deck(w, x, z)
    g = DECK_Y + 1
    w.hollow(x0, g, z0, x1, g + 2, z1, 'spruce_planks')
    w.clear(x0 + 1, g, z0 + 1, x1 - 1, g + 2, z1 - 1)
    for x in (x0, x1):
        for z in (z0, z1):
            w.fill(x, g, z, x, g + 2, z, POST)
    w.clear(x0 + 1, g, z0, x0 + 1, g + 1, z0)
    w.door(x0 + 1, g, z0, 'dark_oak_door', facing='-z')
    S.gable_roof(w, x0, x1, z0, z1, g + 3, 'oak_stairs', 'oak_planks', axis='z')
    w.fill(x1 + 1, g, z1 + 1, x1 + 1, g + 1, z1 + 1, 'oak_fence')   # fishing rod post


def build():
    w, ground = S.build_site()
    # boardwalk along the shore
    bx0, bx1 = BOARDWALK_X
    for x in range(bx0, bx1 + 1):
        s = shore(x)
        for z in range(s, s + BOARDWALK_W):
            deck(w, x, z)
        if x % LANTERN_EVERY == 0:
            w.put(x, DECK_Y + 1, s + BOARDWALK_W - 1, 'oak_fence')
            w.put(x, DECK_Y + 2, s + BOARDWALK_W - 1, 'lantern')
    # pier(s) out to the edge of the site
    for px0, px1 in PIERS:
        for x in range(px0, px1 + 1):
            for z in range(shore(x), PIER_END + 1):
                deck(w, x, z)
        w.put(px0, DECK_Y + 1, PIER_END, 'oak_fence')
        w.put(px1, DECK_Y + 1, PIER_END, 'oak_fence')
    # boathouse: deck ring around a water slip, walls on three sides, open to the lake
    x0, x1, z0, z1 = BOATHOUSE
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z == z0 or x in (x0 + 1, x1 - 1):
                deck(w, x, z)
    g = DECK_Y + 1
    w.fill(x0, g, z0, x1, g + 3, z0, 'spruce_planks')
    w.fill(x0, g, z0, x0, g + 3, z1, 'spruce_planks')
    w.fill(x1, g, z0, x1, g + 3, z1, 'spruce_planks')
    for x in (x0, x1):
        for z in (z0, z1):
            w.fill(x, g, z, x, g + 3, z, POST)
    xm = (x0 + x1) // 2
    w.clear(xm, g, z0, xm, g + 1, z0)
    w.door(xm, g, z0, 'dark_oak_door', facing='-z')
    for z in range(z0 + 2, z1, 2):
        w.put(x0, g + 2, z, 'glass_pane')
    S.gable_roof(w, x0, x1, z0, z1, g + 4, 'dark_oak_stairs', 'spruce_planks', axis='z')
    # a little boat in the slip (oak slabs)
    w.fill(xm, DECK_Y - 1, z0 + 3, xm, DECK_Y - 1, z0 + 5, 'oak_slab', half='top')
    # fishing huts
    for h in HUTS:
        hut(w, *h)
    # path down the terraces from the upper meadow to the boardwalk
    S.path(w, ground, [(34, 6), (34, 24), (40, 24), (40, shore(40) - 1)], width=2)
    for z in (8, 14, 20):
        g2 = ground[(37, z)]
        w.put(37, g2, z, 'oak_fence')
        w.put(37, g2 + 1, z, 'lantern')
    # a net-drying rack and a few trees on the upper meadow
    g3 = ground[(40, 8)]
    for x in (39, 43):
        w.fill(x, g3, 8, x, g3 + 1, 8, 'oak_fence')
    w.fill(39, g3 + 2, 8, 43, g3 + 2, 8, 'spruce_slab')
    for tx, tz in ((20, 8), (44, 16), (17, 26)):
        S.tree(w, tx, ground[(tx, tz)], tz)
    # existing house with log corners and a spruce roof
    S.house(w, wall='oak_planks', post=POST, roof='spruce_stairs', roof_top='spruce_slab',
            floor='spruce_planks')
    S.sunflowers(w, ground, keep_out=[(32, 42, 4, 40)])
    return w


world = build()

if __name__ == '__main__':
    x0, x1, z0, z1 = BOATHOUSE
    S.render_concept(world, 'concept4_lakeside_docks', 'Concept 4: Lakeside fishing hamlet', [
        L('Boathouse over the water', ((x0 + x1 + 1) / 2, DECK_Y + 5, z0), side='right'),
        L('Fishing huts on stilts', (HUTS[0][0] + 1.5, DECK_Y + 3, HUTS[0][2]), side='left'),
        L('Boardwalk and pier', (PIERS[0][0] + 1, DECK_Y + 1, shore(PIERS[0][0]) + 1),
          side='right'),
        S.house_label(),
    ])
