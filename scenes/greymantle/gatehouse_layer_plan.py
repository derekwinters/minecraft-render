"""One flat layer plan of the gatehouse in Minecraft WORLD coordinates, drawn
the way the player sees it standing OUTSIDE the ward looking SOUTH at the gate:
north (the player's side) at the bottom, south (into the ward) at the top, EAST on
the LEFT, WEST on the RIGHT (world X decreases left -> right).

The blocks come from gatehouse_guide.build() (kit.foundation + kit.gatehouse
+ kit.curtain stubs); nothing is re-implemented here. World mapping from
gatehouse_world.py.

    GATEHOUSE_WALK_Y=93 python scenes/greymantle/gatehouse_layer_plan.py [OUT.png] [design_y]
"""
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
os.environ.setdefault('GATEHOUSE_WALK_Y', '93')   # USER: "y93 is my current ground level"

import gatehouse_guide as GG                     # noqa: E402
import gatehouse_world as GW                     # noqa: E402
from PIL import Image, ImageDraw, ImageFont      # noqa: E402

# ---------------------------------------------------------------- inputs
DESIGN_Y = int(sys.argv[2]) if len(sys.argv) > 2 else GG.G   # CODE: g 9 = walking level = Y 93
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out/gatehouse_layer_Y93_from_outside.png'
STAND = (2679, -235)        # USER: "standing at 2679, -235"
CELL = 66                   # ESTIMATE (view only): px per block
MARGIN_ROWS = 1             # ESTIMATE (view only): empty rows drawn N and S of the footprint
BG = (236, 233, 226)        # repo style background
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONT_B = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

COLOURS = {                 # view only
    'cobblestone': ((128, 128, 128), 'C'),
    'stone_bricks': ((176, 176, 172), 'S'),
    'cracked_stone_bricks': ((150, 140, 124), 'K'),
    'mossy_stone_bricks': ((120, 150, 96), 'M'),
    'polished_diorite': ((226, 226, 222), 'D'),
}
AIR = {
    'passage': ((246, 214, 140), 'Gate passage (air, walk through)'),
    'room': ((252, 246, 228), 'Inside the gatehouse (air, open room)'),
    'shaft': ((70, 70, 90), 'Tower shaft (air, 1 x 1 hole)'),
    'outside': ((206, 222, 186), 'Outside / ground (place nothing)'),
}


