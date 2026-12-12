"""Tower-house interiors: cutaways, floor plans and a section.

The concept-6 tower house fitted out inside, tall (24-block walls: ground
+ 3 storeys + garret) and short (18: ground + 2 storeys + garret), on a
flat grass pad. Builders and the vertical standard live in interiors.py;
INTERIORS.md explains them. USER: every floor is 2 blocks thick. All other
numbers are ESTIMATE (proposal).

    python -m blockrender scenes/modular-castle/interiors_tower_house.py

Writes out/interiors_tower_house_<view>.png:
    tall_cut_fl     cutaway from the front-left (front and left walls off)
    tall_cut_bl     cutaway from the back-left (back and left walls off)
    plan_<room>     one plan per storey of the tall tower, cut above the furniture
    plans           all plans side by side
    section         front section through the fireplace, with ruler
    short_cut_fl    cutaway of the short tower
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import interiors as I                        # noqa: E402
from blockrender import World, render, iso, ortho, L, Style  # noqa: E402
from blockrender.render import BG, INK, font  # noqa: E402

X0, Z0 = 0, 0               # tower corner (scene placement only)
G = 1                       # ground-floor walking level (scene placement only)
PAD = 4                     # ESTIMATE: grass pad margin round the tower
PLAN_CUT = 2                # plans cut at floor + 2 (above tables and beds)
GARRET_CUT = 1              # garret plan cut lower, under the first roof course
PLAN_MARGIN = 1             # plan crop beyond the walls (turrets stick out 1)
PLAN_SCALE = 100            # px per block, the same for every plan
SECTION_IZ = I.HEARTH_Z    # section cut: keep interior rows iz >= this (through the hearths)
PANEL_H = 1300              # plan sheet: panel height in px
SHEET_GAP = 30
OUT = 'out/interiors_tower_house'
STYLE = Style(label_size=22)
CUT_PITCH = 18              # cutaway camera pitch (degrees): low enough to see each room's back wall


def build(h):
    w = World()
    I.pad(w, X0 - PAD, X0 + I.TW - 1 + PAD, Z0 - PAD, Z0 + I.TD - 1 + PAD, G)
    info = I.tower_house(w, X0, Z0, G, h)
    I.apron(w, info['t'])
    return w, info


def floor_label(info, k):
    room = I.ROOM_NAMES[info['rooms'][k]]
    return f'{room}, floor +{info["t"].floors[k] - info["t"].g}'


def tread(info, k, near=(1, 1)):
    """Top of the tread of the flight above storey k that minimises
    near[0]*ix + near[1]*iz, i.e. nearest the camera: (1, 1) for a
    front-left view, (1, -1) for back-left."""
    t = info['t']
    lo, hi = t.floors[k], t.floors[k + 1]
    steps = [(c, s) for (c, s, kind) in info['path'] if kind == 'step' and lo < s < hi]
    c, s = min(steps, key=lambda cs: (near[0] * cs[0][0] + near[1] * cs[0][1], cs[1]))
    return (t.X(c[0]) + .5, s, t.Z(c[1]) + .5)


def cut_labels(info, view):
    t = info['t']
    f = t.floors
    c = lambda ix, y, iz: (t.X(ix) + .5, y, t.Z(iz) + .5)   # noqa: E731
    out = []
    if view == 'fl':
        side_l, side_r = 'left', 'right'
        for k in range(t.n + 1):
            out.append(L(floor_label(info, k), c(1, f[k], 2 if k < t.n else 3), 'left'))
        out += [
            L('2-block floor (2 solid layers)', (t.X(1) + .5, f[1] - 1, t.Z(0)), side_r),
            L('Fireplace + deepslate chimney breast', c(5, f[1] + .5, I.HEARTH_Z), side_r),
            L('Newel stair (stone, 6 rises per storey)', tread(info, t.n - 2), side_r),
            L('Step up into a turret closet', (t.X(5) + .5, f[t.n - 1] + .8, t.Z(0) + .5),
              side_r),
            L('Chimney stack', (t.X(5) + .5, info['ridge_y'], t.Z(2) + .5), side_r),
        ]
    else:
        for k in range(t.n + 1):
            out.append(L(floor_label(info, k), c(1, f[k], 3), 'left'))
        out += [
            L('Newel stair, treads round a stone post', tread(info, 1, (1, -1)), 'right'),
            L('Stair opening in the 2-block floor', (t.X(3) + 1, f[1] - 1, t.Z(7) + 1), 'right'),
            L('Guard rail', c(2, f[2] + .7, 6), 'right'),
            L('Hall fireplace', c(5, f[1] + .5, I.HEARTH_Z), 'right'),
            L('Chamber fireplace', c(5, f[2] + .5, I.HEARTH_Z), 'right'),
            L('Timber floor: dark oak beams + planks', (t.X(1) + .5, f[3] - 1.5, t.Z(7) + 1),
              'right'),
        ]
    return out


def cutaways(w, info, name, views=('fl', 'bl')):
    t = info['t']
    for v in views:
        if v == 'fl':
            clip = {'x': (t.x0 + 1, None), 'z': (t.z0 + 1, None)}
            cam = iso('front-left', pitch=CUT_PITCH)
        else:
            clip = {'x': (t.x0 + 1, None), 'z': (None, t.z1 - 1)}
            cam = iso('back-left', pitch=CUT_PITCH)
        title = (f'Tower house interior, {"tall" if t.n == 4 else "short"} '
                 f'({t.h}-block walls): cutaway from the {"front-left" if v == "fl" else "back-left"}')
        render(w, cam, f'{OUT}_{name}_cut_{v}.png', clip=clip, title=title,
               labels=cut_labels(info, v), style=STYLE, min_long_side=1800,
               note='Every floor 2 blocks thick, 4 clear above; storey = 6 blocks. '
                    'All sizes ESTIMATE except the 2-block floors (USER).')


PLAN_LABELS = {             # (text, (ix, height above the floor finish, iz))
    'store': [('Cask rack', (0, 2, 6)), ('Barrels', (0, 2, 0)), ('Chests', (4, 1, 0)),
              ('Hay', (0, 2, 3)), ('Front door', (2, 1, -1)), ('Stair foot', (5, 0, 5)),
              ('Chimney breast (solid)', (5, 1, 2)), ('Stone rail', (3, 1, 4))],
    'hall': [('Long table + benches', (1, 1, 2)), ('Fireplace', (5, 1, 2)),
             ('Hearth stone', (4, 0, 1)), ('Red runner', (3, 0, 1)), ('Sideboard', (0, 1, 6)),
             ('Stair landing', (3, 0, 5)), ("Lord's seat", (1, 1, 5))],
    'chamber': [('Bed', (1, 1, 1)), ('Night stand + candle', (0, 1, 2)), ('Chest', (2, 1, 1)),
                ('Wardrobe', (0, 2, 5)), ('Rug', (3, 0, 3)), ('Fireplace', (5, 1, 2)),
                ('Writing desk', (3, 1, 0)), ('Stair landing', (3, 0, 7))],
    'study': [('Bookshelves', (0, 3, 5)), ('Crafting table', (1, 1, 0)), ('Desk + candle', (3, 1, 0)),
              ('Armour stands', (4, 1, 2)), ('Turret closet', (-1, 2, -1)),
              ('Turret closet ', (6, 2, -1)), ('Turret closet  ', (-1, 2, 8)),
              ('Stair landing (3 cells)', (4, 0, 7)), ('Chimney flue', (5, 1, 2))],
    'garret': [('Bunks along the eave', (0, 1, 3)),
               ('Hay', (1, 2, 7)), ('Stair arrives', (5, 0, 7)), ('Chimney', (5, 1, 2)),
               ('Chests', (4, 1, 0)), ('Turret wall', (0, 2, 0))],
}


def stair_plan_labels(info, k):
    """'Stair up' at the first tread above storey k and 'Stair down' at
    the opening in its floor (the treads of the flight below)."""
    t = info['t']
    F = t.floors[k]
    out = []
    up = [(c, s) for (c, s, kind) in info['path'] if kind == 'step' and s == F + 1]
    if up:
        c, s = up[0]
        out.append(L('Stair up', (t.X(c[0]) + .5, s, t.Z(c[1]) + .5), 'right'))
    down = [(c, s) for (c, s, kind) in info['path'] if kind == 'step' and s == F - 1]
    if down:
        c, s = down[0]
        out.append(L('Stair down (opening)', (t.X(c[0]) + .5, s, t.Z(c[1]) + .5), 'right'))
    return out


def plans(w, info):
    t = info['t']
    paths = []
    for k, room in enumerate(info['rooms']):
        F = t.floors[k]
        cut = PLAN_CUT if k < t.n else GARRET_CUT
        m = PLAN_MARGIN if k >= t.n - 1 else 0         # turrets only reach the top storeys
        clip = {'x': (t.x0 - m, t.x1 + m),
                'z': (t.z0 - m, t.z1 + m),
                'y': (F - 2, F + cut)}
        labels = []
        for text, (ix, dy, iz) in PLAN_LABELS[room]:
            x = t.X(ix) + .5
            z = t.Z(iz) + .5
            side = 'left' if ix <= 3 else 'right'
            labels.append(L(text.strip(), (x, F - 1 + dy, z), side))
        labels += stair_plan_labels(info, k)
        p = f'{OUT}_plan_{room}.png'
        render(w, ortho('top'), p, clip=clip, ruler=True, grid=True, labels=labels,
               title=f'Plan: {floor_label(info, k)} (cut at floor +{cut})',
               style=STYLE, scale=PLAN_SCALE)
        paths.append((p, floor_label(info, k)))
    return paths


def sheet(paths):
    ims = [Image.open(p).convert('RGB') for p, _ in paths]
    f = PANEL_H / max(im.height for im in ims)          # one factor: plans stay 1:1
    ims = [im.resize((int(im.width * f), int(im.height * f)), Image.LANCZOS) for im in ims]
    cap = font(34)
    cap_h = 70
    W = sum(im.width for im in ims) + SHEET_GAP * (len(ims) + 1)
    H = PANEL_H + cap_h + 2 * SHEET_GAP + 60
    out = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(out)
    d.text((SHEET_GAP, SHEET_GAP), 'Tall tower house: plans of every storey (front at the bottom)',
           font=font(40), fill=INK)
    x = SHEET_GAP
    for im, (_, caption) in zip(ims, paths):
        y = SHEET_GAP + 60
        d.text((x + 10, y + 10), caption, font=cap, fill=INK)
        out.paste(im, (x, y + cap_h))
        x += im.width + SHEET_GAP
    p = f'{OUT}_plans.png'
    out.save(p)
    print(f'wrote {p}  {W}x{H}')


def section(w, info):
    t = info['t']
    zc = t.Z(SECTION_IZ)
    labels = []
    for k in range(t.n + 1):
        labels.append(L(floor_label(info, k), (t.X(2) + .5, t.floors[k] + .5, zc), 'right'))
    for k in (1, 2):
        labels.append(L(f'2-block floor (y {t.floors[k] - 2 - t.g:+d}, {t.floors[k] - 1 - t.g:+d})',
                        (t.X(1) + .5, t.floors[k] - 1, zc), 'right'))
    labels += [L('Hall fireplace', (t.X(5) + .5, t.floors[1] + .5, zc), 'right'),
               L('Chamber fireplace', (t.X(5) + .5, t.floors[2] + .5, zc), 'right'),
               L('Chimney breast + stack', (t.X(5) + .5, t.floors[3] + 2, zc), 'right'),
               L('Newel stair', (t.X(4) + .5, t.floors[2] + 2.5, zc), 'right'),
               L('Garret floor = top 2 wall rows', (t.X(4) + .5, t.top, zc), 'right')]
    render(w, ortho('front'), f'{OUT}_section.png', clip={'z': (zc, None)}, ruler=True,
           grid=True, labels=labels, style=STYLE, min_long_side=1800,
           ruler_vfmt=lambda y: f'{y - t.g:+d}', ruler_vtitle='height above ground floor',
           title='Tall tower house: section through the fireplace, looking back')


def main():
    w, info = build(I.TALL_H)
    print('\n'.join(I.check(w, info)))
    cutaways(w, info, 'tall')
    section(w, info)
    sheet(plans(w, info))
    ws, infos = build(I.SHORT_H)
    print('\n'.join(I.check(ws, infos)))
    cutaways(ws, infos, 'short', views=('fl',))


if __name__ == '__main__':
    main()
