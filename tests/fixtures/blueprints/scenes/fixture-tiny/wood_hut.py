"""Fixture wood hut in oak and spruce, plus Litematica, structure block and viewer exports (test fixture).

    python -m blockrender tests/fixtures/blueprints/scenes/fixture-tiny/wood_hut.py
    (the manifest runs it with --all)

    out/fixture_wood_hut_<wood>_iso.png   one per wood
    out/fixture_wood_hut/wood_hut.litematic, .nbt and _viewer.html
"""
import sys

from blockrender import World, render, iso
from blockrender.export import export

HUT = 2                 # ESTIMATE: hut side, blocks
SCALE = 24              # ESTIMATE (view only): px per block
WOODS = ('oak', 'spruce')


def build(wood):
    w = World()
    w.fill(0, 0, 0, HUT - 1, 0, HUT - 1, f'{wood}_planks')
    return w


def main(argv):
    woods = WOODS if '--all' in argv else WOODS[:1]
    for wood in woods:
        render(build(wood), iso('front-left'), f'out/fixture_wood_hut_{wood}_iso.png', scale=SCALE)
    export(build('oak'), 'out/fixture_wood_hut/wood_hut', ('litematic', 'nbt', 'html'), quiet=True)


if __name__ == '__main__':
    main(sys.argv[1:])
