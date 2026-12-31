"""Lothras: pictures of the covered bazaar in the hall under the market tier.

    python -m blockrender scenes/lothras/bazaar_render.py

USER: "What could we fill the bottom floor of the large central building with? Like y230 or 229. Feels like a large
market or little shops could be interesting." Builds the city (lothras.py, whose central hall lothras_bazaar.py fills)
and draws the bazaar: cut open from the front-left (the market floor and the near half of the terrace wall taken
away), in plan at the floor and at the balcony, in section, and its walking lanes. Also exports the hall for building
(Bedrock .mcstructure and behaviour pack, Litematica, the browser viewer), in the city's world coordinates, with
placement notes that list every vendor (villager) and item frame to place by hand.

Writes out/lothras_bazaar_{iso,plan,balcony_plan,section,lanes}.png and out/lothras_bazaar_3d/.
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
LONG = 3000              # long side of the pictures, px (a layout choice: 16 booths and their labels)
LANE4 = 'lime_concrete'  # the lanes plan: floor on a walk 4 wide or more ...
LANE2 = 'yellow_concrete'  # ... and floor on a walk 2 wide only
ISO_PITCH = 48           # the cutaway looks down steeper than the default, into the hall (a layout choice)
ISO_SCALE = 24           # px per block in the cutaway
SECTION_SCALE = 36       # px per block in the section
NEAR_BALCONY = -22       # the balcony's stretch nearer the viewer (x + z from the axis below this) is cut away too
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


def booth_labels(info, fy, y=None, short=False):
    out = []
    for bo in info['booths']:
        name, job = bo['trade'][0], bo['trade'][1]
        x, z = bo['cell'](0, 1)
        text = cap(name) if short else f"{cap(name)} ({job.replace('_', ' ')})"
        out.append(L(text, (x + 0.5, fy + 3.5 if y is None else y, z + 0.5)))
    return out


def light_point(info, what, near, by):
    """A placed light of kind `what` nearest the point near (x, z)."""
    pts = [c['pos'] for c in info['lights'] if c['what'] == what]
    if not pts:
        return None
    x, y, z = min(pts, key=lambda p: math.dist((p[0], p[2]), near))
    return (x + 0.5, y + 0.5, z + 0.5)


def main():
    M, t = K.load_mountain()
    w, a, towers = C.build_city(M, t)
    b = next(b for b in a['buildings'] if b['kind'] == 'bazaar')
    info, it = b['bazaar'], b['interior']
    cx, cz, fy, by, ceil = a['cx'], a['cz'], b['fy'], info['by'], info['ceil']
    out = f'out/{SLUG}'
    gates = info['gates']
    lights = Counter(c['what'] for c in info['lights'])
    n_booth_lights = len(info['booths'])
    light_note = (f"Light: {lights['lantern on chains from the ceiling']} lanterns on chains from the ceiling over the walks, "
                  f"{lights['lantern hung under the balcony']} hung under the balcony and the tea deck, "
                  f"{lights['lantern on chains over the balcony']} over the balcony, a lantern and candles in each of the "
                  f"{n_booth_lights} booths, candles on the tea tables and the kitchen fires: block light 8 or more "
                  'wherever a player stands.')
    gate_text = {s: (f'{s} gateway (the old one)' if s == '-z' else
                     f"{s} gateway (new{', moved ' + str(abs(g['shift'])) + ' along the wall, clear of a house' if g['shift'] else ''})")
                 for s, g in gates.items()}

    # ---- cut open from the front-left: the market floor and the near half of the wall taken away
    near_bal = {c for c in info['balcony'] | info['rail'] if (c[0] - cx) + (c[1] - cz) < NEAR_BALCONY}

    def keep_iso(x, y, z):
        if y >= ceil:
            return False
        r = math.hypot(x - cx, z - cz)
        if r > 36.6 and (x - cx) + (z - cz) < 6:     # the terrace wall nearer the viewer
            return False
        if (x, z) in near_bal and (y >= by - 1 or (x, z) in pillars):   # and the balcony's near stretch
            return False
        return True
    pillars = set(info['pillars'])
    cut = hall_piece(w, info, cx, cz, fy - 1, ceil - 1, keep_iso)
    tidy(cut)
    labels = booth_labels(info, fy)
    for s, g in gates.items():
        x, y, z = g['mid']
        labels.append(L(cap(gate_text[s]), (x + 0.5, fy + 1.5, z + 0.5)))
    sh = next(bb for bb in a['buildings'] if bb['kind'] == 'stair house')
    labels.append(L('Stair house (the central stairwell\'s top), a clear plaza round it', (cx + 0.5, fy + 4, cz + 0.5)))
    labels.append(L(f'Balcony at y {by}, railed, on quartz brick pillars',
                    min(((x + 0.5, by + 1, z + 0.5) for x, z in info['rail']), key=lambda p: (p[0] - cx) - (p[2] - cz))))
    for text, p in it['labels']:
        if text.startswith('Tea') or text.startswith('Stair up'):
            labels.append(L(text, p))
    p = light_point(info, 'lantern on chains from the ceiling', (cx - 10, cz + 14), by)
    if p:
        labels.append(L('Lanterns on long chains from the ceiling (cut away), over the walks', p))
    p = light_point(info, 'lantern on chains over the balcony', (cx + 20, cz + 28), by)
    if p:
        labels.append(L('Lanterns on chains over the balcony', p))
    bo = max(info['booths'], key=lambda bo: bo['mid'][0] + bo['mid'][1])
    labels.append(L('A lantern and candles in every booth, item frames show the wares',
                    (bo['lantern'][0] + 0.5, bo['lantern'][1] + 0.5, bo['lantern'][2] + 0.5)))
    render(cut, iso('front-left', pitch=ISO_PITCH), f'{out}_iso.png', title=f'{NAME} under the market tier, cut open',
           note=f'The hall round the central stair house (floor y {fy}, 73 across, 12 high), the market floor and the near '
                f'half of the terrace wall (and the near stretch of the balcony) taken away: {len(info["booths"])} booths in two rings, a plaza round the stair '
                'house, a loop aisle 4 wide, aisles 5 wide to four gateways, a balcony with a tea house. ' + light_note,
           labels=labels, scale=ISO_SCALE, refine=True)

    # ---- plan at the floor (cut over the counters, under the awnings)
    flat = hall_piece(w, info, cx, cz, fy - 1, fy + 1)
    labels = booth_labels(info, fy, y=fy + 1, short=True)
    for s, g in gates.items():
        x, y, z = g['mid']
        labels.append(L(cap(gate_text[s]), (x + 0.5, fy + 1, z + 0.5)))
    labels.append(L('Stair house, its door to the -z gateway\'s aisle', (cx + 0.5, fy + 1, cz + 0.5)))
    lp = it['rooms']['loop aisle']
    labels.append(L(f'Loop aisle, {int(B.LOOP[1] - B.LOOP[0])} wide', (lp[0] + 0.5, fy, lp[2] + 0.5)))
    labels.append(L(f'Plaza round the stair house, {int(B.PLAZA_R - B.WELL)} blocks of floor all round',
                    (cx + 0.5, fy, cz - 7 + 0.5)))
    for text, p in it['labels']:
        if text.startswith('Stair up') or text.startswith('Quartz brick'):
            labels.append(L(text, (p[0], fy + 1, p[2])))
    render(flat, ortho('top'), f'{out}_plan.png', title=f'{NAME}: plan at the floor, y {fy}',
           note='Cut just over the counters. Each booth: posts and a counter at its open front, the vendor\'s place, the '
                'job block between its stock, item frames on the back wall. Two rows kept clear in front of every counter.',
           labels=labels, min_long_side=LONG, refine=True)

    # ---- plan at the balcony (the booths' awnings below)
    def keep_bal(x, y, z):
        return y <= by + 1 or (x, z) in info['kitchen']
    bal = hall_piece(w, info, cx, cz, fy - 1, by + 2, keep_bal)
    labels = []
    for text, p in it['labels']:
        if text.startswith('Tea'):
            labels.append(L(text, (p[0], by + 1, p[2])))
    for f in info['flights']:
        x, z = sorted(f['landing'])[1]
        labels.append(L(f'Landing of the stair up from the floor ({f["side"]} side)', (x + 0.5, by, z + 0.5)))
    rail = min(info['rail'], key=lambda c: (c[0] - cx) + 0.3 * (c[1] - cz))
    labels.append(L('Railing (warped fence) over the hall', (rail[0] + 0.5, by + 1, rail[1] + 0.5)))
    wide = max(info['upper'], key=lambda c: -(c[0] - cx) - (c[1] - cz))
    labels.append(L(f'Balcony walk, {B.BAL_IN}+ out from the axis to the wall (5 to 6 wide)', (wide[0] + 0.5, by, wide[1] + 0.5)))
    k = [c for c in info['kitchen'] if w.get(c[0], by, c[1]).name == 'campfire']
    if k:
        labels.append(L('Kettle: a cauldron over a campfire', (k[0][0] + 0.5, by + 1.5, k[0][1] + 0.5)))
    labels.append(L('Cooks (villagers) behind the counter', (info['cooks'][0][0] + 0.5, by + 1, info['cooks'][0][2] + 0.5)))
    render(bal, ortho('top'), f'{out}_balcony_plan.png', title=f'{NAME}: plan at the balcony, y {by}',
           note='The gallery round the wall and the tea house on its widened +x side, over the booths\' striped awnings '
                '(below). Tea tables along the railing look out over the stalls; a walk 3 wide runs between them and the '
                'counter.', labels=labels, min_long_side=LONG, refine=True)

    # ---- section through the axis, from the front
    lo, hi = cz - SECTION_HALF, cz + SECTION_HALF
    sec = World()
    for (x, y, z), bl in w.blocks.items():
        if lo <= z <= hi and fy - 3 <= y <= ceil + 1 and abs(x - cx) <= 40:
            sec.blocks[(x, y, z)] = bl
    labels = [L(f'Market floor over the hall (y {ceil})', (cx - 20 + 0.5, ceil + 1, lo)),
              L(f'Hall floor, y {fy}', (cx - 20 + 0.5, fy, lo)),
              L(f'Balcony, floor y {by}: 2 blocks or more of headroom above and below', (cx - 33 + 0.5, by, lo)),
              L('Tea house: tables by the railing, counter, cooks, kitchen against the wall', (cx + 31 + 0.5, by + 1, lo)),
              L('Stair house', (cx + 0.5, fy + 3, lo)),
              L('-x gateway', (cx - 37 + 0.5, fy + 1.5, lo))]
    for bo in info['booths']:
        if lo - 2 <= bo['mid'][1] <= hi + 2:
            x, z = bo['cell'](0, 1)
            labels.append(L(f"{cap(bo['trade'][0])} booth", (x + 0.5, fy + 3.5, lo)))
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
    labels = booth_labels(info, fy, y=fy + 1, short=True)
    for s, g in gates.items():
        x, y, z = g['mid']
        labels.append(L(f'{s} gateway', (x + 0.5, fy + 1, z + 0.5)))
    render(lanes, ortho('top'), f'{out}_lanes.png', title=f'{NAME}: the walking lanes',
           note=f'Green: floor on a walk 4 wide or more ({len(four & two)} cells); yellow: on a walk 2 wide only '
                f'({len(two - four)} cells: booth fronts and corners). The plaza, the loop and the aisles to all four '
                'gateways are 4 wide or more.', labels=labels, min_long_side=LONG, refine=True)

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
                'city\'s world coordinates: 16 booths, the balcony and its tea house. The vendors (villagers) and item '
                'frames are entities: place them by hand (listed at the end of the placement notes).')
    lines = ['', 'Vendors and item frames to place by hand (world coordinates x, y, z):',
             'Each vendor is a villager standing behind its counter; the job block behind it gives it its profession',
             'in Bedrock (an unemployed villager takes the nearest free job block).', '']
    for bo in sorted(info['booths'], key=lambda bo: (bo['ring'], bo['angle'])):
        name, job, _, prof = bo['trade'][:4]
        lines.append(f"  {cap(name)} ({bo['ring']} ring): villager ({prof}) at {bo['vendor']}, job block {job} at "
                     f"{bo['job']}")
        frames = '; '.join(f'{icon} at {p}' for p, icon in bo['frames'])
        lines.append(f'    item frames on the back wall: {frames}')
        counter = [(p, bl.get('item')) for p, bl in w.blocks.items()
                   if bl.name == 'item_frame' and bl.get('wall') == '-y' and p[1] == fy + 1
                   and (p[0], p[2]) in {bo['cell'](aa, 1) for aa in (-1, 0, 1)}]
        if counter:
            lines.append('    item frames lying on the counter: ' + '; '.join(f'{i} at {p}' for p, i in counter))
    lines.append('')
    for p in info['cooks']:
        lines.append(f'  Tea house cook: villager (butcher: the kitchen\'s smokers are its job blocks) at {p}')
    tea = [(p, bl.get('item')) for p, bl in w.blocks.items() if bl.name == 'item_frame' and p[1] == info['by'] + 1
           and math.hypot(p[0] - cx, p[2] - cz) <= 37]
    if tea:
        lines.append('  Tea house item frames (lying flat): ' + '; '.join(f'{i} at {p}' for p, i in sorted(tea)))
    with open(prefix + '_placement.txt', 'a') as f:
        f.write('\n'.join(lines) + '\n')


if __name__ == '__main__':
    main()
