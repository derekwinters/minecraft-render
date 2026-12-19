"""Greymantle ward 1 on the world grid: a top-down plan in WORLD coordinates.

    python -m blockrender scenes/greymantle/ward_world_grid.py

Writes
    out/ward_world_grid.png         the whole ward (and the staked ward 2) on the world grid
    out/ward_world_grid_front.png   close-up of the front two plot rows with the post layout

Data: ward_world_coords.py (which reads wards/v10_ward.json through ward_map.py), so the map
and WARD1_WORLD_COORDS.md show the same numbers. View: flat top-down plan in Derek's
orientation, as ward_plan_top.py: NORTH (the gate side) at the BOTTOM, EAST on the LEFT
(a true top view turned 180 degrees). A block at world (X, Z) is library x = X_HI - X,
z = Z - Z_LO. Grid lines run through the middle of the blocks on world coordinates divisible
by 5 (thin) and 10 (darker): a post on X 2670 stands on the 2670 line. Chunk lines (every 16)
are dashed blue on the block edges.

Fill: built (USER-recorded) items solid; "to confirm" items striped with white; planned items
checkered with white. Lanes, the gate route and the proposed posts and lamps (ward_world_coords
PROPOSAL) on top.
"""
import os
import sys

from blockrender import World, render, ortho, L, Style

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ward_world_coords as WC  # noqa: E402
from ward_plan_top import PAD  # noqa: E402

# ---------------------------------------------------------------- drawing constants (all chosen, view only)
MARGIN = 3                # blocks of empty ground round the drawn extent
NORTH_ROAD = 6            # blocks of the approach road drawn north of the gate (no length recorded)
SCALE = 22                # px per block, whole map
FRONT_SCALE = 30          # px per block, front close-up
RULER_PX = 19             # ruler font size
WALL_TOP = 1              # y of the curtain / tower tops (pads and lanes at 0)
POST_Y = 1                # posts and lamps one above the lane
GRID_Y = 3                # guide lines drawn at this height (above everything)
PALE = 'white_wool'       # the light half of the planned / to-confirm patterns
LANE = 'dirt_path'
ROUTE = 'smooth_stone'
POST = 'polished_blackstone'   # proposed post on a multiple of 5
LAMP = 'glowstone'             # proposed lamp post on a coordinate ending in 0
WALL = 'stone'
TOWER = 'stone_bricks'
WARD2_PAD = 'grass_block'
LEGEND_GAP = 4            # blocks between the back (south) towers and the legend swatches
SWATCH = 3                # legend swatch side
SWATCH_STEP = 7           # legend swatch spacing along X
FRONT_ROWS_Z = 2          # close-up: the front plot rows (0 and 1) and the lane behind them

C5 = (150, 150, 150)      # grid line colour, multiples of 5
C10 = (80, 80, 80)        # multiples of 10
CCHUNK = (40, 90, 200)    # chunk lines
LINE5 = dict(width=1, dash=0, halo=False)
LINE10 = dict(width=2, dash=0, halo=False)
LINE16 = dict(width=3, dash=12, gap=8, halo=True)


