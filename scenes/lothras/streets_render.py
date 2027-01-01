"""Lothras: street life along the walks, close up.

    python -m blockrender scenes/lothras/streets_render.py

USER: "The city walkways need more on them. Flowers, benches, street lamps, etc. it needs to feel more loved in and
busy." Builds the city (lothras.py, whose last pass is streetkit.py) and draws the street life close up, where the
whole-city views are too small to show it: a stretch of the market tier and one of the lowest ring of dwellings, each
round a market cluster and a moonwell fountain, labelled; both floors in plan with the walking lanes marked; the ring
before and after the street life side by side; and exports the city's crowns with their street life for building
(Bedrock .mcstructure and behaviour pack, Litematica, the 3D viewer), in the city's world coordinates.

Writes out/lothras_streets_*.png (the before and after halves under out/_lothras_streets/) and out/lothras_streets_3d/.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'highneedle'))

import citycache                        # noqa: E402  (the built city, shared)
import citykit as K                     # noqa: E402
import lothras as C                     # noqa: E402
import streetkit as S                   # noqa: E402
from blockrender import World, L, render, iso, ortho   # noqa: E402

SLUG = 'lothras_streets'
NAME = 'Lothras street life'
CLOSE_HALF = 17          # a close-up shows this far round its middle (a fountain), blocks (ESTIMATE, a framing choice)
CLOSE_UP = 9             # and this many rows over the floor (lamp posts, awnings, the trees' crowns)
PLAN_UP = 3              # a plan keeps this many rows over the floor (the stalls' awnings at fy + 3)
LONG = 2600              # long side of the close-ups and plans, px
LANE3 = 'lime_concrete'  # the lanes plan: floor on a walk 3 wide or more ...
LANE2 = 'yellow_concrete'  # ... and floor on a walk 2 wide only (the promenade where houses stand close)
EXPORT_FROM = K.CITY_LOW_Y - 2   # the export holds the crowns from just under the lowest floor up

KIND_TEXT = {
    'street lamp': 'Street lamp: a lantern on a post in the parapet line, every {every} blocks',
    'wall lamp': 'Sea lantern set flush in the terrace wall',
    'lamp post': 'Lamp post where the floor was dark',
    'lamp stone': 'Lamp stone: a sea lantern flush in the paving',
    'eave lantern': 'Lanterns hung under the eaves',
    'door lantern': 'Lantern over the door',
    'bench facing the view': 'Bench facing the view, between flower planters',
    'bench by the fountain': 'Bench by the fountain',
    'bench against a wall': 'Bench against a wall, facing the street',
    'planter': 'Planter of mixed flowers along a wall',
    'barrels and crates': 'Barrels, hay and crates',
    'banner': 'Banner on the terrace wall',
    'fountain': 'Moonwell fountain: quartz basin, soul lanterns',
    'signpost': 'Signpost at the foot of the flight',
    'lantern in a tree': 'Lantern hung in a cherry tree',
    'street tree': 'Cherry street tree',
    'lantern on the grass': 'Lantern on the grass',
}


def floor_of(st, fy):
    return next(f for f in st['floors'] if f.fy == fy)


WEIGHT = {'stall': 6, 'fountain': 5, 'bench': 3, 'planter': 2, 'barrels and crates': 2}   # what a close-up centres on


def close_frame(st, a, fy, needles):
    """The close-up's box on floor fy, round its busiest stretch (stalls, fountains, benches, planters weigh most), and
    the camera that looks at it from the needle's side, out over the street to the parapet and the sky."""
    gone = hidden(st, fy, needles)
    props = [p for p in st['props'] if p['fy'] == fy and p['cells'] and not p['cells'] & gone]

    def weight(p):
        k = p['kind']
        return WEIGHT.get('stall' if k.endswith(' stall') else 'bench' if k.startswith('bench') else k, 1)
    best = None
    for c in props:
        cx, cz = c['at'][0], c['at'][2]
        score = sum(weight(p) for p in props if abs(p['at'][0] - cx) <= CLOSE_HALF - 3
                    and abs(p['at'][2] - cz) <= CLOSE_HALF - 3)
        if best is None or score > best[0]:
            best = (score, int(cx), int(cz))
    _, mx, mz = best
    ox, oz = mx - a['cx'], mz - a['cz']
    view = ('back-' if oz <= 0 else 'front-') + ('left' if ox >= 0 else 'right')   # from the needle's side, looking out
    return (mx - CLOSE_HALF, mz - CLOSE_HALF, mx + CLOSE_HALF, mz + CLOSE_HALF), iso(view)


