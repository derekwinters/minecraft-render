"""Lothras: pictures of the covered bazaar in the hall under the market tier.

    python -m blockrender scenes/lothras/bazaar_render.py

USER: "What could we fill the bottom floor of the large central building with? Like y230 or 229. Feels like a large
market or little shops could be interesting." Then: "Can you make a bazaar with like inside buildings and shops inside
it, around the outside sections? Like a mall inside around the sides, if there is room. Then the little huts like you
have, on the inside section". Builds the city (lothras.py, whose central hall lothras_bazaar.py fills) and draws the
bazaar: cut open from the front-left (the market floor, the near half of the terrace wall and the near shops' upper
parts taken away), a close-up of a stretch of mall shops with their roofs off, in plan at the floor and at the gallery,
in section, and its walking lanes. Also exports the hall for building (Bedrock .mcstructure and behaviour pack,
Litematica, the browser viewer), in the city's world coordinates, with placement notes that list every vendor
(villager) and item frame to place by hand.

Writes out/lothras_bazaar_{iso,mall_iso,plan,balcony_plan,section,lanes}.png and out/lothras_bazaar_3d/.
"""
import math
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'highneedle'))

import citykit as K                     # noqa: E402
import lothras as C                     # noqa: E402
import lothras_bazaar as B              # noqa: E402
from blockrender import World, L, render, iso, ortho   # noqa: E402

SLUG = 'lothras_bazaar'
NAME = 'Lothras: the covered bazaar'
LONG = 3000              # long side of the pictures, px (a layout choice: 8 huts, 19 shops and their labels)
LANE4 = 'lime_concrete'  # the lanes plan: floor on a walk 4 wide or more ...
LANE2 = 'yellow_concrete'  # ... and floor on a walk 2 wide only
ISO_PITCH = 48           # the cutaway looks down steeper than the default, into the hall (a layout choice)
ISO_SCALE = 34           # px per block in the cutaway
MALL_SCALE = 44          # px per block in the close-up of the mall shops
MALL_ARC = (10, 90)      # the close-up shows the shops whose doors are between these angles (degrees, 0 = +x,
                         # 90 = +z): the far side from the front-left, their shopfronts facing the camera
MALL_KEEP = 2            # in the close-up the shopfronts are cut over their windows (this many blocks over the floor)
SECTION_SCALE = 36       # px per block in the section
NEAR_CUT = -22           # the shop ring's stretch nearer the viewer (x + z from the axis below this) is cut down to
NEAR_KEEP = 1            # this many blocks over the floor in the cutaway (so the huts and the far shops show)
SECTION_HALF = 1         # the section is a slice 3 blocks thick through the hall's axis (z = middle +- 1)


def hall_piece(w, info, cx, cz, y0, y1, keep=None):
    """The hall's blocks (inside the terrace wall, and the wall itself) from y0 to y1."""
    out = World()
    r = 37.6
    for (x, y, z), b in w.blocks.items():
        if y0 <= y <= y1 and math.hypot(x - cx, z - cz) <= r and (keep is None or keep(x, y, z)):
            out.blocks[(x, y, z)] = b
    return out


def tidy(world):
    """Item frames left hanging free once their wall is cut away."""
    side = {'+x': (1, 0, 0), '-x': (-1, 0, 0), '+z': (0, 0, 1), '-z': (0, 0, -1), '-y': (0, -1, 0)}
    for (x, y, z), b in list(world.blocks.items()):
        if b.name == 'item_frame':
            d = side.get(b.get('wall', '+z'), (0, 0, 1))
            if (x + d[0], y + d[1], z + d[2]) not in world.blocks:
                del world.blocks[(x, y, z)]


def cap(text):
    return text[0].upper() + text[1:]


def hut_labels(info, fy, y=None, short=False):
    out = []
    for bo in info['huts']:
        name, job = bo['trade'][0], bo['trade'][1]
        x, z = bo['cell'](0, 1)
        text = f'{cap(name)} hut' if short else f"{cap(name)} hut ({job.replace('_', ' ')})"
        out.append(L(text, (x + 0.5, fy + 3.5 if y is None else y, z + 0.5)))
    return out


