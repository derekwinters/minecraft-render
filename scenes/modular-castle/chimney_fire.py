"""Chimney fires: a lit campfire in the flue of every chimney built from the
layered tooling (style option "chimney" in styles/greymantle.json, part
parts.chimney_fire), so smoke comes out of the chimney tops; the housing
(chimney.housing) hides the campfire and its hay bale from the sides.

    python scenes/modular-castle/chimney_fire.py              # export + render
    python scenes/modular-castle/chimney_fire.py --no-render  # exports only
    python -m blockrender scenes/modular-castle/chimney_fire.py

Writes, for each housing in HOUSINGS ('trapdoor', 'wide'):

    out/chimney_fire/<housing>/ward_chimneys.litematic / .nbt / _viewer.html /
        _blocks.json / _placement.txt   every converted piece of the v10 ward
                                        (Ward.assemble), world coordinates

and the renders

    out/chimney_fire_tower_compare.png  tall tower house chimney top, housing
                                        none / wide / trapdoor side by side
                                        (stitched from chimney_fire_tower_<housing>.png)
    out/chimney_fire_tower_section.png  slices through the stack, one per housing
                                        (from chimney_fire_tower_section_<housing>.png)
    out/chimney_fire_tower_closeup.png  tall tower house roof and chimney, style housing
    out/chimney_fire_hall_closeup.png   great hall (not placed in the ward), both stacks

and prints every campfire's design and world position and the blocks each
housing adds per chimney. The smoke in the renders is drawn only to show it
(blockrender's render-only `smoke` property); in Minecraft the lit campfire
makes it.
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
from castlekit.style import overrides                        # noqa: E402

WARD = 'v10_ward'
FORMATS = ('litematic', 'nbt', 'html', 'json')
AUTHOR = 'modular-castle'
OUT = 'out'
EXPORT_DIR = os.path.join(OUT, 'chimney_fire')
HOUSINGS = ('trapdoor', 'wide')   # exported (chimney.housing values)
COMPARE = ('none', 'wide', 'trapdoor')   # side by side in the compare render
COMPARE_YAW = 65           # ESTIMATE (view only): compare camera yaw, from the chimney (+x) side
COMPARE_ROWS = 6            # ESTIMATE (view only): rows under the campfire shown in the compare
SMOKE_PUFFS = 12            # ESTIMATE (view only): puffs drawn over each campfire
CLOSE_ROWS = 13             # ESTIMATE (view only): rows under the campfire shown in the close-up
SECTION_ROWS = 7            # ESTIMATE (view only): rows under the campfire shown in the section
LABEL_SIZE = 26             # ESTIMATE (view only): label font px
CLOSE_SCALE = 60            # ESTIMATE (view only): px per block, close-ups
SECTION_SCALE = 90          # ESTIMATE (view only): px per block, section


def fires_of(w):
    return sorted(p for p, b in w.blocks.items() if b.name == 'campfire')


def chimney_fires(w):
    """The campfires open to the sky (in chimneys; indoor hearths have a roof)."""
    top = max(y for _, y, _ in w.blocks)
    return [(x, y, z) for x, y, z in fires_of(w)
            if not any((x, yy, z) in w.blocks for yy in range(y + 1, top + 1))]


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


HOUSING_TEXT = {
    'none': 'no housing: the 1-thick stack shows the campfire and hay at its sides',
    'wide': 'the stack top widens to 3 x 3 masonry round the hay and campfire, cap slabs '
            'round the open flue, corbelled on upside-down stairs',
    'trapdoor': 'the campfire takes the cap\'s place on the stack\'s top masonry, one ring '
                'of open pale oak trapdoors round it on the same row (panels against it), '
                'open sky above, no hay'}


def built(housing, fn):
    """fn(Ward) with the style's chimney housing set to `housing`."""
    with overrides(chimney={'housing': housing}):
        return fn(Ward(WARD))


def export_ward(wd, w, housing, quiet=True):
    ch = wd.style.p.chimney
    if housing == 'trapdoor':
        fire = 'a lit campfire on top of each chimney stack in place of its cap, open sky above'
    else:
        fire = (f'a lit campfire {ch["fire_depth"]} row(s) under each chimney top, open flue '
                f'above, {"a hay bale under it (signal smoke)" if ch["signal_hay"] else "no hay"}')
    note = (f'Every converted piece of the v10 ward (Ward.assemble) with chimney fires: '
            f'{fire}; housing {housing}: {HOUSING_TEXT[housing]}. {wd.summary()}.')
    return export(w, os.path.join(EXPORT_DIR, housing, 'ward_chimneys'), FORMATS,
                  placement=wd.placement(), name='ward_chimneys', author=AUTHOR,
                  title=f'v10 ward: chimney fires, {housing} housing', note=note, quiet=quiet)


