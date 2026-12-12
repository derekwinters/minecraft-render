"""Wall-attached stable: two proposals that use the curtain as the back wall.

Derek: "The short tower house connected to the outer wall. That could be a
cool idea for how the stable works as well."

    python -m blockrender scenes/modular-castle/rooms_stable_wall.py

Builders: rooms.stable_wall_a / rooms.stable_wall_b. Notes: ROOMS.md,
section "Wall-attached stable".

The wall is the REAL kit v5 wall (kit.curtain, kit.corner_tower): one whole
48-long back side of the 3 x 3 first ring between two 8 x 8 corner towers,
with a stub of each side curtain (cut short; in the ward they run on to the
front towers). The ward is at -z, so the iso views look at the wall's ward
side. Option A is placed exactly as vision.py places it on its right curtain:
kit.wall_attached, mode 'abut' (d 4..11), from u = CORNER_IN + WALL_GAP + 1 = 7,
34 long, with the railing left out along the open loft (rail_gap = (1, W-2)).
The corner towers' ground doors open along the side curtains' lanes, away
from the stable, as in the vision (where they open along the front / back
lanes).

Writes out/stable_wall_<a|b>_{iso,cut,section,plan,plan_<level>}.png and
out/stable_wall_compare.png, and prints the stall, access, worker-room,
ladder, one-of-each, tower-door and wall-walk checks.

Sources: USER = 2-block floors, 16 x 16 cells. AGREED = 6-block storeys.
Wall numbers from catalog.md v5 / kit.py (USER: 4 thick, walk at g+6 on
local rows 1..2, railing on row 3; corner towers 8 x 8 at local -3..4).
Everything else is ESTIMATE (a proposal). Option B (stable tower astride
the curtain) was NOT chosen; it is kept refitted to v5 for comparison.
"""
import os
import sys
from collections import Counter

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kit as K                              # noqa: E402
import rooms as R                            # noqa: E402
import rooms_function as RF                  # noqa: E402
from blockrender import World, render, iso, ortho, L  # noqa: E402
from blockrender.render import BG, INK, font  # noqa: E402

G = 1                       # scene placement only: ground walking level = curtain g
CELLS = 3                   # catalog v4/v5: first ring 3 x 3 cells, so one side = 48
CELL = K.MOD_N              # USER: 16 x 16 cells
STUB = 6                    # scene only: side curtains drawn from local u 6 (cut short)
WARD_PAD = 10               # scene only: ward ground shown in front of the range
FIELD_PAD = 4               # scene only: field ground behind the wall
PLAN_SCALE = 40             # px per block on the plans (48-long wall side)
CUT_PITCH = 42              # cutaway camera pitch (degrees)
CUT_UP = 1                  # cutaways keep the ground storey up to floor + 1
SECTION_SCALE = 44          # px per block on the sections
OUT = 'out/stable_wall'
STYLE = RF.STYLE
PAL = K.PALETTES['light']   # curtain and towers: light colourway (vision.py)

PFRAME, _ = K.frame(0, 0, 'back')
ZC = PFRAME(0, K.RAIL_ROW)[1]       # curtain's inner-face row = railing row (d 3) = 12
ZW = PFRAME(0, K.WALK_ROWS[1])[1]   # inner walk row (d 2) = 13; walk rows z 13..14
ZF = PFRAME(0, 0)[1]                # field face row (d 0) = 15
STABLE_U0 = K.CORNER_IN + K.WALL_GAP + 1   # = 7 (vision.py): 2 clear of the corner tower's proud row
STABLE_W = R.WS_X1 - R.WS_X0 + 1    # 34 (rooms.py, ESTIMATE), as vision.py
STABLE_D = R.WS_DEPTH               # 8 (rooms.py, ESTIMATE): d 4..11
STABLE_RAIL_GAP = (1, STABLE_W - 2)  # vision.py: railing out along the loft, between the gables
assert STABLE_U0 == R.WS_X0, 'rooms.WS_X0 must be the kit abut origin'
TOWER_DOORS = [(0, 'left'), (CELL * (CELLS - 1), 'right')]   # corner towers: door lane along
                                    # the side stub (cell x, side), 'end' of cell (cx, 0)
