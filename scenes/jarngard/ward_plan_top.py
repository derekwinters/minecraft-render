"""Järngård ward 1: a flat top-down map of the whole ward (built in the greymantle style).

The ward is read the same way ward_map.py reads it (wards/v10_ward.json, the settled
layout, plus any default branch overlays), so this map matches
ward-layout/ward_map.md. Tower and gatehouse footprints come from the building forms
through ward_map.Geo (castlekit).

View: flat top-down plan in the plan orientation used for these plans, as the farm plans: NORTH (the gate /
street side) at the BOTTOM, EAST on the LEFT (a true top view turned 180 degrees, not
mirrored). A block at world (X, Z) goes on library x = X_HI - X, z = Z - Z_LO: x runs west,
the world's frame mirrored, so the map is drawn with a mirrored camera (blockrender.mirrored).

Drawn: the curtain ring (4 thick, centred on the plot seam: ward_map.py ASSUMPTION),
the corner and seam towers and the gatehouse in grey stone; every plot module's usable
area as a flat coloured pad (one colour per building, gravel for free plots, light stone
for the gate court with its fountain basin, grass for the animal pen); the 2-block lanes as path;
the food farm with plan D's crop layout (food_farm_plan_d.py).

As built (USER, Jan 2027; ward 1 is full): the Nether portal hall stands on 165,-11, the
back-west corner plot the ward file still gives to the animal pens (165,-13..-11); the
animal pens (chickens and cows) are on 165,-13..-12; the tavern is built on 167,-13, the
plot the ward file still has free (open_cr1). The map shows the ward as built without
changing the ward file (AS_BUILT_*, applied by as_built_rows). The ward file, and with it
ward1_scene.py, ward_gate_front.py and the ward tests, still has the 1 x 3 pen and the
free plot (the animal pens module is drawn for a 1 x 3 column only).

Sources: ward file and branches (USER decisions recorded there), tower footprints from
the building forms (CODE), heights below are drawing choices (ESTIMATE).
"""
import importlib.util
import json
import os
import sys

from blockrender import World, render, ortho, mirrored, L, Style

HERE = os.path.dirname(os.path.abspath(__file__))
GREY = os.path.join(os.path.dirname(HERE), 'greymantle')   # the greymantle style: kits and data
sys.path.insert(0, GREY)
sys.path.insert(0, HERE)
import ward_map as WM  # noqa: E402

# ---------------------------------------------------------------- drawing constants
CURTAIN_H = 2             # drawn height of the curtain, context only (ESTIMATE)
TOWER_H = 3               # drawn height of towers and the gatehouse (ESTIMATE)
MARGIN = 2                # blocks of empty ground drawn around the ward extent (chosen)
PLAN_SCALE = 26           # px per block (layout only)
RULER_PX = 20             # ruler font size (layout only)
FOUNTAIN_POOL = 4         # side of the water square drawn in the fountain pad (ESTIMATE; old fountain plot)

PAD = {                   # pad block per building spec (chosen colours)
    'armory': 'polished_blackstone_bricks',
    'fountain': 'calcite',
    'gate_court': 'polished_diorite',
    'stable': 'spruce_planks',
    'stonemason': 'tuff_bricks',
    'kitchen_house': 'bricks',
    'tall_tower_house': 'dark_oak_planks',
    'open_plot': 'gravel',
    'animal_farm': 'grass_block',
    'food_farm': 'farmland',
    'lava_house': 'polished_deepslate',
    'enchant_tower': 'amethyst_block',
    'farmhouse_cottage': 'pale_oak_planks',
    'nether_portal': 'obsidian',
    'tavern': 'red_terracotta',
}
NAME = {
    'armory': 'Armory', 'fountain': 'Courtyard fountain', 'gate_court': 'Gate court',
    'stable': 'Stable', 'stonemason': 'Stonemason', 'kitchen_house': 'Kitchen',
    'tall_tower_house': 'Tall tower house', 'open_plot': 'Free plot',
    'animal_farm': 'Animal pen', 'food_farm': 'Food farm',
    'lava_house': 'Lava house', 'enchant_tower': 'Enchanting tower', 'enchant': 'Enchanting tower',
    'farmhouse_cottage': 'Farmhouse',
    'nether_portal': 'Nether portal hall',
    'tavern': 'Tavern',
}
# As built (USER, Jan 2027: "In ward 1, the farm takes 168,-11 to 166,-11. The nether portal hall
# is 165 -11"; "the animal pens are correct for chicken and cows"; "ward 1 is full. the tavern is
# 167, -13"): map-level overrides of the ward file. AS_BUILT_PLOTS: building id -> (new plots
# (i, j), note): the animal pens keep their two front plots, 165,-13..-12. AS_BUILT_SPEC:
# building id -> (new id, spec, Mason file): the tavern (greymantle module tavern/) on the free
# plot open_cr1, (2, 1) = 167,-13. AS_BUILT_ADD: (id, spec, plots, Mason file): the Nether portal
# hall (greymantle module nether-portal/) on plot (0, 3) = 165,-11.
AS_BUILT_PLOTS = {'animal_farm': ([(0, 1), (0, 2)], 'chickens and cows')}
AS_BUILT_SPEC = {'open_cr1': ('tavern', 'tavern', 'tavern/tavern.mason.yaml')}
AS_BUILT_ADD = [('portal_hall', 'nether_portal', [(0, 3)], 'nether-portal/nether_portal.mason.yaml')]

