"""Frame study: depth from a framing system instead of protruding bands.

The corner columns and horizontal ledges stay in the current outer surface
(the frame plane) and form a continuous frame; the wall fields between them
(panels) are set back PANEL_INSET blocks. Nothing projects beyond today's
outer surface. Built on palette B with the round 5 floors (deepslate tiles
outside; bordered granite / polished deepslate checker on the roofs).

    python -m blockrender scenes/dwarven_castle/frame_study.py

Layout change forced by the frame (estimate, see FACE_TRIM_X): once the
lavafalls move back into the panel plane (z = 0) they occupy x -2..-1 and
8..9, which overlapped the entrance's old face trim columns at x -1 and 8.
The face trim columns of the outer opening therefore move in by one block
to x 0 and x 7 (the opening at the face is 6 wide, x 1..6; the recess
behind is unchanged, 8 wide).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image, ImageDraw  # noqa: E402

from blockrender import World, render, iso, ortho, Style, chamfered, ring  # noqa: E402
from blockrender.palette import stairs_for  # noqa: E402
from blockrender.render import font, BG, INK, LOW_SUN  # noqa: E402
import castle_front as CF  # noqa: E402
import entrance as E  # noqa: E402
import floor_study as FS  # noqa: E402

OUT = 'out'

# ---------------------------------------------------------------- frame rules
PANEL_INSET = 1                 # user-given default: panels set back 1 block
FOUNDATION_TOP = 2              # y 0..2 stay in the frame plane (plinth); y 2 is a ledge
MAIN_LEDGES = (2, 15, 23)       # user-given floor lines on the main face
LT_LEDGES = (2, 15)             # left tower lower section (+ y 26 stair ledge, y 36 below)
LT_UPPER_LEDGES = (36,)         # under the crown cornice
RT_LEDGES = (2, 15, 23, 29)     # right tower
FACE_TRIM_X = (0, 7)            # estimate: entrance face trim columns moved in by 1 (was -1, 8)
BAY_COLUMNS_X = (0, 7)          # variant C: full-height columns between each fall and the entrance

# ---------------------------------------------------------------- variants
BASE = {**FS.PALETTE_B, 'floor': FS.split5('deepslate_tiles')}
VARIANTS = [
    ('frame_A', 'A  Polished deepslate frame',
     dict(corner='polished_deepslate', ledge='polished_deepslate', bays=False)),
    ('frame_B', 'B  Deepslate corners, polished tuff ledges',
     dict(corner='polished_deepslate', ledge='polished_tuff', bays=False)),
    ('frame_C', 'C  As A, main face in 3 bays',
     dict(corner='polished_deepslate', ledge='polished_deepslate', bays=True)),
]

# ---------------------------------------------------------------- cameras / style
STYLE = Style(ao=0.38)
FULL_SCALE = 22
CLOSE_CAM = dict(view='front-left', yaw=40, pitch=24, tones=LOW_SUN)
CLOSE_CLIP = {'x': (-11, 1), 'y': (-1, 17), 'z': (-9, 6)}
CLOSE_SCALE = 62
ELEV_SCALE = 34


def corner_cells(x0, x1, z0, z1, c=1):
    """The chamfer cells of a chamfered rectangle (2 cells per corner for c=1)."""
    return {(x0 + c, z0), (x0, z0 + c), (x1 - c, z0), (x1, z0 + c),
            (x0 + c, z1), (x0, z1 - c), (x1 - c, z1), (x1, z1 - c)}


def outward(cells, x, z):
    s = set(cells)
    return [(dx, dz) for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x + dx, z + dz) not in s]


def frame_tower(w, plan, foot, corners, y_range, ledges, corner_mat, ledge_mat, keep=()):
    """Plan frame / panel cells for one chamfered tower section."""
    edge = ring(foot)
    for y in range(y_range[0], y_range[1] + 1):
        for (x, z) in edge:
            b = w.get(x, y, z)
            if b is None or b.name in keep:
                continue
            outs = outward(foot, x, z)
            if not any(w.get(x + dx, y, z + dz) is None for dx, dz in outs):
                continue                              # hidden face (against another wall)
            if (x, z) in corners:
                if b.name != 'chiseled_deepslate':    # keep palette B corner caps
                    plan[(x, y, z)] = ('set', corner_mat)
            elif y in ledges:
                plan[(x, y, z)] = ('set', ledge_mat)
            elif y <= FOUNDATION_TOP - 1:
                pass                                   # plinth stays as built
            else:
                # cells cleared to set the panel back PANEL_INSET blocks
                cut = {(x - dx * k, z - dz * k) for dx, dz in outs for k in range(PANEL_INSET)}
                plan[(x, y, z)] = ('panel', sorted(cut))


def apply_frame(w, corner, ledge, bays):
    plan = {}
    stair_ledge = stairs_for(ledge)
    # ---- left tower
    x0, x1 = CF.LT_X
    z0, z1 = CF.LT_Z
    lower = CF.chamfered(x0, x1, z0, z1, CF.LT_CHAMFER)
    frame_tower(w, plan, lower, corner_cells(x0, x1, z0, z1), (0, CF.LT_LOWER_Y[1]),
                LT_LEDGES, corner, ledge)
    upper = CF.chamfered(x0 + 1, x1 - 1, z0 + 1, z1 - 1, CF.LT_CHAMFER)
    frame_tower(w, plan, upper, corner_cells(x0 + 1, x1 - 1, z0 + 1, z1 - 1),
                CF.LT_UPPER_Y, LT_UPPER_LEDGES, corner, ledge, keep=('shroomlight',))
    # the y 26 transition: its normal stairs are the ledge (frame plane)
    for (x, z) in ring(lower):
        b = w.get(x, CF.LT_LEDGE_Y, z)
        if b is not None and 'stairs' in b.name:
            plan[(x, CF.LT_LEDGE_Y, z)] = ('set_props', stair_ledge, b.props)
    # window: moves back into the panel plane
    cx = (x0 + x1) // 2
    for y in range(CF.LT_WINDOW_Y[0], CF.LT_WINDOW_Y[1] + 1):
        plan[(cx, y, z0 + 1)] = ('move', (cx, y, z0 + 1 + PANEL_INSET))
    # ---- right tower
    rx0, rx1 = CF.RT_X
    rz0, rz1 = CF.RT_Z
    foot = CF.chamfered(rx0, rx1, rz0, rz1, CF.RT_CHAMFER)
    frame_tower(w, plan, foot, corner_cells(rx0, rx1, rz0, rz1), (0, CF.RT_TOP), RT_LEDGES,
                corner, ledge)
    # ---- main face (front plane z = 0)
    mx0, mx1 = CF.MAIN_X
    falls = [range(a, b + 1) for a, b in E.LAVAFALL_X]
    fall_x = {x for r in falls for x in r}
    ex0, ex1 = FACE_TRIM_X
    for y in range(0, CF.MAIN_TOP + 1):
        for x in range(mx0, mx1 + 1):
            pos = (x, y, 0)
            if x in fall_x and y <= CF.FALL_TOP:
                plan[pos] = ('set', 'lava')            # fall now runs in the panel plane
                continue
            if x in fall_x and y == CF.BAND_Y:
                b = w.get(*pos)                         # cutout stairs, now in the ledge
                plan[pos] = ('set_props', stair_ledge, b.props)
                continue
            if ex0 <= x <= ex1 and y <= E.LINTEL_Y:
                continue                                # entrance (handled below)
            if x in (mx0, mx1):
                plan[pos] = ('set', corner)             # edge columns against the towers
            elif bays and x in BAY_COLUMNS_X:
                plan[pos] = ('set', corner)
            elif y in MAIN_LEDGES:
                plan[pos] = ('set', ledge)
            elif y <= FOUNDATION_TOP - 1:
                pass
            else:
                plan[pos] = ('panel', [(x, z) for z in range(PANEL_INSET)])
    # ---- entrance face trim: old columns x -1 / 8 became lava above; new ones
    for x in FACE_TRIM_X:
        for y in range(E.RECESS_FLOOR_TOP, E.LINTEL_Y + 1):
            plan[(x, y, 0)] = ('set', BASE['structure'])
    # lava under the falls connects to the channels
    for x in fall_x:
        for z in range(-1, 1):
            plan[(x, -1, z)] = ('set', 'lava')

    # ---- apply (plan computed on the unmodified world)
    old_falls = [(x, y, E.LAVAFALL_Z) for x in fall_x for y in range(0, CF.FALL_TOP + 1)]
    for pos in old_falls:
        w.remove(*pos)
    for (x, y, z), act in plan.items():
        kind = act[0]
        if kind == 'set':
            w.put(x, y, z, act[1])
        elif kind == 'set_props':
            w.put(x, y, z, act[1], **act[2])
        elif kind == 'move':
            b = w.get(x, y, z)
            w.remove(x, y, z)
            w.put(*act[1], b.name, **b.props)
        elif kind == 'panel':
            for (cx_, cz_) in act[1]:
                w.remove(cx_, y, cz_)
    return w


def build(var):
    w = CF.build_castle_front(World(), BASE)
    return apply_frame(w, var['corner'], var['ledge'], var['bays'])


def sheet(paths, titles, out_path, width=3000):
    ims = [Image.open(p).convert('RGB') for p in paths]
    cols = len(ims)
    gap, pad, title_h = 24, 32, 64
    panel_w = (width - 2 * pad - (cols - 1) * gap) // cols
    s = min(1.0, panel_w / max(i.width for i in ims))
    ims = [i.resize((round(i.width * s), round(i.height * s)), Image.LANCZOS) for i in ims]
    panel_h = max(i.height for i in ims)
    out = Image.new('RGB', (width, 2 * pad + title_h + panel_h), BG)
    d = ImageDraw.Draw(out)
    ft = font(32)
    for c, (im, t) in enumerate(zip(ims, titles)):
        x = pad + c * (panel_w + gap)
        d.text((x + 6, pad + 12), t, font=ft, fill=INK)
        out.paste(im, (x + (panel_w - im.width) // 2, pad + title_h))
        d.rectangle([x, pad + title_h, x + panel_w - 1, pad + title_h + panel_h - 1],
                    outline=(204, 200, 192), width=2)
    out.save(out_path)
    print(f'wrote {out_path}  {out.width}x{out.height}')


def caption(var):
    v = (f"Corners: {var['corner'].replace('_', ' ')}.  Ledges: {var['ledge'].replace('_', ' ')} "
         f"at y 2 / 15 / 23 (main), 2 / 15 / 26 / 36 (left tower), 2 / 15 / 23 / 29 (right tower).")
    v2 = (f'Panels set back {PANEL_INSET} block, deepslate bricks + 12% cracked. '
          'Palette B, round 5 floors.' + ('  Main face in 3 bays.' if var['bays'] else ''))
    return v + '\n' + v2


if __name__ == '__main__':
    full_cam = iso('front-left')
    close_cam = iso(**CLOSE_CAM)
    panels, titles = [], []
    for stem, title, var in VARIANTS:
        w = build(var)
        render(w, full_cam, f'{OUT}/{stem}_iso.png', scale=FULL_SCALE, style=STYLE,
               title=f'Frame study {title}', note=caption(var))
        render(w, ortho('front'), f'{OUT}/{stem}_elevation.png', scale=ELEV_SCALE, ruler=True,
               grid=True, style=Style(ao=0.45, glow=0.3),
               title=f'Frame study {title}: front elevation (1 square = 1 block)')
        render(w, close_cam, f'{OUT}/{stem}_closeup.png', scale=CLOSE_SCALE, clip=CLOSE_CLIP,
               style=STYLE, title=f'Frame study {title}: lower left tower and left lavafall bay',
               note='Low sun from the right; panels are set back 1 block behind the frame.')
        p = f'{OUT}/.panels/{stem}_iso.png'
        os.makedirs(os.path.dirname(p), exist_ok=True)
        render(w, full_cam, p, scale=FULL_SCALE, style=Style(ao=0.38, margin=12))
        panels.append(p)
        titles.append(title)
    sheet(panels, titles, f'{OUT}/frame_compare.png')
