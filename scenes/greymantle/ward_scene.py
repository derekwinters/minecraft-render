"""Ward 1 as a whole: the settled layout (wards/v10_ward.json) built by the layered
tooling, with every plot module in place. This is the greymantle style's whole-style render.

    python -m blockrender scenes/greymantle/ward_scene.py

    out/ward_iso_gate.png      the whole ward from outside the gate (north-west)
    out/ward_iso_back.png      the whole ward from the back (south-east): food farm, farmhouse
    out/ward_plan.png          top view, north (gate) at the bottom, east on the left
    out/ward_kitchen_iso.png   the kitchen house on its plot (no scene of its own)
    out/ward_tall_iso.png      the tall tower house on its plot (no scene of its own)
    out/ward_court_iso.png     the gate court with the fountain (no scene of its own)
    out/ward_farmhouse_iso.png the farmhouse cottage on its ward plot
    out/ward_ring_iso.png      the curtain, the corner and seam towers and the gatehouse

The food farm placement in the ward file is still a staked placeholder (its spec is not
built), so this scene drops the placeholder and sets food_farm.py's own build on its three
plots (food farm frame x, y, z -> ward x + 40, y + 8, z + 72, from both frames' world
mappings). Every number comes from the data files; the constants here only say what to show.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import render, iso, ortho, L, Style   # noqa: E402
from blockrender.export import Placement               # noqa: E402
from castlekit import Ward                             # noqa: E402
import food_farm as F                                  # noqa: E402

OUT = 'out'
WARD = 'v10_ward'
LABEL_SIZE = 26             # ESTIMATE (view only): label font px
ISO_SCALE = 14              # ESTIMATE (view only): px per block, whole-ward iso views
PLAN_SCALE = 18             # ESTIMATE (view only): px per block, plan
CLOSE_SCALE = 30            # ESTIMATE (view only): px per block, single-plot close-ups
RING_SCALE = 16             # ESTIMATE (view only): px per block, ring view
CLOSE_UPS = (               # (placement id, file stem, title): plot buildings with no scene of their own
    ('kitchen', 'ward_kitchen', 'Kitchen house'),
    ('tall', 'ward_tall', 'Tall tower house'),
    ('court', 'ward_court', 'Gate court with the fountain'),
    ('farmhouse', 'ward_farmhouse', 'Farmhouse cottage'),
)


def set_food_farm(wd, w, own):
    """Replace the food farm placeholder with food_farm.py's build (farm blocks only)."""
    for p in own.get('food_farm', ()):
        w.blocks.pop(p, None)
    fw, info = F.build()
    pl = wd.placement()                                  # ward design -> world
    X0, Y0, Z0 = pl.pos(0, 0, 0)
    dx, dy, dz = F.PASTE[0] - X0, F.PASTE[1] - Y0, F.PASTE[2] - Z0   # farm frame -> ward design
    placed = set()
    for (x, y, z), b in F.farm_only(fw, info['ctx']).blocks.items():
        q = (x + dx, y + dy, z + dz)
        w.blocks[q] = b
        placed.add(q)
    own['food_farm'] = placed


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
    w, own, infos, blds = wd.build(pads=True, curtain=True)
    set_food_farm(wd, w, own)
    st = Style(label_size=LABEL_SIZE, label_gap=12)
    rose = wd.rose()
    g = wd.g
    rx0, rx1, rz0, rz1 = wd.ring
    note = f'{wd.summary()}; {len(w.blocks)} blocks'

    def title(bid):
        if bid == 'food_farm':                           # the spec's title still says placeholder
            return 'Food farm (16 crops)'
        if bid == 'court':
            return 'Gate court + fountain'
        return blds[bid].data.get('title', bid) if bid in blds else bid

    def at(bid):
        """Label point from the gate side: the form's own label anchor (front face)."""
        return infos[bid]['at']

    def mid(bid, up=0.5):
        """Label point from any side: middle of the footprint, `up` of the way up the building."""
        return centre(_box(own[bid]), g + up * (top(own, bid) - g))

    # -------------------------------------------------- whole ward from the gate side
    fx0, fx1, fz0, fz1 = infos['court']['fountain']                     # court frame -> ward
    fountain_pt = wd.module_point('court', (fx0 + fx1 + 1) / 2, 1.0, (fz0 + fz1 + 1) / 2)
    kx0, kx1, kz0, kz1 = _box(own['kitchen'])
    kitchen_roof = (kx0 + 1.5, (g + top(own, 'kitchen')) / 2, (kz0 + kz1 + 1) / 2)  # its door side hides behind the tower
    gate = [
        L(f'Stable range + paddock, plots {plots(wd, "stable")}', at('stable'), 'left'),
        L(f'Animal pens, plots {plots(wd, "animal_farm")}', at('animal_farm'), 'left'),
        L(f'Enchanting bell tower, plot {plots(wd, "enchant")}', at('enchant'), 'left'),
        L(f'Kitchen house, plot {plots(wd, "kitchen")}', kitchen_roof, 'left'),
        L('Gatehouse (twin towers)', infos['gatehouse']['at'], 'right'),
        L(f'Stonemason over the golem vault, plot {plots(wd, "stonemason")}', at('stonemason'), 'right'),
        L(f'Tall tower house, plot {plots(wd, "tall")}', at('tall'), 'right'),
        L(f'Armory and smithy, plot {plots(wd, "armory")}', at('armory'), 'right'),
        L(f'Gate court + fountain (behind the gatehouse), plot {plots(wd, "court")}', fountain_pt, 'right'),
        L(f'Lava house, plot {plots(wd, "lava_house")}', at('lava_house'), 'right'),
        L(f'Farmhouse cottage, plot {plots(wd, "farmhouse")}', at('farmhouse'), 'right'),
    ]
    under = {'y': (g - 2, None)}       # the storage cellars and vaults under the plots are not shown
    note += '; cellars and vaults under the plots not shown'
    render(w, iso('front-left'), f'{OUT}/ward_iso_gate.png', labels=gate, clip=under,
           title='Ward 1: the whole ward from outside the gate', note=note,
           scale=ISO_SCALE, style=st, compass=rose)

    # -------------------------------------------------- whole ward from the back
    # From the south-east the west side of the ward is on the right of the picture and the
    # gate side on the left, so the labels go to the side their building is on.
    back = [
        L('Gatehouse', mid('gatehouse'), 'left'),
        L('Stonemason', mid('stonemason', 0.9), 'left'),
        L('Tall tower house', mid('tall'), 'left'),
        L('Armory and smithy', mid('armory'), 'left'),
        L('Lava house: heat-vent stack on the curtain side', mid('lava_house', 0.6), 'left'),
        L('Farmhouse cottage (storage cellar under the plot)', mid('farmhouse', 0.7), 'left'),
        L('Enchanting bell tower', mid('enchant'), 'right'),
        L('Animal pens: chickens, sheep, cows', mid('animal_farm'), 'right'),
        L('Kitchen house and yard', mid('kitchen'), 'right'),
        L(f'Food farm (16 crops), plots {plots(wd, "food_farm")}', mid('food_farm'), 'right'),
    ]
    render(w, iso('back-right'), f'{OUT}/ward_iso_back.png', labels=back, clip=under,
           title='Ward 1: the whole ward from the back (south-east)', note=note,
           scale=ISO_SCALE, style=st, compass=rose)

    # -------------------------------------------------- plan in Derek's orientation
    # North (gate) at the bottom, east on the left, as ward_plan_top.py: the library's top
    # view draws +x to the right with -z at the bottom, so x is mirrored for this view only.
    m = lambda q: (-q[0], q[1], q[2])                   # noqa: E731
    plan_ids_r = ('stable', 'animal_farm', 'enchant', 'kitchen')
    plan_ids_l = ('court', 'armory', 'stonemason', 'lava_house', 'tall', 'farmhouse', 'food_farm')
    plan = ([L(f'{title(b)} {plots(wd, b)}', m(centre(wd.module_box(b), g)), 'right') for b in plan_ids_r]
            + [L(f'{title(b)} {plots(wd, b)}', m(centre(wd.module_box(b), g)), 'left') for b in plan_ids_l])
    flip = {'+x': '-x', '-x': '+x'}
    render(Placement(mirror_x=True).apply(w), ortho('top'), f'{OUT}/ward_plan.png', labels=plan,
           title='Ward 1: top view (north / gate at the bottom, east on the left)', note=note,
           scale=PLAN_SCALE, style=st, compass={flip.get(k, k): v for k, v in rose.items()})

    # -------------------------------------------------- plot close-ups
    for bid, stem, name in CLOSE_UPS:
        cw, cown, cinfos, cblds = wd.build(ids=[bid], pads=True)
        x0, x1, z0, z1 = wd.module_box(bid)
        b = cblds[bid]
        labs = [L(b.roles.text(t), pt, side) for t, pt, side in cinfos[bid]['accents']]
        render(cw, iso('front-left'), f'{OUT}/{stem}_iso.png', labels=labs,
               clip={'x': (x0, x1), 'z': (z0, z1)},
               title=f'{name}: plot {plots(wd, bid)}, form {b.form_name}',
               note=f'{wd.summary()}; {len(cown[bid])} blocks', scale=CLOSE_SCALE, style=st, compass=rose)

    # -------------------------------------------------- the ring
    ring_ids = [p['id'] for p in wd.data['buildings'] if wd.kind_of(p['id']) != 'plot']
    rw, rown, rinfos, rblds = wd.build(ids=ring_ids, curtain=True)
    ring = [
        L('Gatehouse: twin towers, passage 4 wide', rinfos['gatehouse']['at'], 'right'),
        L('Corner tower (8 x 8), front-left', centre(_box(rown['corner_fl']), top(rown, 'corner_fl')), 'left'),
        L('Corner tower, front-right', centre(_box(rown['corner_fr']), top(rown, 'corner_fr')), 'right'),
        L('Seam tower on the left curtain', centre(_box(rown['seam_left']), top(rown, 'seam_left')), 'left'),
        L('Seam tower on the back curtain', centre(_box(rown['seam_back']), top(rown, 'seam_back')), 'left'),
        L('Seam tower on the right curtain', centre(_box(rown['seam_right']), top(rown, 'seam_right')), 'right'),
        L('Curtain: 4 thick, walk at g + 6, centred on the plot seams',
          (rx0 + 1.0, top(rown, 'curtain'), (rz0 + rz1) / 2 - 12), 'left'),
    ]
    render(rw, iso('front-left'), f'{OUT}/ward_ring_iso.png', labels=ring,
           title='Ward 1: the curtain, corner and seam towers and the gatehouse',
           note=f'{wd.summary()}; {len(rw.blocks)} blocks', scale=RING_SCALE, style=st, compass=rose)


def _box(pts):
    xs = [p[0] for p in pts]
    zs = [p[2] for p in pts]
    return min(xs), max(xs), min(zs), max(zs)


if __name__ == '__main__':
    main()