def shop_labels(shops, y=None, short=False, keep=None, door=False):
    """A label per shop, at its floor inside (or, door=True, over its door outside, where a cutaway sees it)."""
    out = []
    for s in shops:
        if keep is not None and not keep(s):
            continue
        name, job = s['trade'][0], s['trade'][1]
        x, _, z = s['door'] if door else s['inside']
        yy = (s['fy'] + 2.5 if door else s['fy'] + 1) if y is None else y
        text = cap(name) if short else f"{cap(name)} ({job.replace('_', ' ')})"
        out.append(L(text, (x + 0.5, yy, z + 0.5)))
    return out


def light_point(info, what, near, by):
    """A placed light of kind `what` nearest the point near (x, z)."""
    pts = [c['pos'] for c in info['lights'] if c['what'] == what]
    if not pts:
        return None
    x, y, z = min(pts, key=lambda p: math.dist((p[0], p[2]), near))
    return (x + 0.5, y + 0.5, z + 0.5)


def shop_light_counts(info):
    c = Counter()
    for s in info['shops'] + info['uppers']:
        for _, _, _, block in s['plan'].lights:
            c[block] += 1
    return c


def shop_light_text(sl):
    names = (('lantern', 'lanterns'), ('soul_lantern', 'soul lanterns'), (B.PAL['candle'], 'sets of candles'))
    parts = [f'{sl[k]} {t}' for k, t in names if sl[k]]
    return ', '.join(parts[:-1]) + (' and ' if len(parts) > 1 else '') + parts[-1]


