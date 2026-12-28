"""One v10 ward module as 3D files in the user's world coordinates: Litematica
schematic, vanilla structure .nbt, interactive HTML viewer and OBJ.

    python scenes/greymantle/module_export.py MODULE [OUT_DIR]
    python scenes/greymantle/module_export.py --list
    python scenes/greymantle/module_export.py --check-vision

MODULE is a key of MODULES below (stable, stonemason, ...). The stable and
the stonemason are built from the layered tooling (style greymantle,
buildings/<spec>.json and wards/v10_ward.json, the settled layout: each on
its plots there and turned as placed there; the stonemason moved to the
front-east corner plot (3, 0) in Dec 2026); pass --old
for vision.py's own builder on vision.py's plots, the reference. The
others are built with vision.py's own module builder on
its own plot(s), in a fresh World on level ground at the walking level
(USER: "y93 is my current ground level"), together with vision.py's plot
pads (one grass layer at g-1, gravel lanes in the borders) and the ring
(curtain, towers), exactly in vision.build()'s order. Then

  <name>.*               the module's blocks + its plot pad layer, less any
                         column the ring stands in
  <name>_with_curtain.*  (modules next to the ring) the same plus the
                         curtain and towers along it, for context
  README.md              (modules from the settled ward) paste corner,
                         plots, chunks and orientation

World mapping from gatehouse_world.py through gatehouse_export.placement():
design (x, y, z) -> world (x + 2616, y + 84, z - 248) with the gate facing
north. --check-vision rebuilds vision.py's whole ward and checks that every
block vision attributes to a module is the same here.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
os.environ.setdefault('GATEHOUSE_WALK_Y', '93')   # USER: "y93 is my current ground level"

import gatehouse_export as GE                    # noqa: E402  (the shared Placement)
import gatehouse_world as GW                     # noqa: E402
import kit as K                                  # noqa: E402
import vision as V                               # noqa: E402
from blockrender import World                    # noqa: E402
from blockrender.export import export            # noqa: E402

FORMATS = ('litematic', 'nbt', 'html', 'obj')
AUTHOR = 'modular-castle'
CONTEXT_REACH = 6           # ESTIMATE (view only): ring blocks this far round the module
                            # go into the _with_curtain file

# name -> vision.py module key, builder (w, g) -> info, title, variant note, ring context
MODULES = {
    'stable': dict(
        key='stable', build=V.stable_module, ward_id='stable', ward='v10_ward',
        title='Stable range (3 stalls) + open paddock',
        what="the layered tooling's stable / stable_paddock form (vision_modules.stable_paddock "
             "block for block in its own frame)",
        old_what='vision.py stable_module (vision_modules.stable_paddock), vision.py plots',
        context=True),       # the curtain closes the paddock's open side
                             # (--old: vision.py's own builder on vision.py's plots (3, 0) + (3, 1))
    'stonemason': dict(
        key='workshop', build=lambda w, g: V.workshop_module(w, g, key='stone'),
        title='Stonemason over the stone vault',
        what="the layered tooling's workshop / vault_workshop form (vision.py workshop_module "
             "with workshop_vault_kit variant 'stone', vision_modules.workshop12('stone'), "
             "block for block)",
        old_what="vision.py workshop_module with workshop_vault_kit variant 'stone' "
                 "(vision_modules.workshop12('stone')), vision.py's plot (1, 1)",
        context=True,        # the front-east corner plot (3, 0): curtain on two sides, NE corner tower
        ward_id='stonemason', ward='v10_ward'),   # built from the layered tooling (buildings/
                                 # stonemason.json + wards/v10_ward.json); --old draws it with vision.py
    'enchant': dict(
        key='enchant', build=V.enchant_module, ward_id='enchant',
        title='Enchanting bell tower (J, 11 x 11)',
        what="the layered tooling's tower / enchanting_bell_tower form (identical to "
             "enchant_tower_j11 as vision.py places it), plot (1, 3)",
        context=True),       # the back curtain and a seam tower stand close by
}
RING_KEYS = ('curtain', 'gate')
RING_PREFIX = ('corner_', 'seam_')


def is_ring(k):
    return k in RING_KEYS or k.startswith(RING_PREFIX)


def flat_ground():
    g = V.PAD_G
    return {(x, z): g for x in range(V.SITE[0], V.SITE[1] + 1)
            for z in range(V.SITE[2], V.SITE[3] + 1)}


class WardOwner:
    """The ward's ownership map in vision.Owner's terms (`of`: position -> key)."""
    RENAME = {'gatehouse': 'gate', 'stonemason': 'workshop'}      # ward id -> vision.py key

    def __init__(self, own):
        self.of = {p: self.RENAME.get(k, k) for k, ps in own.items() for p in ps}


def build_ward(name):
    """As build(), from the layered tooling: castlekit's Ward (style greymantle,
    buildings/<ward_id>.json, wards/<ward>.json, default v10_vision: vision.py's plot layout) lays
    out the pads, the ring, the module and the lanes. Returns (w, own, info, spec); spec is
    the MODULES entry plus 'ward' (the Ward), 'box' (the module box) and 'plot_list'."""
    from castlekit import Ward
    spec = MODULES[name]
    ward = Ward(spec.get('ward', 'v10_vision'))   # v10_vision: matches the reference builder
    ids = [p['id'] for p in ward.data['buildings'] if ward.kind_of(p['id']) != 'plot']
    w, own, infos, _ = ward.assemble(ids=ids + [spec['ward_id']])
    spec = dict(spec, ward=ward, box=ward.module_box(spec['ward_id']),
                plot_list=[tuple(q) for q in ward.placements[spec['ward_id']]['plots']])
    return w, WardOwner(own), {spec['key']: infos[spec['ward_id']]}, spec


def build(name, build_fn=None, old=False):
    """Fresh World with the plot pads, the ring and module `name`, in
    vision.build()'s order, on level ground. Returns (w, own, info, spec).
    Modules with a ward_id build from the layered tooling unless build_fn or
    old is given."""
    spec = MODULES[name]
    if spec.get('ward_id') and build_fn is None and not old:
        return build_ward(name)
    spec = dict(spec, what=spec.get('old_what', spec['what']), box=V.module_box(spec['key']),
                plot_list=list(V.plots_of(spec['key'])))
    key = spec['key']
    ground = flat_ground()
    w = World()
    own = V.Owner(w)
    info = {}
    V.plot_pads(w, ground, own)
    V.build_ring(w, ground, own, info)
    info[key] = own.run(key, build_fn or spec['build'], w, V.PAD_G)
    own.run('pads', V.paint_lanes, w, ground)
    K.weather(w)
    return w, own, info, spec


def select(w, own, key, box=None):
    """(module positions, context ring positions). Module = every block its
    builder placed + the plot pad's top layer (g-1: grass, gravel lanes) in
    the module's plots where no ring piece stands. The pad's plinth layer
    under it (S.plinth puts one cobblestone row at g-2 even on level ground)
    is left out: on the level ground of the site it would only swap dirt for cobble.
    Context = ring pieces (not the gatehouse) within CONTEXT_REACH.
    box: the module box (build()'s spec['box']); default vision.py's."""
    x0, x1, z0, z1 = box or V.module_box(key)
    ring = {p for p, k in own.of.items() if is_ring(k) and p in w.blocks}
    ring_cols = {(x, z) for x, _, z in ring}
    g = V.PAD_G
    mine = {p for p, k in own.of.items() if p in w.blocks and (
        k == key or (k == 'pads' and p[1] == g - 1 and x0 <= p[0] <= x1 and
                     z0 <= p[2] <= z1 and (p[0], p[2]) not in ring_cols))}
    r = CONTEXT_REACH
    ctx = {p for p in ring if own.of[p] != 'gate' and
           x0 - r <= p[0] <= x1 + r and z0 - r <= p[2] <= z1 + r}
    return mine, ctx


def sub(w, pos):
    out = World()
    out.blocks = {p: w.blocks[p] for p in pos}
    return out


def plots_and_chunks(key, spec=None):
    """[(plot, chunk, world box)] of the module's plots (spec from build(): its ward's
    plots; default vision.py's)."""
    rows = []
    ward = (spec or {}).get('ward')
    for p in (spec['plot_list'] if spec else V.plots_of(key)):
        bx0, bx1, bz0, bz1 = ward.plot_box(*p) if ward else V.plot_box(*p)
        (X0, Z0), (X1, Z1) = GW.xz(bx0, bz0), GW.xz(bx1, bz1)
        rows.append((p, (X0 // 16, Z0 // 16), (min(X0, X1), max(X0, X1), min(Z0, Z1), max(Z0, Z1))))
    return rows


def main(name, out, old=False):
    w, own, info, spec = build(name, old=old)
    key = spec['key']
    pl = GE.placement()
    mine, ctx = select(w, own, key, spec['box'])
    for (x, y, z) in mine | ctx:                      # the two maps must agree everywhere
        X, Y, Z = pl.pos(x, y, z)
        assert (X, Z) == GW.xz(x, z) and Y == GW.Y(y), (x, y, z)
    plots = plots_and_chunks(key, spec)
    where = '; '.join(f'plot {p} = chunk {c} (X {b[0]}..{b[1]}, Z {b[2]}..{b[3]})'
                      for p, c, b in plots)
    turn = orientation(spec)
    note = (f'Modular castle v10 ward: {spec["title"]}, {spec["what"]}'
            + (f', wards/{spec["ward"].name}.json' if spec.get('ward') else '')
            + f'. {where}.' + (f' {turn}.' if turn else '') +
            f' Walking level Y {GW.WALK_Y}, plot pad top Y {GW.WALK_Y - 1}, gate facing '
            f'{GW.GATE_FACING}.')
    res = {'info': info[key], 'plots': plots, 'world': w, 'mine': mine, 'ctx': ctx}
    res['alone'] = export(sub(w, mine), os.path.join(out, name), FORMATS, placement=pl,
                          name=name, author=AUTHOR, title=spec['title'], note=note)
    if spec['context'] and ctx:
        res['with'] = export(sub(w, mine | ctx), os.path.join(out, name + '_with_curtain'),
                             FORMATS, placement=pl, name=name + '_with_curtain',
                             author=AUTHOR, title=spec['title'] + ' with the curtain',
                             note=note + ' Curtain and towers alongside for context.')
    if spec.get('ward'):
        with open(os.path.join(out, 'README.md'), 'w') as f:
            f.write(readme(name, spec, res, plots, turn))
    print(where)
    if turn:
        print(turn)
    return res


COMPASS = {'+x': 'east', '-x': 'west', '+z': 'south', '-z': 'north'}


def orientation(spec):
    """One sentence on how a ward-built module is turned / mirrored on its
    plots (wards/<ward>.json "turn" / "mirror"), or '' if it is set as drawn."""
    ward = spec.get('ward')
    if not ward:
        return ''
    bid = spec['ward_id']
    pl = ward.placements[bid]
    k, m = pl.get('turn', 0) % 4, bool(pl.get('mirror'))
    if not k and not m:
        return ''
    c = ward.module_canvas(None, bid)
    wp = ward.placement()
    sides = ', '.join(f'own {d} -> {COMPASS[wp.dir(c.dir(d))]}' for d in ('-z', '+z', '-x', '+x'))
    turns = {1: 'a quarter turn clockwise', 2: 'a half turn',
             3: 'a quarter turn anticlockwise'}
    how = ' and '.join(x for x in ((f'turned {turns[k]} seen from above') if k else '',
                                   'mirrored in its own x' if m else '') if x)
    return f'Set on its plots {how} from its own frame (wards/{ward.name}.json): {sides}'


def readme(name, spec, res, plots, turn):
    """README.md for a module built from the settled ward: where to paste it."""
    m = res['alone']['model']
    mw = res.get('with', {}).get('model')
    pl = next(b for b in spec['ward'].raw['buildings'] if b['id'] == spec['ward_id'])
    rows = '\n'.join(f'| {p} | {c[0]}, {c[1]} | X {b[0]}..{b[1]}, Z {b[2]}..{b[3]} |'
                     for p, c, b in plots)
    notes = '\n'.join(f'- {pl[k]}' for k in ('_plots', '_orientation') if pl.get(k))
    ctx = (f'| With the curtain (`{name}_with_curtain.*`) | **X {mw.min[0]}, Y {mw.min[1]}, '
           f'Z {mw.min[2]}** | X {mw.min[0]}..{mw.max[0]}, Y {mw.min[1]}..{mw.max[1]}, '
           f'Z {mw.min[2]}..{mw.max[2]} | {len(mw.states):,} |\n' if mw else '')
    return f'''# {spec["title"]} as 3D files

Built from {spec["what"]}, placed by `wards/{spec["ward"].name}.json` (building `{spec["ward_id"]}`),
in your world's coordinates: walking level Y {GW.WALK_Y}, plot pad top Y {GW.WALK_Y - 1}, gate facing
{GW.GATE_FACING}. Minecraft directions: +X east, -Z north, +Z south.

| Plot | Chunk | World box |
|---|---|---|
{rows}

{turn + '.' if turn else 'Set on its plots as drawn (not turned).'}

| File set | Paste corner (minimum X, Y, Z) | World box | Blocks |
|---|---|---|---|
| Alone (`{name}.*`) | **X {m.min[0]}, Y {m.min[1]}, Z {m.min[2]}** | X {m.min[0]}..{m.max[0]}, Y {m.min[1]}..{m.max[1]}, Z {m.min[2]}..{m.max[2]} | {len(m.states):,} |
{ctx}
Files: `{name}_viewer.html` (3D viewer with a layer slider, open in any browser), `{name}.litematic`
(Litematica: origin = the paste corner, rotation none, mirror none), `{name}.nbt` (structure block,
load with the block placed outside the box), `{name}.obj` and `{name}_placement.txt` (the numbers
above, written by the exporter, with any entity such as horses or armour stands to place by hand).

## Placement notes (from the ward file)

{notes}
'''


def check_vision():
    """Every block vision.build() attributes to a module (stable; the
    workshop plot with the 'ore' variant vision draws) equals ours."""
    vw, _, _, vown = V.build()
    fails = 0
    for name, key, fn in (('stable', 'stable', None),
                          ('stonemason', 'workshop', lambda w, g: V.workshop_module(w, g))):
        w, own, _, _ = build(name, fn, old=True)
        a = {p: vw.blocks[p] for p, k in vown.of.items() if k == key and p in vw.blocks}
        b = {p: w.blocks[p] for p, k in own.of.items() if k == key and p in w.blocks}
        diff = [p for p in set(a) | set(b) if (a.get(p) and a[p].name, a.get(p) and a[p].props)
                != (b.get(p) and b[p].name, b.get(p) and b[p].props)]
        print(f'{key}: vision {len(a)} blocks, here {len(b)}, differing {len(diff)} '
              f'{sorted(diff)[:6]}')
        fails += bool(diff)
    return fails


if __name__ == '__main__':
    args = sys.argv[1:]
    if not args or args[0] == '--list':
        print('\n'.join(f'{k}: {v["title"]}' for k, v in MODULES.items()))
    elif args[0] == '--check-vision':
        sys.exit(check_vision())
    else:
        old = '--old' in args
        args = [a for a in args if a != '--old']
        main(args[0], args[1] if len(args) > 1 else f'out/{args[0]}_3d', old=old)
