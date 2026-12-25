"""Fixture town: one street of two huts (test fixture city).

    out/fixture_town_iso.png   the street
"""
from blockrender import World, render, iso

STREET = 9              # ESTIMATE: street length, blocks
HUT = 2                 # ESTIMATE: hut side, blocks
SCALE = 24              # ESTIMATE (view only): px per block


def main():
    w = World()
    w.fill(0, -1, 0, STREET - 1, -1, 3, 'gravel')
    w.fill(1, 0, 2, 1 + HUT - 1, 0, 3, 'cobblestone')
    w.fill(6, 0, 2, 6 + HUT - 1, 0, 3, 'oak_planks')
    render(w, iso('front-left'), 'out/fixture_town_iso.png', scale=SCALE)


if __name__ == '__main__':
    main()