WALK = G + K.WALL_WALK      # walk level g + 6
X_END = CELLS * CELL - 1    # 47


def ground(w):
    for x in range(-K.CORNER_OUT - 1, X_END + K.CORNER_OUT + 2):
        for z in range(-WARD_PAD, ZF + FIELD_PAD + 1):
            w.put(x, G - 2, z, 'dirt')
            w.put(x, G - 1, z, 'grass_block')


def wall(w, skip=()):
    """Back curtain (3 cells), side stubs and the two back corner towers."""
    cl = K.corner_box(0, 0, 'back', 'start')
    cr = K.corner_box(CELL * (CELLS - 1), 0, 'back', 'end')
    boxes = [cl, cr] + list(skip)
    for i in range(CELLS):
        K.curtain(w, i * CELL, 0, G, PAL, 'back', skip=boxes)
    K.curtain(w, 0, 0, G, PAL, 'left', u0=STUB, skip=boxes)
    K.curtain(w, CELL * (CELLS - 1), 0, G, PAL, 'right', u0=STUB, skip=boxes)
    # the side wall first: the ground door faces along the side curtain's
    # lane, away from the stable (as in vision.py)
    K.corner_tower(w, [(0, 0, 'left', 'end', G), (0, 0, 'back', 'start', G)], PAL)
    K.corner_tower(w, [(CELL * (CELLS - 1), 0, 'right', 'end', G),
                       (CELL * (CELLS - 1), 0, 'back', 'end', G)], PAL)
    return cl, cr


def paddock(w, x0, x1, z0, z1, gate_x):
    """Fenced paddock in the ward in front of a wagon door (its back side is
    the range's ward wall)."""
    for z in range(z0, z1 + 1):
        for x in (x0, x1):
            w.put(x, G, z, 'oak_fence')
    for x in range(x0, x1 + 1):
        w.put(x, G, z0, 'oak_fence')
    w.put(gate_x, G, z0, 'oak_fence_gate', facing='-z')
    w.put(x0 + 3, G, z0 + 3, 'horse', facing='-x')


def build_a(roof=True):
    """Option A through kit.wall_attached ('abut', as vision.py): the
    builder draws rooms.stable_wall_a in the kit's canonical frame (x 0..W-1,
    ward face z 0, curtain side z D-1, railing row z D); on a back curtain
    that is a pure shift, so t is rooms' frame with its back row on ZC."""
    w = World()
    ground(w)
    wall(w)
    got = {}

    def build(tw, g):
        s = World()
        got['r'] = R.stable_wall_a(s, STABLE_D, g, roof=roof)
        for (x, y, z), b in s.items():
            tw.put(x - R.WS_X0, y, z, b.name, **b.props)
        return {}
    att = K.wall_attached(w, 0, 0, 'back', STABLE_U0, G, build, STABLE_W, STABLE_D,
                          mode='abut', walk_door=False, rail_gap=STABLE_RAIL_GAP)
    t0, items, info = got['r']
    t = R.Frame(att['box'][0], att['box'][2], t0.W, t0.D, t0.g, t0.H)
    assert (t.x0, t.x1, t.z1) == (R.WS_X0, R.WS_X1, ZC) and att['g'] == G
    info = dict(info, attach=att)
    a, b = R.A_WAGON[0]
    paddock(w, t.X(a) - 4, t.X(b) + 4, -WARD_PAD + 2, t.z0 - 2, t.X(a + 1))
    K.weather(w)
    return w, t, items, info