def main():
    D = WC.data()
    geo, its, lns = D['geo'], D['items'], D['lanes']
    W2 = D['ward2']
    posts = WC.all_posts(D['props'])
    boxes = [it['box'] for it in its] + [W2['ring']] + list(W2['towers'].values())
    x_lo = min(b[0] for b in boxes)
    x_hi = max(b[1] for b in boxes)
    z_lo = min(b[2] for b in boxes) - NORTH_ROAD
    z_hi = max(b[3] for b in boxes) + LEGEND_GAP + SWATCH
    X_LO, X_HI, Z_LO, Z_HI = x_lo - MARGIN, x_hi + MARGIN, z_lo - MARGIN, z_hi + MARGIN

    w = World()

    def put(X, y, Z, name):
        w.put(X_HI - X, y, Z - Z_LO, name)

    def pattern(status, X, Z, name):
        if status == 'built':
            return name
        if status == 'to confirm':
            return name if (X - Z) % 4 < 2 else PALE           # diagonal stripes
        return name if (X + Z) % 2 == 0 else PALE              # checker (planned)

    def fill(wb, y, name, status='built'):
        for X in range(wb[0], wb[1] + 1):
            for Z in range(wb[2], wb[3] + 1):
                put(X, y, Z, pattern(status, X, Z, name))

    def pt(X, y, Z):
        """Library point at the middle of world block (X, Z) (fractional X, Z allowed)."""
        return (X_HI - X + 0.5, y, Z - Z_LO + 0.5)

    def mid(wb, y):
        return pt((wb[0] + wb[1]) / 2, y, (wb[2] + wb[3]) / 2)

    # ---------------------------------------------------------- ward 2 (staked proposal)
    g2 = W2['grid']
    fill((g2[0], g2[1], g2[2], g2[3]), 0, WARD2_PAD, 'planned')
    for lb in W2['lanes']:
        fill(lb, 0, LANE)
    for cb in W2['curtain']:
        fill(cb, WALL_TOP, WALL, 'planned')
    for tb in W2['towers'].values():
        fill(tb, WALL_TOP, TOWER, 'planned')

    # ---------------------------------------------------------- ward 1
    n = geo.border
    for it in its:
        wb = it['box']
        if it['kind'] == 'curtain wall':
            fill(wb, WALL_TOP, WALL, it['status'])
        elif it['kind'] in ('corner tower', 'seam tower', 'gatehouse'):
            continue
        else:
            spec = next(b['spec'] for b in D['d']['buildings'] if b['id'] == it['id'])
            u = (wb[0] + n, wb[1] - n, wb[2] + n, wb[3] - n)
            fill(u, 0, PAD.get(spec, 'oak_planks'), it['status'])
    for it in its:                                   # towers over the curtain
        if it['kind'] in ('corner tower', 'seam tower', 'gatehouse'):
            fill(it['box'], WALL_TOP + 1, TOWER, it['status'])
    for s in lns:
        fill(s['box'], 0, LANE)
    fill(D['court_route'], 0, ROUTE)
    p = D['passage']
    fill((p[0], p[1], z_lo, p[2] - 1), 0, ROUTE, 'planned')            # approach road (planned)
    for _, _, box, _ in WC.MINI_GATES:
        fill(box, WALL_TOP + 2, ROUTE, 'planned')
    for (X, Z), lit in posts.items():
        put(X, POST_Y, Z, LAMP if lit else POST)

    # ---------------------------------------------------------- legend swatches (south of the ward)
    lz = max(b[3] for b in boxes) + LEGEND_GAP
    legend = [('Built (recorded in-game): solid', 'spruce_planks', 'built'),
              ('To confirm: striped', WALL, 'to confirm'),
              ('Planned: checkered', 'bricks', 'planned'),
              ('Lane (gravel), 4 wide on a chunk line', LANE, 'built'),
              ('Gate route / road', ROUTE, 'built'),
              ('PROPOSED post on a multiple of 5', POST, 'post'),
              ('PROPOSED lamp post: coordinate ends in 0', LAMP, 'post')]
    leg_labels = []
    for k, (txt, name, st) in enumerate(legend):
        # statuses at the east end (screen left), lanes and posts at the west end (screen right)
        X1 = x_hi - 2 - k * SWATCH_STEP if k < 3 else x_lo + 2 + (len(legend) - 1 - k) * SWATCH_STEP + SWATCH - 1
        box = (X1 - SWATCH + 1, X1, lz, lz + SWATCH - 1)
        if st == 'post':
            fill(box, 0, LANE)
            put(X1 - 1, POST_Y, lz + 1, name)
            at = pt(X1 - 1, POST_Y + 1, lz + 1)
        else:
            fill(box, 0, name, st)
            at = mid(box, 1)
        leg_labels.append(L(txt, at, side='left' if k < 3 else 'right'))

    # ---------------------------------------------------------- grid guides
    def guides(xr, zr):
        gs = []
        z0, z1 = zr[0] - Z_LO, zr[1] + 1 - Z_LO
        x0, x1 = X_HI - xr[1], X_HI + 1 - xr[0]
        for X in range(xr[0], xr[1] + 1):
            if X % 5 == 0:
                lx = X_HI - X + 0.5
                gs.append(((lx, GRID_Y, z0), (lx, GRID_Y, z1), C10 if X % 10 == 0 else C5,
                           LINE10 if X % 10 == 0 else LINE5))
        for Z in range(zr[0], zr[1] + 1):
            if Z % 5 == 0:
                lz_ = Z - Z_LO + 0.5
                gs.append(((x0, GRID_Y, lz_), (x1, GRID_Y, lz_), C10 if Z % 10 == 0 else C5,
                           LINE10 if Z % 10 == 0 else LINE5))
        for X in range(xr[0], xr[1] + 2):
            if X % WC.CHUNK == 0:
                lx = X_HI + 1 - X
                gs.append(((lx, GRID_Y, z0), (lx, GRID_Y, z1), CCHUNK, LINE16))
        for Z in range(zr[0], zr[1] + 2):
            if Z % WC.CHUNK == 0:
                lz_ = Z - Z_LO
                gs.append(((x0, GRID_Y, lz_), (x1, GRID_Y, lz_), CCHUNK, LINE16))
        return gs

    ruler = dict(ruler=True, grid=False, ruler_hmap=lambda v: X_HI - v, ruler_htitle='world X',
                 ruler_vmap=lambda v: Z_LO + v, ruler_vtitle='world Z', ruler_every=5,
                 ruler_major=10, ruler_size=RULER_PX,
                 compass={'-z': 'N', '+z': 'S', '-x': 'E', '+x': 'W'})
    style = Style(glow=0.15)
    os.makedirs('out', exist_ok=True)

    # ---------------------------------------------------------- whole map labels
    mid_x = (geo.wbox(geo.grid_box)[0] + geo.wbox(geo.grid_box)[1]) / 2

    def side(wb):
        return 'left' if (wb[0] + wb[1]) / 2 > mid_x else 'right'

    labs = []
    for it in its:
        wb = it['box']
        tag = f'{it["name"]} [{it["status"]}]: X {WC.rng(wb[0], wb[1])}, Z {WC.rng(wb[2], wb[3])}'
        if it['kind'] == 'curtain wall':
            continue
        if it['kind'] in ('corner tower', 'seam tower', 'gatehouse'):
            labs.append(L(tag, mid(wb, WALL_TOP + 2), side=side(wb)))
        else:
            labs.append(L(tag, mid((wb[0] + n, wb[1] - n, wb[2] + n, wb[3] - n), 1), side=side(wb)))
    rb = geo.wbox(geo.ring)
    labs.append(L(f'Curtain ring [to confirm]: outer faces X {rb[0]}..{rb[1]}, Z {rb[2]}..{rb[3]}, 4 thick',
                  pt(rb[0] + 1.5, WALL_TOP + 1, (rb[2] + rb[3]) / 2 + 20), side='right'))
    labs.append(L(f'Ward 2 [planned, staked]: plots X {g2[0]}..{g2[1]}, Z {g2[2]}..{g2[3]}',
                  pt((g2[0] + g2[1]) / 2 + 6, 1, (g2[2] + g2[3]) / 2 + 9), side='left'))
    for iid, nm, box, _ in WC.MINI_GATES:
        labs.append(L(f'{nm} [planned]: X {WC.rng(box[0], box[1])}, Z {WC.rng(box[2], box[3])}',
                      mid(box, WALL_TOP + 3), side='left'))
    labs.append(L(f'Approach road [planned]: X {p[0]}..{p[1]}, north of Z {p[2]}',
                  pt((p[0] + p[1]) / 2, 1, z_lo + 1), side='right'))
    labs += leg_labels
    xr, zr = (X_LO, X_HI), (Z_LO, Z_HI)
    gb = geo.wbox(geo.grid_box)
    note = (f'World coordinates (Bedrock, overworld); north (gate) at the bottom, east on the left. '
            f'Walking level Y {geo.w["walk_y"]}, pads and lanes Y {geo.w["walk_y"] - 1}. Anchor: gate plot = '
            f'chunk {geo.w["chunk"][0]},{geo.w["chunk"][1]}; checked against Derek\'s blocks (2694, 93, -218) '
            f'in the stonemason and (2671, 93, -209), the stable\'s SE corner.\n'
            f'Grid lines through the blocks on multiples of 5 (thin) and 10 (dark); dashed blue = chunk '
            f'lines (every 16). Built = recorded in-game (stable, stonemason); every other status is an '
            f'assumption to confirm. Posts and lamps are a PROPOSAL (WARD1_WORLD_COORDS.md).')
    render(w, ortho('top'), 'out/ward_world_grid.png', labels=labs, scale=SCALE, style=style,
           title='Ward 1 on the world grid: built, to confirm and planned, with 5 / 10 / chunk lines',
           note=note, guides=guides(xr, zr), **ruler)

    # ---------------------------------------------------------- front close-up (rows 0 and 1)
    zf1 = gb[2] + geo.plot * FRONT_ROWS_Z + 1          # through the lane behind row 1
    zf0 = z_lo
    xf0, xf1 = rb[0] - 3, rb[1] + 3
    clip = {'x': (X_HI - xf1, X_HI - xf0), 'z': (zf0 - Z_LO, zf1 - Z_LO)}
    flabs = []
    for it in its:
        wb = it['box']
        if wb[2] + n > zf1 or it['kind'] == 'curtain wall' or wb[3] < zf0:
            continue
        if it['kind'] in ('corner tower', 'seam tower', 'gatehouse'):
            if wb[2] > zf1 - 4:
                continue
            at = mid(wb, WALL_TOP + 2)
        else:
            u = (wb[0] + n, wb[1] - n, wb[2] + n, min(wb[3] - n, zf1 - 8))
            at = mid(u, 1)
        flabs.append(L(f'{it["name"]} [{it["status"]}]', at, side=side(wb)))
    shown = sorted(((X, Z), lit) for (X, Z), lit in posts.items() if zf0 <= Z <= zf1 and xf0 <= X <= xf1)
    for (X, Z), lit in shown:
        if (X, Z) in ((2670, -220), (2670, -210), (2689, -220), (2655, -205), (2690, -210),
                      (2689, -195), (2700, -191), (2645, -210), (2689, -210)):
            flabs.append(L(f'{"Lamp" if lit else "Post"} ({X}, {Z})', pt(X, POST_Y + 1, Z),
                           side='left' if X > mid_x else 'right'))
    for s in lns:
        X0, X1, Z0, Z1 = s['box']
        if s['dir'] == 'N-S' and X0 >= 2686:
            flabs.append(L(f'Lane X {X0}..{X1}: no multiple of 5 inside (posts on X {X1})',
                           pt(X0 + 1.5, 1, -197), side='left'))
        if s['dir'] == 'E-W' and Z0 == -210:
            flabs.append(L(f'Lane Z {Z0}..{Z1}: posts on its north edge, Z {Z0} (a 10-line)',
                           pt(2663, 1, -208.5), side='right'))
    cr = D['court_route']
    flabs.append(L(f'Gate route X {cr[0]}..{cr[1]} (kept clear; X 2680 is a centre block)',
                   pt((cr[0] + cr[1]) / 2, 1, cr[3] - 0.5), side='left'))
    render(w, ortho('top'), 'out/ward_world_grid_front.png', labels=flabs, scale=FRONT_SCALE, style=style,
           clip=clip, title='Front of ward 1 on the world grid: the proposed posts and lamps',
           note=('North (gate) at the bottom, east on the left. Grid lines through the blocks on multiples '
                 'of 5 (thin) and 10 (dark); dashed blue = chunk lines. Black = proposed post (multiple of '
                 '5), yellow = proposed lamp post (ends in 0): a PROPOSAL.'),
           guides=guides((xf0, xf1), (zf0, zf1)), **ruler)


if __name__ == '__main__':
    main()