def hidden(st, fy, needles):
    """The cells a close-up of floor fy leaves out: the next tiers' terrace walls and halls (the close-ups look out from
    the needle's side over the street to the parapet) and crowns over it."""
    f = floor_of(st, fy)
    halls = set()
    for n, cx, cz, r, kind, nr in f.discs:
        if nr:
            halls |= K.disc(cx, cz, nr)
    for n in needles:
        if n['tiers'][0][0] > fy:
            halls |= K.disc(n['cx'], n['cz'], n['tiers'][0][1])
    return halls


def street_piece(w, st, box, fy, up, needles):
    """The blocks of floor fy's street in box, from the floor to up rows over it, without the next tier's terrace wall
    and hall (the camera stands on the needle's side) or a crown that stands over the floor on its corbel (the west
    crown's drum rises through the lowest ring)."""
    halls = hidden(st, fy, needles)
    x0, z0, x1, z1 = box
    out = World()
    for (x, y, z), b in w.blocks.items():
        if x0 <= x <= x1 and z0 <= z <= z1 and fy - 1 <= y <= fy + up and (x, z) not in halls \
                and not (b.name.endswith('_banner') and b.get('wall')):    # the terrace wall they hang on is cut away
            out.blocks[(x, y, z)] = b
    return out


def seen(world, cam, at):
    """Is the world point at seen by the camera: no block of the drawn world (bar plants and the like) on the line from
    it toward the camera?"""
    if world is None:
        return True
    toward = -cam.far / max(1e-9, float(abs(cam.far).max()))
    p = [float(v) for v in at]
    own = (math.floor(p[0]), math.floor(p[1]), math.floor(p[2]))
    for k in range(1, 120):
        q = [p[i] + toward[i] * 0.35 * k for i in range(3)]
        c = (math.floor(q[0]), math.floor(q[1]), math.floor(q[2]))
        if c == own:
            continue
        b = world.get(*c)
        if b is not None and not S.passable(b) and 'leaves' not in b.name:
            return False
    return True


def labels_for(st, box, fy, cam, gone=frozenset(), drawn=None):
    """One label per kind of street life in the box (outside the cells gone): the example nearest the camera that it
    sees (drawn: the world as drawn)."""
    x0, z0, x1, z1 = box
    best = {}
    for p in st['props']:
        x, y, z = p['at']
        if (math.floor(x), math.floor(z)) in gone or p['fy'] != fy and p['kind'] != 'eave lantern':
            continue
        if not (x0 <= x <= x1 + 1 and z0 <= z <= z1 + 1 and fy - 1 <= y <= fy + CLOSE_UP + 1):
            continue
        kind = 'stall' if p['kind'].endswith(' stall') else p['kind']
        if kind in ('banner', 'wall lamp') and gone:
            continue                                     # on the terrace wall, cut away in the close-ups
        depth = cam.project(p['at'])[2]
        if kind == 'stall':
            kind = p['kind']
        if (kind not in best or depth < best[kind][0]) and seen(drawn, cam, p['at']):
            best[kind] = (depth, p)
    out = []
    for kind, (_, p) in sorted(best.items(), key=lambda kv: kv[1][0]):
        if kind.endswith(' stall'):
            text = f'Market stall ({p["trade"]}): awning, counter, vendor, hanging lantern'
        else:
            text = KIND_TEXT.get(kind, kind).format(every=S.RIM_LAMP_EVERY)
        out.append(L(text, p['at']))
    return out


