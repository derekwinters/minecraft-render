"""Fixture yard: the full render and the stone hut module (test fixture).

    out/fixture_yard_iso.png        the whole yard
    out/fixture_yard_top.png        top plan
    out/fixture_stone_hut_iso.png   the stone hut alone
"""
from blockrender import World, render, iso, ortho

PAD = 7                 # ESTIMATE: pad side, blocks
HUT = 2                 # ESTIMATE: hut side, blocks
SCALE = 24              # ESTIMATE (view only): px per block


def hut(w, x, block):
    w.fill(x, 0, 2, x + HUT - 1, 0, 2 + HUT - 1, block)


def main():
    w = World()
    w.fill(0, -1, 0, PAD - 1, -1, PAD - 1, 'grass_block')
    hut(w, 1, 'cobblestone')
    hut(w, 4, 'oak_planks')
    render(w, iso('front-left'), 'out/fixture_yard_iso.png', scale=SCALE)
    render(w, ortho('top'), 'out/fixture_yard_top.png', scale=SCALE)
    s = World()
    hut(s, 0, 'cobblestone')
    render(s, iso('front-left'), 'out/fixture_stone_hut_iso.png', scale=SCALE)


if __name__ == '__main__':
    main()