def additions(housing):
    """Blocks the housing adds (and takes away) per chimney, versus 'none'."""
    from collections import Counter
    from check_identity import spec_alone
    out = {}
    for spec in ('tall_tower_house', 'short_tower_house', 'great_hall'):
        with overrides(chimney={'housing': 'none'}):
            a = spec_alone(spec, (0, 0, 0))
        with overrides(chimney={'housing': housing}):
            b = spec_alone(spec, (0, 0, 0))
        n = len(chimney_fires(b))
        d = Counter()
        for p in set(a.blocks) | set(b.blocks):
            if a.blocks.get(p) != b.blocks.get(p):
                if p in b.blocks:
                    d[b.blocks[p].name] += 1
                if p in a.blocks:
                    d[a.blocks[p].name] -= 1
        out[spec] = (n, {k: v for k, v in sorted(d.items()) if v})
    return out


def tall(housing):
    """(Ward, world, the tall tower house's cells, its chimney campfire) with `housing`."""
    def go(wd):
        w, own, _, _ = wd.build(ids=['tall'])
        mine = own['tall']
        fire, = [p for p in chimney_fires(w) if p in mine]
        return wd, w, mine, fire
    return built(housing, go)


def stitch(paths, out, gap=40, bg=(236, 233, 226)):
    """The PNGs side by side on one canvas (tops aligned)."""
    from PIL import Image
    ims = [Image.open(p).convert('RGB') for p in paths]
    w = sum(i.width for i in ims) + gap * (len(ims) - 1)
    canvas = Image.new('RGB', (w, max(i.height for i in ims)), bg)
    x = 0
    for i in ims:
        canvas.paste(i, (x, 0))
        x += i.width + gap
    canvas.save(out)
    print(f'wrote {out}  {canvas.width}x{canvas.height}  (stitched)')
    return out


def tower_compare(st):
    """The tall tower house's chimney top for each housing in COMPARE, each
    from the chimney (+x) side and in section through the stack, then
    stitched side by side (out/chimney_fire_tower_compare.png / _section.png)."""
    paths = {'compare': [], 'section': []}
    default = Ward(WARD).style.p.chimney['housing']
    for h in COMPARE:
        wd, w, mine, (x, y, z) = tall(h)
        Y = lambda v: v + wd.dy()                                 # noqa: E731
        X, Z = wd.xz(x, z)
        tag = ' (style default)' if h == default else ''
        dep = wd.style.p.chimney['fire_depth']
        hay = w.blocks.get((x, y - 1, z))
        has_hay = hay is not None and hay.name == 'hay_block'
        # view from the chimney side
        sub = with_smoke(crop(w, lambda a, b, c: (a, b, c) in mine and b >= y - COMPARE_ROWS))
        if h == 'none':
            labs = [L('Campfire shows at the side', (x + 1, y + 0.3, z + 0.5), 'right'),
                    L('Hay bale shows too', (x + 1, y - 0.5, z + 0.5), 'right')]
        elif h == 'wide':
            labs = [L('3 x 3 masonry round hay + campfire', (x + 2, y - 0.5, z - 0.5), 'right'),
                    L('Cap slabs round the open flue', (x + 2, y + dep + 0.25, z - 0.5), 'right'),
                    L('Corbel: upside-down stairs', (x + 2, y - 1.5, z - 0.5), 'right')]
        else:
            labs = [L('One row of open pale oak trapdoors', (x + 1.9, y + 0.5, z + 0.5),
                      'right'),
                    L('Campfire on the stack top (no cap)', (x + 0.5, y + 0.2, z + 0.5),
                      'right'),
                    L('Stone brick stack, no hay', (x + 1, y - 1.5, z + 0.5), 'right')]
        labs.append(L('Smoke rises from the open top', (x + 0.5, y + 5.5, z + 0.5), 'right'))
        path = f'{OUT}/chimney_fire_tower_{h}.png'
        render(sub, iso('front-right', yaw=COMPARE_YAW), path, labels=labs,
               title=f'Housing "{h}"{tag}',
               note=f'{HOUSING_TEXT[h]}. Campfire at world X {X} Y {Y(y)} Z {Z}',
               scale=CLOSE_SCALE, style=st)
        paths['compare'].append(path)
        # section through the stack column
        sub = with_smoke(crop(w, lambda a, b, c: (a, b, c) in mine and a == x and
                              b >= y - SECTION_ROWS))
        labs = [L(f'Campfire, lit (Y {Y(y)})', (x + 1, y + 0.3, z + 0.5), 'left'),
                L(f'Open flue to the sky (Y {Y(y + 1)} up)', (x + 1, y + 1.5, z + 0.5), 'left')]
        if has_hay:
            labs.append(L(f'Hay bale (Y {Y(y - 1)})', (x + 1, y - 0.5, z + 0.5), 'left'))
        if h == 'wide':
            labs += [L('Masonry in front of the flue', (x + 1, y + 0.5, z - 0.5), 'right'),
                     L('Corbel', (x + 1, y - 1.5, z - 0.5), 'right')]
        elif h == 'trapdoor':
            labs += [L('Open trapdoor in front of the campfire', (x + 1, y + 0.8, z - 0.1),
                       'left'),
                     L('Open trapdoor behind', (x + 1, y + 0.5, z + 1.1), 'right'),
                     L(f'Stack top masonry (Y {Y(y - 1)})', (x + 1, y - 0.5, z + 0.5), 'left')]
        path = f'{OUT}/chimney_fire_tower_section_{h}.png'
        render(sub, ortho('right'), path, labels=labs,
               title=f'Section, housing "{h}"{tag}',
               note=f'Slice through the stack column (world X {X}), seen from the east (+x); '
                    f'front (-z) on the left', scale=SECTION_SCALE, style=st)
        paths['section'].append(path)
    return [stitch(paths['compare'], f'{OUT}/chimney_fire_tower_compare.png'),
            stitch(paths['section'], f'{OUT}/chimney_fire_tower_section.png')]