def counts_note(st, fy):
    c = {}
    for p in st['props']:
        if p['fy'] == fy:
            k = 'stalls' if p['kind'].endswith(' stall') else 'benches' if p['kind'].startswith('bench') else p['kind']
            c[k] = c.get(k, 0) + 1
    keys = [('street lamp', 'street lamp'), ('lamp post', 'lamp post'), ('wall lamp', 'wall lamp'),
            ('benches', 'bench'), ('planter', 'planter'), ('stalls', 'market stall'), ('fountain', 'fountain'),
            ('barrels and crates', 'barrel stack'), ('banner', 'banner')]
    return ', '.join(f'{c[k]} {t}{("es" if t.endswith("ch") else "s") if c[k] > 1 else ""}' for k, t in keys if c.get(k))


def plan_piece(w, st, box, fy):
    """Floor fy's blocks in box up to PLAN_UP rows over it, without the halls inside the next tiers' terrace walls."""
    f = floor_of(st, fy)
    halls = set()
    for n, cx, cz, r, kind, nr in f.discs:
        if nr:
            halls |= K.disc(cx, cz, nr - 1)
    x0, z0, x1, z1 = box
    out = World()
    for (x, y, z), b in w.blocks.items():
        if x0 <= x <= x1 and z0 <= z <= z1 and fy - 1 <= y <= fy + PLAN_UP and (x, z) not in halls:
            out.blocks[(x, y, z)] = b
    return out


def lanes_world(w, st, fy):
    """A copy of floor fy's blocks with its street floor coloured by walk width: LANE3 under cells on a walk 3 wide or
    more, LANE2 under those on a walk only 2 wide."""
    f = floor_of(st, fy)
    open_ = S.open_cells(w, f)
    xs, zs = [x for x, _ in open_], [z for _, z in open_]
    box = (min(xs), min(zs), max(xs), max(zs))
    cov = {}
    for k in (2, 3):
        cov[k] = {(x + i, z + j) for x, z in S.windows(open_, k, *box) for i in range(k) for j in range(k)}
    out = World()
    for (x, y, z), b in w.blocks.items():
        if fy - 1 <= y <= fy + PLAN_UP:
            out.blocks[(x, y, z)] = b
    paving = {C.PAVE, C.PAVE_ALT, C.PAVE_EDGE}
    for c in open_:
        b = w.get(c[0], fy - 1, c[1])
        if b is None or b.name not in paving:
            continue                                     # lawns stay grass
        if c in cov[3]:
            out.put(c[0], fy - 1, c[1], LANE3)
        elif c in cov[2]:
            out.put(c[0], fy - 1, c[1], LANE2)
    return out


def side_by_side(paths, heads, out):
    """The before and after pictures side by side under their headings, on the renders' background."""
    from PIL import Image, ImageDraw
    from blockrender.render import font, BG
    ims = [Image.open(p).convert('RGB') for p in paths]
    h = max(i.height for i in ims)
    pad, top = 40, 110
    sheet = Image.new('RGB', (sum(i.width for i in ims) + pad * (len(ims) + 1), h + top + pad), BG)
    d = ImageDraw.Draw(sheet)
    x = pad
    for im, head in zip(ims, heads):
        sheet.paste(im, (x, top))
        d.text((x + 10, 30), head, fill=(40, 40, 40), font=font(54))
        x += im.width + pad
    sheet.save(out)
    print(f'wrote {out}  {sheet.width}x{sheet.height}')