def build_b(roof=True):
    w = World()
    ground(w)
    tx0, tx1 = R.B_TOWER
    wall(w, skip=[(tx0, tx1, ZC - R.WS_DEPTH, ZF + R.B_TOWER_OUT)])
    rt, T, items, info = R.stable_wall_b(w, ZC, G, PAL, roof=roof)
    a, b = R.B_WAGON
    paddock(w, rt.X(a) - 4, rt.X(b) + 4, -WARD_PAD + 2, rt.z0 - 2, rt.X(a + 1))
    K.weather(w)
    return w, rt, T, items, info


# ================================================================ checks
def tower_lanes():
    """Catalog v5: 3 clear in front of every corner tower's ground door. The
    door is the inner corner block (u 4, d 4 of the lower segment's frame),
    facing along that segment's lane; its lane cells are the next 3 columns
    on the lane rows d 4..5. Here the doors face along the side stubs.
    Returns [(door (x, z), [lane cells])]."""
    out = []
    for cx, side in TOWER_DOORS:
        P, _ = K.frame(cx, 0, side)
        uf, st = K.MOD_N - 1 - K.CORNER_IN, -1             # 'end' of the cell side
        cells = [P(uf + st * k, d) for k in (1, 2, 3)
                 for d in (K.CORNER_IN, K.CORNER_IN + 1)]
        out.append((P(uf, K.CORNER_IN), cells))
    return out


def lanes_clear(w, name):
    lines, bad = [], []
    for door, cells in tower_lanes():
        b = w.get(door[0], G, door[1])
        is_door = b is not None and b.name.endswith('_door')
        def clear(c):
            if all(R.passable(w, (c[0], y, c[1])) for y in (G, G + 1)):
                return True
            s = w.get(c[0], G, c[1])                   # the kit's base-batter stair ring:
            return s is not None and s.name.endswith('_stairs') and \
                all(R.passable(w, (c[0], y, c[1])) for y in (G + 1, G + 2))   # a step up
        blocked = [c for c in cells if not clear(c)]
        steps = [c for c in cells if c not in blocked and w.get(c[0], G, c[1]) is not None]
        ok = is_door and not blocked
        xs = sorted({c[0] for c in cells})
        zs = sorted({c[1] for c in cells})
        lines.append(f'  {name}: corner-tower ground door {door} '
                     f'{"present" if is_door else "MISSING"}, door lane x {xs[0]}..{xs[-1]}, '
                     f'z {zs[0]}..{zs[-1]} clear'
                     + (f' (batter step at {steps})' if steps else '')
                     + ' -> ' + ('OK' if ok else f'FAIL {blocked}'))
        if not ok:
            bad.append(f'{name} tower door {door}')
    return lines, bad


def rail_gap_ok(w, t, name):
    """Railing (v5, row d 3 = ZC) out along the open loft (the frame's
    interior x), standing again between the gable ends and the towers."""
    def rail(x):
        b = w.get(x, WALK, ZC)
        return b is not None and b.name == K.RAIL
    gap = range(t.X(0), t.X(t.IW - 1) + 1)
    stay = [x for x in range(K.CORNER_IN + 1, X_END - K.CORNER_IN) if x not in gap]
    left = [x for x in gap if rail(x)]
    miss = [x for x in stay if not rail(x)]
    ok = not left and not miss
    return [f'  {name}: railing (z {ZC}, y {WALK}) out along the loft x {gap[0]}..{gap[-1]}, '
            f'standing on x {stay[0]}..{t.x0} and {t.x1}..{stay[-1]} -> '
            + ('OK' if ok else f'FAIL rail left {left[:5]}, missing {miss[:5]}')], \
        ([] if ok else [name])


def one_of_each(w, box, n_stalls, name):
    """Derek's rule: one of each working block per room (a symmetric pair
    allowed). Stall troughs and hay are one per stall; chests are storage."""
    x0, x1, z0, z1 = box
    c = Counter(b.name for (x, y, z), b in w.items()
                if x0 <= x <= x1 and z0 <= z <= z1 and G - 1 <= y <= G + 20)
    want = dict(lectern=1, barrel=1, cauldron=n_stalls, red_bed=2)
    bad = {k: c.get(k, 0) for k, v in want.items() if c.get(k, 0) != v}
    line = (f'  {name}: lectern {c["lectern"]}, golden-carrot barrel {c["barrel"]}, troughs '
            f'{c["cauldron"]} (one per stall), bed {c["red_bed"] // 2}, chests {c["chest"]} '
            f'(tack 2 + worker 1) -> ' + ('OK' if not bad else f'FAIL {bad}'))
    return [line], ([name] if bad else [])