def main():
    M, t = K.load_mountain()
    w, a, towers = C.build_city(M, t)
    b = next(b for b in a['buildings'] if b['kind'] == 'bazaar')
    info, it = b['bazaar'], b['interior']
    cx, cz, fy, by, ceil = a['cx'], a['cz'], b['fy'], info['by'], info['ceil']
    out = f'out/{SLUG}'
    gates = info['gates']
    shops, uppers, huts = info['shops'], info['uppers'], info['huts']
    lights = Counter(c['what'] for c in info['lights'])
    sl = shop_light_counts(info)
    light_note = (f"Light: {len(info['posts'])} lamp posts round the mall walk, "
                  f"{lights['lantern on chains from the ceiling']} lanterns on chains from the ceiling over the walks, "
                  f"{lights['lantern hung under the deck']} hung under the deck in the gateways' passages, "
                  f"{lights['lantern on chains over the gallery']} over the gallery, "
                  f"{lights['lantern on a railing post over the stair']} on the railing posts over the stairs; "
                  'a lantern and candles in each hut; in the shops ' + shop_light_text(sl) +
                  ' (and the smiths\' forges glow): block light 8 or more wherever a player stands.')
    gate_text = {s: (f'{s} gateway (the old one)' if s == '-z' else
                     f"{s} gateway (new{', moved ' + str(abs(g['shift'])) + ' along the wall, clear of a house' if g['shift'] else ''})")
                 for s, g in gates.items()}
    sh = next(bb for bb in a['buildings'] if bb['kind'] == 'stair house')

    # ---- cut open from the front-left: the market floor, the near half of the wall, the near shops' upper parts
    def near(x, z):
        return (x - cx) + (z - cz) < NEAR_CUT and math.hypot(x - cx, z - cz) >= B.MALL_FRONT - 0.5

    def keep_iso(x, y, z):
        if y >= ceil:
            return False
        r = math.hypot(x - cx, z - cz)
        if r > 36.6 and (x - cx) + (z - cz) < 6:     # the terrace wall nearer the viewer
            return False
        if near(x, z) and y > fy + NEAR_KEEP - 1:
            return False
        return True
    cut = hall_piece(w, info, cx, cz, fy - 1, ceil - 1, keep_iso)
    tidy(cut)
    labels = hut_labels(info, fy, short=True)
    labels += shop_labels([s for s in shops + uppers if not near(s['door'][0], s['door'][2])], short=True,
                          door=True)
    for s, g in gates.items():
        x, y, z = g['mid']
        labels.append(L(cap(gate_text[s]), (x + 0.5, fy + 1.5, z + 0.5)))
    labels.append(L('Stair house (the central stairwell\'s top), a clear plaza round it', (cx + 0.5, fy + 4, cz + 0.5)))
    labels.append(L(f'Gallery on the shops\' roofs, y {by}, railed',
                    min(((x + 0.5, by + 1, z + 0.5) for x, z in info['rail'] if not near(x, z)),
                        key=lambda p: (p[0] - cx) - (p[2] - cz))))
    ns = [s for s in shops if near(s['door'][0], s['door'][2])]
    if ns:
        s0 = ns[len(ns) // 2]
        labels.append(L('Near shops cut down to the floor: their rooms and furniture',
                        (s0['inside'][0] + 0.5, fy + 0.5, s0['inside'][2] + 0.5)))
    for text, p in it['labels']:
        if text.startswith('Tea house') or text.startswith('Stair up'):
            labels.append(L(text, p))
    p = light_point(info, 'lantern on chains from the ceiling', (cx - 8, cz + 16), by)
    if p:
        labels.append(L('Lanterns on long chains from the ceiling (cut away), over the walks', p))
    if info['posts']:
        q = max(info['posts'], key=lambda c: (c[0] - cx) - (c[1] - cz) * 0.2)
        labels.append(L('Lamp posts between the loop and the mall walk', (q[0] + 0.5, fy + 3.5, q[1] + 0.5)))
    render(cut, iso('front-left', pitch=ISO_PITCH), f'{out}_iso.png', title=f'{NAME} under the market tier, cut open',
           note=f'The hall round the central stair house (floor y {fy}, 73 across, 12 high), the market floor and the '
                f'near half of the terrace wall taken away, the near shops cut down to their floors: a ring of '
                f'{len(huts)} open huts round the plaza, a loop 4 wide, lamp posts, a mall walk 4 wide, then '
                f'{len(shops)} walk-in shops against the wall, opening for four gateways and two stairs; on their '
                f'roofs a railed gallery with {len(uppers)} upper shops and a tea house. ' + light_note,
           labels=labels, scale=ISO_SCALE, refine=True)

    # ---- close-up of a stretch of mall shops, roofs off, the shopfronts cut over their windows
    stretch = [s for s in shops if MALL_ARC[0] <= s['angle'] <= MALL_ARC[1]]
    lo_a = min(s['angle'] for s in stretch) - 14
    hi_a = max(s['angle'] for s in stretch) + 14
    fronts = set().union(*(s['front'] for s in stretch))

    def keep_mall(x, y, z):
        r = math.hypot(x - cx, z - cz)
        ang = math.degrees(math.atan2(z - cz, x - cx)) % 360
        if r < B.MALL_WALK[0] - 1 or not (lo_a <= ang <= hi_a):
            return False
        if y >= by - 1 and r > B.MALL_FRONT - 1:                # the deck and everything on it
            return False
        if (x, z) in fronts and y > fy + MALL_KEEP:
            return False
        if (x, z) not in info['hall'] and y > fy + 1:   # the terrace wall behind, cut low, so it frames
            return False
        return True
    mall = hall_piece(w, info, cx, cz, fy - 1, ceil - 1, keep_mall)
    tidy(mall)
    labels = []
    for s in stretch:
        name, job = s['trade'][0], s['trade'][1]
        plan = s['plan']
        labels.append(L(f"{cap(name)}: {job.replace('_', ' ')} (its job block) and the vendor",
                        (s['job'][0] + 0.5, fy + 1, s['job'][2] + 0.5)))
    s0 = stretch[len(stretch) // 2]
    for text, p in s0['plan'].labels:
        if text.startswith('Counter') or text.startswith('Barrel'):
            labels.append(L(text, p))
    x, y, z = s0['door']
    labels.append(L('Warped door, an item frame over it shows the trade', (x + 0.5, fy + 1, z + 0.5)))
    win = [c for c in s0['front'] if (b_ := w.get(c[0], fy + 1, c[1])) is not None and b_.name == B.SHOP_GLASS]
    if win:
        c = win[0]
        labels.append(L('Display windows: cyan glass panes', (c[0] + 0.5, fy + 2, c[1] + 0.5)))
    pw = [c for c in info['party'] if any(math.dist(c, q) < 1.5 for q in s0['cells'])]
    if pw:
        c = max(pw, key=lambda c: math.hypot(c[0] - cx, c[1] - cz))
        labels.append(L('Party wall between two shops (smooth quartz)', (c[0] + 0.5, fy + 4, c[1] + 0.5)))
    lt = [p for p in stretch[0]['plan'].lights if p[3] in ('lantern', 'soul_lantern')]
    if lt:
        x, y, z, bl = lt[0]
        labels.append(L(f"{cap(bl.replace('_', ' '))}s on chains from the roof (taken away) light each shop",
                        (x + 0.5, y + 0.5, z + 0.5)))
    mp = min(info['mall_walk'], key=lambda c: abs(math.degrees(math.atan2(c[1] - cz, c[0] - cx)) % 360
                                                   - s0['angle']) + abs(math.hypot(c[0] - cx, c[1] - cz) - 24))
    labels.append(L(f'Mall walk, {B.MALL_WALK[1] - B.MALL_WALK[0]} wide, in front of the shopfronts',
                    (mp[0] + 0.5, fy, mp[1] + 0.5)))
    render(mall, iso('front-left', pitch=ISO_PITCH), f'{out}_mall_iso.png',
           title=f'{NAME}: walk-in mall shops, roofs off',
           note=f'{len(stretch)} of the {len(shops)} mall shops on the far (+x, +z) side, the gallery deck over them '
                f'taken away and their shopfronts cut down to {MALL_KEEP} blocks (over the windows). Each shop is a room '
                'behind a warped door and display windows: its job block and vendor, a counter of goods, barrels of '
                'wares under item frames and storage against the walls round a walk 2 wide from the door, lit by its '
                'own lanterns and candles.', labels=labels, scale=MALL_SCALE, refine=True)

    # ---- plan at the floor (cut over the counters)
    flat = hall_piece(w, info, cx, cz, fy - 1, fy + 1)
    labels = hut_labels(info, fy, y=fy + 1, short=True) + shop_labels(shops, y=fy + 1, short=True)
    for s, g in gates.items():
        x, y, z = g['mid']
        labels.append(L(cap(gate_text[s]), (x + 0.5, fy + 1, z + 0.5)))
    labels.append(L('Stair house, its door to the -z gateway\'s aisle', (cx + 0.5, fy + 1, cz + 0.5)))
    lp = it['rooms']['loop aisle']
    labels.append(L(f'Loop, {int(B.LOOP[1] - B.LOOP[0])} wide', (lp[0] + 0.5, fy, lp[2] + 0.5)))
    mp = it['rooms']['mall walk']
    labels.append(L(f'Mall walk, {B.MALL_WALK[1] - B.MALL_WALK[0]} wide', (mp[0] + 0.5, fy, mp[2] + 0.5)))
    labels.append(L(f'Plaza round the stair house, {int(B.PLAZA_R - B.WELL)} blocks of floor all round',
                    (cx + 0.5, fy, cz - 7 + 0.5)))
    for text, p in it['labels']:
        if text.startswith('Stair up'):
            labels.append(L(text, (p[0], fy + 1, p[2])))
    render(flat, ortho('top'), f'{out}_plan.png', title=f'{NAME}: plan at the floor, y {fy}',
           note='Cut just over the counters. Round the plaza, the open huts: posts and a counter at the open front, the '
                'vendor\'s place, the job block between its stock, two rows kept clear in front. Against the wall, the '
                'walk-in shops: a warped door between display windows, the job block and vendor, a counter and wares '
                'along the walls, party walls between them.', labels=labels, min_long_side=LONG, refine=True)

    # ---- plan at the gallery (the huts' awnings below)
    def keep_bal(x, y, z):
        return y <= by + 1 or (x, z) in info['kitchen']
    bal = hall_piece(w, info, cx, cz, fy - 1, by + 2, keep_bal)
    labels = shop_labels(uppers, y=by + 1)
    for text, p in it['labels']:
        if text.startswith('Tea'):
            labels.append(L(text, (p[0], by + 1, p[2])))
    for f in info['flights']:
        x, z = sorted(f['landing'])[1]
        labels.append(L(f'Landing of the stair up from the floor ({f["side"]} side)', (x + 0.5, by, z + 0.5)))
    rail = min(info['rail'], key=lambda c: (c[0] - cx) + 0.3 * (c[1] - cz))
    labels.append(L('Railing (warped fence) over the hall', (rail[0] + 0.5, by + 1, rail[1] + 0.5)))
    gal = max(info['gallery'] - info['rail'], key=lambda c: -(c[0] - cx) - (c[1] - cz))
    labels.append(L('Gallery on the shops\' roofs (warped planks), to the wall', (gal[0] + 0.5, by, gal[1] + 0.5)))
    k = [c for c in info['kitchen'] if w.get(c[0], by, c[1]).name == 'campfire']
    if k:
        labels.append(L('Kettle: a cauldron over a campfire', (k[0][0] + 0.5, by + 1.5, k[0][1] + 0.5)))
    labels.append(L('Cooks (villagers) behind the counter', (info['cooks'][0][0] + 0.5, by + 1, info['cooks'][0][2] + 0.5)))
    render(bal, ortho('top'), f'{out}_balcony_plan.png', title=f'{NAME}: plan at the gallery, y {by}',
           note=f'The gallery on the mall shops\' roofs, round the wall: {len(uppers)} upper walk-in shops against the '
                'wall, and the tea house on the +x side; below, the huts\' striped awnings. Tea tables along the '
                'railing look out over the huts; a walk 4 wide runs between them and the counter.',
           labels=labels, min_long_side=LONG, refine=True)

    # ---- section through the axis, from the front
    lo, hi = cz - SECTION_HALF, cz + SECTION_HALF
    sec = World()
    for (x, y, z), bl in w.blocks.items():
        if lo <= z <= hi and fy - 3 <= y <= ceil + 1 and abs(x - cx) <= 40:
            sec.blocks[(x, y, z)] = bl
    labels = [L(f'Market floor over the hall (y {ceil})', (cx - 20 + 0.5, ceil + 1, lo)),
              L(f'Hall floor, y {fy}', (cx - 20 + 0.5, fy, lo)),
              L(f'Gallery on the shops\' roofs, floor y {by}: 2 blocks or more of headroom', (cx - 29 + 0.5, by, lo)),
              L('Tea house: tables by the railing, counter, cooks, kitchen against the wall', (cx + 31 + 0.5, by + 1, lo)),
              L('Stair house', (cx + 0.5, fy + 3, lo)),
              L('-x gateway and its passage under the gallery', (cx - 34 + 0.5, fy + 1.5, lo))]
    for bo in huts:
        if lo - 2 <= bo['mid'][1] <= hi + 2:
            x, z = bo['cell'](0, 1)
            labels.append(L(f"{cap(bo['trade'][0])} hut", (x + 0.5, fy + 3.5, lo)))
    for s in shops:
        if any(lo <= z <= hi for _, z in s['cells']):
            xs = [x for x, z in s['cells'] if lo <= z <= hi]
            labels.append(L(f"{cap(s['trade'][0])} (mall shop)", (sum(xs) / len(xs) + 0.5, fy + 2, lo)))
    ln = [c['pos'] for c in info['lights'] if lo <= c['pos'][2] <= hi and c['what'] == 'lantern on chains from the ceiling']
    if ln:
        x, y, z = min(ln, key=lambda p: abs(p[0] - cx + 15))
        labels.append(L('Lantern on chains', (x + 0.5, y + 0.5, lo)))
    render(sec, ortho('front'), f'{out}_section.png', title=f'{NAME}: section through the hall',
           note=f'A slice 3 blocks thick through the axis (z {lo} to {hi}), seen from the front (-z), so +x is on the left.',
           labels=labels, scale=SECTION_SCALE, ruler=True, ruler_vtitle='world Y')

    # ---- the walking lanes
    lanes = hall_piece(w, info, cx, cz, fy - 1, fy + 1)
    free = {c for c in info['hall'] if w.get(c[0], fy - 1, c[1]) is not None and w.get(c[0], fy, c[1]) is None
            and w.get(c[0], fy + 1, c[1]) is None}
    sh_out = sh['outside']
    four = window_reach(free, (sh_out[0], sh_out[2] - 1), 4)
    two = window_reach(free, (sh_out[0], sh_out[2] - 1), 2)
    for x, z in two:
        lanes.put(x, fy - 1, z, LANE4 if (x, z) in four else LANE2)
    labels = hut_labels(info, fy, y=fy + 1, short=True)
    for s, g in gates.items():
        x, y, z = g['mid']
        labels.append(L(f'{s} gateway', (x + 0.5, fy + 1, z + 0.5)))
    labels.append(L(f'Mall walk, {B.MALL_WALK[1] - B.MALL_WALK[0]} wide', (mp[0] + 0.5, fy, mp[2] + 0.5)))
    render(lanes, ortho('top'), f'{out}_lanes.png', title=f'{NAME}: the walking lanes',
           note=f'Green: floor on a walk 4 wide or more ({len(four & two)} cells); yellow: on a walk 2 wide only '
                f'({len(two - four)} cells: hut fronts, corners, the stairs\' feet). The plaza, the loop, the mall walk '
                'and the aisles to all four gateways are 4 wide or more; inside the shops (not coloured) every piece '
                'of furniture is reached on a walk 2 wide from the door.', labels=labels, min_long_side=LONG,
           refine=True)

    export_bazaar(w, a, b)


def window_reach(free, start, k):
    """Cells covered by a k x k window moving through free cells from any window covering start."""
    from collections import deque

    def ok(x, z):
        return all((x + i, z + j) in free for i in range(k) for j in range(k))
    sx, sz = start
    q = deque((x, z) for x in range(sx - k + 1, sx + 1) for z in range(sz - k + 1, sz + 1) if ok(x, z))
    seen = set(q)
    while q:
        x, z = q.popleft()
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, z + dz)
            if n not in seen and ok(*n):
                seen.add(n)
                q.append(n)
    return {(x + i, z + j) for x, z in seen for i in range(k) for j in range(k)}


def export_bazaar(w, a, b):
    """The hall (floor to the market floor over it) as files to build from, in the city's world coordinates, and a list
    of the vendors and item frames to place by hand appended to the placement notes."""
    from blockrender.export import export, Placement
    info = b['bazaar']
    cx, cz, fy, ceil = a['cx'], a['cz'], b['fy'], info['ceil']
    piece = World()
    for (x, y, z), bl in w.blocks.items():
        if fy - 1 <= y <= ceil and math.hypot(x - cx, z - cz) <= 37.6:
            piece.blocks[(x, y, z)] = bl
    prefix = 'out/lothras_bazaar_3d/lothras_bazaar'
    export(piece, prefix, formats=('litematic', 'mcstructure', 'html'), placement=Placement(offset=(0, 0, 0)),
           name='lothras_bazaar', title='Lothras: the covered bazaar under the market tier',
           note='The central hall of Lothras under the market tier (floor y 230 to the market floor at y 242), in the '
                f"city's world coordinates: {len(info['huts'])} huts round the plaza, {len(info['shops'])} walk-in mall "
                f"shops against the wall, the gallery on their roofs with {len(info['uppers'])} upper shops and the tea "
                'house. The vendors (villagers) and item frames are entities: place them by hand (listed at the end of '
                'the placement notes).')
    frames = {p: bl.get('item') for p, bl in piece.blocks.items() if bl.name == 'item_frame'}
    lines = ['', 'Vendors and item frames to place by hand (world coordinates x, y, z):',
             'Each vendor is a villager beside its job block, which gives it its profession in Bedrock',
             '(an unemployed villager takes the nearest free job block).', '', 'Huts round the plaza:']
    used = set()
    for bo in sorted(info['huts'], key=lambda bo: bo['angle']):
        name, job, _, prof = bo['trade'][:4]
        lines.append(f"  {cap(name)} hut: villager ({prof}) at {bo['vendor']}, job block {job} at {bo['job']}")
        mine = [(p, frames[p]) for p in frames if any(math.dist((p[0], p[2]), c) < 0.5 for c in bo['foot'])]
        used |= {p for p, _ in mine}
        if mine:
            lines.append('    item frames: ' + '; '.join(f'{i} at {p}' for p, i in sorted(mine)))
    for title, group in (('Mall shops against the wall:', info['shops']), ('Upper shops off the gallery:', info['uppers'])):
        lines += ['', title]
        for s in sorted(group, key=lambda s: s['angle']):
            name, job, _, prof, _ = s['trade']
            lines.append(f"  {cap(name)}: door at {s['door']}; villager ({prof}) at {s['vendor']}, job block {job} at "
                         f"{s['job']}")
            (sp, icon) = s['sign']
            mine = [(p, frames[p]) for p in frames if p[1] in (s['fy'] + 1, s['fy'] + 2)
                    and (p[0], p[2]) in s['cells']]
            used |= {p for p, _ in mine} | {sp}
            lines.append(f'    item frame over the door (outside): {icon} at {sp}')
            if mine:
                lines.append('    item frames inside: ' + '; '.join(f'{i} at {p}' for p, i in sorted(mine)))
    lines.append('')
    for p in info['cooks']:
        lines.append(f'  Tea house cook: villager (butcher: the kitchen\'s smokers are its job blocks) at {p}')
    rest = sorted((p, i) for p, i in frames.items() if p not in used)
    if rest:
        lines.append('  Other item frames (the tea house\'s, lying flat): ' + '; '.join(f'{i} at {p}' for p, i in rest))
    with open(prefix + '_placement.txt', 'a') as f:
        f.write('\n'.join(lines) + '\n')


if __name__ == '__main__':
    main()
