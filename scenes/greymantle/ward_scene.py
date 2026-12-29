"""Greymantle modules on their ward 1 plots: the settled layout (wards/v10_ward.json)
built by the layered tooling. The whole-ward views are Järngård's (the city built in this
style): scenes/jarngard/ward1_scene.py, which reuses the label helpers here.

    python -m blockrender scenes/greymantle/ward_scene.py

    out/ward_kitchen_iso.png   the kitchen house on its plot (no scene of its own)
    out/ward_tall_iso.png      the tall tower house on its plot (no scene of its own)
    out/ward_court_iso.png     the gate court with the fountain (no scene of its own)
    out/ward_farmhouse_iso.png the farmhouse cottage on its ward plot
    out/stable_context.png     the stable in its row along the front curtain, with the curtain,
                               the NW corner tower and the gatehouse
    out/armory_plain_context.png, out/armory_textured_context.png
                               the armory on its last planned plot (3, 0) beside the east
                               curtain (not placed in ward 1: the stonemason holds that plot)
    out/armory_3d/armory_with_curtain.*, out/armory_textured_3d/armory_textured_with_curtain.*
                               the armory with the curtain and towers alongside, as 3D files
    out/lava_house_context.png the lava house on its plot beside the stonemason and the curtain
    out/lava_house_3d/lava_house_with_curtain.*
                               the lava house with the curtain and towers alongside, as 3D files
    out/animal_pen_top.png     the animal pens' top plan, with the curtain and the corner tower beside them
    out/stonemason_3d/stonemason_with_curtain.*
                               the stonemason with the curtain and the NE corner tower alongside
    out/ward_ring_iso.png      the curtain (with the ward file's field-face variant), the corner
                               and seam towers and the gatehouse

The kitchen house, the farmhouse cottage, the stable, the food farm, the lava house, the stonemason, the animal pens and the armory are Mason files the
ward stamps on their plots (placement key "mason"). Every number comes from the data files;
the constants here only say what to show.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import World, render, iso, ortho, Style   # noqa: E402
from blockrender import L as WL                        # noqa: E402  labels on a view drawn as built (not mirrored)
from blockrender.export import export                  # noqa: E402
from castlekit import Ward                             # noqa: E402
from castlekit import handed as H                      # noqa: E402
from castlekit.handed import L                         # noqa: E402  label points mirrored

OUT = 'out'
WARD = 'v10_ward'
LABEL_SIZE = 26             # ESTIMATE (view only): label font px
CLOSE_SCALE = 30            # ESTIMATE (view only): px per block, single-plot close-ups
RING_SCALE = 16             # ESTIMATE (view only): px per block, ring view
CONTEXT_SCALE = 24          # ESTIMATE (view only): px per block, the stable's context view
CONTEXT_YAW = 35            # ESTIMATE (view only): turn toward the front face
ARMORY_SCALE = 30           # ESTIMATE (view only): px per block, the armory's context views
# The armory is not placed in ward 1 (USER, Dec 2026: the stonemason took the front-east corner
# plot (3, 0) it was planned for); its context views show it there, turned to face the court,
# in a copy of the ward with the stonemason left out: a design frame, not a placement.
ARMORY_SPOT = {"id": "armory", "plots": [[3, 0]], "standalone": True, "turn": 2}
ARMORY_REACH = 6            # ESTIMATE (view only): ring blocks this far round the plot, in the views and files
ARMORY_FILES = (('plain', 'armory/armory.mason.yaml'), ('textured', 'armory/armory_textured.variant.toml'))
LAVA_REACH = 6              # ESTIMATE (view only): ring blocks this far round the lava house's plot, in its 3D files
LAVA_SCALE = 30             # ESTIMATE (view only): px per block, the lava house's context view
PENS_REACH = 6              # ESTIMATE (view only): ring blocks this far round the animal pens, in their top plan
PENS_SCALE = 40             # ESTIMATE (view only): px per block, the animal pens' top plan
STONEMASON_REACH = 6        # ESTIMATE (view only): ring blocks this far round the stonemason's plot, in its 3D files
LAVA_YAW = 70               # ESTIMATE (view only): the context view from the west, the stonemason in front
LAVA_NEIGHBOUR = 'stonemason'   # ward file: the plot across the lane in front of the lava house, (3, 0)
CLOSE_UPS = (               # (placement id, file stem, title): plot buildings with no scene of their own
    ('kitchen', 'ward_kitchen', 'Kitchen house'),
    ('tall', 'ward_tall', 'Tall tower house'),
    ('court', 'ward_court', 'Gate court with the fountain'),
    ('farmhouse', 'ward_farmhouse', 'Farmhouse cottage'),
)


def centre(box, y):
    x0, x1, z0, z1 = box
    return ((x0 + x1 + 1) / 2, y, (z0 + z1 + 1) / 2)


def top(own, bid):
    return max(p[1] for p in own[bid]) + 1


def plots(wd, bid):
    return ' + '.join(str(tuple(q)) for q in wd.placements[bid]['plots'])


def main():
    os.makedirs(OUT, exist_ok=True)
    wd = Ward(WARD)
    st = Style(label_size=LABEL_SIZE, label_gap=12)
    rose = H.rose(wd.rose())        # every view is drawn world-true: see castlekit/handed.py
    rx0, rx1, rz0, rz1 = wd.ring

    # -------------------------------------------------- plot close-ups
    for bid, stem, name in CLOSE_UPS:
        cw, cown, cinfos, cblds = wd.build(ids=[bid], pads=True)
        x0, x1, z0, z1 = wd.module_box(bid)
        b = cblds[bid]
        swap = {'left': 'right', 'right': 'left'}       # the view is the mirror of the form's
        if b.kind == 'mason':                           # a Mason file: its pictures label its parts
            mid = centre(_box(cown[bid]), wd.g + 0.6 * (top(cown, bid) - wd.g))   # up the middle of the building
            labs = [L(b.data['title'], mid, 'right')]
            what = f'Mason {os.path.basename(b.path)}'
        else:
            labs = [L(b.roles.text(t), pt, swap.get(side, side)) for t, pt, side in cinfos[bid]['accents']]
            what = f'form {b.form_name}'
        render(H.world(cw), iso('front-right'), f'{OUT}/{stem}_iso.png', labels=labs,
               clip=H.clip({'x': (x0, x1), 'z': (z0, z1)}),
               title=f'{name}: plot {plots(wd, bid)}, {what}',
               note=f'{wd.summary()}; {len(cown[bid])} blocks', scale=CLOSE_SCALE, style=st, compass=rose)

    # -------------------------------------------------- the ring
    ring_ids = [p['id'] for p in wd.data['buildings'] if wd.kind_of(p['id']) != 'plot']
    rw, rown, rinfos, rblds = wd.build(ids=ring_ids, curtain=True)
    ring = [
        L('Gatehouse: twin towers, passage 4 wide', rinfos['gatehouse']['at'], 'left'),
        L('NW corner tower (8 x 8)', centre(_box(rown['corner_fl']), wd.g + rinfos['corner_fl']['top'] + 1), 'right'),
        L('NE corner tower', centre(_box(rown['corner_fr']), wd.g + rinfos['corner_fr']['top'] + 1), 'left'),
        L('Seam tower on the west curtain', centre(_box(rown['seam_left']), wd.g + rinfos['seam_left']['top'] + 1), 'right'),
        L('Seam tower on the south (back) curtain', centre(_box(rown['seam_back']), wd.g + rinfos['seam_back']['top'] + 1), 'right'),
        L('Seam tower on the east curtain', centre(_box(rown['seam_right']), wd.g + rinfos['seam_right']['top'] + 1), 'left'),
        L(f'Curtain: 4 thick, walk at g + {wd.ring_p().wall_walk}, centred on the plot seams',
          (rx0 + 1.5, wd.g + wd.ring_p().wall_walk, (rz0 + rz1) / 2 - 12), 'right'),
    ]
    feet = sorted(p for p in rown['curtain'] if p[2] == rz0 - 2 and rw.blocks[p].name.endswith('_stairs'))
    if feet:                                        # the field face: a buttress under a lantern post
        bx, by, bz = feet[len(feet) // 2]
        ring += [L('Field face: deepslate buttresses under the lantern posts, diorite band, a slit in every bay',
                   (bx + 0.5, by + 1.5, bz + 1), 'left'),
                 L('Parapet on two tiers of polished diorite corbels, deepslate rail and lantern posts',
                   (bx + 3.5, wd.g + wd.ring_p().wall_walk - 0.5, rz0 - 1), 'left')]
    render(H.world(rw), iso('front-right'), f'{OUT}/ward_ring_iso.png', labels=ring,
           title='Ward 1: the curtain, corner and seam towers and the gatehouse',
           note=f'{wd.summary()}; {len(rw.blocks)} blocks', scale=RING_SCALE, style=st, compass=rose)

    # -------------------------------------------------- the stable in its row along the front curtain
    cw, cown, cinfos, _ = wd.build(ids=ring_ids + ['stable'], pads=True, curtain=True)
    sx0, sx1, sz0, sz1 = wd.module_box('stable')
    reach = 6                                       # ESTIMATE (view only): ring blocks this far round the row
    near = {p: b for p, b in cw.blocks.items()
            if sx0 - reach <= p[0] <= sx1 + reach and sz0 - reach <= p[2] <= sz1 + reach}
    cw.blocks = near
    ridge = [p for p in cown['stable'] if p[1] >= top(cown, 'stable') - 2]   # the range's roof, not the trees
    ridge = [p for p in ridge if cw.blocks.get(p) and 'leaves' not in cw.blocks[p].name] or list(cown['stable'])
    ctx = [L('Stable range in the NW corner (plots (0, 0) + (1, 0))', centre(_box(ridge), top(cown, 'stable') - 2), 'left'),
           L('NW corner tower', centre(_box(cown['corner_fl']), top(cown, 'corner_fl')), 'left'),
           L('Front (north) curtain', ((sx0 + sx1) / 2, top(cown, 'curtain') - 2, sz0 - 2), 'right')]
    render(H.world(cw), iso('back-left', yaw=CONTEXT_YAW), f'{OUT}/stable_context.png', labels=ctx,
           title='Stable range (3 stalls) + open paddock: in its row along the front curtain (from the south-east)',
           note=f'{wd.summary()}; plots {plots(wd, "stable")}', scale=CONTEXT_SCALE, style=st, compass=rose)

    # -------------------------------------------------- the lava house beside the stonemason and the curtain
    lava_house(wd, ring_ids, st, OUT)

    # -------------------------------------------------- the animal pens' top plan, with the curtain
    animal_pens_top(wd, ring_ids, OUT)

    # -------------------------------------------------- the stonemason with the curtain, as 3D files
    stonemason_with_curtain(wd, ring_ids, OUT)

    # -------------------------------------------------- the armory on its last planned spot
    for variant, path in ARMORY_FILES:
        aw, cw, cown = armory_ward(path, ring_ids)
        ax0, ax1, az0, az1 = aw.module_box('armory')
        reach = ARMORY_REACH
        export_with_curtain(aw, cw, cown, ring_ids, variant, path, OUT)
        cw.blocks = {p: b for p, b in cw.blocks.items()
                     if ax0 - reach <= p[0] <= ax1 + reach and az0 - reach <= p[2] <= az1 + reach}
        g = aw.g
        ctx = [L('Armory and smithy (plot (3, 0), last planned spot: not placed)',
                 centre(_box(cown['armory']), top(cown, 'armory')), 'right'),
               L('Curtain wall, east run', (aw.ring[1] - 1.5, g + 3.5, az0 + 10.5), 'left'),
               L('NE corner tower', (aw.ring[1] - 3.5, g + 9.5, aw.ring[2] + 3.5), 'left')]
        render(H.world(cw), iso('back-right', yaw=CONTEXT_YAW), f'{OUT}/armory_{variant}_context.png', labels=ctx,
               title=f'Armory and smithy, {variant} walls: beside the curtain wall',
               note=f'{aw.summary()}; plot (3, 0), last planned spot (not placed in ward 1 for now)',
               scale=ARMORY_SCALE, style=st, compass=rose)


def plot_text(wd, bid):
    """'plot 3, 1 = chunk 168, -13' from the ward file."""
    i, j = wd.placements[bid]['plots'][0]
    x0, _, z0, _ = wd.module_box(bid)
    X, Z = wd.xz(x0, z0)
    return f'plot {i}, {j} = chunk {X // 16}, {Z // 16}'


def lava_house(wd, ring_ids, st, out_dir=OUT):
    """The lava house (a Mason file the ward stamps on plot (3, 1)): out/lava_house_context.png,
    beside the stonemason across the lane and the curtain, drawn as built; and
    out/lava_house_3d/lava_house_with_curtain.*: the house and its plot's pad layer (less any
    column the curtain stands in) plus the curtain and towers within LAVA_REACH, in the ward's
    world coordinates."""
    bid, nb = 'lava_house', LAVA_NEIGHBOUR
    w, own, _, _ = wd.build(ids=ring_ids + [nb, bid], pads=True, curtain=True)
    g = wd.g
    x0, x1, z0, z1 = wd.module_box(bid)
    ring = set(own.get('curtain', ()))
    for k in ring_ids:
        ring |= own.get(k, set())
    cols = {(x, z) for x, _, z in ring}
    pads = own.get('pads', ())
    mine = set(own[bid]) | {p for p in pads if p[1] == g - 1 and x0 <= p[0] <= x1 and z0 <= p[2] <= z1
                            and (p[0], p[2]) not in cols}
    r = LAVA_REACH
    near = {p for p in ring if x0 - r <= p[0] <= x1 + r and z0 - r <= p[2] <= z1 + r
            and p not in own.get('gatehouse', ())}
    part = World()
    part.blocks = {p: w.blocks[p] for p in mine | near if p in w.blocks}
    title = 'Lava house (castle lava supply) with the curtain'
    out = os.path.join(out_dir, 'lava_house_3d')
    os.makedirs(out, exist_ok=True)
    export(part, os.path.join(out, 'lava_house_with_curtain'), ('litematic', 'nbt', 'html'),
           placement=wd.placement(), name='lava_house_with_curtain', title=title,
           note=f'{title}: lava_house/lava_house.mason.yaml on {plot_text(wd, bid)}, {wd.summary()}; '
                f'the curtain and towers within {r} blocks alongside for context.', quiet=True)
    # the context view: both plots, their lanes, the curtain near them
    tx0, tx1, tz0, tz1 = wd.module_box(nb)
    cx0, cz0 = min(tx0, x0), min(tz0, z0)
    lanes = {p for p in pads if p[1] == g - 1 and cx0 <= p[0] <= x0 + 15 and cz0 - 1 <= p[2] <= z0 + 15}
    wall = {p for p in ring if cx0 - 2 <= p[0] <= x0 + 21 and cz0 - 8 <= p[2] <= z0 + 22}
    view = World()
    view.blocks = {p: w.blocks[p] for p in {p for p in own[nb] if p[1] >= g - 1} | set(own[bid]) | lanes | wall
                   if p in w.blocks}
    ntop = max(p[1] for p in own[nb] if tx0 + 2 <= p[0] <= tx1 - 2 and tz0 + 2 <= p[2] <= tz1 - 2)
    ridge = max(p[1] for p in own[bid] if x0 + 6 <= p[0] <= x0 + 9 and z0 + 6 <= p[2] <= z0 + 9) + 1
    labs = [WL(f'Lava house ({plot_text(wd, bid)})', (x0 + 7.5, ridge, z0 + 7.5), 'left'),
            WL(f'Stonemason ({plot_text(wd, nb)})', (tx0 + 8, ntop - 1.0, tz0 + 8), 'right'),
            WL('Curtain wall, right-hand run', (x0 + 16.5, g + 7.0, z0 - 1.0), 'left'),
            WL('Lane between the stonemason and the lava house', (x0 - 0.5, g, z0 - 0.5), 'right')]
    render(view, iso('back-left', yaw=LAVA_YAW), f'{out_dir}/lava_house_context.png', labels=labs,
           title='Lava house: beside the stonemason and the curtain wall',
           note=f'{wd.summary()}; {plot_text(wd, bid)}, {len(mine)} blocks with the pad layer',
           scale=LAVA_SCALE, style=st, compass=wd.rose())


def animal_pens_top(wd, ring_ids, out_dir=OUT):
    """out/animal_pen_top.png: the animal pens (a Mason file the ward stamps on plots (0, 1) to
    (0, 3)) from above with the plots' pad layer and the curtain and towers within PENS_REACH,
    world X and Z on the rulers."""
    bid = 'animal_farm'
    w, own, _, _ = wd.build(ids=ring_ids + [bid], pads=True, curtain=True)
    g = wd.g
    x0, x1, z0, z1 = wd.module_box(bid)
    ring = set(own.get('curtain', ()))
    for k in ring_ids:
        ring |= own.get(k, set())
    cols = {(x, z) for x, _, z in ring}
    mine = set(own[bid]) | {p for p in own.get('pads', ()) if p[1] == g - 1 and x0 <= p[0] <= x1
                            and z0 <= p[2] <= z1 and (p[0], p[2]) not in cols}
    r = PENS_REACH
    near = {p for p in ring if x0 - r <= p[0] <= x1 + r and z0 - r <= p[2] <= z1 + r
            and p not in own.get('gatehouse', ())}
    view = World()
    view.blocks = {p: w.blocks[p] for p in mine | near if p in w.blocks}
    P = lambda lx, y, lz: (x0 + lx, g + y, z0 + lz)                            # noqa: E731
    labs = [WL('Chicken pen: 9 x 7, the coop, 12 chickens', P(8, 1, 9), 'left'),
            WL('Sheep pen: 9 x 11, 29 sheep', P(8, 1, 19), 'left'),
            WL('Cow pen: 9 x 19, one trough, 32 cows', P(8, 1, 35), 'left'),
            WL('Airlock vestibules: 2 x 1, one per pen', P(5, 1, 14), 'right'),
            WL('Keeper spur: 1 wide', P(2.5, 0, 30), 'right'),
            WL('Entry lane: 2 wide, beside the service spot', P(9, 1, 3.5), 'right'),
            WL('Border: gravel, kept clear', P(14.5, 0, 10), 'left'),
            WL("Corner tower: its notch left empty", P(3, 0, 45), 'right')]
    st = Style(label_size=LABEL_SIZE, label_gap=14, glow=0.25)
    X0, Z0 = wd.xz(x0, z0)
    render(view, ortho('top'), f'{out_dir}/animal_pen_top.png', labels=labs,
           title='Animal pens (chickens, sheep, cows): top plan, with the curtain and the corner tower',
           note=f'{wd.summary()}; plots (0, 1) to (0, 3), chunks {X0 // 16}, {Z0 // 16}..{Z0 // 16 + 2}; '
                f'the animals are stand-ins, not in the 3D files',
           scale=PENS_SCALE, ruler=True, ruler_hmap=lambda v: wd.xz(v, z0)[0], ruler_vmap=lambda v: wd.xz(x0, v)[1],
           ruler_htitle='world X', ruler_vtitle='world Z', ruler_every=2, style=st, compass=wd.rose())


def stonemason_with_curtain(wd, ring_ids, out_dir=OUT):
    """out/stonemason_3d/stonemason_with_curtain.*: the stonemason (a Mason file the ward
    stamps on plot (3, 0)) and its plot's pad layer (less any column the curtain stands in)
    plus the curtain and towers within STONEMASON_REACH, in the ward's world coordinates."""
    bid = 'stonemason'
    w, own, _, _ = wd.build(ids=ring_ids + [bid], pads=True, curtain=True)
    g = wd.g
    x0, x1, z0, z1 = wd.module_box(bid)
    ring = set(own.get('curtain', ()))
    for k in ring_ids:
        ring |= own.get(k, set())
    cols = {(x, z) for x, _, z in ring}
    mine = set(own[bid]) | {p for p in own.get('pads', ()) if p[1] == g - 1 and x0 <= p[0] <= x1
                            and z0 <= p[2] <= z1 and (p[0], p[2]) not in cols}
    r = STONEMASON_REACH
    near = {p for p in ring if x0 - r <= p[0] <= x1 + r and z0 - r <= p[2] <= z1 + r
            and p not in own.get('gatehouse', ())}
    part = World()
    part.blocks = {p: w.blocks[p] for p in mine | near if p in w.blocks}
    title = 'Stonemason over the stone vault with the curtain'
    out = os.path.join(out_dir, 'stonemason_3d')
    os.makedirs(out, exist_ok=True)
    return export(part, os.path.join(out, 'stonemason_with_curtain'), ('litematic', 'nbt', 'html'),
                  placement=wd.placement(), name='stonemason_with_curtain', title=title,
                  note=f'{title}: stonemason/stonemason.mason.yaml on {plot_text(wd, bid)}, {wd.summary()}; '
                       f'the curtain and towers within {r} blocks alongside for context.', quiet=True)


