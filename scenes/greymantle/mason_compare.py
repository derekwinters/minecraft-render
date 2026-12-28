"""The Python greymantle buildings, for the Mason comparison pictures.

Each greymantle module written in Mason has a sidecar (<stem>.mason.toml)
whose `[compare]` table names one of these functions:

    python -m blockrender.mason build scenes/greymantle/butcher/butcher.mason

then draws out/butcher_mason_compare.png: the World the function returns
(the Python building on its own plot, its walking level at y 0, like the
Mason site) on the left, the Mason building on the right, same camera.
The comparison is an optional extra: the Mason pictures need no Python.
The Python buildings themselves are not changed here.
"""
import os
import sys

from blockrender.world import World

STYLE = os.path.dirname(os.path.abspath(__file__))
WARD = 'v10_ward'            # the ward file placing the ward-built Python buildings
PLOT = 16                    # the style's plot, 16 x 16 (stated by the style)
TURN = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}   # a half turn about the plot's middle


def _path(*sub):
    """Put the style folder (castlekit, mason kits) and a module folder on sys.path."""
    for p in (STYLE, os.path.join(STYLE, *sub)):
        if p not in sys.path:
            sys.path.insert(0, p)


def _moved(pw, dy=0, low=None):
    """A copy of `pw` moved `dy` up, without the blocks below `low`."""
    w = World()
    for (x, y, z), blk in pw.items():
        if low is None or y >= low:
            w.put(x, y + dy, z, blk.name, **blk.props)
    return w


def _grassed(w, width=PLOT, depth=PLOT):
    """Grass where the plot has no ground."""
    for x in range(width):
        for z in range(depth):
            if not w.get(x, -1, z):
                w.put(x, -1, z, 'grass_block')
    return w


def _ward(bid, **m):
    """A ward-built Python building on its own plot, weathered as the ward weathers it."""
    _path()
    from castlekit import Ward
    from castlekit.canvas import Canvas
    wd = Ward(WARD)
    b = wd.building(bid)
    w = World()
    b.form.build(Canvas(w, (0, 0, 0), 0, b.roles), dict(b.m, **m), wd.style.p)
    wd.style.weather(w)
    return w


def apiary():
    _path('apiary')
    import apiary as K
    return K.build(with_bees=False)[0]


def armory():
    """The plain variant, turned round so its door is at the front."""
    _path('armory')
    import armory_export as A
    from castlekit.canvas import Canvas
    wd = A.design_ward()
    b = wd.building(A.BID, variant='plain')
    w = World()
    b.form.build(Canvas(w, (PLOT - 1, 0, PLOT - 1), 0, b.roles, axes=(-1, 0, 0, -1)), b.m, wd.style.p)
    wd.style.weather(w)
    return _grassed(w)


def bank_small():
    _path('bank')
    import bank_small_kit as K
    return _moved(K.build()[0], -K.GROUND)


def butcher():
    """With its shop front, hoist and walled back yard; above the pad."""
    _path('butcher')
    import butcher_kit as K
    return _moved(K.build()[0], -K.GROUND, K.GROUND - 1)


def cottage():
    """The approved exterior: design 1 in the spruce finish, on grass."""
    _path('farmhouse_ranch')
    import cottage_palettes as CP
    w = World()
    for x in range(PLOT):
        for z in range(PLOT):
            w.put(x, -1, z, 'grass_block')
    CP.builder('base')(w)
    return w


def kitchen_house():
    return _grassed(_ward('kitchen'))


def lava_house():
    """In its own frame (turn 0, the door at the front)."""
    return _grassed(_ward('lava_house', turn=0))


def logging_hut():
    """With its decor and weathering, turned round so its door is at the front."""
    _path('logging-hut')
    import logging_hut_site
    w, _, _, _ = logging_hut_site.build()
    out = World()
    for (x, y, z), blk in w.items():
        props = {k: TURN.get(v, v) if k in ('facing', 'wall') else v for k, v in blk.props.items()}
        out.put(PLOT - 1 - x, y, PLOT - 1 - z, blk.name, **props)
    return out


def nether_portal():
    _path('nether-portal')
    import nether_portal_kit as K
    return K.build(context=False)[0]


