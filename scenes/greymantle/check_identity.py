"""Block-for-block checks: buildings from the layered tooling (style +
building spec + ward file + castlekit parts) against the original builders
(kit.py, vision.py, vision_modules.py), which stay as the references.

    python scenes/greymantle/check_identity.py --building gatehouse
    python scenes/greymantle/check_identity.py --all
    python scenes/greymantle/check_identity.py --list

Every check compares, for each named selection (a building alone, the
building in its ward context, the whole ward, ...):
  * the library World in the design frame: (x, y, z, block, properties)
  * the exported Minecraft states in world coordinates: (X, Y, Z, id, state)
    exactly as the .litematic / .nbt / viewer / .obj writers receive them
and for the selections marked `files` also the written files: the decoded
.litematic and .nbt blocks must match and the .nbt and .obj files must be
byte-identical. The world placements (design -> Minecraft) must be equal.
Chimney fires (a style option the old builders do not have) are switched
off for every comparison: IDENTITY_OVERRIDES.
Prints the counts and every difference; exits 1 if there is any.
"""
import argparse
import filecmp
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
os.environ.setdefault('GATEHOUSE_WALK_Y', '93')   # as gatehouse_export.py / module_export.py

from blockrender import World                    # noqa: E402
from blockrender.export import Model, export, read_litematic, read_structure  # noqa: E402
from castlekit import Ward                       # noqa: E402
from castlekit.style import overrides as style_overrides  # noqa: E402

WARD = 'v10_vision'                              # vision.py's plot layout (reference); the settled layout is v10_ward
SHOW = 20                                        # differences printed per comparison


def sub(w, keep):
    out = World()
    out.blocks = {p: w.blocks[p] for p in keep if p in w.blocks}
    return out


def lib_set(w):
    return {(*p, b.name, tuple(sorted(b.props.items()))) for p, b in w.blocks.items()}


def mc_set(w, pl):
    m = Model(w, pl)
    return {(*p, mid, props) for p, (mid, props) in m.states.items()}


def compare(label, a, b):
    only_a, only_b = sorted(a - b), sorted(b - a)
    print(f'{label:44s}: old {len(a)}, new {len(b)}, only old {len(only_a)}, '
          f'only new {len(only_b)}')
    for t in only_a[:SHOW]:
        print('   - old', t)
    for t in only_b[:SHOW]:
        print('   + new', t)
    return len(only_a) + len(only_b)


def compare_files(name, old, new, pl0, pl1):
    with tempfile.TemporaryDirectory() as d:
        paths = {}
        for tag, w, pl in (('old', old, pl0), ('new', new, pl1)):
            pre = os.path.join(d, tag, name)
            export(w, pre, ('litematic', 'nbt', 'obj'), placement=pl, name=name, quiet=True)
            paths[tag] = pre
        lo, ln = (read_litematic(paths[t] + '.litematic')[0] for t in ('old', 'new'))
        nbts = {t: sorted(f for f in os.listdir(os.path.dirname(paths[t]))
                          if f.endswith('.nbt')) for t in ('old', 'new')}
        so, sn = ({}, {}) if nbts['old'] != nbts['new'] else (
            [read_structure(os.path.join(os.path.dirname(paths[t]), f))[0]
             for f in nbts[t]] for t in ('old', 'new'))
        same = {'.obj': filecmp.cmp(paths['old'] + '.obj', paths['new'] + '.obj',
                                    shallow=False),
                '.nbt': nbts['old'] == nbts['new'] and all(filecmp.cmp(
                    os.path.join(os.path.dirname(paths['old']), f),
                    os.path.join(os.path.dirname(paths['new']), f), shallow=False)
                    for f in nbts['old'])}
        so, sn = list(so), list(sn)
    print(f'files, {name:37s}: litematic blocks {len(lo)} / {len(ln)} '
          f'{"equal" if lo == ln else "DIFFER"}, nbt blocks {sum(map(len, so))} / '
          f'{sum(map(len, sn))} in {len(so)} / {len(sn)} file(s) '
          f'{"equal" if so == sn else "DIFFER"}, .nbt bytes '
          f'{"identical" if same[".nbt"] else "DIFFER"}, .obj bytes '
          f'{"identical" if same[".obj"] else "DIFFER"}')
    return (lo != ln) + (so != sn) + (not same['.nbt']) + (not same['.obj'])


