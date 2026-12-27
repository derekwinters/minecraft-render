"""The ward's tall tower house (plot (2, 2)) and its switchback stair: cutaways, sections
and a plan of every floor, drawn world-true from the module exactly as wards/v10_ward.json
builds it (castlekit form crow_stepped with the `stair` measurement of
buildings/tall_tower_house.json; parts.landing_stair).

The stair climbs only on straight runs and changes direction only on flat landings (The user,
Dec 2026): a 2 x 5 switchback along the south (back) wall, one lap per storey. From the
floor landing at the west end, 3 treads up east along the inner lane, a 2-cell half-landing
across the east end at floor +3, 3 treads back west along the south wall, the third set in
the next floor's top slab row, flush with it, then the floor landing turns into the next
flight (The user: "3 stairs up one direction, three stairs up the other"). The ground storey
has its own 2-block floor, smooth stone on stone, top at the walking level (The user: "The
bottom level needs a floor."; the `ground_floor` measurement).

    python -m blockrender scenes/greymantle/tall_tower_house_stair.py

Writes out/tall_tower_house_<view>.png:
    cutaway             from the north-west, the west wall, the west roof slope and all but
                        the south 3 rows off (view only): the stair on every floor
    cutaway_stair       from the south-east, east and south walls off: every flight and
                        half-landing in profile from the ground floor to the garret
    section_front       1-block slice through the south wall lane, looking north: the
                        flight back west, its top tread set in the floor
    section_side        slice through the east end (treads and half-landings), looking east
    plan_<k>_<floor>    one plan per floor (ground, storeys 1..3, garret); the ground plan
                        shows the ground floor's smooth stone
    plans               the plans side by side
and runs the stair check (interiors.check_stair with the flat-turn check) on the module as
built in the ward.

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
NOTE = ('Shell unchanged (kit TALL, 8 x 10, 24-row walls, 2-block floors). Stair: 2 x 5 '
        'switchback, turns only on flat landings (ESTIMATE). Ground floor: smooth stone on '
        'stone, 2 thick.')
GROUND_FLOOR = 'Ground floor: smooth stone on stone, 2 thick'   # CODE: style roles ground_floor(_base)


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
        self.cells = sorted({c for c, _, _ in self.path})
        self.pl = wd.placement()                                 # design -> world
        fr = info['footprint']
        self.turret_cells = set()
        for (tx, tz) in ((fr[0], fr[2]), (fr[1] - 2, fr[2]), (fr[0], fr[3] - 2),
                         (fr[1] - 2, fr[3] - 2)):
            self.turret_cells |= {(x, z) for x in range(tx, tx + 3) for z in range(tz, tz + 3)}
        self.chimney = {(self.x1 - 1, z) for z in range(self.z0 + 4, self.z0 + 6)}
        first = self.steps(0)
        self.lane_in = first[0][0][1]                            # z of the inner lane (up east)
        self.lane_wall = first[-1][0][1]                         # z of the lane by the south wall

    def wx(self, lib_x):
        """World X of a column of the mirrored (world-true) picture."""
        return self.pl.pos(-1 - lib_x, 0, 0)[0]

    def wz(self, z):
        return self.pl.pos(0, 0, z)[2]

    def wy(self, y):
        return self.pl.pos(0, y, 0)[1]

    def c(self, cell, y):
        return (cell[0] + .5, y, cell[1] + .5)

    def storey(self, k):
        """[(cell, walking y, kind)] between floor k and floor k + 1 (both excluded)."""
        lo, hi = self.floors[k], self.floors[k + 1]
        return [(c, s, kind) for c, s, kind in self.path if lo < s < hi]

    def steps(self, k):
        """Treads from floor k to floor k + 1, lowest first (the last one set in floor k + 1)."""
        lo, hi = self.floors[k], self.floors[k + 1]
        return [(c, s) for c, s, kind in self.path if kind == 'step' and lo < s <= hi]

    def half(self, k):
        """The half-landing (turn cells) between floor k and floor k + 1."""
        return [(c, s) for c, s, kind in self.storey(k) if kind == 'turn']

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
    zk = f.lane_in - 1                                          # one room row in front of the stair
    clip = {'x': (f.x0 + 1, None), 'z': (zk, None)}             # west wall and the north part off
    labels = floor_labels(f, lambda k, F: (f.x0 + 1.5, F, zk + .5), 'left')
    n = len(f.floors) - 1
    for k in range(n):                                          # each storey's half-landing
        c, s = f.half(k)[0]
        labels.append(L(f'Half-landing, floor +{s - f.g} (flat turn)',
                        f.c(c, s - .5), 'right'))
    c, s = f.steps(2)[1]
    labels.append(L('3 treads up east (inner lane)', f.c(c, s - .5), 'left'))
    c, s = f.steps(0)[-2]
    labels.append(L('3 treads back west (south wall lane)', f.c(c, s - .5), 'right'))
    labels += [
        L('Floor landing: turns into the next flight', f.c(f.landing(1)[-1], f.floors[1]),
          'right'),
        L('Top tread, flush with the garret floor', f.c(f.steps(n - 1)[-1][0], f.floors[-1] - .5),
          'right'),
        L(GROUND_FLOOR, (f.x0 + 4.5, f.floors[0] - 1, zk), 'left'),
    ]
    render(H.world(lift_west_roof(w, f)), iso('front-right', pitch=CUT_PITCH),
           f'{OUT}_cutaway.png', clip=H.clip(clip), labels=labels, style=st, scale=CUT_SCALE,
           compass=H.rose(wd.rose()),
           title='Tall tower house: switchback stair along the south wall, cutaway from the '
                 'north-west (west wall, west roof slope and all but the south 3 rows off)',
           note=NOTE)


def cutaway_stair(w, f, wd, st):
    clip = {'x': (None, f.x1 - 1), 'z': (None, f.z1 - 1)}        # east and south walls off
    labels = floor_labels(f, lambda k, F: (f.x1 - 1.5, F, f.z0 + 2.5) if k < len(f.floors) - 1
                          else (f.x0 + 2.5, F, f.z1 - 1.5), 'right')   # the garret's east side is the chimney
    for k in range(len(f.floors) - 1):
        c, s = f.half(k)[-1]
        labels.append(L(f'Half-landing, floor +{s - f.g}', f.c(c, s - .5), 'left'))
    c, s = f.steps(1)[-1]
    labels.append(L('3 treads up west, the top one set in the floor', f.c(c, s - .5), 'left'))
    labels += [
        L('Top landing in the garret', f.c(f.landing(len(f.floors) - 1)[0], f.floors[-1]),
          'left'),
        L(GROUND_FLOOR, (f.x0 + 3.5, f.floors[0] - 1, f.z1), 'left'),
    ]
    hole = [c for c in f.cells if c[1] == f.lane_in and
            w.blocks.get((c[0], f.floors[2] - 1, c[1])) is None]
    labels.append(L('Opening in each floor (5 cells)', f.c(hole[0], f.floors[2] - 1), 'right'))
    gr = rails(w, f, 1)
    if gr:
        labels.append(L('Guard rail (spruce fence)', f.c(gr[len(gr) // 2], f.floors[1] + .7),
                        'right'))
    gr0 = rails(w, f, 0)
    if gr0:
        labels.append(L('Guard rail (stone brick wall)', f.c(gr0[len(gr0) // 2], f.floors[0] + .7),
                        'right'))
    render(H.world(w), iso('back-left', pitch=CUT_PITCH), f'{OUT}_cutaway_stair.png',
           clip=H.clip(clip), labels=labels, style=st, scale=CUT_SCALE, compass=H.rose(wd.rose()),
           title='Tall tower house: the switchback in profile, cutaway from the south-east '
                 '(east and south walls off)', note=NOTE)


# ------------------------------------------------------------------ sections
def section_front(w, f, st):
    zw = f.lane_wall                                            # the lane by the south wall
    labels = []
    for k in range(len(f.floors)):
        labels.append(L(floor_label(f, k), (f.x0 + 1.5, f.floors[k] - (.5 if k else 0), zw + .5),
                        'left'))
    F1 = f.floors[1]
    labels.append(L(f'2-block floor (rows {F1 - 2 - f.g:+d}, {F1 - 1 - f.g:+d})',
                    (f.x0 + 1.5, F1 - 1, zw + .5), 'left'))
    c, s = f.steps(1)[-2]
    labels.append(L('Tread up west (2nd of 3)',
                    (c[0] + .5, s - .5, zw + .5), 'right'))
    c, s = f.steps(2)[-1]
    labels.append(L('Top tread (3rd of 3), set in the floor flush with it',
                    (c[0] + .5, s - .5, zw + .5), 'right'))
    c, s = f.steps(1)[3]
    labels.append(L('First tread back west, off the half-landing', (c[0] + .5, s - .5, zw + .5),
                    'right'))
    c, s = [(c, s) for c, s in f.half(2) if c[1] == zw][0]
    labels.append(L('Half-landing block (flat turn)', (c[0] + .5, s - .5, zw + .5), 'right'))
    lc = [q for q in f.landing(1) if q[1] == zw][0]
    labels.append(L('Floor landing (flat turn)', (lc[0] + .5, f.floors[1] - .5, zw + .5), 'right'))
    hole = [c for c in f.cells if c[1] == zw and                # open through both slab rows
            all(w.blocks.get((c[0], y, c[1])) is None for y in (f.floors[3] - 2, f.floors[3] - 1))]
    if hole:
        labels.append(L('Opening in the floor', (hole[-1][0] + .5, f.floors[3] - 1, zw + .5),
                        'right'))
    labels.append(L('Garret floor = top 2 wall rows', (f.x0 + 1.5, f.top, zw + .5), 'left'))
    labels.append(L(f'{GROUND_FLOOR} (rows -2, -1)', (f.x0 + 4.5, f.floors[0] - 1, zw + .5),
                    'right'))
    render(H.world(w), ortho('back'), f'{OUT}_section_front.png', clip={'z': (zw, zw)},
           ruler=True, grid=True, labels=labels, style=st, scale=SECTION_SCALE,
           ruler_vfmt=lambda y: f'{y - f.g:+d}', ruler_vtitle='height above the ground floor',
           ruler_hmap=f.wx, ruler_htitle='world X (east on the right)', ruler_every=2,
           title='Tall tower house: section through the south wall lane of the stair, '
                 'looking north (3 treads up west, the top one in the floor)',
           note=NOTE)


def section_side(w, f, st):
    xc = max(c[0] for c, _ in f.steps(0))                       # the east end tread column
    labels = []
    for k in range(len(f.floors)):
        labels.append(L(floor_label(f, k), (xc, f.floors[k] - (.5 if k else 0), f.z0 + 2.5), 'left'))
    c, s = [(c, s) for c, s in f.steps(1) if c[0] == xc][0]
    labels.append(L('Last tread up east (inner lane)', (xc, s - .5, c[1] + .5), 'right'))
    c, s = [(c, s) for c, s in f.steps(2) if c[0] == xc][-1]
    labels.append(L('First tread back west (south wall lane)', (xc, s - .5, c[1] + .5), 'right'))
    c, s = f.half(0)[-1]                                        # the cell beside the south wall
    labels.append(L('Half-landing beyond (flat turn, level with the last tread up)',
                    (c[0] + .5, s - .5, c[1] + .5), 'right'))
    gr = [q for q in rails(w, f, 2) if q[0] == xc]
    if gr:
        labels.append(L('Guard rail', (xc + .5, f.floors[2] + .7, gr[0][1] + .5), 'left'))
    # mirrored view: design +x (east) is library -x, so 'right' looks from library +x =
    # design west; the clip keeps the design east end from the tread column
    render(H.world(w), ortho('right'), f'{OUT}_section_side.png',
           clip=H.clip({'x': (xc, xc + 1)}),
           ruler=True, grid=True, labels=labels, style=st, scale=SECTION_SCALE,
           ruler_vfmt=lambda y: f'{y - f.g:+d}', ruler_vtitle='height above the ground floor',
           ruler_hmap=f.wz, ruler_htitle='world Z', ruler_every=2,
           title='Tall tower house: section through the east end of the stair, looking east',
           note=NOTE)


# ------------------------------------------------------------------ plans
def plan_labels(w, f, k, info):
    F = f.floors[k]
    out = []
    last = k == len(f.floors) - 1
    land = f.landing(k)
    if not last:
        c, s = f.steps(k)[0]
        out.append(L('Stair up east (3 treads)', f.c(c, s), 'right'))
        c, s = f.half(k)[0]
        out.append(L(f'Half-landing at +{s - f.g} (flat turn)', f.c(c, s), 'left'))
    if k:
        cut = GARRET_CUT if last else PLAN_CUT                  # a cell open in the whole cut
        hole = [c for c in f.cells
                if all(w.blocks.get((c[0], y, c[1])) is None for y in range(F - 2, F + cut + 1))]
        if hole:
            out.append(L('Opening in the floor, stair down', f.c(hole[0], F - 2), 'left'))
    if k:
        c, s = f.steps(k - 1)[-1]
        out.append(L('Top tread of the flight up, flush with the floor', f.c(c, s), 'left'))
    if last:
        out.append(L('Garret landing (1 cell)', f.c(land[0], F), 'right'))
    else:
        out.append(L(f'Floor landing ({len(land)} cells, the turn is flat)', f.c(land[0], F),
                     'right'))
    r = rails(w, f, k)
    if r:
        out.append(L(f'Guard rail ({"stone brick wall" if k == 0 else "spruce fence"})',
                     f.c(r[-1], F + 1), 'left'))
    if k == 0:
        out.append(L('Front door', (f.x0 + 3.5, F + 1, f.z0 + .5), 'right'))
        out.append(L(GROUND_FLOOR, (f.x0 + 3.5, F, f.z0 + 4.5), 'right'))
    if last:
        cx = f.x1 - 1
        cz = f.z0 + 1 + 3
        out.append(L('Chimney stack', (cx + .5, F + 1, cz + .5), 'left'))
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
    lines = I.check_stair(w, st['path'], st['floors'], st['floors'], st['interior'],
                          st['solid'], 'tall tower house in the ward', flat_turns=True)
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
    sheet(paths, 'Tall tower house: the switchback stair on every floor (north at the bottom)',
          f'{OUT}_plans.png')


if __name__ == '__main__':
    main()
