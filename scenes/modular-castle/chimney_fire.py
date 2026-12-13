"""Chimney fires: a lit campfire in the flue of every chimney built from the
layered tooling (style option "chimney" in styles/greymantle.json, part
parts.chimney_fire), so smoke comes out of the chimney tops.

    python scenes/modular-castle/chimney_fire.py              # export + render
    python scenes/modular-castle/chimney_fire.py --no-render  # exports only
    python -m blockrender scenes/modular-castle/chimney_fire.py

Writes:

    out/chimney_fire/ward_chimneys.litematic / .nbt / _viewer.html /
        _blocks.json / _placement.txt   every converted piece of the v10 ward
                                        (Ward.assemble), world coordinates
    out/chimney_fire_tower_closeup.png  tall tower house roof and chimney, smoke drawn
    out/chimney_fire_tower_section.png  slice through the stack: hay, campfire, open flue
    out/chimney_fire_hall_closeup.png   great hall (not placed in the ward), both stacks

and prints every campfire's design and world position. The smoke in the
renders is drawn only to show it (blockrender's render-only `smoke`
property); in Minecraft the lit campfire makes it.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import World, render, iso, ortho, L, Style   # noqa: E402
from blockrender.export import export                        # noqa: E402
from castlekit import Ward                                   # noqa: E402

WARD = 'v10_ward'
FORMATS = ('litematic', 'nbt', 'html', 'json')
AUTHOR = 'modular-castle'
OUT = 'out'
EXPORT_DIR = os.path.join(OUT, 'chimney_fire')
SMOKE_PUFFS = 12            # ESTIMATE (view only): puffs drawn over each campfire
CLOSE_ROWS = 13             # ESTIMATE (view only): rows under the campfire shown in the close-up
SECTION_ROWS = 7            # ESTIMATE (view only): rows under the campfire shown in the section
LABEL_SIZE = 26             # ESTIMATE (view only): label font px
CLOSE_SCALE = 60            # ESTIMATE (view only): px per block, close-ups
SECTION_SCALE = 90          # ESTIMATE (view only): px per block, section


def fires_of(w):
    return sorted(p for p, b in w.blocks.items() if b.name == 'campfire')


def with_smoke(w):
    """A copy of w with the render-only smoke plume on every lit campfire."""
    out = World()
    out.blocks = dict(w.blocks)
    for p in fires_of(w):
        b = w.blocks[p]
        if b.props.get('lit'):
            out.put(*p, b.name, **dict(b.props, smoke=SMOKE_PUFFS))
    return out


def crop(w, keep):
    out = World()
    out.blocks = {p: b for p, b in w.blocks.items() if keep(*p)}
    return out


def export_ward(wd, w, quiet=True):
    ch = wd.style.p.chimney
    note = (f'Every converted piece of the v10 ward (Ward.assemble) with chimney fires: '
            f'a lit campfire {ch["fire_depth"]} row(s) under each chimney top, open flue above, '
            f'{"a hay bale under it (signal smoke)" if ch["signal_hay"] else "no hay"}. '
            f'{wd.summary()}.')
    return export(w, os.path.join(EXPORT_DIR, 'ward_chimneys'), FORMATS,
                  placement=wd.placement(), name='ward_chimneys', author=AUTHOR,
                  title='v10 ward: chimney fires', note=note, quiet=quiet)


def tower_views(wd, st):
    w, own, infos, _ = wd.build(ids=['tall'])
    mine = own['tall']
    (fx, fy, fz), = [p for p in fires_of(w) if p in mine]
    Y = lambda y: y + wd.dy()                                     # noqa: E731
    X, Z = wd.xz(fx, fz)
    hay = w.blocks.get((fx, fy - 1, fz))
    paths = []
    # close-up: the upper tower, roof and chimney, from the chimney (+x) side
    sub = with_smoke(crop(w, lambda x, y, z: (x, y, z) in mine and y >= fy - CLOSE_ROWS))
    labs = [L(f'Lit campfire in the flue (Y {Y(fy)})', (fx + 0.5, fy + 0.3, fz + 0.5), 'right'),
            L('Open top: no cap over the flue', (fx + 0.5, fy + 1.0, fz + 0.5), 'right'),
            L('Cap slab on the other stack cell', (fx + 0.5, fy + 1.4, fz + 1.5), 'right'),
            L('Smoke rises from the flue', (fx + 0.5, fy + 5.5, fz + 0.5), 'left'),
            L('Chimney stack, +x wall', (fx + 1, fy - 3.5, fz + 1), 'right')]
    if hay is not None and hay.name == 'hay_block':
        labs.append(L(f'Hay bale under it: signal smoke (Y {Y(fy - 1)})',
                      (fx + 1, fy - 0.5, fz + 0.5), 'right'))
    path = f'{OUT}/chimney_fire_tower_closeup.png'
    render(sub, iso('front-right', yaw=40), path, labels=labs,
           title='Chimney fire: tall tower house',
           note=f'Campfire at world X {X} Y {Y(fy)} Z {Z}; style {wd.style.name}. '
                f'Smoke drawn to show it (Minecraft makes it from the lit campfire)',
           scale=CLOSE_SCALE, style=st, compass=wd.rose())
    paths.append(path)
    # section: only the stack's column, seen from +x
    sub = with_smoke(crop(w, lambda x, y, z: (x, y, z) in mine and x == fx and
                          y >= fy - SECTION_ROWS))
    labs = [L(f'Campfire, lit (Y {Y(fy)})', (fx + 1, fy + 0.3, fz + 0.5), 'left'),
            L(f'Open flue to the sky (Y {Y(fy + 1)} up)', (fx + 1, fy + 1.2, fz + 0.5), 'left'),
            L(f'Cap slab, other cell (Y {Y(fy + 1)})', (fx + 1, fy + 1.25, fz + 1.5), 'right'),
            L('Stone stack', (fx + 1, fy - 3.5, fz + 1.5), 'right')]
    if hay is not None and hay.name == 'hay_block':
        labs.append(L(f'Hay bale (Y {Y(fy - 1)})', (fx + 1, fy - 0.5, fz + 0.5), 'left'))
    path = f'{OUT}/chimney_fire_tower_section.png'
    render(sub, ortho('right'), path, labels=labs,
           title='Chimney fire: the stack in section',
           note=f'Slice through the stack column (world X {X}), seen from the east (+x); '
                f'front (-z) on the left',
           scale=SECTION_SCALE, style=st)
    paths.append(path)
    return paths


def hall_view(wd, st):
    from check_identity import spec_alone
    w = spec_alone('great_hall', (0, 0, 0))
    fires = fires_of(w)
    top = min(y for _, y, _ in fires) - 9
    sub = with_smoke(crop(w, lambda x, y, z: y >= top))
    labs = []
    for k, (x, y, z) in enumerate(fires):
        labs.append(L(f'Campfire in stack {k + 1} (y {y}), hay under it', (x + 0.5, y + 0.3, z + 0.5),
                      'left' if k == len(fires) - 1 else 'right'))
    path = f'{OUT}/chimney_fire_hall_closeup.png'
    render(sub, iso('back-left', yaw=40), path, labels=labs,
           title='Chimney fire: great hall, two stacks',
           note='Not placed in the v10 ward; drawn on its own (local y, 0 = walking level). '
                'Smoke drawn to show it',
           scale=CLOSE_SCALE, style=st)
    return [path]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--no-render', action='store_true')
    ap.add_argument('--no-export', action='store_true')
    a = ap.parse_args(argv)
    wd = Ward(WARD)
    print(wd.summary())
    print('chimney options:', wd.style.p.chimney)
    w = wd.assemble()[0]
    for x, y, z in fires_of(w):
        X, Z = wd.xz(x, z)
        print(f'campfire: design ({x}, {y}, {z}) -> world X {X} Y {y + wd.dy()} Z {Z}, '
              f'under it: {w.blocks.get((x, y - 1, z)).name}')
    if not a.no_export:
        m = export_ward(wd, w)['model']
        print(f'ward: {len(m.states)} blocks, world X {m.min[0]}..{m.max[0]} '
              f'Y {m.min[1]}..{m.max[1]} Z {m.min[2]}..{m.max[2]}, paste corner {m.min}'
              + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    if not a.no_render:
        st = Style(label_size=LABEL_SIZE, label_gap=12)
        tower_views(wd, st)
        hall_view(wd, st)
    return 0


if __name__ == '__main__':
    # under `python -m blockrender <scene>` argv holds the scene path, not options
    main(sys.argv[1:] if sys.argv[0].endswith('chimney_fire.py') else [])
