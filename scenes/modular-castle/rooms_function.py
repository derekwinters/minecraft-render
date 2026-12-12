"""Function rooms: plans, cutaways and an overview for nine working rooms.

Builders: rooms.py. Notes and block positions: ROOMS.md.

    python -m blockrender scenes/modular-castle/rooms_function.py

Writes out/rooms_<room>_plan.png and out/rooms_<room>_cut.png for
bedroom, storage, potion, potion_store, armory, loom,
cartography, kitchen, kitchen_loft, stable, stable_loft;
out/rooms_kitchen_smoker_section.png; and out/rooms_overview.png. Prints the
stair, access, smoker, stall and worker-room checks.

The stable is option A (CHOSEN by Derek): the lean-to range with 7 stalls
against the curtain, built by rooms.stable_wall_a. Its builder, checks and
plan / cutaway views come from rooms_stable_wall.py. The old freestanding
two-cell stable (rooms.stable) is superseded and no longer rendered.

Sources: USER = 2-block floors, 16 x 16 cells. AGREED = 6-block storeys.
Everything else is ESTIMATE (a proposal).
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import interiors as I                        # noqa: E402
import kit as K                              # noqa: E402
import interiors_modules as M                # noqa: E402
import rooms as R                            # noqa: E402
from blockrender import World, render, iso, ortho, L, Style  # noqa: E402
from blockrender.render import BG, INK, font  # noqa: E402

G = 1                       # scene placement only: ground walking level
CELL = 16                   # USER: module cells are 16 x 16
PAD = 3                     # ESTIMATE: grass margin round each tower in the scene
PLAN_CUT = 2                # plans cut at floor + 2 (furniture and frames read)
PLAN_SCALE = 70             # px per block on every plan
CUT_PITCH = 24              # cutaway camera pitch (degrees)
CUT_UP = K.CLEAR - 1        # cutaways keep the storey up to floor + 3 (its last clear row)
SHORT_CUT_UP = 1            # short tower: keep only up to floor + 1 (stair is front-left)
LOFT_CUT_UP = 1             # lofts: keep up to floor + 1 so the low eaves do not hide the room
LOFT_PLAN_CUT = -1          # loft plans cut at floor + 1, under the eaves (roof at floor + 2)
KITCHEN_CUT_SCALE = 52     # px per block: the kitchen cut includes its garden
STABLE_LOFT_PITCH = 42     # stable loft cutaway: camera pitch (degrees), as rooms_stable_wall
OUT = 'out/rooms'
STYLE = Style(label_size=22)
SHEET_W = 3                 # overview: panels per row
PANEL_W = 1100              # overview: panel width in px


def pad(w, x0, x1, z0, z1, g=G):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            w.put(x, g - 2, z, 'dirt')
            w.put(x, g - 1, z, 'grass_block')


def labels_for(t, F, items, mid=None, plan=False):
    """Item list -> L(...) labels at world points. dy = height above the floor."""
    mid = t.IW / 2 if mid is None else mid
    out = []
    for itm in items:
        if itm.only and itm.only != ('plan' if plan else 'cut'):
            continue
        ix, dy, iz = itm.at
        p = (t.X(0) + ix + .5, F + dy, t.Z(0) + iz + .5)
        side = itm.side
        if plan or side == 'auto':
            side = 'left' if ix < mid else 'right'
        out.append(L(itm.text.strip(), p, side))
    return out


def plan(w, t, F, items, name, title, margin=1, extra_y=0, note=None):
    clip = {'x': (t.x0 - margin, t.x1 + margin), 'z': (t.z0 - margin, t.z1 + margin),
            'y': (F - 2, F + PLAN_CUT + extra_y)}
    p = f'{OUT}_{name}_plan.png'
    render(w, ortho('top'), p, clip=clip, ruler=True, grid=True,
           labels=labels_for(t, F, items, plan=True), style=STYLE, scale=PLAN_SCALE,
           title=f'Plan: {title} (cut at floor +{PLAN_CUT + extra_y}, front at the bottom)',
           note=note)
    return p


def cut(w, t, F, items, name, title, clip_extra=None, view='front-left', up=CUT_UP, note=None,
        scale=None):
    clip = {'x': (t.x0 + 1, None), 'z': (t.z0 + 1, None), 'y': (F - 2, F + up)}
    clip.update(clip_extra or {})
    p = f'{OUT}_{name}_cut.png'
    render(w, iso(view, pitch=CUT_PITCH), p, clip=clip, labels=labels_for(t, F, items),
           style=STYLE, min_long_side=1800, title=f'{title}: cutaway', note=note, scale=scale)
    return p


# ================================================================ builds
def build_tower(size, rooms):
    w = World()
    k = K.TALL if size == 'tall' else K.SHORT
    W, D = k['W'], k['D']
    pad(w, -PAD, W - 1 + PAD, -PAD, D - 1 + PAD)
    info, items = R.tower(w, 0, 0, G, size, rooms)
    I.apron(w, 0, W - 1, 0, D - 1, G)
    return w, info, items


def checks_tower(w, info, items, rooms, lines, bad):
    t = info['t']
    res = next(l for l in I.check_tower(w, info) if l.startswith('RESULT'))
    lines.append(f'{t.size} tower ({t.h}-row walls), stair + slab check '
                 f'(interiors.check_tower): {res.split(": ")[1]}')
    for k, r in enumerate(info['rooms']):
        if r not in rooms:
            continue
        entry = R.tower_landing_exit(info, k)
        ln, b = R.access(w, t, t.floors[k], entry, items[r], R.ROOM_TITLE[r])
        lines += ln
        bad += b


def main():
    lines, bad, cuts = [], [], []
    wlines = ['Worker rooms (bed, chest, lantern, door; 2 clear above the bed):']

    # ---- tall tower house: bedroom (+12), personal storage (+18)
    w, info, items = build_tower('tall', R.TALL_ROOMS)
    checks_tower(w, info, items, ('bedroom', 'storage'), lines, bad)
    t = info['t']
    for k, r in ((2, 'bedroom'), (3, 'storage')):
        F = t.floors[k]
        title = f'{R.ROOM_TITLE[r]}, tall tower house floor +{F - G}'
        top_storey = k == t.n - 1
        plan(w, t, F, items[r], r, title, margin=1 if top_storey else 0)
        cuts.append((cut(w, t, F, items[r], r, title), title))

    # ---- short tower house: potion room (+6), potion store (+12)
    w, info, items = build_tower('short', R.SHORT_ROOMS)
    checks_tower(w, info, items, ('potion', 'potion_store'), lines, bad)
    t = info['t']
    for k, r in ((1, 'potion'), (2, 'potion_store')):
        F = t.floors[k]
        title = f'{R.ROOM_TITLE[r]}, short tower house floor +{F - G}'
        top_storey = k == t.n - 1
        plan(w, t, F, items[r], r, title, margin=1 if top_storey else 0)
        # the stair fills the front-left corner: cut lower so it hides less
        cuts.append((cut(w, t, F, items[r], r, title, up=SHORT_CUT_UP,
                         note=f'Cut at floor +{SHORT_CUT_UP + 1} so the newel stair in the '
                              f'front-left corner hides less of the room.'), title))

    # ---- gatehouse armory (+6); ground floor from the interiors thread
    w = World()
    pad(w, -1, CELL, -2, CELL)
    ginfo = M.gatehouse(w, 0, 0, G, K.PALETTES['light'])
    t, F, items = ginfo['t'], ginfo['F'], ginfo['armory']
    hx, hz = R.HATCH
    lx, lz = M.GH_LADDER
    ladder_ok = (t.X(hx), t.Z(hz)) == (lx, lz) and \
        all(w.get(t.X(hx), y, t.Z(hz)) is not None and w.get(t.X(hx), y, t.Z(hz)).name == 'ladder'
            for y in range(G, F)) and \
        all(R.passable(w, t.at(hx, y, hz)) for y in range(F, F + K.CLEAR))
    lines.append(f'Armory hatch: ladder ({lx}, {lz}) rungs y {G}..{F - 1} under interior cell '
                 f'{R.HATCH}, {K.CLEAR} clear above: ' + ('ok' if ladder_ok else 'BLOCKED'))
    if not ladder_ok:
        bad.append('armory hatch')
    for xw, side in ((t.x0, '-x'), (t.x1, '+x')):
        door_ok = all(R.passable(w, (xw, y, t.Z(iz))) for iz in R.WALK_IZ
                      for y in range(F, F + K.WALK_DOOR_H))
        lines.append(f'Armory wall-walk door {side} (x {xw}, iz {R.WALK_IZ}, '
                     f'{K.WALK_DOOR_H} high): ' + ('open' if door_ok else 'BLOCKED'))
        if not door_ok:
            bad.append(f'wall-walk door {side}')
    entries = [('wall-walk door -x', (0, R.WALK_IZ[0])),
               ('wall-walk door +x', (t.IW - 1, R.WALK_IZ[0])),
               ('ladder hatch', R.HATCH)]
    for en, e in entries:
        ln, b = R.access(w, t, F, e, items, f'Armory via the {en}')
        lines += ln
        bad += b
    title = f'Armory, gatehouse upper floor +{F - G}'
    plan(w, t, F, items, 'armory', title, margin=2)
    cuts.append((cut(w, t, F, items, 'armory', title,
                     note='Access: wall-walk doors in both side walls, and a ladder from the '
                          'guardroom through a 1 x 1 hatch.'),
                 title))

    # ---- workshop range: loom room (0), cartography (+6)
    w = World()
    pad(w, -1, CELL, -2, CELL)
    t, st, loom, carto, winfo = R.workshop(w, 0, 0, G)
    lines += R.access(w, t, G, (5, 0), loom, 'Loom and fabric room')[0]
    bad += R.access(w, t, G, (5, 0), loom, 'Loom')[1]
    ln, b = R.check_worker(w, t, G, (5, 0), winfo['worker'], 'Workshop worker room (ground)')
    wlines += ln
    bad += b
    up = t.floor(1)
    ln, b = R.access(w, t, up, st['landing'], carto, 'Cartography room')
    lines += ln
    bad += b
    lines.append(f'  workshop stair: treads {st["treads"]}, opening ix {st["opening"]}, '
                 f'landing {st["landing"]}')
    title = 'Loom and fabric room, workshop range ground floor'
    plan(w, t, G, loom, 'loom', title)
    pen = winfo['pen']
    cuts.append((cut(w, t, G, loom + [R.it('Sheep pen (shear here)', (pen[0] + 2 - t.X(0), 1.2,
                                                                         pen[2] + 2 - t.Z(0)),
                                           'right')], 'loom', title,
                     clip_extra={'z': (t.z0 + 1, None)}), title))
    title = f'Cartography room, workshop range floor +{up - G}'
    plan(w, t, up, carto, 'cartography', title)
    cuts.append((cut(w, t, up, carto, 'cartography', title), title))

    # ---- kitchen
    w = World()
    pad(w, -1, CELL, -1, CELL)
    t, items, kinfo = R.kitchen(w, 0, 0, G)
    ln, b = R.access(w, t, G, (R.KITCHEN_DOOR, 0), items, 'Kitchen')
    lines += ln
    bad += b
    sl, sb = R.check_smokers(w, t, G)
    lines += ['Automatic smoker (hopper directions):'] + sl
    bad += sb
    gx0, gx1, gz0, gz1 = kinfo['garden']
    garden = [R.it('Kitchen garden: wheat, carrots, potatoes, beetroot on farmland',
                   (gx0 + 3 - t.X(0), 0.6, gz0 + 1 - t.Z(0)), 'left'),
              R.it('Water channel (hydrates 4 blocks each way)', (gx0 + 1 - t.X(0), 0, gz0 + 2 - t.Z(0)),
                   'right'),
              R.it('Back door to the garden', (R.KITCHEN_DOOR, 1, 6.4), 'right')]
    title = 'Kitchen + smokehouse (new module)'
    plan(w, t, G, items, 'kitchen', title, extra_y=1,
         note='Cut at floor +3 so the raw-food input chest on top of the smoker shows. '
              'The hopper stack is drawn in rooms_kitchen_smoker_section.png.')
    cuts.append((cut(w, t, G, items + garden, 'kitchen', title, scale=KITCHEN_CUT_SCALE), title))
    smoker_section(w, t)
    loft, li = kinfo['loft'], kinfo['loft_items']
    entry = kinfo['ladder']
    ln, b = R.access(w, t, loft, entry, li, 'Kitchen loft')
    lines += ln
    bad += b
    ln, b = R.check_worker(w, t, loft, entry, kinfo['worker'], 'Kitchen worker room (loft)')
    wlines += ln
    bad += b
    title = f'Kitchen loft + worker room, floor +{loft - G}'
    plan(w, t, loft, li, 'kitchen_loft', title, extra_y=LOFT_PLAN_CUT,
         note='Cut at floor +1: the roof comes down to floor +2 over the front and back rows.')
    cuts.append((cut(w, t, loft, li, 'kitchen_loft', title, up=LOFT_CUT_UP,
                     note='Cut at floor +2 so the roof eaves do not hide the room.'), title))

    # ---- stable: option A (CHOSEN), lean-to range against the curtain.
    # Reuses the option-A builder, checks and views of rooms_stable_wall.py
    # (imported here, not at the top: that scene imports this one).
    import rooms_stable_wall as SW
    w, t, items, info = SW.build_a()
    ln, b = SW.checks_a(w, t, items, info)
    ln = [l.replace('(roof under the walk), proposal',
                    '(roof under the walk): OPEN, the catalog thread must accept it')
          for l in ln[1:]]
    lines += ['Stable (option A, chosen):'] + ln
    bad += b
    loft = info['loft']
    title = 'Stable, lean-to against the curtain (option A, chosen)'
    p = f'{OUT}_stable_plan.png'
    SW.plan(w, G, PLAN_CUT, SW.cut_labels(t, items, t.X(5), view='plan'), p,
            f'Plan: {title} (cut at floor +{PLAN_CUT}; curtain at the top, ward at the bottom)')
    lp = f'{OUT}_stable_loft_plan.png'
    SW.plan(w, loft, 0, SW.cut_labels(t, info['loft_items'], t.X(16), F=loft, view='plan'), lp,
            f"Plan: stable hay loft + groom's room at the walk level, floor +{loft - G} "
            f'(cut at floor +1)',
            note='The loft floor is flush with the 2-wide wall walk: no wall between them.')
    wc, tc, ic, infc = SW.build_a(roof=False)
    p = f'{OUT}_stable_cut.png'
    SW.cut_iso(wc, tc, p, f'{title}: cutaway (cut at floor +{SW.CUT_UP + 1}, ward wall off)',
               SW.cut_labels(tc, [i for i in ic if 'Wagon' not in i.text], tc.X(8)),
               'Stalls against the curtain, aisle on the ward side, tack room at the west end.')
    cuts.append((p, 'Stable (option A, lean-to against the curtain)'))
    p = f'{OUT}_stable_loft_cut.png'
    stable_loft_cut(wc, tc, infc, p)
    cuts.append((p, f"Stable hay loft + groom's room, floor +{loft - G} (walk level)"))

    overview(cuts)
    lines += wlines
    lines.append('RESULT: ' + ('PASS' if not bad else f'FAIL {bad}'))
    print('\n'.join(lines))
    if bad:
        raise SystemExit('room checks failed')


def stable_loft_cut(w, t, info, path):
    """Option A's hay loft at the walk level, roof off, cut at loft + LOFT_CUT_UP.
    Clipped from the loft slab up, so the ground storey does not show."""
    import rooms_stable_wall as SW
    loft = info['loft']
    clip = {'y': (loft - 2, loft + LOFT_CUT_UP), 'x': (R.WS_X0 - 1, R.WS_X1 + 1),
            'z': (t.z0, SW.ZF)}
    lab = SW.cut_labels(t, [i for i in info['loft_items'] if not i.text.startswith('Roof:')], t.X(16),
                        F=loft)
    render(w, iso('front-left', pitch=STABLE_LOFT_PITCH), path, clip=clip, labels=lab,
           style=STYLE, min_long_side=2600,
           title=f"Stable hay loft + groom's room (option A): cutaway at floor "
                 f'+{LOFT_CUT_UP + 1}, roof off',
           note='The loft floor is the wall-walk level g+6: step straight off the walk onto it.')


def smoker_section(w, t):
    """Side section through one smoker column, looking -x: the stack chest /
    hopper / smoker / hopper / chest and the fuel hopper behind."""
    ix = R.SMOKERS[0]
    x = t.X(ix)
    F = G
    b = R.BANK_IZ
    z = lambda iz: t.Z(iz) + .5          # noqa: E731
    lab = [L('Raw-food chest (input)', (x + .5, F + 3.6, z(b)), 'left'),
           L('Hopper pointing DOWN into the smoker top = input', (x + .5, F + 2.5, z(b)), 'left'),
           L('Smoker at floor + 1', (x + .5, F + 1.5, z(b)), 'left'),
           L('Hopper under the smoker pulls cooked food out ...', (x + .5, F + .7, z(b)), 'left'),
           L('... and pushes it into the output chest', (x + .5, F + .3, z(b - 1)), 'left'),
           L('Fuel chest', (x + .5, F + 2.6, z(b + 1)), 'right'),
           L('Hopper pointing into the smoker back = side = fuel', (x + .5, F + 1.5, z(b + 1)),
             'right'),
           L('Plinth (not a hopper)', (x + .5, F + .5, z(b + 1)), 'right'),
           L('Service aisle for the fuel', (x + .5, F + .1, z(b + 2)), 'right'),
           L('Front aisle: output and input chests', (x + .5, F + .1, z(0)), 'left')]
    render(w, ortho('right'), f'{OUT}_kitchen_smoker_section.png',
           clip={'x': (x, x), 'y': (F - 1, F + K.CLEAR), 'z': (t.z0, t.z1)}, ruler=True, grid=True,
           labels=lab, style=STYLE, scale=110,
           ruler_vfmt=lambda y: f'{y - G:+d}', ruler_vtitle='height above the floor',
           title='Automatic smoker: section through one column (front of the kitchen on the left)')


def overview(cuts):
    ims = []
    for p, caption in cuts:
        im = Image.open(p).convert('RGB')
        f = PANEL_W / im.width
        ims.append((im.resize((PANEL_W, int(im.height * f)), Image.LANCZOS), caption))
    gap, cap_h, head = 30, 56, 90
    rows = [ims[i:i + SHEET_W] for i in range(0, len(ims), SHEET_W)]
    row_h = [max(im.height for im, _ in r) + cap_h for r in rows]
    W = SHEET_W * PANEL_W + (SHEET_W + 1) * gap
    H = head + sum(row_h) + (len(rows) + 1) * gap
    out = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(out)
    d.text((gap, gap), 'Function rooms of the modular castle: overview (cutaways; all sizes ESTIMATE)',
           font=font(44), fill=INK)
    y = head + gap
    for r, h in zip(rows, row_h):
        x = gap
        for im, caption in r:
            d.text((x + 6, y), caption, font=font(28), fill=INK)
            out.paste(im, (x, y + cap_h))
            x += PANEL_W + gap
        y += h + gap
    p = f'{OUT}_overview.png'
    out.save(p)
    print(f'wrote {p}  {W}x{H}')


if __name__ == '__main__':
    main()