# ---------------------------------------------------------------- the checks
# Each returns (old placement, new placement, [(label, old World, new World, files)]).

def _gatehouse():
    import gatehouse_export as GE
    import gatehouse_guide as GG
    w0, gate0, _, _, _ = GG.build()                 # kit.foundation + kit.gatehouse + stubs
    ward = Ward(WARD)
    w1, own, _, _ = ward.build(ids=['gatehouse'], stubs=GG.STUB)
    return GE.placement(), ward.placement(), [
        ('gatehouse alone', sub(w0, gate0), sub(w1, own['gatehouse']), True),
        ('gatehouse with curtain stubs', w0, w1, True)]


def _stable():
    import gatehouse_export as GE
    import kit as K
    import vision as V
    w0 = World()                                    # vision.stable_module on its own
    V.stable_module(w0, V.PAD_G)
    K.weather(w0)
    ward = Ward(WARD)
    w1, own, _, _ = ward.build(ids=['stable'])
    w2, k2 = old_ward([('stable', lambda w, g, ctx: V.stable_module(w, g))])          # module_export.build('stable')
    w3, k3, _, _ = ward.assemble(ids=RING_IDS + ['stable'])
    return GE.placement(), ward.placement(), [
        ('stable alone (vision.stable_module)', w0, sub(w1, own['stable']), True)] + \
        ward_sels(w2, k2, w3, k3, ['stable'], 'ward: pads + ring + stable + lanes')


def _stonemason():
    import gatehouse_export as GE
    import kit as K
    import vision as V

    def workshop(w, g, ctx=None):
        return V.workshop_module(w, g, key='stone')
    w0 = World()                                    # vision.workshop_module on its own
    workshop(w0, V.PAD_G)
    K.weather(w0)
    ward = Ward(WARD)
    w1, own, _, _ = ward.build(ids=['stonemason'])
    w2, k2 = old_ward([('workshop', workshop)])     # module_export.build('stonemason')
    w3, k3, _, _ = ward.assemble(ids=RING_IDS + ['stonemason'])
    return GE.placement(), ward.placement(), [
        ('stonemason alone (vision.workshop_module)', w0, sub(w1, own['stonemason']), True)] + \
        ward_sels(w2, k2, w3, k3, ['stonemason'], 'ward: pads + ring + stonemason + lanes')


RING_IDS = ['gatehouse', 'seam_left', 'seam_right', 'seam_back',
            'corner_fl', 'corner_fr', 'corner_br', 'corner_bl']
NEW_DESIGNS = {'armory': 'open_fcl', 'lava_house': 'open_r2'}   # ward pieces vision.py does not have -> the open plot they replace
OLD_KEY = {'gatehouse': 'gate', 'stonemason': 'workshop'}                  # new id -> vision.Owner key, where they differ


def old_ward(modules=()):
    """The ward as module_export.build() makes it, generalised: vision's own
    plot_pads, build_ring (curtain, gatehouse, seam and corner towers), the
    given (key, builder(w, g, ctx)) modules (ctx: ground, info), paint_lanes
    and kit.weather, on level ground. Returns (world, {key: positions})."""
    import kit as K
    import module_export as ME
    import vision as V
    ground = ME.flat_ground()
    w = World()
    own = V.Owner(w)
    V.plot_pads(w, ground, own)
    info = {}
    V.build_ring(w, ground, own, info)
    ctx = dict(ground=ground, info=info)
    for key, fn in modules:
        info[key] = own.run(key, fn, w, V.PAD_G, ctx)
    own.run('pads', V.paint_lanes, w, ground)
    K.weather(w)
    keys = {}
    for pos, k in own.of.items():
        if pos in w.blocks:
            keys.setdefault(k, set()).add(pos)
    return w, keys


def ward_sels(w0, k0, w1, k1, names, whole):
    sels = [(f'{n} in the ward', sub(w0, k0.get(OLD_KEY.get(n, n), ())), sub(w1, k1.get(n, ())),
             False) for n in names]
    return sels + [(whole, w0, w1, True)]


def _ring():
    import gatehouse_export as GE
    w0, k0 = old_ward()
    ward = Ward(WARD)
    w1, k1, _, _ = ward.build(ids=RING_IDS, pads=True, curtain=True)
    return GE.placement(), ward.placement(), ward_sels(
        w0, k0, w1, k1, ['pads', 'curtain'] + RING_IDS, 'ward: pads + ring + lanes')