def stable():
    """The corner variant on its 16 x 32 module, without its horses and armour stands."""
    w = _grassed(_ward('stable'), 16, 32)
    for (x, y, z) in [p for p, blk in w.items() if blk.name in ('horse', 'armor_stand')]:
        w.remove(x, y, z)                             # entities: not in a comparison of blocks
    return w


def stonemason():
    return _ward('stonemason')


def tall_tower_house():
    return _ward('tall')


def tavern():
    _path('tavern')
    import tavern_kit as K
    return _moved(K.build()[0], -K.GROUND)


def keep():
    _path('ward-keep')
    import keep_concept as K
    return K.build(context=False)[0]


def watch_tower():
    _path('watch-tower')
    import watch_tower as K
    return K.build(context=False)[0]


def apothecary():
    _path('apothecary')
    import apothecary_kit as K
    return _moved(K.build()[0], -K.GROUND)


def enchant_tower():
    """The Python tower's own blocks on its plot (as enchant_tower_spec.py builds it), on grass."""
    _path()
    from castlekit import Ward
    wd = Ward(WARD)
    w, own, _, _ = wd.build(ids=['enchant'])
    ox, oz = wd.module_box('enchant')[0], wd.module_box('enchant')[2]
    out = World()
    for x in range(PLOT):
        for z in range(PLOT):
            out.put(x, -1, z, 'grass_block')
    for x, y, z in own['enchant']:
        blk = w.get(x, y, z)
        if blk and y - wd.g >= -1:
            out.put(x - ox, y - wd.g, z - oz, blk.name, **blk.props)
    return out


LIGHTHOUSE_SHIFT = (8, 15)   # COUNT: the Python's (x, z) to the Mason site's: TX, TZ to x 8, z 8
LIGHTHOUSE_SITE = (32, 16)   # COUNT: the site's 2 x 1 chunks, as lighthouse.mason's `site`


def lighthouse():
    """The Python lighthouse's clifftop cut to the Mason site, its walking level (TOP) y 0."""
    _path('lighthouse')
    import lighthouse_kit as K
    sx, sz = LIGHTHOUSE_SHIFT
    out = World()
    for (x, y, z), blk in K.build()[0].items():
        mx, my, mz = x + sx, y - K.TOP, z + sz
        if 0 <= mx < LIGHTHOUSE_SITE[0] and 0 <= mz < LIGHTHOUSE_SITE[1] and my >= -1:
            out.put(mx, my, mz, blk.name, **blk.props)
    return out


def windmill(sails=True):
    """The Python windmill on its plot, its walking level (GROUND) y 0; without
    `sails`, its sails, hub and windshaft left out (the body Mason writes)."""
    _path('windmill')
    import windmill_kit as K
    out = World()
    for (x, y, z), blk in K.build()[0].items():
        if y - K.GROUND < -1:
            continue
        if not sails and z < K.CAP[2] and y >= K.COURSE:   # the sail plane, in front of the cap
            continue
        out.put(x, y - K.GROUND, z, blk.name, **blk.props)
    return out


CURTAIN_VARIANT = 'buttressed'   # FILE (buildings/curtain.json): the field face Mason writes (ward 1 now builds
                                 # 'railed', its rail, posts, slits and walk at g + 7 not Mason words yet)
CORNER_IDS = ('corner_fl', 'corner_fr', 'corner_br', 'corner_bl')
PLAIN = {i: None for i in CORNER_IDS + ('gatehouse',)}   # FILE: the corner towers and the gatehouse as
                                 # their specs are written (merlons, roof), the ones the Mason files write;
                                 # ward 1 places their railed variants
CURTAIN_LEFT_OUT = ('gatehouse',)   # a module of its own (gatehouse.mason)
CURTAIN_SITE = (96, 96)      # COUNT: curtain.mason's site, 6 x 6 chunks


def curtain():
    """Ward 1's curtain ring with its corner and seam towers, in its "buttressed"
    field face, the gatehouse left out; the ward's frame is curtain.mason's, its ground g y 0."""
    _path()
    from castlekit import Ward
    from check_identity import RING_IDS
    wd = Ward(WARD)
    w, _, _, _ = wd.build(ids=[i for i in RING_IDS if i not in CURTAIN_LEFT_OUT], curtain=True,
                          variants=dict(PLAIN, curtain=CURTAIN_VARIANT))
    return _grassed(_moved(w, -wd.g, wd.g - 1), *CURTAIN_SITE)


