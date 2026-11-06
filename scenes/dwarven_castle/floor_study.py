"""Floor study: palette B with six different `floor` materials.

The floor role covers the walking surfaces (castle_front.floor_cells): the main
face wall-walk at y 23, the left tower's crown deck and flat ledge corners, the
right tower roof, and the entrance path, step, recess floor and threshold.
Everything else is palette B from palette_study.py; geometry is identical.

    python -m blockrender scenes/dwarven_castle/floor_study.py                  # both rounds
    FLOOR_ROUNDS=3 python -m blockrender scenes/dwarven_castle/floor_study.py   # round 3 only
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image, ImageDraw  # noqa: E402

from blockrender import World, render, iso, ortho, Style  # noqa: E402
from blockrender.render import font, BG, INK  # noqa: E402
import castle_front as CF  # noqa: E402
import entrance as E  # noqa: E402
import palette_study as PS  # noqa: E402

OUT = 'out'
PALETTE_B = dict(PS.VARIANTS[1][2])

# Cameras (estimates; floors need a steeper look-down than the usual iso)
FULL_YAW, FULL_PITCH = 45, 50          # whole front, from the front-left
FULL_SCALE = 22                        # px per block, same for all six
PANEL_SCALE = 22                       # px per block in the 3x2 sheet (largest that fits a 960 px column)
ENT_YAW, ENT_PITCH = 35, 38            # entrance close-up
ENT_SCALE = 70
ENT_CLIP = {'x': (-5, 12), 'y': (-1, 9), 'z': (-7, 6)}   # entrance floor area
COMPARE_W = 3000

# Round 2 (user picked 3 and 5 from round 1, plus granite checkers / border)
FLOORS2 = [
    ('polished_granite', 'Polished granite', 'polished_granite'),
    ('checker_deepslate_tuff', 'Checker: pol. deepslate / pol. tuff',
     ('checker', 'polished_deepslate', 'polished_tuff')),
    ('checker_granite_deepslate', 'Checker: pol. granite / pol. deepslate',
     ('checker', 'polished_granite', 'polished_deepslate')),
    ('checker_granite_tuff', 'Checker: pol. granite / pol. tuff',
     ('checker', 'polished_granite', 'polished_tuff')),
    ('checker_granite_blackstone', 'Checker: pol. granite / pol. blackstone',
     ('checker', 'polished_granite', 'polished_blackstone')),
    ('granite_deepslate_border', 'Granite, polished deepslate border',
     ('border', 'polished_granite', 'polished_deepslate')),
]

# Round 3: simpler entrance approach, patterns on the recess floor / threshold
GD = ('checker', 'polished_granite', 'polished_deepslate')
DT = ('checker', 'polished_deepslate', 'polished_tuff')
G_BORDER = ('border', 'polished_granite', 'polished_deepslate')
INSIDE = ('recess', 'threshold')
OUTSIDE = ('path', 'step')
ROOF = ('wallwalk', 'lt_deck', 'lt_ledge', 'rt_deck')


def per_area(**groups):
    """{area: spec} from keyword groups: inside=..., outside=..., roof=..."""
    m = {'inside': INSIDE, 'outside': OUTSIDE, 'roof': ROOF}
    return {a: spec for g, spec in groups.items() for a in m[g]}


FLOORS3 = [
    ('combo_checker_border', 'Granite/deepslate checker, deepslate border',
     ('border', GD, 'polished_deepslate')),
    ('simple_granite_inside_gd', 'Granite approach, granite/deepslate checker inside',
     per_area(outside=G_BORDER, inside=GD, roof=G_BORDER)),
    ('simple_granite_inside_dt', 'Granite approach, deepslate/tuff checker inside',
     per_area(outside=G_BORDER, inside=DT, roof=G_BORDER)),
    ('simple_tiles_inside_gd', 'Deepslate tile approach, granite/deepslate checker inside',
     per_area(outside='deepslate_tiles', inside=GD, roof='polished_granite')),
]

# Round 3 entrance camera: steeper and more front-on so the recess floor and
# threshold under the overhang show; clip above the tuff arch (y 8) so the
# overhang does not hide them. Same for all four.
ENT3_YAW, ENT3_PITCH = 28, 46
ENT3_CLIP = {'x': (-5, 12), 'y': (-1, 8), 'z': (-7, 6)}

# Round 4: granite/deepslate checker inside, "just deepslate" everywhere else
FLOORS4 = [
    ('outside_polished_deepslate', 'Outside: polished deepslate',
     per_area(outside='polished_deepslate', inside=GD, roof='polished_deepslate')),
    ('outside_deepslate_tiles', 'Outside: deepslate tiles',
     per_area(outside='deepslate_tiles', inside=GD, roof='deepslate_tiles')),
    ('outside_deepslate', 'Outside: plain deepslate',
     per_area(outside='deepslate', inside=GD, roof='deepslate')),
]

# Round 5 (user-given split): simple deepslate outside (path, step, recess floor,
# threshold); bordered granite/deepslate checker on the roofs (wall-walk, tower
# decks, ledge corners).
OUTSIDE5 = ('path', 'step', 'recess', 'threshold')
ROOF5 = ('wallwalk', 'lt_deck', 'lt_ledge', 'rt_deck')
ROOF5_SPEC = ('border', GD, 'polished_deepslate')


def split5(outside):
    return {**{a: outside for a in OUTSIDE5}, **{a: ROOF5_SPEC for a in ROOF5}}


FLOORS5 = [
    ('outside_polished_deepslate', 'Outside: polished deepslate', split5('polished_deepslate')),
    ('outside_deepslate_tiles', 'Outside: deepslate tiles', split5('deepslate_tiles')),
    ('outside_deepslate', 'Outside: plain deepslate', split5('deepslate')),
]
FULL5_YAW, FULL5_PITCH = 45, 62     # steeper so the wall-walk and decks read
TOP5_SCALE = 44                     # px per block for floor5_top.png

FLOORS = [
    ('deepslate_tiles', 'Deepslate tiles', 'deepslate_tiles'),
    ('polished_diorite', 'Polished diorite', 'polished_diorite'),
    ('polished_granite', 'Polished granite', 'polished_granite'),
    ('polished_tuff', 'Polished tuff', 'polished_tuff'),
    ('checker_deepslate_tuff', 'Checker: polished deepslate / polished tuff',
     ('checker', 'polished_deepslate', 'polished_tuff')),
    ('checker_tiles_blackstone', 'Checker: deepslate tiles / polished blackstone',
     ('checker', 'deepslate_tiles', 'polished_blackstone')),
]


def describe(spec):
    if isinstance(spec, dict):
        parts = []
        groups = ((('outside: path, step, recess floor, threshold', OUTSIDE5),
                   ('wall-walk + tower decks', ROOF5))
                  if spec.get('recess') == spec.get('path') else
                  (('approach (path + step)', OUTSIDE),
                   ('recess floor + threshold', INSIDE),
                   ('wall-walk + tower decks', ROOF)))
        for label, areas in groups:
            parts.append(f'{label}: {describe(spec[areas[0]])}')
        return '\n'.join(parts)
    if isinstance(spec, tuple) and spec[0] == 'checker':
        return f'{PS.nice(spec[1])} / {PS.nice(spec[2])} checker'
    if isinstance(spec, tuple) and spec[0] == 'border':
        return f'{describe(spec[1])} with {PS.nice(spec[2])} border'
    if spec is None:
        return 'as palette B'
    return PS.nice(spec)
    return PS.nice(spec)


def stairs_for_safe(n):
    from blockrender.palette import stairs_for
    try:
        return stairs_for(n)
    except KeyError:
        return None


def step_note(spec):
    from blockrender.palette import stairs_for
    if isinstance(spec, dict):
        spec = spec['step']
    names = spec[1:] if isinstance(spec, tuple) else (spec,)
    if isinstance(spec, tuple) and spec[0] == 'border':
        names = (spec[2],)
    out = []
    for n in names:
        st = CF.step_stairs_for(n)
        note = '' if st == stairs_for_safe(n) else ' (no vanilla stairs for this block)'
        out.append(PS.nice(st) + note)
    return ' / '.join(dict.fromkeys(out))


def sheet(paths, titles, out_path, cols=3, width=COMPARE_W):
    ims = [Image.open(p).convert('RGB') for p in paths]
    rows = (len(ims) + cols - 1) // cols
    gap, pad, title_h = 24, 32, 64
    panel_w = (width - 2 * pad - (cols - 1) * gap) // cols
    assert max(im.width for im in ims) <= panel_w, 'panel render wider than its column; lower PANEL_SCALE'
    panel_h = max(im.height for im in ims)
    H = 2 * pad + rows * (title_h + panel_h) + (rows - 1) * gap
    out = Image.new('RGB', (width, H), BG)
    d = ImageDraw.Draw(out)
    ft = font(30)
    for i, (im, t) in enumerate(zip(ims, titles)):
        r, c = divmod(i, cols)
        x = pad + c * (panel_w + gap)
        y = pad + r * (title_h + panel_h + gap)
        d.text((x + 6, y + 14), t, font=ft, fill=INK)
        out.paste(im, (x + (panel_w - im.width) // 2, y + title_h))
        d.rectangle([x, y + title_h, x + panel_w - 1, y + title_h + panel_h - 1],
                    outline=(204, 200, 192), width=2)
    out.save(out_path)
    print(f'wrote {out_path}  {out.width}x{out.height}')


def pad_same(paths):
    ims = [Image.open(p).convert('RGB') for p in paths]
    W, H = max(i.width for i in ims), max(i.height for i in ims)
    for p, im in zip(paths, ims):
        if im.size != (W, H):
            c = Image.new('RGB', (W, H), BG)
            c.paste(im, ((W - im.width) // 2, 0))
            c.save(p)


def run(floors, prefix, entrance_sheet=None, ent_view=None, cols=3,
        panel_scale=None, ent_panel_scale=None, full_view=None):
    fy, fp = full_view or (FULL_YAW, FULL_PITCH)
    full_cam = iso('front-left', yaw=fy, pitch=fp)
    ent_yaw, ent_pitch, ent_clip = ent_view or (ENT_YAW, ENT_PITCH, ENT_CLIP)
    ent_cam = iso('front-left', yaw=ent_yaw, pitch=ent_pitch)
    tmp = f'{OUT}/.panels'
    os.makedirs(tmp, exist_ok=True)
    fulls, ents, panels, epanels, titles = [], [], [], [], []
    for i, (stem, title, spec) in enumerate(floors, 1):
        w = CF.build_castle_front(World(), {**PALETTE_B, 'floor': spec})
        name = f'{prefix}_{i}_{stem}'
        sep = '\n' if isinstance(spec, dict) else ' '
        cap = (f'Floor:{sep}{describe(spec)}\n'
               f'Front step: {step_note(spec)}. Everything else: palette B.')
        render(w, full_cam, f'{OUT}/{name}.png', scale=FULL_SCALE,
               title=f'Floor {i}: {title}', note=cap)
        render(w, ent_cam, f'{OUT}/{name}_entrance.png', scale=ENT_SCALE, clip=ent_clip,
               title=f'Floor {i}: {title}, entrance',
               note=f'Floor:{sep}{describe(spec)}')
        p = f'{tmp}/{name}.png'
        render(w, full_cam, p, scale=panel_scale or PANEL_SCALE, style=Style(margin=12))
        panels.append(p)
        if entrance_sheet:
            ep = f'{tmp}/{name}_entrance.png'
            render(w, ent_cam, ep, scale=ent_panel_scale or ENT_PANEL_SCALE, clip=ent_clip, style=Style(margin=12))
            epanels.append(ep)
        fulls.append(f'{OUT}/{name}.png')
        ents.append(f'{OUT}/{name}_entrance.png')
        titles.append(f'{i}  {title}')
    pad_same(fulls)
    pad_same(ents)
    sheet(panels, titles, f'{OUT}/{prefix}_compare.png', cols=cols)
    if entrance_sheet:
        sheet(epanels, titles, f'{OUT}/{entrance_sheet}', cols=cols)


ENT_PANEL_SCALE = 34   # px per block for entrance panels in the 3x2 sheet

if __name__ == '__main__':
    # FLOOR_ROUNDS=2 renders only round 2 (default: both)
    rounds = os.environ.get('FLOOR_ROUNDS', '1,2,3,4,5').split(',')
    if '1' in rounds:
        run(FLOORS, 'floor')
    if '2' in rounds:
        run(FLOORS2, 'floor2', entrance_sheet='floor2_entrance_compare.png')
    if '3' in rounds:
        run(FLOORS3, 'floor3', entrance_sheet='floor3_entrance_compare.png',
            ent_view=(ENT3_YAW, ENT3_PITCH, ENT3_CLIP), cols=2,
            panel_scale=30, ent_panel_scale=50)
    if '4' in rounds:
        run(FLOORS4, 'floor4', entrance_sheet='floor4_entrance_compare.png',
            ent_view=(ENT3_YAW, ENT3_PITCH, ENT3_CLIP), cols=3)
    if '5' in rounds:
        run(FLOORS5, 'floor5', entrance_sheet='floor5_entrance_compare.png',
            ent_view=(ENT3_YAW, ENT3_PITCH, ENT3_CLIP), cols=3,
            full_view=(FULL5_YAW, FULL5_PITCH))
        stem, title, spec = FLOORS5[0]
        w = CF.build_castle_front(World(), {**PALETTE_B, 'floor': spec})
        render(w, ortho('top'), f'{OUT}/floor5_top.png', scale=TOP5_SCALE, ruler=True, grid=True,
               title=f'Floor 5.1 top view: {title} (1 square = 1 block)',
               note='Roofs: polished granite / polished deepslate checker, polished deepslate '
                    'border. Front of the castle at the bottom.')