def armory_ward(path, ring_ids=None):
    """(ward, world, own): a copy of the ward with the Mason armory at `path` (relative to
    this folder) stamped on ARMORY_SPOT, whatever holds that plot left out, built with the
    ring, the pads and the curtain."""
    aw = Ward(WARD)
    spot = {tuple(q) for q in ARMORY_SPOT['plots']}
    keep = [b for b in aw.data['buildings'] if not ({tuple(q) for q in b.get('plots', ())} & spot)]
    aw.data = dict(aw.data, buildings=keep + [dict(ARMORY_SPOT, mason=path)])
    aw.placements = {b['id']: b for b in aw.data['buildings']}
    if ring_ids is None:
        ring_ids = [p['id'] for p in aw.data['buildings'] if aw.kind_of(p['id']) != 'plot']
    w, own, _, _ = aw.build(ids=ring_ids + ['armory'], pads=True, curtain=True)
    return aw, w, own


def export_with_curtain(wd, w, own, ring_ids, variant, path, out_dir=OUT):
    """out/<stem>_3d/<stem>_with_curtain.*: the armory and its plot's pad layer (less any
    column the curtain stands in) plus the curtain and towers within ARMORY_REACH, in the
    ward's world coordinates, for pasting with the wall alongside."""
    stem = 'armory' if variant == 'plain' else f'armory_{variant}'
    x0, x1, z0, z1 = wd.module_box('armory')
    ring = set(own.get('curtain', ()))
    for k in ring_ids:
        ring |= own.get(k, set())
    cols = {(x, z) for x, _, z in ring}
    g = wd.g
    mine = set(own['armory']) | {p for p in own.get('pads', ()) if p[1] == g - 1 and x0 <= p[0] <= x1
                                 and z0 <= p[2] <= z1 and (p[0], p[2]) not in cols}
    r = ARMORY_REACH
    ctx = {p for p in ring if x0 - r <= p[0] <= x1 + r and z0 - r <= p[2] <= z1 + r
           and p not in own.get('gatehouse', ())}
    part = World()
    part.blocks = {p: w.blocks[p] for p in mine | ctx if p in w.blocks}
    title = f'Armory and smithy ({variant} walls) with the curtain'
    out = os.path.join(out_dir, f'{stem}_3d')
    os.makedirs(out, exist_ok=True)
    return export(part, os.path.join(out, f'{stem}_with_curtain'), ('litematic', 'nbt', 'html'),
           placement=wd.placement(), name=f'{stem}_with_curtain', title=title,
           note=f'{title}: {path} on plot (3, 0), its last planned spot (not placed in ward 1), '
                f'{wd.summary()}; the curtain and towers within {r} blocks alongside for context.',
           quiet=True)


def _box(pts):
    xs = [p[0] for p in pts]
    zs = [p[2] for p in pts]
    return min(xs), max(xs), min(zs), max(zs)


if __name__ == '__main__':
    main()