def ladder_ok(w, t, cell, y0, y1):
    return all((w.get(*t.at(cell[0], y, cell[1])) or None) is not None and
               w.get(*t.at(cell[0], y, cell[1])).name == 'ladder' for y in range(y0, y1 + 1))


def checks_a(w, t, items, info):
    lines, bad = ['Option A: lean-to range, loft off the walk'], []
    ln, b = R.check_stall_cells(w, t, G, info['starts'], 'A')
    lines += ln
    bad += b
    entry = (R.A_WAGON[0][0] + 1, 0)
    ln, b = R.access(w, t, G, entry, items, '  A ground (from a wagon door)')
    lines += ln
    bad += b
    loft = info['loft']
    ln, b = rail_gap_ok(w, t, 'A railing gap')
    lines += ln
    bad += b
    walk_rows = {(ix, iz) for ix in range(t.IW) for iz in (t.ID, t.ID + 1)}   # z ZC, ZW
    ok = R.reach(w, t, loft, (10, t.ID + 1), extra=walk_rows)
    from_walk = (10, t.ID - 1) in ok
    lines.append(f'  A loft reached from the wall walk (walk cell z {ZW} over the railing gap '
                 f'z {ZC} straight onto the loft): ' + ('OK' if from_walk else 'FAIL'))
    if not from_walk:
        bad.append('A loft from walk')
    lad = info['ladder']
    lok = ladder_ok(w, t, lad, G, loft - 1) and lad in R.reach(w, t, loft, (10, t.ID - 1))
    lines.append(f'  A ladder tack room -> loft at {lad}, rungs y {G}..{loft - 1}, top on the loft: '
                 + ('OK' if lok else 'FAIL'))
    if not lok:
        bad.append('A ladder')
    ln, b = R.access(w, t, loft, (10, t.ID - 1), info['loft_items'], '  A loft (from the walk)')
    lines += ln
    bad += b
    ln, b = R.check_worker(w, t, loft, (10, t.ID - 1), info['worker'], "A groom's room (loft)")
    lines += ln
    bad += b
    ln, b = R.check_walk(w, K.CORNER_IN, X_END - K.CORNER_IN, ZW, WALK, 'A wall walk')
    lines += ln
    bad += b
    ln, b = lanes_clear(w, 'A')
    lines += ln
    bad += b
    ln, b = one_of_each(w, (t.x0, t.x1, t.z0, t.z1), R.A_STALLS, 'A one of each')
    lines += ln
    bad += b
    lines.append(f'  A roof: top {info["roof_top"] - G:+d} at the walk edge = '
                 f'{info["roof_top"] - WALK} above the walk -> DEVIATION from the lean-to rule '
                 f'(roof under the walk), proposal')
    return lines, bad