GATEHOUSE_STUB = 6           # FILE (gatehouse_spec.py STUB): curtain either side
GATEHOUSE_SHIFT = (40, 8)    # COUNT: the ward's x and z less these is gatehouse.mason's site (body x 58 -> 18)
GATEHOUSE_SITE = (48, 32)    # COUNT: gatehouse.mason's site, 3 x 2 chunks


def gatehouse():
    """The twin-tower gatehouse with its curtain stubs (as gatehouse_spec.py builds
    it), moved onto gatehouse.mason's site, its walking level y 0."""
    _path()
    from castlekit import Ward
    wd = Ward(WARD)
    w, _, _, _ = wd.build(ids=['gatehouse'], stubs=GATEHOUSE_STUB,
                          variants={'gatehouse': None, 'curtain': CURTAIN_VARIANT})
    out, (sx, sz) = World(), GATEHOUSE_SHIFT
    for (x, y, z), blk in w.items():
        if y - wd.g >= -1:
            out.put(x - sx, y - wd.g, z - sz, blk.name, **blk.props)
    return _grassed(out, *GATEHOUSE_SITE)


MINI_GATE_SHIFT = (16, 8)    # COUNT: the kit's local x and z plus these is mini_gate.mason's site
MINI_GATE_SITE = (32, 32)    # COUNT: mini_gate.mason's site, 2 x 2 chunks
MINI_GATE_CURTAIN = 'buttressed_wallrail'   # FILE (buildings/curtain.json): the wall mini_gate.mason
                             # writes (the stone wall rail, walk at g + 6); ward 1 now builds 'railed'


def mini_gate():
    """Form A (the stretch of ward 1's east curtain with its seam tower converted),
    in the kit's local frame moved onto mini_gate.mason's site; the walls, not the wards' ground."""
    _path('mini-gate')
    import copy
    import mini_gate_kit as K
    wd = K.ward()
    wd.data = copy.deepcopy(wd.data)
    wd.data['curtain']['variant'] = MINI_GATE_CURTAIN
    w, _, _ = K.stretch(wd, K.TOWER_SEAM)
    K.convert_seam_tower(w, wd)
    out, (sx, sz) = World(), MINI_GATE_SHIFT
    for (x, y, z), blk in K.local_placement(wd, K.TOWER_SEAM).apply(w).items():
        if y >= 0:
            out.put(x + sx, y, z + sz, blk.name, **blk.props)
    return _grassed(out, *MINI_GATE_SITE)


def _cut(pw, shift, site, low=-1):
    """`pw` moved by `shift` (dx, dy, dz) onto a site `site` (width, depth),
    without what falls off the site or below `low`."""
    (dx, dy, dz), (sw, sd) = shift, site
    out = World()
    for (x, y, z), blk in pw.items():
        mx, my, mz = x + dx, y + dy, z + dz
        if 0 <= mx < sw and 0 <= mz < sd and my >= low:
            out.put(mx, my, mz, blk.name, **blk.props)
    return out


STONE_ARCH_SHIFT = (-80, -63, 5)   # FILE (stone_arch_bridge.mason): world x 90 -> 10, waterline y 63 -> 0, z 0 -> 5
STONE_ARCH_SITE = (112, 16)        # COUNT: stone_arch_bridge.mason's site, 7 x 1 chunks
RIVERBED = -4                      # FILE (both bridges' .mason): a river 3 deep, its bed at y -4


def stone_arch_bridge():
    """The chosen stone arch bridge (as arch_bridge.py builds it: the
    long span, castle-wall body on 20-block bays, 5 wide, the drawn arch), with its banks
    and its river down to the bed, moved onto stone_arch_bridge.mason's site."""
    _path('bridges', 'stone-arch')
    import arch_kit as K
    w, _ = K.build(K.long(body='wall', bay=K.WALL_BODY_BAY_20), arch20=K.ARCH_20_DRAWN, grid=True,
                   west_x=K.WALL_BODY_WEST_X_20, body='wall', parapet_out=K.PARAPET_OUT_FLUSH,
                   bay=K.WALL_BODY_BAY_20)
    return _grassed(_cut(w, STONE_ARCH_SHIFT, STONE_ARCH_SITE, low=RIVERBED), *STONE_ARCH_SITE)


