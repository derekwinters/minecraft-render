"""Lothras: pictures of the interiors, cut open.

    python -m blockrender scenes/lothras/interiors_render.py

USER: "I want to add interiors to all the buildings [...] I want you to design it all." Builds the city (lothras.py,
which furnishes every building: lothras_interiors.py, lothras_arcanum.py, lothras_armory.py, lothras_chapel.py) and draws each kind of interior
cut open (the walls nearest the camera and everything over the room taken away) and in plan: three dwellings side
by side, the shops, the Arcanum's two floors, the armory (and a view down its archery range), its lounge, the chapel
and the central keep's great hall. Labels name the furniture and the light sources. Also exports the armory and
the Arcanum (with the lounge over the armory) for building: Bedrock .mcstructure, Litematica and the browser viewer,
in the city's world coordinates (x -> world X, z -> world Z, y is world Y).

Writes out/lothras_interiors_*.png and out/lothras_{armory,arcanum}_3d/.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'highneedle'))

import citycache                        # noqa: E402  (the built city, shared)
import citykit as K                     # noqa: E402
import lothras_interiors as I                   # noqa: E402
import lothras_armory as armory                         # noqa: E402
from blockrender import World, L, render, iso, ortho   # noqa: E402

SLUG = 'lothras_interiors'
NAME = 'Lothras interiors'
GAP = 4                  # blocks between buildings drawn side by side (ESTIMATE, a layout choice)
CUT_ABOVE = 3            # a cut-open small building keeps this many rows over its floor (the lantern row)
HALL_CUT = 4             # a cut-open hall keeps this many rows over its floor (the chandelier row)
LONG = 2400              # long side of each picture, px
HALL_SCALE = 40          # px per block for the Arcanum's cut-open floors (wide labels would shrink them)


def piece(w, box, y0, y1, keep=None):
    """A World holding w's blocks in box's x and z (box = ((x0, _, z0), (x1, _, z1))) from y0 to y1 (and where
    keep(x, z), when given)."""
    (x0, _, z0), (x1, _, z1) = box
    out = World()
    for (x, y, z), b in w.blocks.items():
        if x0 <= x <= x1 and z0 <= z <= z1 and y0 <= y <= y1 and (keep is None or keep(x, z)):
            out.blocks[(x, y, z)] = b
    return out


def round_keep(cx, cz, r):
    return lambda x, z: math.hypot(x - cx, z - cz) <= r + 0.5


def shift(src, dx, dz, dst=None):
    dst = dst if dst is not None else World()
    for (x, y, z), b in src.blocks.items():
        dst.blocks[(x + dx, y, z + dz)] = b
    return dst


def cut_walls(world, it, fy, near):
    """Take away the blocks that are not on the interior's floors (walls, shells) where near(x, z), from the
    floor up: the walls between the camera and the room (and grates left standing free of their wall)."""
    cells = set().union(*it['levels'].values())
    for (x, y, z) in list(world.blocks):
        if y >= fy and (x, z) not in cells and near(x, z):
            del world.blocks[(x, y, z)]
    tidy(world)


def tidy(world):
    """Take away grates and item frames left hanging free once their wall is cut away."""
    side = {'+x': (1, 0, 0), '-x': (-1, 0, 0), '+z': (0, 0, 1), '-z': (0, 0, -1), '-y': (0, -1, 0)}
    for (x, y, z), b in list(world.blocks.items()):
        if b.name == 'item_frame':
            d = side.get(b.get('wall', '+z'), (0, 0, 1))
            if (x + d[0], y + d[1], z + d[2]) not in world.blocks:
                del world.blocks[(x, y, z)]
        if b.name == 'iron_bars' and not any((x + dx, y, z + dz) in world.blocks and
                                             world.blocks[(x + dx, y, z + dz)].name != 'iron_bars'
                                             for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            del world.blocks[(x, y, z)]


def labels_of(it, y_lo, y_hi, dx=0, dz=0, furniture=True, lights=True, limit=None, skip=(), drawn=None):
    """Labels from an interior's record (furniture and lights, one per text) whose points lie between y_lo and y_hi;
    a light only when its block is in the World `drawn` (not cut away)."""
    out, seen = [], set(skip)
    pairs = (list(it['labels']) if furniture else []) + \
        ([(t, p, 1) for t, p in it['light_labels']] if lights else [])
    for item in pairs:
        text, (x, y, z) = item[:2]
        if text in seen or not (y_lo <= y <= y_hi):
            continue
        if len(item) == 3 and drawn is not None and (int(x - 0.5) + dx, int(y - 0.5), int(z - 0.5) + dz) not in drawn.blocks:
            continue
        seen.add(text)
        out.append(L(text, (x + dx, y, z + dz)))
    return out[:limit] if limit else out


def row_of(w, buildings, title, path_iso, path_plan, note):
    """Buildings side by side along x, cut open (iso) and in plan."""
    cut, flat = World(), World()
    labels_iso, labels_plan = [], []
    off = 0
    for b in buildings:
        it = b['interior']
        x0, z0, x1, z1 = b['box']
        fy = b['fy']
        box = ((x0, 0, z0), (x1, 0, z1))
        p = piece(w, box, fy - 1, fy + CUT_ABOVE)
        dx, dz = off - x0, -z0
        q = piece(w, box, fy - 1, fy + 1)
        shift(q, dx, dz, flat)
        cut_walls(p, it, fy, lambda x, z, x0=x0, z0=z0: x == x0 or z == z0)
        shift(p, dx, dz, cut)
        W, D = x1 - x0 - 1, z1 - z0 - 1
        head = f"{it['name'][0].upper() + it['name'][1:]}, {W} x {D} inside"
        labels_iso.append(L(head, (x1 + dx + 0.5, fy + CUT_ABOVE + 0.5, z1 + dz + 0.5)))
        labels_iso += labels_of(it, fy, fy + CUT_ABOVE + 1, dx, dz, drawn=cut)
        labels_plan.append(L(head, (x1 + dx + 0.5, fy + 1, z1 + dz + 0.5)))
        labels_plan += labels_of(it, fy, fy + 1.5, dx, dz, lights=False)
        off += (x1 - x0 + 3) + GAP
    render(cut, iso('front-left'), path_iso, title=title, note=note, labels=labels_iso, min_long_side=LONG,
           refine=True)
    render(flat, ortho('top'), path_plan, title=title + ', plan', note='Cut just over the furniture; door gaps in the walls.',
           labels=labels_plan, min_long_side=LONG, refine=True)


def find(needles, kind):
    return [b for n in needles for b in n['buildings'] if 'interior' in b and b['interior']['kind'] == kind]


def main():
    _, w, a, towers = citycache.load_city()   # built once, shared by the Lothras scenes
    needles = [a] + [ta for _, _, ta in towers.values()]
    out = f'out/{SLUG}'

    # ---- dwellings: one of each layout
    homes = {}
    for b in sorted(find(needles, 'dwelling'), key=lambda b: (b['box'][0], b['box'][1])):
        homes.setdefault(b['interior']['name'], b)
    picks = [homes[k] for k in sorted(homes, key=lambda k: ('family' in k, k))][:4]
    n_d = len(find(needles, 'dwelling'))
    row_of(w, picks, f'{NAME}: dwellings', f'{out}_dwellings_iso.png', f'{out}_dwellings_plan.png',
           f'{len(picks)} of the {n_d} dwellings, one of each layout, cut open. Furniture stands against the walls, '
           'one block deep, so a walk 2 wide reaches every bed, chest, stove and table from the door.')
    # ---- shops
    shops = {}
    for b in find(needles, 'shop'):
        shops.setdefault(b['interior']['name'], b)
    row_of(w, list(shops.values())[:4], f'{NAME}: shops by trade', f'{out}_shops_iso.png', f'{out}_shops_plan.png',
           'The market houses as shops: a counter with goods opposite the door, the trade\'s workstation, barrels '
           'of wares under item frames that show them, a 2-wide aisle.')

    # ---- the Arcanum
    arc = find(needles, 'arcanum')[0]
    it = arc['interior']
    fy = arc['fy']
    up = fy + 6
    (bx0, _, bz0), (bx1, _, bz1) = it['box']
    cx, cz = a['cx'], a['cz']
    ground = piece(w, it['box'], fy - 1, fy + 4, keep=lambda x, z: x <= bx1 - 1 and math.hypot(x - cx, z - cz) <= 26.5)
    cut_walls(ground, it, fy, lambda x, z: x == bx0 or z == bz0 or abs(z - cz) == 3)
    for (x, y, z) in list(ground.blocks):           # the room walls cut down to 2 rows, to see over them
        if abs(z - cz) == 3 and y > fy + 1 and (x, z) not in it['levels'][fy]:
            del ground.blocks[(x, y, z)]
    render(ground, iso('front-left'), f'{out}_arcanum_ground_iso.png',
           title=f'{NAME}: the Arcanum, ground floor',
           note='The enchanting chamber (front), the foyer with the stair up, and the alchemy lab (back), cut open. '
                'The portal (right) opens from the market tier.',
           labels=labels_of(it, fy - 1, fy + 4.5, drawn=ground), scale=HALL_SCALE, refine=True)
    render(piece(w, it['box'], fy - 1, fy + 2, keep=lambda x, z: x <= bx1 - 1 and math.hypot(x - cx, z - cz) <= 26.5), ortho('top'), f'{out}_arcanum_ground_plan.png',
           title=f'{NAME}: the Arcanum, ground floor plan',
           note='Cut over the bookshelf ring. Every room is entered through an opening 2 wide.',
           labels=labels_of(it, fy - 1, fy + 2.5, lights=False), min_long_side=LONG, refine=True)
    upper = piece(w, it['box'], up - 1, up + 4, keep=lambda x, z: x <= bx1 - 1 and math.hypot(x - cx, z - cz) <= 26.5)
    cut_walls(upper, it, up, lambda x, z: x == bx0 or z == bz0)
    render(upper, iso('front-left'), f'{out}_arcanum_upper_iso.png',
           title=f'{NAME}: the Arcanum, upper floor (the arcane library)',
           note='Bookshelf rows 3 high with aisles 2 wide, a reading hall round the railed stairwell, desks by the portal end.',
           labels=labels_of(it, up - 1, up + 4.5, drawn=upper), scale=HALL_SCALE, refine=True)
    render(piece(w, it['box'], up - 1, up + 2, keep=lambda x, z: x <= bx1 - 1 and math.hypot(x - cx, z - cz) <= 26.5), ortho('top'), f'{out}_arcanum_upper_plan.png',
           title=f'{NAME}: the Arcanum, upper floor plan',
           note='The sea lanterns set in the floor light the rooms below too.',
           labels=labels_of(it, up - 1, up + 2.5, lights=False), min_long_side=LONG, refine=True)

    # ---- the armory
    arm = find(needles, 'armory')[0]
    it = arm['interior']
    fy = arm['fy']
    ax, az, ar = arm['round']
    shell = K.perimeter(K.disc(ax, az, ar))
    hall = piece(w, it['box'], fy - 1, fy + HALL_CUT, keep=round_keep(ax, az, ar))
    cut_walls(hall, it, fy, lambda x, z: (x, z) in shell and (x - ax) + (z - az) < 0)
    lab = labels_of(it, fy - 1, fy + HALL_CUT + 0.5, drawn=hall,
                    skip=('Shooting line', 'Forge: lava cauldron behind an iron grate, blast furnaces, flue to a chimney'))
    lab.append(L('Forge (its front faces the stair house: see the smithy view)', (ax - 12, fy + 4, az + 4.5)))
    lab.append(L('West stairwell\'s stair house', (ax + 0.5, fy + 3, az + 0.5)))
    render(hall, iso('front-left'), f'{out}_armory_iso.png', title=f'{NAME}: the armory',
           note='The west crown\'s hall, cut open: the weapon hall (left of the stair house), the smithy (right), the archery '
                'range (back), the entrance court from the gateway (front).',
           labels=lab, min_long_side=2800, refine=True)
    render(piece(w, it['box'], fy - 1, fy + 2, keep=round_keep(ax, az, ar)), ortho('top'), f'{out}_armory_plan.png',
           title=f'{NAME}: the armory, plan', note='Cut over the weapon racks. The walk round the stair house is kept 2 wide or more.',
           labels=labels_of(it, fy - 1, fy + 2.5, lights=False) + [L('Gateway: three warped doors', (ax + 0.5, fy + 1, az - ar + 0.5))],
           min_long_side=2800, refine=True)
    smithy = piece(w, ((ax - ar, 0, az - 9), (ax - 5, 0, az + 8)), fy - 1, fy + HALL_CUT, keep=round_keep(ax, az, ar))
    cut_walls(smithy, it, fy, lambda x, z: (x, z) in shell and z < az)
    sl = [L(text, p) for text, p in it['labels'] if any(k in text for k in ('Forge', 'Anvils', 'metal'))]
    sl += [L(t, p) for t, p in it['light_labels'] if 'Glowstone' in t and p[0] < ax - 5 and abs(p[2] - az) <= 8][:1]
    sl.append(L('Quench cauldron', (ax - 11.5, fy + 1, az + 1.5)))
    render(smithy, iso('front-right'), f'{out}_armory_smithy.png', title=f'{NAME}: the armory\'s smithy',
           note='From the stair house: the forge (lava cauldron behind an iron grate between two lit blast furnaces, '
                'under a hood, its flue up to a chimney on the tier above), anvils, smithing table, grindstone.',
           labels=sl, min_long_side=LONG, refine=True)
    rng = piece(w, ((ax - ar, 0, az + 7), (ax + ar, 0, az + ar)), fy - 1, fy + 5, keep=round_keep(ax, az, ar))
    for (x, y, z) in list(rng.blocks):
        if (x, z) in shell and x < ax:
            del rng.blocks[(x, y, z)]
    tidy(rng)
    rl = [L(text, p) for text, p in it['labels'] if 'rchery' in text or 'arget' in text or 'hooting' in text]
    rl += [L('Fence rail between the walk and the lanes', (ax + 2.5, fy + 1, az + 8.5))]
    render(rng, iso('front-left', yaw=78, pitch=22), f'{out}_armory_range.png',
           title=f'{NAME}: down the archery range', note='From behind the shooting line: target blocks set in a hay bale backstop.',
           labels=rl, min_long_side=LONG, refine=True)

    # ---- the lounge, the chapel, the great hall
    for kind, cam, near, title, note in (
            ('lounge', iso('front-right'), lambda x, z, c=None: False, 'the armory\'s lounge and library',
             'One tier up from the armory: two fireplaces (campfires in blackstone hearths, chimneys outside the wall), '
             'armchairs and a table at each, a round reading table, bookshelves and lecterns.'),
            ('chapel', iso('back-right'), None, 'the chapel', 'In the hall under the turret ring, entered from the cherry '
             'garden: pews either side of a centre aisle 3 wide, the altar opposite the door.'),
            ('keep', iso('front-left'), None, 'the central keep\'s great hall',
             'A long table with chairs, a throne on a blackstone dais under banners, lanterns on chains as chandeliers.')):
        b = find(needles, kind)[0]
        it = b['interior']
        fy = b['fy']
        bx, bz, br = b['round']
        sh = K.perimeter(K.disc(bx, bz, br))
        if kind == 'lounge':
            def near(x, z):
                return (x, z) in sh and (x - bx) - (z - bz) > 0
        elif kind == 'chapel':
            def near(x, z):
                return (x, z) in sh and (x - bx) + (z - bz) > 0
        else:
            def near(x, z):
                return (x, z) in sh and (x - bx) + (z - bz) < 0
        rk = round_keep(bx, bz, br)
        if kind == 'lounge':                         # and the chimney breasts outside its wall
            def rk(x, z, bx=bx, bz=bz, br=br):
                dx, dz = x - bx, z - bz
                return math.hypot(dx, dz) <= br + 0.5 or (math.hypot(dx, dz) <= br + 2.5 and any(
                    abs(dx * uz - dz * ux) <= 1 and dx * ux + dz * uz > 0 for ux, uz in armory.LOUNGE_FIRES))
        p = piece(w, it['box'], fy - 1, fy + HALL_CUT, keep=rk)
        cut_walls(p, it, fy, near)
        lit = list(dict.fromkeys(t for t, _ in it['light_labels']))
        if lit:                                      # the lights, also those above the cut
            note += ' Light: ' + '; '.join(t[0].lower() + t[1:] for t in lit) + '.'
        render(p, cam, f'{out}_{kind}_iso.png', title=f'{NAME}: {title}', note=note,
               labels=labels_of(it, fy - 1, fy + HALL_CUT + 0.5, drawn=p), min_long_side=LONG, refine=True)
        render(piece(w, it['box'], fy - 1, fy + 1, keep=rk), ortho('top'), f'{out}_{kind}_plan.png',
               title=f'{NAME}: {title}, plan', labels=labels_of(it, fy - 1, fy + 1.5, lights=False),
               min_long_side=LONG, refine=True)

    export_halls(w, a, towers, needles)


def export_halls(w, a, towers, needles):
    """The armory (with its lounge) and the Arcanum as files to build from, in the city's coordinates."""
    from blockrender.export import export, Placement
    arm = find(needles, 'armory')[0]
    lng = find(needles, 'lounge')[0]
    (x0, y0, z0), (x1, _, z1) = arm['interior']['box']
    (_, _, _), (_, y1, _) = lng['interior']['box']
    y1 += 4                                           # the chimneys over the keep tier
    export(piece(w, ((x0 - 3, 0, z0 - 3), (x1 + 3, 0, z1 + 3)), y0, y1), 'out/lothras_armory_3d/lothras_armory',
           formats=('litematic', 'mcstructure', 'html'), placement=Placement(offset=(0, 0, 0)), name='lothras_armory',
           title='Lothras: the armory, smithy, archery range and lounge',
           note='The west crown hall of Lothras and the hall above it, in the city\'s world coordinates. '
                'Item frames and armour stands are entities: place them by hand.')
    arc = find(needles, 'arcanum')[0]
    (x0, y0, z0), (x1, y1, z1) = arc['interior']['box']
    export(piece(w, ((x0, 0, z0), (x1 + 2, 0, z1)), y0, y1), 'out/lothras_arcanum_3d/lothras_arcanum',
           formats=('litematic', 'mcstructure', 'html'), placement=Placement(offset=(0, 0, 0)), name='lothras_arcanum',
           title='Lothras: the Arcanum (enchanting and potions)',
           note='The Arcanum under the cherry garden of Lothras, in the city\'s world coordinates. '
                'Item frames are entities: place them by hand.')


if __name__ == '__main__':
    main()