def checks_b(w, rt, T, items, info):
    lines, bad = ['Option B (NOT chosen, kept for comparison): low lean-to + stable tower '
                  'astride the curtain'], []
    ln, b = R.check_stall_cells(w, rt, G, info['starts'], 'B')
    lines += ln
    bad += b
    ln, b = R.access(w, rt, G, (R.B_WAGON[0] + 1, 0), items['ground'],
                     '  B range (from the wagon door)')
    lines += ln
    bad += b
    dx, dz = info['aisle_door']
    door_ok = R.passable(w, (dx, G, dz)) and R.passable(w, (dx, G + 1, dz)) and \
        R.walkable(w, rt, 0, dz - rt.Z(0), G) and R.walkable(w, T, T.IW - 1, dz - T.Z(0), G)
    lines.append(f'  B aisle -> tack-room door (x {dx}, z {dz}): ' + ('OK' if door_ok else 'FAIL'))
    if not door_ok:
        bad.append('B aisle door')
    ln, b = R.access(w, T, G, (T.IW - 1, dz - T.Z(0)), items['tack'], '  B tack room (tower ground)')
    lines += ln
    bad += b
    passage = (0, T.ID - 2)
    ln, b = R.check_worker(w, T, info['F1'], passage, info['worker'],
                           "B groom's room (tower +6, off the walk passage)")
    lines += ln
    bad += b
    lad = info['ladder']
    lok = ladder_ok(w, T, lad, G, T.top) and \
        all(lad in R.reach(w, T, F, lad) for F in (info['F1'], info['F2']))
    lines.append(f'  B ladder {lad}: rungs y {G}..{T.top} (to the deck), steps off at +6 and +12: '
                 + ('OK' if lok else 'FAIL'))
    if not lok:
        bad.append('B ladder')
    ln, b = R.access(w, T, info['F2'], lad, items['hay'], '  B hay loft (tower +12)')
    lines += ln
    bad += b
    ln, b = R.check_walk(w, K.CORNER_IN, X_END - K.CORNER_IN, ZW, WALK,
                         'B wall walk (through the stable tower)')
    lines += ln
    bad += b
    ln, b = lanes_clear(w, 'B')
    lines += ln
    bad += b
    ln, b = one_of_each(w, (T.x0, rt.x1, rt.z0, T.z1), R.B_STALLS, 'B one of each')
    lines += ln
    bad += b
    top = max(y for (x, y, z), blk in w.items()
              if rt.x0 < x <= rt.x1 + 1 and rt.z0 - 1 <= z < ZC)
    rule = top <= WALK - 1
    lines.append(f'  B lean-to roof top y {top} <= walk surface y {WALK - 1} '
                 f'(catalog: roof under the walk): ' + ('OK' if rule else 'FAIL'))
    if not rule:
        bad.append('B roof rule')
    return lines, bad


# ================================================================ renders
def W(x, y, z):
    return (x + .5, y, z + .5)


ROOF_LIFT_IX = 22            # iso of A only: roof lifted over ix >= this to show the loft and walk


def lift_roof(w, x0, x1, z0, z1, y0):
    """Copy-free view aid: drop the roof blocks over x0..x1 (rows z0..z1, y >= y0)."""
    names = {K.SLATE, K.ROOF, R.ROOF_SLAB}
    for (x, y, z), b in list(w.items()):
        if x0 <= x <= x1 and z0 <= z <= z1 and y >= y0 and b.name in names:
            w.remove(x, y, z)


def iso_a(w, t, info):
    lift_roof(w, t.X(ROOF_LIFT_IX), t.x1, t.z0 - 1, ZC - 1, info['loft'])
    lab = [L('Corner tower 8 x 8 (kit v5): walk door at g+6, ladder inside', W(1, WALK + 7, ZC), 'left'),
           L('Curtain 4 thick: walk 2 wide at g+6, railing on row 3', W(6, WALK, ZW), 'left'),
           L('Railing stands again at the gable end', W(6, WALK + .6, ZC), 'left'),
           L('Mono-pitch roof, 1 in 2, from 3 above the walk', W(20, info['roof_top'], ZC - 1),
             'left'),
           L('Roof post on the walk edge', W(t.X(R.A_POSTS[2]), WALK + 1.5, ZC - 1), 'right'),
           L('Hay loft at walk level, open to the walk (roof lifted here)',
             W(t.X(26), WALK, ZC - 3), 'right'),
           L("Groom's room in the loft (east end)", W(t.X(29), WALK + 1, ZC - 3), 'right'),
           L('Ward wall: 6 high to the loft floor', W(t.X(2), G + 2, t.z0), 'left'),
           L('Wagon door to the paddock (3 gates, 3 high)', W(t.X(12), G + 1, t.z0 - .4), 'left'),
           L('Paddock (oak fence)', W(t.X(12) - 3, G + .8, t.z0 - 6), 'left'),
           L('Walk runs on, past the range, to the far tower', W(42, WALK, ZW), 'right'),
           L('Railing left out along the open loft', W(t.X(24), WALK + .3, ZC), 'right'),
           L("Gable end, 2 clear of the corner tower's proud row", W(t.x1, WALK + 1, ZC - 3), 'right'),
           L('Wagon door to the ward (open gate shown)', W(t.X(24), G + 1, t.z0 - .4), 'right'),
           L('Range 34 x 9 against the curtain (7 stalls)', W(t.X(28), G + 3, t.z0), 'right')]
    render(w, iso('front-left'), f'{OUT}_a_iso.png', labels=lab, style=STYLE, min_long_side=2200,
           title='Option A: lean-to range against the curtain, hay loft off the wall walk',
           note='Real kit v5 wall (kit.curtain + kit.corner_tower), one 48-long side; stable placed '
                'by kit.wall_attached as in the vision. Roof lifted over the east end to show the '
                'loft. All stable sizes ESTIMATE.')