def spec_alone(name, origin, colourway=None, **over):
    """A building spec drawn on its own at `origin` (ward frame) with the
    ward's style, weathered: for buildings not placed in the ward file."""
    from castlekit import Canvas
    from castlekit.ward import Building
    ward = Ward(WARD)
    b = Building(name, ward.style, None, colourway)
    w = World()
    b.form.build(Canvas(w, origin, 0, b.roles), dict(b.m, **over), ward.style.p)
    ward.style.weather(w)
    return w


# The tall tower house's stair as the reference draws it (interior cells ix, iz):
# buildings/tall_tower_house.json 'stair', a 2 x 5 switchback along the back wall
# that turns only on flat landings (INTERIORS.md "The ward's tall tower house stair").
TALL_STAIR = dict(cycle=[(1, 6), (2, 6), (3, 6), (4, 6), (5, 6), (5, 7), (4, 7), (3, 7), (2, 7),
                         (1, 7)], start=8)
# ...and its ground floor (buildings/tall_tower_house.json 'ground_floor'): 2 thick
# over the whole interior, its top at the walking level, (lower row, upper row) blocks
# as INTERIORS.md "Floors" gives the ground floor (style roles ground_floor_base,
# ground_floor).
TALL_GROUND_FLOOR = ('stone', 'smooth_stone')
# ...and its furniture (buildings/tall_tower_house.json 'fit_out': castlekit.fitouts
# TALL_SWITCHBACK, the table's cells as they stand), its roles as block ids here.
TALL_FIT_OUT = 'tall_switchback'
TALL_FIT_OUT_BLOCKS = dict(
    cask='barrel', chest='chest', hay='hay_block', lantern='lantern', table_top='spruce_slab',
    bench='spruce_stairs', seat='dark_oak_stairs', candle='candle', rug='red_carpet',
    hearth_fire='campfire', trim_stairs='stone_brick_stairs', bed='red_bed',
    banner='red_banner', desk='dark_oak_slab', lectern='lectern', wardrobe='spruce_planks',
    wardrobe_door='spruce_trapdoor', item_frame='item_frame', crafting_table='crafting_table',
    shulker_box='purple_shulker_box', ender_chest='ender_chest', bunk='blue_bed')


def kit_tall(w, x, z, g):
    """The tall tower house's reference: kit.tower_house(TALL) as vision.build
    draws it at plot corner (x, z), plus the landing stair TALL_STAIR (treads,
    turn landings, slab openings, guard rails: parts.landing_stair on block
    ids), the ground floor TALL_GROUND_FLOOR (rows g - 2, g - 1 over the
    interior) and the furniture (the TALL_FIT_OUT table with
    TALL_FIT_OUT_BLOCKS), the additions the ward module makes
    (buildings/tall_tower_house.json 'stair', 'ground_floor', 'fit_out')."""
    import interiors as I
    import kit as K
    import vision as V
    from castlekit import parts as P
    info = K.tower_house(w, x, z, g, V.pal(V.CW['tall']), K.TALL, door='-z')
    t = I.T(x + K.TOWER_OFF[0], z + K.TOWER_OFF[1], g, 'tall')
    for ix, iz in t.interior():
        for dy, name in zip((-2, -1), TALL_GROUND_FLOOR):
            w.put(t.X(ix), g + dy, t.Z(iz), name)
    P.landing_stair(I._wc(w), [t.W(c) for c in TALL_STAIR['cycle']], TALL_STAIR['start'],
                    t.floors, [t.W(c) for c in t.interior()], storey=I.STOREY,
                    tread=I.MAT['tread'], landing=I.MAT['newel'],
                    rail_ground=I.MAT['rail_stone'], rail=I.MAT['rail_wood'])
    from castlekit import Canvas, fitouts
    P.fit_out(Canvas(w, roles=TALL_FIT_OUT_BLOCKS.__getitem__), fitouts.table(TALL_FIT_OUT)[0],
              t.W, t.floors)
    return info


