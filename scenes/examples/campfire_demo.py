"""Campfire close-up: the campfire block in its states, near enough to see the
logs, the embers and the crossed flames.

    python -m blockrender scenes/examples/campfire_demo.py

Writes out/campfire_demo_iso.png, out/campfire_demo_front.png and
out/campfire_demo_closeup.png.
"""
from blockrender import World, render, iso, ortho, L, Style
from blockrender.palette import PALETTE

# ---------------------------------------------------------------- layout
# A demo, not a build: every number here is a layout choice (ESTIMATE).
PAD = (0, 2, 0, 2)           # x0, x1, z0, z1 of the stone pad under the fires (y = -1)
LIT = (0, 0)                 # (x, z) lit campfire, default facing ('-z')
UNLIT = (2, 0)               # unlit campfire (lit=False)
SMOKE = (2, 2)               # lit campfire turned to face '+x', with smoke puffs
SMOKE_PUFFS = 3              # puffs drawn over the smoking fire (render only, not exported)
SOUL = (0, 2)                # soul campfire (blue flames), when the palette has it
CLOSEUP_SCALE = 420            # px per block in the close-up
GROUP_SCALE = 230              # px per block in the group views
ROW_STEP = 2                   # x spacing of the fires in the front elevation's row
HAS_SOUL = 'soul_campfire' in PALETTE


def build():
    w = World()
    x0, x1, z0, z1 = PAD
    w.fill(x0, -1, z0, x1, -1, z1, 'smooth_stone')
    w.put(LIT[0], 0, LIT[1], 'campfire', lit=True)
    w.put(UNLIT[0], 0, UNLIT[1], 'campfire', lit=False)
    w.put(SMOKE[0], 0, SMOKE[1], 'campfire', lit=True, facing='+x', smoke=SMOKE_PUFFS)
    if HAS_SOUL:
        w.put(SOUL[0], 0, SOUL[1], 'soul_campfire', lit=True)
    return w


def build_row():
    """The same fires in a row, for the front elevation."""
    w = World()
    w.fill(0, -1, 0, ROW_STEP * 3, -1, 0, 'smooth_stone')
    w.put(0, 0, 0, 'campfire', lit=True)
    w.put(ROW_STEP, 0, 0, 'campfire', lit=False)
    w.put(ROW_STEP * 2, 0, 0, 'campfire', lit=True, facing='+x')
    if HAS_SOUL:
        w.put(ROW_STEP * 3, 0, 0, 'soul_campfire', lit=True)
    return w


def build_single():
    w = World()
    w.put(0, -1, 0, 'smooth_stone')
    w.put(0, 0, 0, 'campfire', lit=True)
    return w


world = build()
row = build_row()
single = build_single()


def labels():
    out = [L('Lit campfire: crossed flames over glowing logs', (LIT[0] + .5, .8, LIT[1] + .5), side='left'),
           L('Unlit (lit=False): no flames, cold logs', (UNLIT[0] + .5, .3, UNLIT[1] + .2), side='right'),
           L('Lit, facing +x (upper logs turned), with smoke', (SMOKE[0] + .5, .45, SMOKE[1] + .2), side='right')]
    if HAS_SOUL:
        out.append(L('Soul campfire: blue soul flames', (SOUL[0] + .5, .8, SOUL[1] + .5), side='left'))
    return out


if __name__ == '__main__':
    style = Style(ao=0.3)
    render(world, iso('front-left'), 'out/campfire_demo_iso.png', style=style, scale=GROUP_SCALE,
           title='Campfire block: lit, unlit, smoking' + (', soul' if HAS_SOUL else ''),
           labels=labels())
    render(row, ortho('front'), 'out/campfire_demo_front.png', style=style, ruler=True,
           scale=GROUP_SCALE, ruler_size=28,
           title='Campfire block, front elevation, left to right: lit (facing -z), unlit, lit (facing +x)'
                 + (', soul' if HAS_SOUL else ''))
    render(single, iso('front-left'), 'out/campfire_demo_closeup.png', style=style, scale=CLOSEUP_SCALE,
           title='Lit campfire, close up',
           labels=[L('Upper logs cross on top', (.75, 7 / 16, 3 / 16), side='right'),
                   L('Bottom logs on the ground (end grain)', (3 / 16, 2 / 16, 0), side='left'),
                   L('Fire on two crossed planes', (.5, .9, .5), side='right'),
                   L('Glowing ember log, ember cracks on the inner faces', (.55, 1 / 16, .5 / 16), side='right')])