def iso_b(w, rt, T, info):
    lab = [L('Corner tower 8 x 8 (kit v5)', W(1, WALK + 7, ZC), 'left'),
           L('Stable tower astride the curtain, 3 storeys + deck', W(T.x0, G + 15, T.z0), 'left'),
           L('Walk enters the tower: 2 x 3 walk door', W(T.x0, WALK + 1.5, ZW), 'left'),
           L('Ward door to the tack room', W(T.X(2), G + 1, T.z0), 'left'),
           L('Paddock (oak fence)', W(rt.X(R.B_WAGON[0]) - 3, G + .8, rt.z0 - 6), 'left'),
           L('Walk leaves the tower and runs on behind the railing', W(30, WALK, ZW), 'right'),
           L('Lean-to roof: top flush with the walk (catalog rule)', W(24, WALK - 1, ZC - 1),
             'right'),
           L('Range 28 x 9 (6 stalls + feed bay)', W(34, G + 3.5, ZC - 5), 'right'),
           L('Low ward wall (2 high) under the eave', W(rt.X(20), G + .3, rt.z0), 'right'),
           L('Wagon door: 3 gates, 2 high', W(rt.X(R.B_WAGON[0] + 1), G + .5, rt.z0), 'right')]
    render(w, iso('front-left'), f'{OUT}_b_iso.png', labels=lab, style=STYLE, min_long_side=2200,
           title='Option B (not chosen): low lean-to + stable tower, the wall walk passes through it',
           note='Real kit v5 wall (kit.curtain + kit.corner_tower), one 48-long side. Option A was '
                'chosen; B is kept for comparison. All stable sizes ESTIMATE.')


def cut_labels(t, items, split, F=G, view='cut'):
    """Labels for a cutaway or plan: points west of world x `split` go to the
    left column, the rest to the right (fewer crossing leaders)."""
    out = []
    for i in items:
        if i.only == 'check' or (i.only and i.only != view):
            continue
        ix, dy, iz = i.at
        out.append(L(i.text.strip(), (t.X(0) + ix + .5, F + dy, t.Z(0) + iz + .5),
                     'left' if t.X(0) + ix < split else 'right'))
    return out


def cut_iso(w, t, path, title, labels, note):
    """Ground storey cut at floor + CUT_UP; the ward wall is taken off."""
    clip = {'y': (G - 2, G + CUT_UP), 'x': (R.WS_X0 - 1, R.WS_X1 + 1), 'z': (t.z0 + 1, ZF)}
    render(w, iso('front-left', pitch=CUT_PITCH), path, clip=clip, labels=labels, style=STYLE,
           min_long_side=2600, title=title, note=note)


SLICE = 1                   # sections: a slice x - 1 .. x + 1, so nothing behind shows through