def _tower_house():
    import gatehouse_export as GE
    import kit as K
    import vision as V
    x, z = V.P2W(V.plots_of('tall')[0], 0, 0)

    def tall(w, g, ctx=None):
        return kit_tall(w, x, z, g)
    w0 = World()
    tall(w0, V.PAD_G)
    K.weather(w0)
    ward = Ward(WARD)
    w1, own, _, _ = ward.build(ids=['tall'])
    sels = [('tall tower house alone (kit.tower_house + TALL_STAIR + TALL_GROUND_FLOOR + TALL_FIT_OUT)', w0, sub(w1, own['tall']), True)]
    w2, k2 = old_ward([('tall', tall)])
    w3, k3, _, _ = ward.assemble(ids=RING_IDS + ['tall'])
    sels += ward_sels(w2, k2, w3, k3, ['tall'], 'ward: pads + ring + tall + lanes')
    for door in ('-z', '-x'):                       # the short tower house, both doors
        w4 = World()
        K.tower_house(w4, 0, 0, 0, K.PALETTES['dark'], K.SHORT, door=door)
        K.weather(w4)
        sels.append((f'short tower house, door {door}', w4,
                     spec_alone('short_tower_house', (0, 0, 0), door=door), False))
    return GE.placement(), ward.placement(), sels


def _hall():
    import kit as K
    sels = []
    for door in ('+x', '-x'):
        for cw in ('light', 'dark'):
            w0 = World()
            K.great_hall(w0, 0, 0, 0, K.PALETTES[cw], door=door)
            K.weather(w0)
            sels.append((f'great hall, {cw}, door {door}', w0,
                         spec_alone('great_hall', (0, 0, 0), cw, door=door), door == '+x'))
    pl = Ward(WARD).placement()
    return pl, pl, sels


def vision_modules():
    """(key, builder) of every module the ward file now builds, in
    vision.build()'s order (the kitchen house is the _kitchen check, the
    workshop the stonemason, the enchanting tower the _enchant check)."""
    import kit as K
    import vision as V
    x, z = V.P2W(V.plots_of('tall')[0], 0, 0)
    mods = [('tall', lambda w, g, ctx: kit_tall(w, x, z, g)),
            ('kitchen', lambda w, g, ctx: V.kitchen_module(w, g)),
            ('enchant', lambda w, g, ctx: V.enchant_module(w, g)),
            ('stable', lambda w, g, ctx: V.stable_module(w, g)),
            ('fountain', lambda w, g, ctx: V.fountain_module(w, g))]
    mods += [(k, (lambda k: lambda w, g, ctx: V.open_module(w, k, g))(k)) for k in V.OPEN_KEYS
             if k not in NEW_DESIGNS.values()]
    mods.append(('workshop', lambda w, g, ctx: V.workshop_module(w, g, key='stone')))
    mods.append(('court', lambda w, g, ctx: V.court_plot(w, ctx['ground'], ctx['info'])))
    return mods


def _plots():
    import gatehouse_export as GE
    import kit as K
    import vision as V
    ward = Ward(WARD)
    sels = []
    for key, fn in [('fountain', V.fountain_module)] + \
            [(k, (lambda k: lambda w, g: V.open_module(w, k, g))(k)) for k in V.OPEN_KEYS
             if k not in NEW_DESIGNS.values()]:
        w0 = World()
        fn(w0, V.PAD_G)
        K.weather(w0)
        w1, own, _, _ = ward.build(ids=[key])
        sels.append((f'{key} alone', w0, sub(w1, own[key]), key == 'fountain'))
    return GE.placement(), ward.placement(), sels


def _ward():
    import gatehouse_export as GE
    mods = vision_modules()
    w0, k0 = old_ward(mods)
    ward = Ward(WARD)
    w1, k1, _, _ = ward.assemble(ids=[p['id'] for p in ward.data['buildings']
                                      if p['id'] not in NEW_DESIGNS])
    return GE.placement(), ward.placement(), ward_sels(
        w0, k0, w1, k1, ['pads', 'curtain'] + RING_IDS +
        ['stonemason' if k == 'workshop' else k for k, _ in mods],
        'ward: every converted piece')