def main():
    _, w, a, towers = citycache.load_city()   # built once, shared by the Lothras scenes
    st = a['street']
    needles = [a] + [ta for p, spec, ta in towers.values()]
    os.makedirs('out/_lothras_streets', exist_ok=True)
    total = st['counts']
    print('street life:', total)
    views = [(C.TIERS[1][0], 'market', 'the market tier'), (C.TIERS[0][0], 'ring', 'the lowest ring of dwellings')]
    for fy, key, where in views:
        box, cam = close_frame(st, a, fy, needles)
        x0, z0, x1, z1 = box
        p = street_piece(w, st, box, fy, CLOSE_UP, needles)
        render(p, cam, f'out/{SLUG}_{key}_iso.png', title=f'{NAME}: {where}, y {fy}',
               note='Lamps on the parapet posts, set into the walls and hung under the eaves; benches, planters and '
                    'market stalls, all off a walk kept 3 wide (2 on the promenade where it was 2). Seen from the '
                    f"needle's side with the terrace wall cut away, {CLOSE_UP} blocks over the floor.",
               labels=labels_for(st, box, fy, cam, hidden(st, fy, needles), p), min_long_side=LONG, refine=True)
        # the whole floor in plan, with its counts
        f = floor_of(st, fy)
        xs, zs = [x for x, _ in f.cells], [z for _, z in f.cells]
        pbox = (min(xs) - 2, min(zs) - 2, max(xs) + 2, max(zs) + 2)
        plan = plan_piece(w, st, pbox, fy)
        render(plan, ortho('top'), f'out/{SLUG}_{key}_plan.png', title=f'{NAME}: {where}, y {fy}, plan',
               note=f'{counts_note(st, fy)}. Cut {PLAN_UP} blocks over the floor (roofs off; the awnings show). '
                    'Front at the bottom.',
               labels=labels_for(st, box, fy, ortho('top'), hidden(st, fy, needles)), min_long_side=LONG, refine=True)
        lw = lanes_world(w, st, fy)
        lw = plan_piece(lw, st, pbox, fy)
        render(lw, ortho('top'), f'out/{SLUG}_{key}_lanes.png', title=f'{NAME}: {where}, y {fy}, the walking lanes',
               note='Green: paving on a walk 3 wide or more; yellow: on a walk 2 wide (the promenade inside the parapet '
                    'where houses stand near it, as before); lawns stay grass. Every prop leaves the lanes as wide as '
                    'they were: tests/test_lothras_streets.py. Front at the bottom.',
               min_long_side=LONG, refine=True)
    # before and after: the lowest ring's close-up, without and with the street life
    fy = C.TIERS[0][0]
    box, cam = close_frame(st, a, fy, needles)
    x0, z0, x1, z1 = box
    before = st['before']()
    halves = []
    for key, world in (('before', before), ('after', w)):
        path = f'out/_lothras_streets/{SLUG}_ring_{key}.png'
        render(street_piece(world, st, box, fy, CLOSE_UP, needles), cam, path, min_long_side=1800)
        halves.append(path)
    side_by_side(halves, ['Before: the ring as it was', 'After: street life along the walks'],
                 f'out/{SLUG}_before_after.png')
    export_streets(w)


def export_streets(w):
    """The city's crowns (every floor from the lowest ring up) with their street life, to build from."""
    from blockrender.export import export, Placement
    crowns = World()
    for (x, y, z), b in w.blocks.items():
        if y >= EXPORT_FROM:
            crowns.blocks[(x, y, z)] = b
    export(crowns, 'out/lothras_streets_3d/lothras_streets', formats=('litematic', 'mcstructure', 'html'),
           placement=Placement(offset=(0, 0, 0)), name='lothras_streets',
           title='Lothras: the city crowns with their street life',
           note="Every needle's crown of Lothras from just under the lowest ring (y 228) up, in the city's world "
                'coordinates: houses, interiors and the street life. The stall vendors (villagers), item frames and '
                'armour stands are entities: place them by hand.')


if __name__ == '__main__':
    main()