def section(w, x, path, title, labels, note):
    clip = {'x': (x - SLICE, x + SLICE), 'z': (-4, ZF + 4), 'y': (G - 2, None)}
    render(w, ortho('right'), path, clip=clip, labels=labels, style=STYLE, scale=SECTION_SCALE,
           ruler=True, grid=True, ruler_vfmt=lambda y: f'{y - G:+d}',
           ruler_vtitle='height above g (ward ground)', title=title, note=note)


def plan(w, F, up, labels, path, title, note=None):
    clip = {'y': (G - 2, F + up), 'x': (1, X_END - 1), 'z': (-3, ZF + 2)}
    render(w, ortho('top'), path, clip=clip, ruler=True, grid=True, labels=labels, style=STYLE,
           scale=PLAN_SCALE, title=title, note=note)


def compare(paths, out):
    ims = [(Image.open(p).convert('RGB'), c) for p, c in paths]
    pw = 1500
    rows = [ims[i:i + 2] for i in range(0, len(ims), 2)]
    rs = [[(im.resize((pw, int(im.height * pw / im.width)), Image.LANCZOS), c) for im, c in r]
          for r in rows]
    gap, cap, head = 30, 54, 96
    rh = [max(im.height for im, _ in r) + cap for r in rs]
    Wd = 2 * pw + 3 * gap
    H = head + sum(rh) + (len(rs) + 1) * gap
    out_im = Image.new('RGB', (Wd, H), BG)
    d = ImageDraw.Draw(out_im)
    d.text((gap, gap), 'Wall-attached stable: option A (left, CHOSEN) vs option B (right). Kit v5 '
                       'wall; all stable sizes ESTIMATE', font=font(44), fill=INK)
    y = head + gap
    for r, h in zip(rs, rh):
        x = gap
        for im, c in r:
            d.text((x + 6, y), c, font=font(28), fill=INK)
            out_im.paste(im, (x, y + cap))
            x += pw + gap
        y += h + gap
    out_im.save(out)
    print(f'wrote {out}  {Wd}x{H}')