def main():
    w, gate, cur, info, ground = GG.build()
    x0, x1 = GG.X0 - GG.STUB, GG.X1 + GG.STUB
    z0, z1 = GG.TZ0 - MARGIN_ROWS, GG.BZ1 + MARGIN_ROWS
    ys = DESIGN_Y
    WY = GW.Y(ys)
    tshafts = {(tx0 + 1, GG.TZ0 + 1) for tx0, _ in GG.TOWERS}

    def air_kind(x, z):
        if (x, z) in tshafts:
            return 'shaft'
        if GG.AX0 <= x <= GG.AX1 and GG.BZ0 <= z <= GG.BZ1:
            return 'passage'
        if GG.X0 < x < GG.X1 and GG.BZ0 < z < GG.BZ1:
            return 'room'
        return 'outside'

    cols = sorted(range(x0, x1 + 1), key=lambda x: -GW.xz(x, z0)[0])   # world X descending
    rows = sorted(range(z0, z1 + 1), key=lambda z: -GW.xz(x0, z)[1])   # world Z descending (S top)
    f = lambda s, b=False: ImageFont.truetype(FONT_B if b else FONT, s)
    fcell, flab, fz, ftitle, fbig, fleg = f(30, True), f(22), f(24), f(46, True), f(34, True), f(28)

    LM, TOP = 300, 330
    GWID, GHGT = len(cols) * CELL, len(rows) * CELL
    LEG_X = LM + GWID + 300
    W_, H_ = LEG_X + 760, TOP + GHGT + 520
    im = Image.new('RGB', (W_, H_), BG)
    d = ImageDraw.Draw(im)

    def ctext(xy, t, font, fill=(30, 30, 30), anchor='mm'):
        d.text(xy, t, font=font, fill=fill, anchor=anchor)

    def vtext(cx, cy, t, font):
        bb = font.getbbox(t)
        tw, th = bb[2] - bb[0] + 4, bb[3] - bb[1] + 8
        tmp = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
        ImageDraw.Draw(tmp).text((2 - bb[0], 4 - bb[1]), t, font=font, fill=(30, 30, 30))
        tmp = tmp.rotate(90, expand=True)
        im.paste(tmp, (int(cx - tmp.width / 2), int(cy - tmp.height / 2)), tmp)

    ctext((W_ / 2, 60), f'Gatehouse layer Y {WY} (first layer), view from outside looking south',
          ftitle)
    ctext((W_ / 2, 115), 'One square = one block. Top = SOUTH (into the ward), bottom = NORTH '
          '(you).  EAST is on your LEFT, WEST on your RIGHT, as in game.', fleg, (70, 70, 70))

    counts = Counter()
    air_counts = Counter()
    for j, z in enumerate(rows):
        for i, x in enumerate(cols):
            X, Z = GW.xz(x, z)
            px, py = LM + i * CELL, TOP + j * CELL
            b = w.get(x, ys, z)
            if b is not None:
                col, ch = COLOURS.get(b.name, ((255, 0, 255), '?'))
                counts[b.name] += 1
            else:
                k = air_kind(x, z)
                col, ch = AIR[k][0], ''
                air_counts[k] += 1
            d.rectangle([px, py, px + CELL, py + CELL], fill=col, outline=(40, 40, 40), width=2)
            if ch:
                tc = (255, 255, 255) if sum(col) < 420 else (20, 20, 20)
                ctext((px + CELL / 2, py + CELL / 2), ch, fcell, tc)
    # chunk boundaries (dashed blue)
    for i in range(1, len(cols)):
        Xa, Xb = GW.xz(cols[i - 1], z0)[0], GW.xz(cols[i], z0)[0]
        if Xa // 16 != Xb // 16:
            px = LM + i * CELL
            for yy in range(TOP - 10, TOP + GHGT + 10, 24):
                d.line([px, yy, px, yy + 12], fill=(40, 90, 200), width=4)
    for j in range(1, len(rows)):
        Za, Zb = GW.xz(x0, rows[j - 1])[1], GW.xz(x0, rows[j])[1]
        if Za // 16 != Zb // 16:
            py = TOP + j * CELL
            for xx in range(LM - 10, LM + GWID + 10, 24):
                d.line([xx, py, xx + 12, py], fill=(40, 90, 200), width=4)
    # gate centre line: world X of the body's centre (a block edge when the
    # body is an even number of blocks wide). Columns run world X descending
    # (east on the left), so the edge X = c is the left edge of column c - 1.
    colX = [GW.xz(x, z0)[0] for x in cols]
    wx0, wx1 = sorted((GW.xz(GG.X0, z0)[0], GW.xz(GG.X1, z0)[0]))
    XC2 = wx0 + wx1 + 1                                   # 2 x the centre line's X
    if XC2 % 2 == 0:
        cx = LM + colX.index(XC2 // 2 - 1) * CELL
        ctxt = f'between X {XC2 // 2 - 1} | {XC2 // 2}'
    else:
        cx = LM + colX.index(XC2 // 2) * CELL + CELL / 2
        ctxt = f'X {XC2 // 2}'
    for yy in range(TOP - 40, TOP + GHGT + 40, 30):
        d.line([cx, yy, cx, yy + 18], fill=(200, 30, 30), width=5)
    sx = LM + colX.index(STAND[0]) * CELL + CELL / 2      # where the player stands (block centre)
    # X labels top and bottom (rotated), Z labels both sides
    for i, x in enumerate(cols):
        X = GW.xz(x, z0)[0]
        c = LM + i * CELL + CELL / 2
        vtext(c, TOP - 60, f'X {X}', flab)
        vtext(c, TOP + GHGT + 60, f'X {X}', flab)
    for j, z in enumerate(rows):
        Z = GW.xz(x0, z)[1]
        c = TOP + j * CELL + CELL / 2
        ctext((LM - 12, c), f'Z {Z}', fz, anchor='rm')
        ctext((LM + GWID + 12, c), f'Z {Z}', fz, anchor='lm')
    ctext((cx, TOP - 135), f'gate centre line {ctxt}', flab, (200, 30, 30))
    # compass
    ctext((LM + GWID / 2, TOP - 165), 'SOUTH  (into the ward)', fbig, (60, 60, 60))
    ctext((LM + GWID / 2, TOP + GHGT + 150), 'NORTH  (outside, your side)', fbig, (60, 60, 60))
    vtext(70, TOP + GHGT / 2, 'EAST  (+X, your left)', fbig)
    vtext(LM + GWID + 205, TOP + GHGT / 2, 'WEST  (-X, your right)', fbig)
    # you + arrow (pointing up = south)
    ay0, ay1 = TOP + GHGT + 420, TOP + GHGT + 200
    d.line([sx, ay0, sx, ay1 + 30], fill=(200, 30, 30), width=10)
    d.polygon([(sx - 26, ay1 + 40), (sx + 26, ay1 + 40), (sx, ay1)], fill=(200, 30, 30))
    d.ellipse([sx - 16, ay0 - 16, sx + 16, ay0 + 16], fill=(200, 30, 30))
    ctext((sx + 40, ay0), f'You ({STAND[0]}, {STAND[1]}), looking south', fbig, (200, 30, 30),
          anchor='lm')
    if XC2 % 2 == 0:
        ctext((sx + 40, ay0 + 48), f'Block {STAND[0]} is the first block WEST of the centre '
              f'line; stand at X {XC2 // 2}.0 to be exactly centred', fleg, (200, 30, 30),
              anchor='lm')
    # legend
    y = TOP - 40
    ctext((LEG_X, y), f'Blocks at Y {WY} (this layer)', fbig, anchor='lm')
    y += 60
    tot = 0
    for name, (col, ch) in COLOURS.items():
        if not counts[name]:
            continue
        d.rectangle([LEG_X, y - 22, LEG_X + 44, y + 22], fill=col, outline=(40, 40, 40), width=2)
        tc = (255, 255, 255) if sum(col) < 420 else (20, 20, 20)
        ctext((LEG_X + 22, y), ch, fcell, tc)
        ctext((LEG_X + 62, y), f'{name.replace("_", " ")}: {counts[name]}', fleg, anchor='lm')
        tot += counts[name]
        y += 60
    ctext((LEG_X, y), f'Total blocks: {tot}', fleg, anchor='lm')
    gate_n = sum(1 for p in gate if p[1] == ys and w.get(*p) is not None)
    y += 40
    ctext((LEG_X, y), f'(gatehouse {gate_n}, curtain stubs {tot - gate_n})', fleg, (90, 90, 90),
          anchor='lm')
    y += 70
    for k, (col, text) in AIR.items():
        d.rectangle([LEG_X, y - 22, LEG_X + 44, y + 22], fill=col, outline=(40, 40, 40), width=2)
        ctext((LEG_X + 62, y), text, fleg, anchor='lm')
        y += 60
    y += 10
    for xx in range(LEG_X, LEG_X + 44, 16):
        d.line([xx, y, xx + 8, y], fill=(40, 90, 200), width=4)
    ctext((LEG_X + 62, y), 'chunk boundary', fleg, anchor='lm')
    y += 50
    for xx in range(LEG_X, LEG_X + 44, 16):
        d.line([xx, y, xx + 8, y], fill=(200, 30, 30), width=5)
    ctext((LEG_X + 62, y), f'gate centre line {ctxt}', fleg, anchor='lm')
    y += 40
    ctext((LEG_X + 62, y), f'(passage {wx0 + (wx1 - wx0 + 1 - GG.K.ARCH_W) // 2}..'
          f'{wx0 + (wx1 - wx0 + 1 - GG.K.ARCH_W) // 2 + GG.K.ARCH_W - 1}, '
          f'{GG.K.ARCH_W} wide)', fleg, (90, 90, 90), anchor='lm')
    y += 70
    found = sum(1 for p in gate if p[1] == ys - 1 and w.get(*p) is not None)
    for line in (f'Under this layer (Y {WY - 1}): cobblestone', 'foundation under the whole',
                 f'footprint ({wx1 - wx0 + 1} x {GG.FOOT_D} = {found})',
                 'and the curtain stubs.', 'Stone-brick mix (S/K/M) is',
                 'random: any mix is fine.'):
        ctext((LEG_X, y), line, fleg, (90, 90, 90), anchor='lm')
        y += 38
    os.makedirs(os.path.dirname(OUT) or '.', exist_ok=True)
    im.save(OUT)
    print(OUT, im.size, dict(counts), dict(air_counts))


if __name__ == '__main__':
    main()