def _kitchen():
    import gatehouse_export as GE
    import kit as K
    import vision as V
    ward = Ward(WARD)
    w1, own, _, _ = ward.build(ids=['kitchen'])
    sels = []
    w2 = World()                                    # as set on its plot by vision.kitchen_module
    V.kitchen_module(w2, V.PAD_G)
    K.weather(w2)
    sels.append(('kitchen alone, on its plot (vision.kitchen_module)', w2,
                 sub(w1, own['kitchen']), True))
    w3, k3 = old_ward([('kitchen', lambda w, g, ctx: V.kitchen_module(w, g))])
    w4, k4, _, _ = ward.assemble(ids=RING_IDS + ['kitchen'])
    sels += ward_sels(w3, k3, w4, k4, ['kitchen'], 'ward: pads + ring + kitchen + lanes')
    return GE.placement(), ward.placement(), sels


def _enchant():
    """The enchanting tower: against the old script's own World
    (enchant_tower_j11.build), and in the ward against vision.enchant_module."""
    import enchant_tower_j11 as EJ
    import gatehouse_export as GE
    import vision as V
    ward = Ward(WARD)
    sels = []
    # (a) the old script's whole World less what vision leaves out (terrain, the
    # 16 x 16 plinth and yard), set in the plot's frame (x + 1, y - walking level, z + 1)
    src, _ = EJ.build()
    et, gl = EJ.ET, EJ.ET.walk_y(0)
    cells = set(et.CELLS)
    old = World()
    for (x, y, z), b in src.items():
        if b.name in V.TERRAIN or z < 1:
            continue
        if (x, z) in cells or (y >= gl and et.X0 - 1 <= x <= et.X1 + 1 and z <= et.Z1 + 1):
            old.put(x + 1, y - gl, z + 1, b.name, **b.props)
    new = World()
    from castlekit import Canvas
    from castlekit.ward import Building
    b = Building('enchant_tower', ward.style, None, None)
    new.blocks = {}
    b.form.build(Canvas(new, (0, 0, 0), 0, b.roles), b.m, ward.style.p)
    scratch = World()
    for (x, y, z), blk in new.items():                 # weathered in the old script's frame
        scratch.put(x - 1, y + gl, z - 1, blk.name, **blk.props)
    ward.style.weather(scratch)
    new = World()
    for (x, y, z), blk in scratch.items():
        new.put(x + 1, y - gl, z + 1, blk.name, **blk.props)
    # the old World was weathered once in its own frame (kit.weather), so compare
    # the old script's World to the form's, both before the ward's second pass
    sels.append(('enchant tower, enchant_tower_j11.build() less plinth and yard', old, new, False))
    # (b) in the ward, against vision.enchant_module and its whole-ward order
    w0, k0 = old_ward([('enchant', lambda w, g, ctx: V.enchant_module(w, g))])
    w1, k1, _, _ = ward.assemble(ids=RING_IDS + ['enchant'])
    sels += ward_sels(w0, k0, w1, k1, ['enchant'], 'ward: pads + ring + enchant + lanes')
    return GE.placement(), ward.placement(), sels


CHECKS = {
    'gatehouse': _gatehouse,
    'stable': _stable,
    'stonemason': _stonemason,
    'kitchen_house': _kitchen,
    'ring': _ring,
    'tower_house': _tower_house,
    'hall': _hall,
    'enchant': _enchant,
    'plots': _plots,
    'ward': _ward,
}


# The old builders have no chimney fires: compare with them switched off.
IDENTITY_OVERRIDES = {'chimney': {'fire': False}}


def run(name):
    print(f'== {name}')
    with style_overrides(**IDENTITY_OVERRIDES):
        pl0, pl1, sels = CHECKS[name]()
    diff = 0 if pl0 == pl1 else 1
    if diff:
        print(f'placement DIFFERS: old {pl0}, new {pl1}')
    for label, w0, w1, files in sels:
        diff += compare(f'design frame, {label}', lib_set(w0), lib_set(w1))
        diff += compare(f'export states, {label}', mc_set(w0, pl0), mc_set(w1, pl1))
        if files:
            diff += compare_files(re.sub(r'[^a-z0-9]+', '_', label.lower()).strip('_'),
                                  w0, w1, pl0, pl1)
    print(f'{name} DIFF: {diff}')
    return diff


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--building', action='append', choices=sorted(CHECKS))
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--list', action='store_true')
    a = ap.parse_args(argv)
    if a.list:
        print('\n'.join(CHECKS))
        return 0
    names = list(CHECKS) if a.all or not a.building else a.building
    total = sum(run(n) for n in names)
    print(f'TOTAL DIFF: {total}')
    return 1 if total else 0


if __name__ == '__main__':
    sys.exit(main())
