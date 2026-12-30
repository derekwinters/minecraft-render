"""Campfire close-up: the campfire block in its states, near enough to see the
logs, the embers and the crossed flames.

    python -m blockrender scenes/examples/campfire_demo.py

Writes out/campfire_demo_iso.png, out/campfire_demo_front.png,
out/campfire_demo_closeup.png and the 3D viewer and schematics in
out/campfire_demo_3d/. A campfire always burns.
"""
from blockrender import World, render, iso, ortho, L, Style
from blockrender.export import export
from blockrender.palette import PALETTE

# ---------------------------------------------------------------- layout
# A demo, not a build: every number here is a layout choice (ESTIMATE).
PAD = (0, 2, 0, 2)           # x0, x1, z0, z1 of the stone pad under the fires (y = -1)
PLAIN = (0, 0)               # (x, z) campfire, default facing ('-z')
SIGNAL = (2, 0)              # campfire on a hay bale (a signal fire in the game), smoking
SMOKE_PUFFS = 3              # puffs drawn over the signal fire (render only, not exported)
TURNED = (2, 2)              # campfire turned to face '+x' (upper logs across z)
SOUL = (0, 2)                # soul campfire (blue flames), when the palette has it
CLOSEUP_SCALE = 420            # px per block in the close-up
GROUP_SCALE = 230              # px per block in the group views
ROW_STEP = 2                   # x spacing of the fires in the front elevation's row
HAS_SOUL = 'soul_campfire' in PALETTE


def build():
    w = World()
    x0, x1, z0, z1 = PAD
    w.fill(x0, -1, z0, x1, -1, z1, 'smooth_stone')
    w.put(PLAIN[0], 0, PLAIN[1], 'campfire')
    w.put(SIGNAL[0], 0, SIGNAL[1], 'hay_block')
    w.put(SIGNAL[0], 1, SIGNAL[1], 'campfire', smoke=SMOKE_PUFFS)
    w.put(TURNED[0], 0, TURNED[1], 'campfire', facing='+x')
    if HAS_SOUL:
        w.put(SOUL[0], 0, SOUL[1], 'soul_campfire')
    return w


def build_row():
    """The same fires in a row, for the front elevation."""
    w = World()
    w.fill(0, -1, 0, ROW_STEP * 3, -1, 0, 'smooth_stone')
    w.put(0, 0, 0, 'campfire')
    w.put(ROW_STEP, 0, 0, 'hay_block')
    w.put(ROW_STEP, 1, 0, 'campfire', smoke=SMOKE_PUFFS)
    w.put(ROW_STEP * 2, 0, 0, 'campfire', facing='+x')
    if HAS_SOUL:
        w.put(ROW_STEP * 3, 0, 0, 'soul_campfire')
    return w


def build_single():
    w = World()
    w.put(0, -1, 0, 'smooth_stone')
    w.put(0, 0, 0, 'campfire')
    return w


world = build()
row = build_row()
single = build_single()


def labels():
    out = [L('Campfire: crossed flames over glowing logs', (PLAIN[0] + .5, .8, PLAIN[1] + .5), side='left'),
           L('On a hay bale (signal fire), with smoke', (SIGNAL[0] + .5, .5, SIGNAL[1]), side='right'),
           L('Facing +x: the upper logs turned', (TURNED[0] + .5, .45, TURNED[1] + .2), side='right')]
    if HAS_SOUL:
        out.append(L('Soul campfire: blue soul flames', (SOUL[0] + .5, .8, SOUL[1] + .5), side='left'))
    return out


if __name__ == '__main__':
    style = Style(ao=0.3)
    render(world, iso('front-left'), 'out/campfire_demo_iso.png', style=style, scale=GROUP_SCALE,
           title='Campfire block: facing -z, on a hay bale with smoke, facing +x' + (', soul' if HAS_SOUL else ''),
           labels=labels())
    render(row, ortho('front'), 'out/campfire_demo_front.png', style=style, ruler=True,
           scale=GROUP_SCALE, ruler_size=28,
           title='Campfire block, front elevation, left to right: facing -z, on a hay bale, facing +x'
                 + (', soul' if HAS_SOUL else ''))
    render(single, iso('front-left'), 'out/campfire_demo_closeup.png', style=style, scale=CLOSEUP_SCALE,
           title='Campfire, close up',
           labels=[L('Upper logs cross on top', (.75, 7 / 16, 3 / 16), side='right'),
                   L('Bottom logs on the ground (end grain)', (3 / 16, 2 / 16, 0), side='left'),
                   L('Fire on two crossed planes', (.5, .9, .5), side='right'),
                   L('Glowing ember log, ember cracks on the inner faces', (.55, 1 / 16, .5 / 16), side='right')])
    export(world, 'out/campfire_demo_3d/campfire_demo', ('litematic', 'nbt', 'html'), name='campfire_demo',
           title='Campfire demo', quiet=True)
