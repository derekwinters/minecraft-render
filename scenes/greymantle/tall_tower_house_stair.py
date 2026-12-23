"""The ward's tall tower house (plot (2, 2)) and its newel stair: cutaway, sections and a
plan of every floor, drawn world-true from the module exactly as wards/v10_ward.json builds
it (castlekit form crow_stepped with the `stair` measurement of
buildings/tall_tower_house.json; parts.newel_stair, the interiors.py stair of INTERIORS.md).

    python -m blockrender scenes/greymantle/tall_tower_house_stair.py

Writes out/tall_tower_house_<view>.png:
    cutaway             from the north-west, north and west walls and the west roof slope
                        off (view only): the stair in its corner on every floor
    cutaway_stair       from the south-east, east and south walls off: every flight in
                        profile from the ground floor to the garret
    section_front       2-block slice through the newel row and the back row of treads,
                        looking south
    section_side        2-block slice through the newel column and the east column of
                        treads, looking east
    plan_<k>_<floor>    one plan per floor (ground, storeys 1..3, garret)
    plans               the plans side by side
and runs the stair check (interiors.check_stair) on the module as built in the ward.

Every block position comes from the data files (style, building spec, ward file); the
constants below only choose what to show.
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

import interiors as I                                  # noqa: E402
from blockrender import render, iso, ortho, Style      # noqa: E402
from blockrender.render import BG, INK, font           # noqa: E402
from castlekit import Ward                             # noqa: E402
from castlekit import handed as H                      # noqa: E402
from castlekit.handed import L                         # noqa: E402  label points mirrored

OUT = 'out/tall_tower_house'
WARD = 'v10_ward'
BID = 'tall'
PAD_MARGIN = 2              # ESTIMATE (view only): pad shown round the tower's footprint
CUT_PITCH = 22              # ESTIMATE (view only): cutaway camera pitch, low enough to see each landing
CUT_SCALE = 34              # ESTIMATE (view only): px per block, cutaway
SECTION_SCALE = 44          # ESTIMATE (view only): px per block, sections
PLAN_SCALE = 100            # ESTIMATE (view only): px per block, every plan the same
PLAN_CUT = 2                # ESTIMATE (view only): storey plans cut at floor + 2
GARRET_CUT = 1              # ESTIMATE (view only): garret plan cut lower, under the roof
PANEL_H = 1300              # ESTIMATE (view only): plan sheet panel height, px
SHEET_GAP = 30              # ESTIMATE (view only): plan sheet gaps, px
LABEL_SIZE = 22             # ESTIMATE (view only): label font px
FLOOR_NAMES = ('Ground floor', 'Storey 1', 'Storey 2', 'Storey 3', 'Garret')   # CODE: 4 storeys + garret
NOTE = ('Shell unchanged (kit TALL, 8 x 10, 24-row walls, 2-block floors). Stair: '
        'interiors.py / INTERIORS.md design, ESTIMATE.')


def build():
    wd = Ward(WARD)
    w, own, infos, blds = wd.build(ids=[BID], pads=True)
    info = infos[BID]
    fx0, fx1, fz0, fz1 = info['footprint']
    keep = (fx0 - PAD_MARGIN, fx1 + PAD_MARGIN, fz0 - PAD_MARGIN, fz1 + PAD_MARGIN)
    w.blocks = {p: b for p, b in w.blocks.items()
                if keep[0] <= p[0] <= keep[1] and keep[2] <= p[2] <= keep[3]}
    return wd, w, info


class Frame:
    """The tower in the ward frame: walls box, floors and stair cells."""

    def __init__(self, wd, info):
        st = info['stair']
        fx0, fx1, fz0, fz1 = info['footprint']
        self.x0, self.x1, self.z0, self.z1 = fx0 + 1, fx1 - 1, fz0 + 1, fz1 - 1   # walls
        self.g = wd.g
        self.top = self.g + info['top']
        self.st = st
        self.path = st['path']
        self.floors = st['floors']
        self.nx, self.nz = st['newel']
        self.cells = sorted({c for c, _, _ in self.path})
        self.pl = wd.placement()                                 # design -> world
        fr = info['footprint']
        self.turret_cells = set()
        for (tx, tz) in ((fr[0], fr[2]), (fr[1] - 2, fr[2]), (fr[0], fr[3] - 2),
                         (fr[1] - 2, fr[3] - 2)):
            self.turret_cells |= {(x, z) for x in range(tx, tx + 3) for z in range(tz, tz + 3)}
        self.chimney = {(self.x1 - 1, z) for z in range(self.z0 + 4, self.z0 + 6)}

    def wx(self, lib_x):
        """World X of a column of the mirrored (world-true) picture."""
        return self.pl.pos(-1 - lib_x, 0, 0)[0]

    def wz(self, z):
        return self.pl.pos(0, 0, z)[2]

    def wy(self, y):
        return self.pl.pos(0, y, 0)[1]

    def c(self, cell, y):
        return (cell[0] + .5, y, cell[1] + .5)

    def steps(self, k):
        """Treads of the flight from floor k to floor k + 1, lowest first."""
        lo, hi = self.floors[k], self.floors[k + 1]
        return [(c, s) for c, s, kind in self.path if kind == 'step' and lo < s < hi]

    def landing(self, k):
        return [c for c, s, kind in self.path if kind == f'land{k}']


def floor_label(f, k):
    return f'{FLOOR_NAMES[k]}, floor +{f.floors[k] - f.g}'


def rails(w, f, k):
    F = f.floors[k]
    return [c for c in sorted(f.st['interior'])
            if (b := w.blocks.get((c[0], F, c[1]))) is not None and
            b.name in ('stone_brick_wall', 'spruce_fence')]


# ------------------------------------------------------------------ cutaways
def lift_west_roof(w, f):
    """View only: a copy of w without the roof west of the ridge over the tower (turrets
    and the chimney stack stay), so the garret shows from the north-west."""
    out = type(w)()
    xm = (f.x0 + f.x1 + 1) // 2
    out.blocks = {p: b for p, b in w.blocks.items()
                  if not (p[1] > f.top and f.x0 <= p[0] < xm and f.z0 <= p[2] <= f.z1 and
                          (p[0], p[2]) not in f.turret_cells | f.chimney)}
    return out


def floor_labels(f, at, side):
    return [L(floor_label(f, k), at(k, f.floors[k]), side) for k in range(len(f.floors))]


def cutaway(w, f, wd, st):
    clip = {'x': (f.x0 + 1, None), 'z': (f.z0 + 1, None)}       # north and west walls off
    labels = floor_labels(f, lambda k, F: (f.x0 + 2.5, F, f.z0 + 2.5), 'left')
    for k in range(len(f.floors) - 1):                          # the lowest treads show under each slab
        c, s = f.steps(k)[0 if k == 0 else 1]
        labels.append(L(f'Flight {k + 1}: 5 treads up from {FLOOR_NAMES[k].lower()}',
                        f.c(c, s), 'right'))
    labels += [
        L('Newel post (polished andesite)', (f.nx + .5, f.floors[0] + 1.5, f.nz), 'right'),
        L('Stair arrives in the garret', f.c(f.landing(len(f.floors) - 1)[0], f.floors[-1]),
          'right'),
        L('Chimney stack (garret)', (f.x1 - .5, f.floors[-1] + 2, f.z0 + 5), 'right'),
    ]
    render(H.world(lift_west_roof(w, f)), iso('front-right', pitch=CUT_PITCH),
           f'{OUT}_cutaway.png', clip=H.clip(clip), labels=labels, style=st, scale=CUT_SCALE,
           compass=H.rose(wd.rose()),
           title='Tall tower house: newel stair in the south-east corner, cutaway from the '
                 'north-west (north and west walls, west roof slope off)', note=NOTE)


def cutaway_stair(w, f, wd, st):
    clip = {'x': (None, f.x1 - 1), 'z': (None, f.z1 - 1)}        # east and south walls off
    labels = floor_labels(f, lambda k, F: (f.x1 - 1.5, F, f.z0 + 2.5) if k < len(f.floors) - 1
                          else (f.x0 + 2.5, F, f.z1 - 1.5), 'right')   # the garret's east side is the chimney
    for k in range(len(f.floors) - 1):
        fl = f.steps(k)
        c, s = fl[len(fl) // 2]
        labels.append(L(f'Flight {k + 1}: 5 treads, rise 1', f.c(c, s), 'left'))
    labels += [
        L('Top landing in the garret', f.c(f.landing(len(f.floors) - 1)[0], f.floors[-1]),
          'left'),
        L('Stair opening in each floor (3 cells)', f.c(f.landing(2)[-1], f.floors[2] - 1), 'right'),
    ]
    gr = rails(w, f, 1)
    if gr:
        labels.append(L('Guard rail (spruce fence)', f.c(gr[0], f.floors[1] + .7), 'right'))
    gr0 = rails(w, f, 0)
    if gr0:
        labels.append(L('Guard rail (stone brick wall)', f.c(gr0[0], f.floors[0] + .7), 'right'))
    render(H.world(w), iso('back-left', pitch=CUT_PITCH), f'{OUT}_cutaway_stair.png',
           clip=H.clip(clip), labels=labels, style=st, scale=CUT_SCALE, compass=H.rose(wd.rose()),
           title='Tall tower house: the stair in profile, cutaway from the south-east '
                 '(east and south walls off)', note=NOTE)


# ------------------------------------------------------------------ sections
def section_front(w, f, st):
    zc = f.nz
    labels = []
    for k in range(len(f.floors)):
        labels.append(L(floor_label(f, k), (f.x0 + 1.5, f.floors[k] - (.5 if k else 0), zc), 'right'))
    F1 = f.floors[1]
    labels.append(L(f'2-block floor (rows {F1 - 2 - f.g:+d}, {F1 - 1 - f.g:+d})',
                    (f.x0 + 2.5, F1 - 1, zc), 'right'))
    labels.append(L('Newel post, ground floor to garret', (f.nx + .5, f.floors[2] + 3, zc), 'left'))
    cut = [(c, s) for c, s, kind in f.path if c[1] == zc and kind == 'step']
    c, s = cut[1]
    labels.append(L('Tread in the section plane', (c[0] + .5, s - .5, zc), 'left'))
    back = [(c, s) for c, s, kind in f.path if c[1] == zc + 1 and kind == 'step']
    c, s = back[len(back) // 2]
    labels.append(L('Treads along the back wall', (c[0] + .5, s - .5, zc + 1), 'left'))
    hole = [c for c in f.cells if c[1] == zc and
            w.blocks.get((c[0], f.floors[3] - 1, c[1])) is None]
    if hole:
        labels.append(L('Opening in the floor', (hole[0][0] + .5, f.floors[3] - 1.5, zc), 'left'))
    labels.append(L('Garret floor = top 2 wall rows', (f.x0 + 1.5, f.top, zc), 'right'))
    render(H.world(w), ortho('front'), f'{OUT}_section_front.png', clip={'z': (zc, zc + 1)},
           ruler=True, grid=True, labels=labels, style=st, scale=SECTION_SCALE,
           ruler_vfmt=lambda y: f'{y - f.g:+d}', ruler_vtitle='height above the ground floor',
           ruler_hmap=f.wx, ruler_htitle='world X (east on the left)', ruler_every=2,
           title='Tall tower house: section through the newel row, looking south', note=NOTE)


def section_side(w, f, st):
    xc = f.nx
    labels = []
    for k in range(len(f.floors)):
        labels.append(L(floor_label(f, k), (xc, f.floors[k] - (.5 if k else 0), f.z0 + 2.5), 'left'))
    labels.append(L('Newel post', (xc + .5, f.floors[3] + 2.5, f.nz + .5), 'right'))
    cut = [(c, s) for c, s, kind in f.path if c[0] == xc and kind == 'step']
    c, s = cut[len(cut) // 2]
    labels.append(L('Tread in the section plane', (xc, s - .5, c[1] + .5), 'right'))
    land = [(c, s) for c, s, kind in f.path if c[0] == xc and kind.startswith('land')]
    c, s = land[0]
    labels.append(L('Landing beside the newel', (xc, s - .5, c[1] + .5), 'right'))
    # mirrored view: design +x (east) is library -x, so 'right' looks from library +x =
    # design west; the clip keeps the design east half from the newel column
    render(H.world(w), ortho('right'), f'{OUT}_section_side.png',
           clip=H.clip({'x': (xc, xc + 1)}),
           ruler=True, grid=True, labels=labels, style=st, scale=SECTION_SCALE,
           ruler_vfmt=lambda y: f'{y - f.g:+d}', ruler_vtitle='height above the ground floor',
           ruler_hmap=f.wz, ruler_htitle='world Z', ruler_every=2,
           title='Tall tower house: section through the newel column, looking east', note=NOTE)


# ------------------------------------------------------------------ plans
def plan_labels(w, f, k, info):
    F = f.floors[k]
    out = []
    last = k == len(f.floors) - 1
    land = f.landing(k)
    land_side = 'left'
    if not last:
        c, s = f.steps(k)[0]
        # the picture is mirrored (east on the left): a label goes on the side its
        # point is nearer, so the leaders of the landing and the first tread never overlap
        up_side = 'left' if c[0] > land[-1][0] else 'right'
        land_side = 'right' if up_side == 'left' else 'left'
        out.append(L('Stair up', f.c(c, s), up_side))
    if k:
        cut = GARRET_CUT if last else PLAN_CUT                  # a cell open in the whole cut
        hole = [c for c in f.cells
                if all(w.blocks.get((c[0], y, c[1])) is None for y in range(F - 2, F + cut + 1))]
        out.append(L('Opening in the floor, stair down', f.c(hole[0], F - 2),
                     'left'))
    out.append(L(f'Landing ({len(land)} cell{"s" if len(land) > 1 else ""})',
                 f.c(land[-1], F), land_side))
    out.append(L('Newel post', (f.nx + .5, F + (1 if last else PLAN_CUT), f.nz + .5), 'left'))
    r = rails(w, f, k)
    if r:
        out.append(L(f'Guard rail ({"stone brick wall" if k == 0 else "spruce fence"})',
                     f.c(r[-1], F + 1), 'right'))
    if k == 0:
        out.append(L('Front door', (f.x0 + 3.5, F + 1, f.z0 + .5), 'right'))
    if last:
        cx = f.x1 - 1
        cz = f.z0 + 1 + 3
        out.append(L('Chimney stack', (cx + .5, F + 1, cz + .5), 'right'))
    return out


def plans(w, f, info, st, wd):
    paths = []
    for k, F in enumerate(f.floors):
        last = k == len(f.floors) - 1
        cut = GARRET_CUT if last else PLAN_CUT
        m = 1 if k >= len(f.floors) - 2 else 0                  # turrets on the top storeys
        clip = {'x': (f.x0 - m, f.x1 + m), 'z': (f.z0 - m, f.z1 + m), 'y': (F - 2, F + cut)}
        p = f'{OUT}_plan_{k}_{FLOOR_NAMES[k].lower().replace(" ", "")}.png'
        render(H.world(w), ortho('top'), p, clip=H.clip(clip), ruler=True, grid=True,
               labels=plan_labels(w, f, k, info), style=st, scale=PLAN_SCALE,
               compass=H.rose(wd.rose()), ruler_hmap=f.wx, ruler_htitle='world X', ruler_size=24,
               ruler_vmap=f.wz, ruler_vtitle='world Z',
               title=f'Plan: {floor_label(f, k)} (cut at floor +{cut}), north at the bottom')
        paths.append((p, floor_label(f, k)))
    return paths


def sheet(paths, title, out):
    ims = [Image.open(p).convert('RGB') for p, _ in paths]
    s = PANEL_H / max(im.height for im in ims)                 # one factor: plans stay 1:1
    ims = [im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS) for im in ims]
    cap_h = 70
    W = sum(im.width for im in ims) + SHEET_GAP * (len(ims) + 1)
    Hh = PANEL_H + cap_h + 2 * SHEET_GAP + 60
    img = Image.new('RGB', (W, Hh), BG)
    d = ImageDraw.Draw(img)
    d.text((SHEET_GAP, SHEET_GAP), title, font=font(40), fill=INK)
    x = SHEET_GAP
    for im, (_, caption) in zip(ims, paths):
        y = SHEET_GAP + 60
        d.text((x + 10, y + 10), caption, font=font(34), fill=INK)
        img.paste(im, (x, y + cap_h))
        x += im.width + SHEET_GAP
    img.save(out)
    print(f'wrote {out}  {W}x{Hh}')


def check(w, f):
    st = f.st
    lines = I.check_stair(w, st['path'], st['floors'], st['floors'][1:], st['interior'],
                          st['solid'], 'tall tower house in the ward')
    print('\n'.join(lines))


def main():
    os.makedirs('out', exist_ok=True)
    wd, w, info = build()
    f = Frame(wd, info)
    check(w, f)
    st = Style(label_size=LABEL_SIZE, label_gap=12)
    cutaway(w, f, wd, st)
    cutaway_stair(w, f, wd, st)
    section_front(w, f, st)
    section_side(w, f, st)
    paths = plans(w, f, info, st, wd)
    sheet(paths, 'Tall tower house: the newel stair on every floor (north at the bottom)',
          f'{OUT}_plans.png')


if __name__ == '__main__':
    main()