TIMBER_SHIFT = (5, 0, 5)           # FILE (timber_bridge.mason): deck x 0 -> 5, z 0 -> 5; y as the Python's
TIMBER_SITE = (64, 16)             # COUNT: timber_bridge.mason's site, 4 x 1 chunks
TIMBER_CLEAR = 39                  # FILE (timber_bridge.py LONG_CLEAR; importing it renders): the long span
TIMBER_PIERS = 2                   # FILE (timber_bridge.py LONG_PIERS)


def timber_bridge():
    """The timber covered bridge's long span (timber_bridge.py: LONG_CLEAR, LONG_PIERS)
    with its banks and its river down to the bed, moved onto timber_bridge.mason's site."""
    _path('bridges', 'timber')
    import bridge_kit as K
    w = World()
    K.build(w, 0, TIMBER_CLEAR, piers=TIMBER_PIERS)
    return _grassed(_cut(w, TIMBER_SHIFT, TIMBER_SITE, low=RIVERBED), *TIMBER_SITE)


FOOD_FARM_SITE = (48, 16)          # COUNT: food_farm.mason's site, 3 x 1 chunks


def food_farm():
    """The food farm (food_farm.py, plan D) without its context (curtain and towers),
    its ground layer y -1 like the Mason site's."""
    _path()
    import food_farm as F
    w, info = F.build()
    return _grassed(_cut(F.farm_only(w, info['ctx']), (0, -1, 0), FOOD_FARM_SITE), *FOOD_FARM_SITE)


ANIMAL_PENS_SITE = (16, 48)        # COUNT: animal_pens.mason's site, 1 x 3 chunks


def animal_pens():
    """Option A of the animal pens (as animal_pen_scene.py builds it from the ward),
    its own blocks without the animals, in the module's local frame, walking level y 0."""
    _path()
    from castlekit import Ward
    import animal_pen_export as AE
    wd = Ward(AE.WARD)
    w, mine, _, _, _ = AE.build(wd)
    x0, _, z0, _ = wd.module_box(AE.BID)
    return _grassed(_cut(AE.sub(w, mine), (-x0, -wd.g, -z0), ANIMAL_PENS_SITE), *ANIMAL_PENS_SITE)


def barracks():
    """The barracks (barracks_kit.py) on its two plots, the lane's walking level at y 0."""
    _path('barracks')
    import barracks_kit as K
    return _moved(K.build()[0], -K.GROUND, K.GROUND - 1)


def bank_large():
    """The large bank (bank_large_kit.py) on its two plots, the walking level at y 0."""
    _path('bank')
    import bank_large_kit as K
    return _moved(K.build()[0], -K.GROUND, K.GROUND - 1)


PATH_SHIFT = (20, 0, 20)           # FILE (path.mason): the showcase moved 20 along and 20 back
PATH_SITE = (128, 64)              # COUNT: path.mason's site, 8 x 4 chunks


def path():
    """The path showcase (path.py, finished stage) with its gate stub and bridge, its
    terrain down to the ground layer, moved onto path.mason's site."""
    _path('path')
    import path as P
    return _grassed(_cut(P.build('finished')[0], PATH_SHIFT, PATH_SITE), *PATH_SITE)


def gate_court():
    """The gate court's fountain variant (court_gate.py, as ward 1 builds it on its plot,
    with the ward's pad: its grass, gravel lane and dirt route), in the plot's frame,
    the walking level at y 0."""
    _path()
    from castlekit import Ward
    wd = Ward(WARD)
    w, _, _, _ = wd.build(ids=['court'], pads=True)
    x0, _, z0, _ = wd.module_box('court')
    return _cut(w, (-x0, -wd.g, -z0), (PLOT, PLOT))


CLIFF_DOCK_SHIFT = (6, -70, 16)    # FILE (cliff_dock.mason): x + 6 (CLIFF_X0 -6), y - 70 (TOP 70), z + 16 (WATER_REACH 16)
CLIFF_DOCK_SITE = (64, 32)         # COUNT: cliff_dock.mason's site, 4 x 2 chunks


def cliff_dock():
    """The cliff dock (dock.py, with its boats, hoist, trees and weathering), its
    cliff, water and seabed whole, moved onto cliff_dock.mason's site: the clifftop
    at y 0, the seabed at y -11."""
    _path('cliff-dock')
    import dock as D
    return _cut(D.build()[0], CLIFF_DOCK_SHIFT, CLIFF_DOCK_SITE, low=D.SEABED - D.TOP)