TOWER_NAME = {'corner_fl': 'NW corner tower', 'corner_fr': 'NE corner tower',
              'corner_br': 'SE corner tower', 'corner_bl': 'SW corner tower',
              'seam_left': 'West seam tower', 'seam_right': 'East seam tower',
              'seam_back': 'South (back) seam tower'}


def load_plan_d():
    spec = importlib.util.spec_from_file_location('food_farm_plan_d', os.path.join(GREY, 'food_farm_plan_d.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def court_fountain():
    """The fountain basin (x0, x1, z0, z1) in the gate court's frame, from its
    Mason file (gate_court.mason.yaml)."""
    from blockrender.mason import compile_file
    b = compile_file(os.path.join(GREY, 'gate_court.mason.yaml'))
    f = next(t for t in b.yard_things if hasattr(t, 'water'))
    return f.x, f.x + f.wide - 1, f.z, f.z + f.deep - 1


def chunk_text(wb):
    """World box -> 'chunk 165,-11..-13' / 'chunks 166-168,-11' (the user's way of writing them)."""
    cx0, cx1, cz0, cz1 = wb[0] // 16, wb[1] // 16, wb[2] // 16, wb[3] // 16
    xs = str(cx0) if cx0 == cx1 else f'{cx0}-{cx1}'
    zs = str(cz0) if cz0 == cz1 else f'{cz1}..{cz0}'
    return ('chunk ' if cx0 == cx1 else 'chunks ') + f'{xs},{zs}'


def as_built_rows(rows, geo):
    """The ward file's address rows with the as-built overrides (AS_BUILT_PLOTS, AS_BUILT_SPEC,
    AS_BUILT_ADD):
    same (id, kind, world box, entry) shape; an overridden entry is a copy with its new
    `plots` and a `note`."""
    def wbox(plots):
        bx = [geo.plot_box(*q) for q in plots]
        return geo.wbox((min(x[0] for x in bx), max(x[1] for x in bx),
                         min(x[2] for x in bx), max(x[3] for x in bx)))
    out = []
    for bid, kind, wb, b in rows:
        if bid in AS_BUILT_PLOTS:
            plots, note = AS_BUILT_PLOTS[bid]
            b = dict(b, plots=[list(q) for q in plots], note=note)
            wb = wbox(plots)
        if bid in AS_BUILT_SPEC:
            bid, kind, mason = AS_BUILT_SPEC[bid]
            b = dict(b, id=bid, spec=kind, mason=mason)
        out.append((bid, kind, wb, b))
    for bid, spec, plots, mason in AS_BUILT_ADD:
        out.append((bid, spec, wbox(plots), {'id': bid, 'spec': spec, 'plots': [list(q) for q in plots],
                                             'mason': mason, 'standalone': True}))
    return out


def world_line(wd):
    """'World seed ...; gate ...' from the ward file's world block (seed, gate_point, chunk, facing)."""
    gx, gy, gz = wd['gate_point']
    return (f'World seed {wd["seed"]}. Gate faces {wd["facing"]}; standing inside it: X {gx}, Y {gy}, Z {gz} '
            f'(chunk {gx // 16}, {gz // 16}); gate plot = chunk {wd["chunk"][0]}, {wd["chunk"][1]}.')


def main():
    files, branches = [WM.BASE], WM.DEFAULT_BRANCHES
    d = WM.load(files, branches)
    geo = WM.Geo(d, files[0])
    rows = as_built_rows(WM.address_rows(d, geo), geo)
    rs, ((x_lo, x_hi), (z_lo, z_hi)) = WM.ring_section(d, geo)
    X_LO, X_HI = x_lo - MARGIN, x_hi + MARGIN
    Z_LO, Z_HI = z_lo - MARGIN, z_hi + MARGIN

    w = World()

    def put(X, y, Z, name, **k):
        if X_LO <= X <= X_HI and Z_LO <= Z <= Z_HI:
            w.put(X_HI - X, y, Z - Z_LO, name, **k)

    def fill(wb, y0, y1, name):
        for X in range(wb[0], wb[1] + 1):
            for Z in range(wb[2], wb[3] + 1):
                for y in range(y0, y1 + 1):
                    put(X, y, Z, name)

    def pt(X, y, Z):
        """Library point at the centre of world cell (X, Z) (X, Z may be fractional)."""
        return (X_HI - X + 0.5, y, Z - Z_LO + 0.5)

    def centre(wb, y):
        return pt((wb[0] + wb[1]) / 2, y, (wb[2] + wb[3]) / 2)

    # lanes: the whole plot grid as path, then the pads on top
    grid_w = geo.wbox(geo.grid_box)
    fill(grid_w, 0, 0, 'dirt_path')
    n = geo.border
    plot_rows = [r for r in rows if r[3] is not None and 'plots' in r[3]]
    pads = {}
    for bid, kind, wb, b in plot_rows:
        u = (wb[0] + n, wb[1] - n, wb[2] + n, wb[3] - n)
        pads[bid] = u
        if b['spec'] == 'food_farm':
            continue
        fill(u, 0, 0, PAD.get(b['spec'], 'oak_planks'))
        if b['spec'] == 'fountain':
            cx, cz = (u[0] + u[1]) // 2, (u[2] + u[3]) // 2
            h = FOUNTAIN_POOL // 2
            fill((cx - h + 1, cx + h, cz - h + 1, cz + h), 0, 0, 'water')
        if b['spec'] == 'gate_court':
            fb = court_fountain()                    # court frame (x, z from the plot's -x / -z corner)
            px0, _, pz0, _ = geo.plot_box(*b['plots'][0])
            rim = geo.wbox((px0 + fb[0], px0 + fb[1], pz0 + fb[2], pz0 + fb[3]))
            fill(rim, 0, 0, 'stone_bricks')
            fill((rim[0] + 1, rim[1] - 1, rim[2] + 1, rim[3] - 1), 0, 0, 'water')

    # the food farm: plan D's layout (local frame lx 0 = world X 2656, lz 0 = world Z -176)
    ff = next(r for r in plot_rows if r[3]['spec'] == 'food_farm')
    D = load_plan_d()
    assert (D.WORLD_X0, D.WORLD_Z0) == (ff[2][0], ff[2][2]), 'plan D frame differs from the ward file'
    plan = D.build()
    D.check(plan, quiet=True)
    D.paint_farm(lambda lx, y, lz, name, **k: put(D.WORLD_X0 + lx, y, D.WORLD_Z0 + lz, name, **k), plan)

    # curtain ring and towers / gatehouse
    ring_rows = [r for r in rows if r[1] == 'curtain wall']
    for _, _, wb, _ in ring_rows:
        fill(wb, 0, CURTAIN_H - 1, 'stone')
    tower_rows = [r for r in rows if r[1] in ('corner tower', 'seam tower', 'gatehouse')]
    for bid, kind, wb, _ in tower_rows:
        fill(wb, 0, TOWER_H - 1, 'stone_bricks')

    # ---------------------------------------------------------- labels
    mid_x = (grid_w[0] + grid_w[1]) / 2
    labs = []
    for bid, kind, wb, b in plot_rows:
        spec = b['spec']
        nm = NAME.get(spec, spec)
        qs = b['plots']
        shape = ''
        if len(qs) > 1:
            ii = {q[0] for q in qs}
            jj = {q[1] for q in qs}
            if len(ii) > 1 and len(jj) > 1:
                shape = f' {len(ii)}x{len(jj)}'
            else:                         # a row or a column: written as 1xN either way
                shape = f' 1x{max(len(ii), len(jj))}'
        extra = ' (plan D crops)' if spec == 'food_farm' else ''
        if spec == 'gate_court' and b.get('variant') == 'fountain':
            nm = 'Gate court + fountain'
        if b.get('note'):
            extra += f' ({b["note"]})'
        txt = f'{nm}{shape}, {chunk_text(wb)}{extra}'
        u = pads[bid]
        side = 'left' if (wb[0] + wb[1]) / 2 > mid_x else 'right'
        at = centre(u, 1)
        if spec == 'food_farm':           # point at the middle of the strip's crops
            at = pt((u[0] + u[1]) / 2 + 0.5, 2, u[2] + 5)
        if spec == 'animal_farm':
            at = centre(u, 1)
        labs.append(L(txt, at, side=side))
    for bid, kind, wb, b in tower_rows:
        if kind == 'gatehouse':
            labs.append(L(f'Gatehouse and gate, {chunk_text(wb)}', pt((wb[0] + wb[1]) / 2, TOWER_H,
                                                                       wb[2] + 1), side='right'))
            continue
        cx = (wb[0] + wb[1]) / 2
        side = 'left' if cx > mid_x else 'right'
        labs.append(L(TOWER_NAME.get(bid, bid), centre(wb, TOWER_H), side=side))
    rb = geo.wbox(geo.ring)
    labs += [
        L('North / gate side (front curtain)', pt(rb[0] + 12, CURTAIN_H, rb[2] + 1.5), side='right'),
        L('East (curtain)', pt(rb[1] - 1.5, CURTAIN_H, (rb[2] + rb[3]) / 2 + 8), side='left'),
        L('Lanes: 2-block plot borders (path)', pt(grid_w[0] + 32, 1, grid_w[2] + 31.5), side='right'),
    ]

    # chunk lines (dashed guides) every 16 blocks
    gy = TOWER_H + 1.1
    guides = []
    for X in range(X_LO, X_HI + 2):
        if X % 16 == 0:
            lx = X_HI + 1 - X
            guides.append(((lx, gy, 0), (lx, gy, Z_HI - Z_LO + 1)))
    for Z in range(Z_LO, Z_HI + 2):
        if Z % 16 == 0:
            lz = Z - Z_LO
            guides.append(((0, gy, lz), (X_HI - X_LO + 1, gy, lz)))

    free = [f'{r[0]} {chunk_text(r[2])}' for r in plot_rows if r[3]['spec'] == 'open_plot']
    note = (f'Read from wards/v10_ward.json, the settled layout (as ward_map.py), drawn as built (Jan 2027): '
            f'the Nether portal hall on 165,-11, the animal pens on 165,-13..-12, the tavern on 167,-13 '
            f'(ward 1 is full); the ward file still has the pen on 165,-13..-11 and 167,-13 free.\n'
            f'Curtain ring X {rb[0]}..{rb[1]} Z {rb[2]}..{rb[3]}; plot grid X {grid_w[0]}..{grid_w[1]} '
            f'Z {grid_w[2]}..{grid_w[3]}; walk Y {geo.w["walk_y"]}, pad Y {geo.w["walk_y"] - 1}.\n'
            f'Free plots: {", ".join(free) or "none"}. Pads = usable area of each module; dashed lines = chunk '
            f'lines (each plot is one chunk). North (gate) at the bottom, east on the left.\n'
            f'{world_line(geo.w)}')
    os.makedirs('out', exist_ok=True)
    render(w, mirrored(ortho('top')), 'out/ward_plan_top.png', title='Järngård ward 1: top-down map', note=note,
           labels=labs, ruler=True, grid=False,
           ruler_hmap=lambda v: X_HI - v, ruler_htitle='world X',
           ruler_vmap=lambda v: Z_LO + v, ruler_vtitle='world Z',
           ruler_every=4, ruler_major=4, compass={'-z': 'N', '+z': 'S', '-x': 'E', '+x': 'W'},
           guides=guides, style=Style(glow=0.2), scale=PLAN_SCALE, ruler_size=RULER_PX)


if __name__ == '__main__':
    main()
