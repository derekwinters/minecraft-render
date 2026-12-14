"""Tower-house interiors on the kit shells: cutaways, floor plans, section.

The kit's tall tower house (8 x 10, 24-row walls: ground + 3 storeys +
garret) and short tower house (8 x 8, 18 rows: ground + 2 storeys + garret)
fitted out inside, each on a flat grass pad. Shells: kit.py / catalog.md.
Builders: interiors.py; INTERIORS.md explains them. USER: every floor is 2
blocks thick. Storey 6 / clear 4: AGREED (catalog). Everything else inside
is ESTIMATE (proposal).

    python -m blockrender scenes/modular-castle/interiors_tower_house.py

Writes out/interiors_tower_house_<view>.png:
    tall_cut_fl, tall_cut_bl    cutaways of the tall tower (front and left
                                walls off / back and left walls off; the
                                near roof slope is lifted so the garret shows)
    plan_<room>                 one plan per storey of the tall tower
    plans                       tall plans side by side
    section                     tall tower, front section through the fireplaces
    short_cut_fl, short_cut_bl  cutaways of the short tower
    short_plan_<room>, short_plans   the same plans for the short tower
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import interiors as I                        # noqa: E402
from blockrender import World, render, iso, ortho, L, Style  # noqa: E402
from blockrender.render import BG, INK, font  # noqa: E402

X0, Z0 = 0, 0               # tower front-left wall corner (scene placement only)
G = 1                       # ground-floor walking level (scene placement only)
PAD = 4                     # ESTIMATE: grass pad margin round the tower
PLAN_CUT = 2                # plans cut at floor + 2 (above tables and beds)
GARRET_CUT = 1              # garret plan cut lower, under the first roof course
PLAN_MARGIN = 1             # plan crop beyond the walls (turrets stick out 1)
PLAN_SCALE = 100            # px per block, the same for every plan
PANEL_H = 1300              # plan sheet: panel height in px
SHEET_GAP = 30
OUT = 'out/interiors_tower_house'
STYLE = Style(label_size=22)
CUT_PITCH = 18              # cutaway camera pitch (degrees): low enough to see each room's back wall
NOTE = ('Every floor 2 blocks thick (USER), 4 clear rows, storey = 6 (catalog). '
        'Shell = kit tower house; fit-out is a proposal (ESTIMATE).')


def build(size, roof_side=None):
    w = World()
    spec = I.SIZES[size]['kit']
    I.pad(w, X0 - PAD, X0 + spec['W'] - 1 + PAD, Z0 - PAD, Z0 + spec['D'] - 1 + PAD, G)
    info = I.tower_house(w, X0, Z0, G, size)
    t = info['t']
    I.apron(w, t.x0, t.x1, t.z0, t.z1, G)
    if roof_side:
        I.open_roof(w, t, roof_side)
    return w, info


def floor_label(info, k):
    room = I.ROOM_NAMES[info['rooms'][k]]
    return f'{room}, floor +{info["t"].floors[k] - info["t"].g}'


def tread(info, k, near=(1, 1)):
    """Top of the tread of the flight above storey k that minimises
    near . (x, z), i.e. nearest the camera."""
    t = info['t']
    lo, hi = t.floors[k], t.floors[k + 1]
    steps = [(c, s) for (c, s, kind) in info['path'] if kind == 'step' and lo < s < hi]
    c, s = min(steps, key=lambda cs: (near[0] * cs[0][0] + near[1] * cs[0][1], cs[1]))
    return (c[0] + .5, s, c[1] + .5)


def cut_labels(info, view):
    t = info['t']
    f = t.floors
    c = lambda ix, y, iz: (t.X(ix) + .5, y, t.Z(iz) + .5)   # noqa: E731
    bz = t.breast[0][1]
    out = []
    tall = t.size == 'tall'
    # room labels on the left, at a free floor cell near the camera
    room_cell = {('tall', 'fl'): (2, 1), ('tall', 'bl'): (2, 6),
                 ('short', 'fl'): (4, 4), ('short', 'bl'): (3, 4)}[(t.size, view)]
    for k in range(t.n + 1):
        out.append(L(floor_label(info, k), c(room_cell[0], f[k], room_cell[1]), 'left'))
    hk = 1                                                     # hall fireplace storey
    if view == 'fl':
        out += [
            L('2-block floor (2 solid layers)', (t.X(1) + .5, f[1] - 1, t.Z(0)), 'right'),
            L('Fireplace on the chimney breast', c(t.IW - 1, f[hk] + .5, bz), 'right'),
            L('Newel stair (polished andesite)', tread(info, t.n - 2 if tall else 1), 'right'),
            L('Chimney stack', (t.kit['chimney'][0] + .5, t.ridge, t.kit['chimney'][1] + .5),
              'right'),
        ]
        if tall:
            out.append(L('Step up into a turret closet',
                         (t.X(t.IW - 1) + .5, f[t.n - 1] + .8, t.Z(0) + .5), 'right'))
    else:
        out += [
            L('Newel stair, treads round a post', tread(info, 1, (1, -1)), 'right'),
            L('Stair opening in the 2-block floor',
              _opening_point(info, 2 if tall else 1), 'right'),
            L('Hall fireplace', c(t.IW - 1, f[1] + .5, bz), 'right'),
            L('Chamber fireplace', c(t.IW - 1, f[2] + .5, bz), 'right'),
            L('Timber floor: dark oak beams + planks',
              (t.X(0) + .5, f[2] - 1.5, t.Z(t.ID - 1) + 1), 'right'),
        ]
        if not tall:
            out.append(L('Guard rail', _rail_point(w_cache[t.size], info, 2), 'right'))
    return out


w_cache = {}


def _opening_point(info, k):
    """A point on the edge of the stair opening in floor k."""
    t = info['t']
    F = t.floors[k]
    hs = sorted(c for (c, s, kind) in info['path'] if kind == 'step' and F - 3 <= s <= F - 1)
    c = max(hs, key=lambda c: (-c[0], c[1]))
    return (c[0] + .5, F - 1, c[1] + .5)


def _rail_point(w, info, k):
    t = info['t']
    F = t.floors[k]
    for ix, iz in sorted(t.interior(), key=lambda c: (-c[1], c[0])):
        b = w.get(t.X(ix), F, t.Z(iz))
        if b is not None and b.name == I.MAT['rail_wood']:
            return (t.X(ix) + .5, F + .7, t.Z(iz) + .5)
    raise ValueError('no rail')


CUT_VIEWS = {   # view -> (camera, clip builder, roof side to lift)
    'fl': ('front-left', lambda t: {'x': (t.x0 + 1, None), 'z': (t.z0 + 1, None)}),
    'bl': ('back-left', lambda t: {'x': (t.x0 + 1, None), 'z': (None, t.z1 - 1)}),
}
ROOF_SIDE = {('tall', 'fl'): '-x', ('tall', 'bl'): '-x', ('short', 'fl'): '-z',
             ('short', 'bl'): '+z'}


def cutaways(size, views=('fl', 'bl')):
    for v in views:
        w, info = build(size, ROOF_SIDE[(size, v)])
        w_cache[size] = w
        t = info['t']
        cam_name, clip_fn = CUT_VIEWS[v]
        title = (f'Tower house interior, {size} ({t.h}-row walls): cutaway from the '
                 f'{cam_name}, near roof slope lifted')
        render(w, iso(cam_name, pitch=CUT_PITCH), f'{OUT}_{size}_cut_{v}.png',
               clip=clip_fn(t), title=title, labels=cut_labels(info, v), style=STYLE,
               min_long_side=1800, note=NOTE)


PLAN_LABELS = {             # (size, room) -> [(text, (ix, height above the floor finish, iz))]
    ('tall', 'store'): [
        ('Cask rack', (0, 2, 6)), ('Barrels', (0, 2, 0)), ('Chests', (4, 1, 0)),
        ('Hay', (0, 2, 3)), ('Front door', (2, 1, -1)), ('Stair foot', (3, 0, 7)),
        ('Chimney breast (solid)', (5, 1, 3)), ('Barrel under the stair', (3, 1, 6)),
        ('Stone rail', (4, 1, 4))],
    ('tall', 'hall'): [
        ('Long table + benches', (1, 1, 2)), ('Fireplace, 2 campfires', (5, 1, 3)),
        ('Hearth stones', (4, 0, 3)), ('Red runner', (3, 0, 1)), ('Sideboard', (0, 1, 6)),
        ('Stair landing', (3, 0, 5)), ("Lord's seat", (1, 1, 5)), ('Guard rail', (2, 1, 7))],
    ('tall', 'chamber'): [
        ('Bed', (1, 1, 1)), ('Night stand + candle', (0, 1, 0)), ('Chest', (2, 1, 1)),
        ('Wardrobe', (0, 2, 6)), ('Rug', (3, 0, 3)), ('Fireplace', (5, 1, 3)),
        ('Writing desk', (3, 1, 0)), ('Stair landing (2 cells)', (4, 0, 5))],
    ('tall', 'study'): [
        ('Bookshelves', (0, 3, 3)), ('Crafting table', (1, 1, 7)), ('Desk + candle', (3, 1, 0)),
        ('Armour stands', (5, 1, 1)), ('Chest', (1, 1, 0)),
        ('Turret closet', (-1, 2, -1)), ('Turret closet ', (6, 2, -1)),
        ('Turret closet  ', (-1, 2, 8)),
        ('Stair landing (3 cells)', (5, 0, 6)), ('Chimney flue', (5, 1, 3))],
    ('tall', 'garret'): [
        ('Bunks along the eave', (0, 1, 3)), ('Hay', (1, 2, 7)), ('Stair arrives', (5, 0, 6)),
        ('Chimney stack', (5, 1, 3)), ('Chests', (4, 1, 0)), ('Turret wall', (0, 2, 0))],
    ('short', 'store'): [
        ('Front door', (2, 1, -1)), ('Stair foot', (2, 0, 0)), ('Chests', (4, 1, 0)),
        ('Cask rack', (0, 2, 5)), ('Hay', (3, 2, 5)), ('Barrels', (5, 2, 5)),
        ('Chimney breast (solid)', (5, 1, 2)), ('Stone rail', (0, 1, 3)),
        ('Barrel under the stair', (2, 1, 2))],
    ('short', 'hall'): [
        ('Table + bench', (2, 1, 4)), ("Lord's seat", (0, 1, 4)),
        ('Fireplace, 2 campfires', (5, 1, 2)), ('Hearth stones', (4, 0, 3)),
        ('Sideboard', (5, 1, 5)), ('Stair landing', (2, 0, 2)), ('Runner', (3, 0, 3)),
        ('Guard rail', (3, 1, 0))],
    ('short', 'chamber'): [
        ('Bed', (3, 1, 4)), ('Night stand', (2, 1, 5)), ('Chest', (3, 1, 3)),
        ('Wardrobe', (5, 2, 5)), ('Writing desk', (5, 1, 1)), ('Fireplace', (5, 1, 3)),
        ('Stair landing', (0, 0, 2)), ('Turret closet', (6, 2, -1)),
        ('Turret closet ', (-1, 2, 6)), ('Rug', (1, 0, 4))],
    ('short', 'garret'): [
        ('Bunks along the eave', (2, 1, 5)), ('Hay', (5, 1, 4)), ('Stair arrives', (0, 0, 0)),
        ('Chimney stack', (5, 1, 2)), ('Chest', (4, 1, 0)), ('Gable window', (-1, 2, 2))],
}


def stair_plan_labels(info, k):
    """'Stair up' at the first tread above floor k and 'Stair down' at the
    opening in its floor (the treads of the flight below)."""
    t = info['t']
    F = t.floors[k]
    out = []
    up = [(c, s) for (c, s, kind) in info['path'] if kind == 'step' and s == F + 1]
    if up:
        c, s = up[0]
        out.append(L('Stair up', (c[0] + .5, s, c[1] + .5), 'right'))
    down = [(c, s) for (c, s, kind) in info['path'] if kind == 'step' and s == F - 1]
    if down:
        c, s = down[0]
        out.append(L('Stair down (opening)', (c[0] + .5, s, c[1] + .5), 'right'))
    return out


def plans(size):
    w, info = build(size)
    t = info['t']
    prefix = f'{OUT}_' if size == 'tall' else f'{OUT}_short_'
    paths = []
    for k, room in enumerate(info['rooms']):
        F = t.floors[k]
        cut = PLAN_CUT if k < t.n else GARRET_CUT
        m = PLAN_MARGIN if k >= t.n - 1 else 0         # turrets only reach the top storeys
        clip = {'x': (t.x0 - m, t.x1 + m), 'z': (t.z0 - m, t.z1 + m), 'y': (F - 2, F + cut)}
        labels = []
        for text, (ix, dy, iz) in PLAN_LABELS[(size, room)]:
            side = 'left' if ix <= t.IW // 2 - 1 else 'right'
            labels.append(L(text.strip(), (t.X(ix) + .5, F - 1 + dy, t.Z(iz) + .5), side))
        labels += stair_plan_labels(info, k)
        p = f'{prefix}plan_{room}.png'
        render(w, ortho('top'), p, clip=clip, ruler=True, grid=True, labels=labels,
               title=f'Plan: {floor_label(info, k)} (cut at floor +{cut})',
               style=STYLE, scale=PLAN_SCALE)
        paths.append((p, floor_label(info, k)))
    return w, info, paths


def sheet(paths, title, out):
    ims = [Image.open(p).convert('RGB') for p, _ in paths]
    f = PANEL_H / max(im.height for im in ims)          # one factor: plans stay 1:1
    ims = [im.resize((int(im.width * f), int(im.height * f)), Image.LANCZOS) for im in ims]
    cap = font(34)
    cap_h = 70
    W = sum(im.width for im in ims) + SHEET_GAP * (len(ims) + 1)
    H = PANEL_H + cap_h + 2 * SHEET_GAP + 60
    img = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((SHEET_GAP, SHEET_GAP), title, font=font(40), fill=INK)
    x = SHEET_GAP
    for im, (_, caption) in zip(ims, paths):
        y = SHEET_GAP + 60
        d.text((x + 10, y + 10), caption, font=cap, fill=INK)
        img.paste(im, (x, y + cap_h))
        x += im.width + SHEET_GAP
    img.save(out)
    print(f'wrote {out}  {W}x{H}')


def section(w, info):
    t = info['t']
    bz = t.breast[0][1]
    zc = t.Z(bz)
    labels = []
    for k in range(t.n + 1):
        labels.append(L(floor_label(info, k), (t.X(2) + .5, t.floors[k] + .5, zc), 'right'))
    for k in (1, 2):
        labels.append(L(f'2-block floor (rows {t.floors[k] - 2 - t.g:+d}, '
                        f'{t.floors[k] - 1 - t.g:+d})',
                        (t.X(1) + .5, t.floors[k] - 1, zc), 'right'))
    xb = t.X(t.IW - 1) + .5
    labels += [L('Hall fireplace', (xb, t.floors[1] + .5, zc), 'right'),
               L('Chamber fireplace', (xb, t.floors[2] + .5, zc), 'right'),
               L('Chimney breast + stack', (xb, t.floors[3] + 2, zc), 'right'),
               L('Newel stair', (t.X(t.spec['newel'][0]) + .5, t.floors[2] + 2.5, zc), 'right'),
               L('Garret floor = top 2 wall rows', (t.X(3) + .5, t.top, zc), 'right')]
    render(w, ortho('front'), f'{OUT}_section.png', clip={'z': (zc, None)}, ruler=True,
           grid=True, labels=labels, style=STYLE, min_long_side=1800,
           ruler_vfmt=lambda y: f'{y - t.g:+d}', ruler_vtitle='height above ground floor',
           title='Tall tower house: section through the fireplaces, looking back')


def main():
    w, info, paths = plans('tall')
    print('\n'.join(I.check_tower(w, info)))
    sheet(paths, 'Tall tower house (kit, 8 x 10): plans of every storey (front at the bottom)',
          f'{OUT}_plans.png')
    section(w, info)
    cutaways('tall')
    ws, infos, paths = plans('short')
    print('\n'.join(I.check_tower(ws, infos)))
    sheet(paths, 'Short tower house (kit, 8 x 8): plans of every storey (front at the bottom)',
          f'{OUT}_short_plans.png')
    cutaways('short')


if __name__ == '__main__':
    main()