def tower_views(wd, st):
    w, own, infos, _ = wd.build(ids=['tall'])
    mine = own['tall']
    (fx, fy, fz), = [p for p in chimney_fires(w) if p in mine]
    Y = lambda y: y + wd.dy()                                     # noqa: E731
    X, Z = wd.xz(fx, fz)
    h = wd.style.p.chimney['housing']
    # close-up: the upper tower, roof and chimney, from the chimney (+x) side
    sub = with_smoke(crop(w, lambda x, y, z: (x, y, z) in mine and y >= fy - CLOSE_ROWS))
    lit = ('Lit campfire inside the trapdoor ring' if h == 'trapdoor' else
           'Lit campfire in the flue, hidden')
    labs = [L(f'{lit} (Y {Y(fy)})', (fx + 0.5, fy + 0.3, fz + 0.5), 'right'),
            L('Open top: no cap over the flue',
              (fx + 0.5, fy + (1 if h == 'trapdoor' else
                               wd.style.p.chimney['fire_depth']) + 0.5, fz + 0.5), 'right'),
            L('Smoke rises from the flue', (fx + 0.5, fy + 5.5, fz + 0.5), 'left'),
            L('Chimney stack, +x wall', (fx + 1, fy - 3.5, fz + 1), 'right')]
    if h == 'wide':
        labs += [L('3 x 3 top round hay and campfire, cap slabs', (fx + 2, fy + 0.5, fz - 0.5),
                   'right'),
                 L('Corbel: upside-down stone brick stairs', (fx + 2, fy - 1.5, fz - 0.5), 'right')]
    elif h == 'trapdoor':
        labs.append(L('Ring of open pale oak trapdoors, one row', (fx + 1.9, fy + 0.5, fz + 0.5),
                      'right'))
    path = f'{OUT}/chimney_fire_tower_closeup.png'
    render(sub, iso('front-right', yaw=40), path, labels=labs,
           title=f'Chimney fire: tall tower house ({h} housing)',
           note=f'Campfire at world X {X} Y {Y(fy)} Z {Z}; style {wd.style.name}. '
                f'Smoke drawn to show it (Minecraft makes it from the lit campfire)',
           scale=CLOSE_SCALE, style=st, compass=wd.rose())
    return [path]


def hall_view(wd, st):
    from check_identity import spec_alone
    w = spec_alone('great_hall', (0, 0, 0))
    h = wd.style.p.chimney['housing']
    inside = {'trapdoor': 'campfire (y {y}) inside a ring of open trapdoors',
              'wide': 'campfire (y {y}) and hay inside the 3 x 3 top'}.get(h, 'campfire (y {y})')
    fires = sorted(chimney_fires(w))
    top = min(y for _, y, _ in fires) - 9
    sub = with_smoke(crop(w, lambda x, y, z: y >= top))
    labs = []
    for k, (x, y, z) in enumerate(fires):
        labs.append(L(f'Stack {k + 1}: ' + inside.format(y=y),
                      (x + 0.5, y + 1.0, z + 0.5),
                      'left' if k == len(fires) - 1 else 'right'))
    path = f'{OUT}/chimney_fire_hall_closeup.png'
    render(sub, iso('back-left', yaw=40), path, labels=labs,
           title=f'Chimney fire: great hall, two stacks ({h} housing)',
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
    for h in HOUSINGS:
        wh, w = built(h, lambda wd: (wd, wd.assemble()[0]))
        print(f'--- housing {h}: {HOUSING_TEXT[h]}')
        for x, y, z in chimney_fires(w):
            X, Z = wh.xz(x, z)
            print(f'campfire: design ({x}, {y}, {z}) -> world X {X} Y {y + wh.dy()} Z {Z}, '
                  f'under it: {w.blocks.get((x, y - 1, z)).name}')
        for spec, (n, d) in additions(h).items():
            print(f'  adds per building: {spec} ({n} chimney(s)): {d}')
        if not a.no_export:
            m = export_ward(wh, w, h)['model']
            print(f'ward: {len(m.states)} blocks, world X {m.min[0]}..{m.max[0]} '
                  f'Y {m.min[1]}..{m.max[1]} Z {m.min[2]}..{m.max[2]}, paste corner {m.min}'
                  + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    if not a.no_render:
        st = Style(label_size=LABEL_SIZE, label_gap=12)
        tower_compare(st)
        tower_views(wd, st)
        hall_view(wd, st)
    return 0


if __name__ == '__main__':
    # under `python -m blockrender <scene>` argv holds the scene path, not options
    main(sys.argv[1:] if sys.argv[0].endswith('chimney_fire.py') else [])