def main():
    os.makedirs('out', exist_ok=True)
    lines, bad = [], []

    # ---- option A
    w, t, items, info = build_a()
    ln, b = checks_a(w, t, items, info)
    lines += ln
    bad += b
    loft = info['loft']
    plan(w, G, RF.PLAN_CUT, cut_labels(t, items, t.X(5), view='plan'), f'{OUT}_a_plan.png',
         'Option A plan: ground storey (cut at floor +2; curtain at the top, ward at the bottom)')
    plan(w, loft, 0, cut_labels(t, info['loft_items'], t.X(16), F=loft, view='plan'),
         f'{OUT}_a_plan_loft.png',
         'Option A plan: hay loft at the walk level g+6 (cut at +1)',
         note='The loft floor is flush with the 2-wide walk: no wall between them.')
    iso_a(w, t, info)                      # last: it lifts part of the roof
    wc, tc, ic, infc = build_a(roof=False)
    cut_iso(wc, tc, f'{OUT}_a_cut.png', 'Option A cutaway: ground storey (cut at floor +2, '
            'ward wall off)', cut_labels(tc, [i for i in ic if 'Wagon' not in i.text], tc.X(8)),
            'Stalls against the curtain, aisle on the ward side, tack room at the west end.')
    xs = t.X(R.A_TACK + 1 + 3 * (R.STALL + 1) + 1)            # through the middle of stall 4
    sec = [L('Field side', W(xs, G + 2, ZF + 2), 'right'),
           L('Walk g+6, 2 wide; parapet + merlons', W(xs, WALK, ZW), 'right'),
           L('Railing row (d 3): left out along the loft', W(xs, WALK, ZC), 'right'),
           L('Loft floor = walk level, open to it', W(xs, WALK, ZC - 2), 'left'),
           L('Mono-pitch roof (3 above the walk at the edge)', W(xs, info['roof_top'], ZC - 1),
             'left'),
           L('2-block slab (g+4..g+5)', W(xs, G + 4.5, ZC - 4), 'left'),
           L('Stall 3 deep: curtain is its back wall', W(xs, G + .5, ZC - 2), 'right'),
           L('Aisle 3 wide, 4 clear', W(xs, G + .2, ZC - 6), 'left'),
           L('Ward wall + roof eave', W(xs, G + 4, t.z0), 'left')]
    section(w, xs, f'{OUT}_a_section.png', 'Option A section through a stall (looking west)', sec,
            'Ward on the left, field on the right.')

    # ---- option B
    w, rt, T, items, info = build_b()
    ln, b = checks_b(w, rt, T, items, info)
    lines += ln
    bad += b
    iso_b(w, rt, T, info)
    plab = cut_labels(rt, items['ground'], rt.X(6), view='plan') + \
        cut_labels(T, items['tack'], 999, view='plan')
    plan(w, G, RF.PLAN_CUT, plab, f'{OUT}_b_plan.png',
         'Option B plan: ground storey (cut at floor +2; curtain at the top, ward at the bottom)')
    F1, F2 = info['F1'], info['F2']
    plan(w, F1, 2, cut_labels(T, items['walk'], T.X(2), F=F1, view='plan') +
         [L('Lean-to roof below the walk', W(28, WALK - 1, ZC - 3), 'right'),
          L('Walk g+6 continues east', W(40, WALK, ZW), 'right')],
         f'{OUT}_b_plan_walk.png', "Option B plan: walk level g+6 (groom's room in the tower)")
    plan(w, F2, 2, cut_labels(T, items['hay'], T.X(2), F=F2, view='plan'),
         f'{OUT}_b_plan_hay.png', 'Option B plan: tower hay loft g+12')
    wc, rc, Tc, ic, infc = build_b(roof=False)
    cut_iso(wc, rc, f'{OUT}_b_cut.png', 'Option B cutaway: ground storey (cut at floor +2, '
            'ward wall off)',
            cut_labels(rc, [i for i in ic['ground'] if 'agon' not in i.text], rc.X(6)) +
            cut_labels(Tc, [i for i in ic['tack'] if i.text != 'Ward door'], 999),
            'Tack room in the tower (left), stalls against the curtain, feed bay at the east end.')
    xs = T.X(1)
    sec = [L('Field side', W(xs, G + 2, ZF + 3), 'right'),
           L('Deck g+18, merlons', W(xs, G + 18, T.Z(4)), 'left'),
           L('Hay loft g+12', W(xs, F2 + .5, T.Z(2)), 'left'),
           L("Groom's room g+6", W(xs, F1 + .5, T.Z(2)), 'left'),
           L('Tack room g', W(xs, G + .5, T.Z(3)), 'left'),
           L('Walk passage g+6 (walk doors in both side walls)', W(xs, F1 + .5, ZW), 'right'),
           L('2-block slabs at g+4, g+10, g+16', W(xs, G + 10.5, T.Z(5)), 'right'),
           L("Partition + door to the groom's room", W(xs, F1 + 2, ZC - 1), 'right')]
    section(w, xs, f'{OUT}_b_section.png', 'Option B section through the stable tower (looking west)',
            sec, 'Ward on the left, field on the right. The ladder (field-side corner, x 8) runs through '
            'every floor to the deck; the walk doors are in the side walls, outside this slice.')

    compare([(f'{OUT}_a_iso.png', 'A: lean-to range, loft off the walk (7 stalls)'),
             (f'{OUT}_b_iso.png', 'B: low lean-to + stable tower (6 stalls)'),
             (f'{OUT}_a_section.png', 'A: section through a stall'),
             (f'{OUT}_b_section.png', 'B: section through the tower'),
             (f'{OUT}_a_plan.png', 'A: ground plan'),
             (f'{OUT}_b_plan.png', 'B: ground plan')], f'{OUT}_compare.png')

    lines.append('RESULT: ' + ('PASS' if not bad else f'FAIL {bad}'))
    print('\n'.join(lines))
    if bad:
        raise SystemExit('stable checks failed')


if __name__ == '__main__':
    main()
