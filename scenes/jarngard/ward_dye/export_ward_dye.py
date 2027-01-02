"""Färgargården, the whole dye ward, as 3D files placed at its world site: a self-contained HTML
viewer, a placement note with the world coordinates to build by hand, a Litematica schematic,
structure .nbt tiles, and for Bedrock .mcstructure tiles in a behaviour pack; plus two check renders.

    python scenes/jarngard/ward_dye/export_ward_dye.py [OUT_DIR]

Writes OUT_DIR/ward_dye_viewer.html, ward_dye_placement.txt, ward_dye.litematic and ward_dye*.nbt
(default OUT_DIR out/ward_dye), and out/ward_dye_export_iso.png and out/ward_dye_export_vaults.png.
The build is ward_dye_kit.build() as the ward renders draw it (layout v5): the curtain with the
wall gate in its right side, the corner towers, the lanes, the dye garden, the sheep pens with
their locks, the Kiln house, the apiary and the Dyehouse with their standard chunk vaults.

The site (USER): WEST of ward 1, sharing ward 1's west curtain (ward 1's plots are world
X 2640..2703, Z -224..-161). The design's x 0 side is that wall, so the design frame is mirrored
east-west: world X = 2639 - x, Z = -224 + z, Y = design y + 84 (walking level Y 93). The files
are placed with Placement(mirror_x=True), which mirrors every block's facing, wall side, stair
corner and door hinge; fences, panes and stair shapes are worked out again from their mirrored
neighbours. The two buildings come out mirrored too (their own module files stay unmirrored).
The shared left curtain and its two corner towers are ward 1's own wall and towers: they are left
out of the files.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import ward_dye_kit as K                                    # noqa: E402
from blockrender import World, render, iso, Style           # noqa: E402
from blockrender.export import export, Placement            # noqa: E402
from castlekit import handed as H                           # noqa: E402  (the frame placed mirrored; the path set by the kit)
from blockrender import L                                   # noqa: E402  design-frame labels

NAME = 'ward_dye'
FORMATS = ('litematic', 'nbt', 'mcstructure', 'mcpack', 'html')   # as the Dyehouse and Kiln house exports (no OBJ)
AUTHOR = 'modular-castle'
WALK_Y = 93                 # USER (Järngård): walking level Y 93
VAULT_DEPTH = 6             # CODE (standard vault): its hall walks at g-6, Y 87
WORLD_X0, WORLD_Z0 = K.WORLD_X0, K.WORLD_Z0   # USER, CODE (the kit): X = 2639 - x, Z = -224 + z
SHARED = ('corner_fl', 'corner_bl')   # USER: ward 1's NW and SW corner towers stand there (not exported)
SHARED_X = 1                # FILE: the shared left curtain is design x <= 1 (x -2..1, ward 1's X 2638..2641)
VIEW_SCALE = 14             # ESTIMATE (view only): px per block in the check renders
LABEL_SIZE = 24             # ESTIMATE (view only)


def wx(x):
    """World X of design column x (the frame mirrored east-west)."""
    return WORLD_X0 - x


def wz(z):
    return WORLD_Z0 + z


def wxr(x0, x1):
    """World X range (low..high) of design columns x0..x1."""
    return f'X {min(wx(x0), wx(x1))}..{max(wx(x0), wx(x1))}'


def wzr(z0, z1):
    return f'Z {wz(z0)}..{wz(z1)}'


def placement(res):
    """Design -> world: x mirrored (X = WORLD_X0 - x), y + (93 - g), z + WORLD_Z0."""
    return Placement(offset=(WORLD_X0 + 1, WALK_Y - res['g'], WORLD_Z0), mirror_x=True)


def shared_cells(res):
    """The blocks of the shared left curtain and its two corner towers (ward 1's wall)."""
    own = res['own']
    out = {p for k in SHARED for p in own[k]}
    out |= {p for p in own['curtain'] if p[0] <= SHARED_X}
    return out


def shared_columns(res):
    """The (x, z) columns of ward 1's wall and towers (their footprint on the ground: the wall,
    the towers' bodies and skirts). The railed towers' corbel rings overhang a block further, over
    the ward's front and back curtain ends (design x 4, from the deck's row, above the curtain's
    top): those cells are ward 1's too (shared_cells, kept as structure_void), not their columns."""
    g = res['g']
    tower = {p for k in SHARED for p in res['own'][k]}
    return {(x, z) for x, y, z in shared_cells(res) if p_foot(x, y, z, g, tower)}


def p_foot(x, y, z, g, tower):
    """True for a shared cell on ward 1's footprint: the curtain's, or a tower's below g + 2."""
    return (x, y, z) not in tower or y < g + 2


def files_world(res):
    """The ward as exported: everything but ward 1's wall and towers, and nothing at all in their
    columns from the ground row (g-1, where ward 1's curtain foundation is) up; below that the
    ward's ground pad is left out too, except over the Kiln house vault, whose ceiling (g-2) runs
    under the shared wall."""
    w, gone, _ = _files(res)
    return w, len(gone)


def by_hand_over_wall(res):
    """The ward's own blocks (not its ground pad) that stand in ward 1's wall and tower columns
    and so are not in the files: build them by hand."""
    return _files(res)[2]


def _files(res):
    gone = shared_cells(res)
    cols = shared_columns(res)
    pads = res['own']['pads']
    g = res['g']
    vault = {(x, z) for (x, y, z) in res['world'].blocks if (x, z) in cols and y < g - 2}
    w = World()
    hand = {}
    for p, b in res['world'].blocks.items():
        c = (p[0], p[2])
        if p in gone:
            continue
        if c in cols and p[1] >= g - 1:
            if p not in pads:
                hand[p] = b
            continue
        if p in pads and c in cols and c not in vault:
            continue
        w.blocks[p] = b
    return w, gone, hand


def void_cells(res, w):
    """Design cells inside the export box that the ward does not own: every cell of ward 1's wall
    and towers, every empty cell over their footprint, and every cell of a box column the ward has
    no block in. The .nbt holds
    them as structure_void so a structure block paste keeps what stands there."""
    xs, ys, zs = zip(*w.blocks)
    own = {(x, z) for x, y, z in w.blocks}
    cols = shared_columns(res)
    out = {p for p in shared_cells(res) if p not in w.blocks   # ward 1's own cells (the corbel rings)
           and min(xs) <= p[0] <= max(xs) and min(ys) <= p[1] <= max(ys) and min(zs) <= p[2] <= max(zs)}
    for x in range(min(xs), max(xs) + 1):
        for z in range(min(zs), max(zs) + 1):
            if (x, z) in cols or (x, z) not in own:
                out |= {(x, y, z) for y in range(min(ys), max(ys) + 1) if (x, y, z) not in w.blocks}
    return out


def note_lines(res, model, unmapped, left_out):
    """The placement note for building by hand on the Bedrock realm (world coordinates)."""
    g, dy = res['g'], WALK_Y - res['g']
    by, sheep = {}, 0
    for k, n in unmapped.items():
        k = k.split(' ')[0]
        if k.endswith('sheep'):
            sheep += n
        else:
            by[k] = n
    hand = [f'{n} {k.replace("_", " ")}s' for k, n in sorted(by.items())]
    if sheep:
        hand.append(f'{sheep} sheep ({sheep // 16} of each of the 16 colours, one colour per pen)')
    hand = ', '.join(hand)
    gx = sorted({x for x, z in res['info']['gate']})
    gz = sorted({z for x, z in res['info']['gate']})
    kb, db = K.KILN_AT, K.DYEHOUSE_AT
    (kw, kd), (dw, dd) = res['kiln'][1]['size'], res['dye'][1]['size']   # FILE: each house's wide, deep
    kiln = (kb[0], kb[0] + kw - 1, kb[1], kb[1] + kd - 1)
    dye = (db[0], db[0] + dw - 1, db[1], db[1] + dd - 1)
    y0, y1 = K.YARD[0], K.YARD[1]
    aw = res['apiary']['world']
    hives = [p for p, b in aw.blocks.items() if b.name == 'beehive']
    hx = (min(p[0] for p in hives), max(p[0] for p in hives))
    hz = (min(p[2] for p in hives), max(p[2] for p in hives))
    hy = hives[0][1] + dy
    ag = next((p[0], p[2]) for p, b in aw.blocks.items() if b.name == 'spruce_fence_gate')
    hb = by_hand_over_wall(res)
    over = '; '.join(f'{b.name.replace("_", " ")} at X {wx(x)} Y {y + dy} Z {wz(z)}'
                     for (x, y, z), b in sorted(hb.items(), key=lambda t: (t[0][2], t[0][1], t[0][0])))
    pg = res['info']['pens']
    strips = res['info']['strips']
    lo, hi = model.min, model.max
    size = tuple(b - a + 1 for a, b in zip(lo, hi))
    rows = [f'    {s["name"]:<22} {wxr(*s["x"])}  ({s["colour"]} dye)' for s in strips[:len(K.DYE_PLANTS)]]
    spare = strips[len(K.DYE_PLANTS):]
    return [
        '',
        'FOR THE BEDROCK REALM: load the .mcstructure tiles from ward_dye_bedrock.mcpack with the',
        '/structure load commands under "Bedrock Edition" below, or build by hand from the world',
        'coordinates (the viewer shows every block, layer by layer). The .litematic and .nbt files are for Java.',
        '',
        'SITE (USER): west of ward 1, sharing ward 1\'s west curtain, on the spot the logging ward 2',
        'proposal had (chunks 162..164, -14..-11). The design is mirrored east-west to fit:',
        f'world X = {WORLD_X0} - design x, world Z = {WORLD_Z0} + design z. North is the front (the garden),',
        'west is the gate side, east is the wall shared with ward 1. The two buildings are built mirrored',
        'in this ward: their own module pictures (dyehouse_*, kiln_house_*) show them unmirrored, so',
        'their "east" walls stand on the west here.',
        f'Walking level Y {WALK_Y}: ground blocks (grass, gravel, path) at Y {WALK_Y - 1}.',
        '',
        f'Ward plots (inside the curtain): {wxr(0, 47)}, {wzr(0, 63)}.',
        f'Front (north) curtain: {wxr(4, 43)}, {wzr(-2, 1)}; back (south) curtain {wxr(4, 43)}, {wzr(62, 65)};',
        f'west curtain (the gate side): {wxr(46, 49)}, {wzr(4, 59)}.',
        f'New corner towers (8 x 8): north-west {wxr(44, 51)}, {wzr(-4, 3)}; south-west {wxr(44, 51)}, {wzr(60, 67)}.',
        f'Shared (east) side: ward 1\'s west curtain ({wxr(-2, 1)}) and its NW and SW corner towers',
        f'({wxr(-4, 3)}) stand there already. They are NOT in the files ({left_out} blocks left out).',
        f'Gate: a wall gate through the west curtain, {wxr(gx[0], gx[-1])}, {wzr(gz[0], gz[-1])}, Y {WALK_Y}..{WALK_Y + 3}',
        '(a 4 wide, 4 tall arch, a portcullis, spruce fence gates 2 in), on the lane',
        f'{wzr(30, 33)} that crosses the ward between the middle row and the pens.',
        '',
        f'Dye garden (front row): {wxr(*K.GARDEN[:2])}, {wzr(*K.GARDEN[2:])}; 2 x 8 strips at {wzr(*K.STRIP_Z)},',
        'one strip per dye a plant gives directly, east to west:', *rows,
        f'    then {len(spare)} spare strips from {wxr(*spare[0]["x"])} to {wxr(*spare[-1]["x"])} (every 3 blocks);',
        f'    composters along Z {wz(K.COMPOSTERS[2])}, {wxr(K.COMPOSTERS[0], K.COMPOSTERS[1])}, behind the spares.',
        '    Lapis also gives blue. The other dyes: black from squid ink sacs; lime, cyan, purple, gray and light',
        '    gray are crafted from two dyes.',
        f'Kiln house: {wxr(kiln[0], kiln[1])}, {wzr(kiln[2], kiln[3])}, door on the north side.',
        f'Apiary (the greymantle apiary module, over the second Dyehouse vault): its plot {wxr(16, 31)}, {wzr(16, 31)};',
        f'    fence and lean-to {wxr(y0, y1)}, {wzr(K.YARD[2], K.YARD[3])}; gate in the north fence at X {wx(ag[0])}, Z {wz(ag[1])};',
        f'    12 beehives in two rows {wxr(*hx)}, {wzr(*hz)} at Y {hy} (each on a yellow carpet on a lit',
        f'    campfire at Y {hy - 2}), under the open shelter; the beekeeper\'s lean-to on the west, {wxr(26, 29)}, {wzr(27, 29)}.',
        '    In game it is the apiary module exactly as its own pictures draw it (unmirrored).',
        f'    Vault hatch (a spruce trapdoor at Y {WALK_Y - 1}, flush): X {wx(19)}, {wzr(23, 24)}, on the keeper\'s',
        '    walk round the hives; keep it clear.',
        f'Dyehouse: {wxr(dye[0], dye[1])}, {wzr(dye[2], dye[3])} (banners hang 1 out on its east wall and north gable).',
        f'Sheep pens: fences {wxr(*K.PEN_X)}; north row {wzr(*K.FRONT_ROW)}, the 4-wide path {wzr(*K.WALK_Z)}',
        f'wall to wall, south row {wzr(*K.BACK_ROW)} (its back fence on the south curtain); the 2-wide cross path',
        f'{wxr(*K.CROSS_X)}, {wzr(*K.CROSS_Z)}. North row white .. yellow and south row lime .. pink, east to west.',
        '',
        f'Vault digs: dig each to Y {lo[1]} (the vault floor slab) up to Y {WALK_Y - 1}:',
        f'    Kiln house vault: {wxr(0, 15)}, {wzr(16, 31)} (chunk 164, -13), walking level Y {WALK_Y - VAULT_DEPTH};',
        f'    Dyehouse vaults: {wxr(16, 47)}, {wzr(16, 31)} (chunks 162..163, -13), the two side by side, joined',
        f'    by their hall under the lane at X {wx(32)}..{wx(31)}. The west one runs under the west curtain; the',
        '    Kiln house vault runs under the shared wall (its outer hall row sealed by its own wall).',
        '',
        f'Build by hand, not in any file (entities): {hand}.',
        'Planting the garden (Bedrock): beetroot on farmland kept wet by the water block in its strip;',
        'replant a seed from each harvest (the beetroot itself is food). The tall flowers (sunflower, peony,',
        'lilac) on grass drop a copy when you use bone meal on them. Small flowers (orange tulip, blue orchid,',
        'cornflower, lily of the valley) on grass in a checkerboard, every other cell left as open grass: in',
        'Bedrock, bone meal on one flower spreads copies onto the empty grass round it, so after picking, bone',
        'meal one flower to refill the strip. Keep the open grass clear. Every strip is ringed by dirt path',
        '(the walks between strips and along both ends), so no flower spreads into the next strip; do not',
        'turn those paths back into grass. Cactus on sand with nothing beside it; it grows by itself. Cocoa',
        'beans on the jungle logs; replant a bean from each harvest.',
        f'Also by hand (they stand over ward 1\'s tower foot, so the files leave them out): {over}.',
        'Bedrock: the hoppers, copper golems, item frames and plants get a separate Bedrock check.',
        '',
        'THE FILES (Litematica, structure blocks, Bedrock /structure load):',
        f'  box X {lo[0]}..{hi[0]}, Y {lo[1]}..{hi[1]}, Z {lo[2]}..{hi[2]} ({size[0]} x {size[1]} x {size[2]}), {len(model.states)} blocks.',
        f'  The box reaches over ward 1\'s west curtain and NW and SW towers (their footprint at {wxr(0, 4)} inside the box).',
        f'  Those columns, and the box columns the ward does not use, are not the ward\'s: {len(model.void)} empty cells.',
        '  The .nbt and .mcstructure tiles hold them as structure void, so a structure block paste or',
        '  /structure load keeps ward 1\'s wall and towers.',
        '  The .litematic holds them as air: paste it with Litematica\'s replace behaviour set to "None"',
        '  (only into air) or it clears ward 1\'s wall and towers. Nothing of the ward is in those columns',
        f'  from Y {WALK_Y - 1} (ward 1\'s curtain foundation) up; below that the ward\'s ground pad is left out',
        f'  too, except the Kiln house vault\'s ceiling at Y {WALK_Y - 2}.',
    ]


def check_views(res, w, out='out'):
    """Two check renders of the exported build (`w`, ward 1's wall left out), world-true: the
    design frame (+x west, +z south) is placed mirrored, so it is drawn mirrored
    (castlekit/handed.py camera()), as the 3D viewer shows the files. The whole ward, and its
    vault level."""
    g = res['g']
    st = Style(label_size=LABEL_SIZE, label_gap=12, glow=0.3)
    rose = H.rose(res['wd'].rose())          # design directions named for +x west
    gate = res['info']['gate']
    lo_y = min(p[1] for p in w.blocks)
    render(w, H.camera(iso('front-right')), f'{out}/ward_dye_export_iso.png', scale=VIEW_SCALE, style=st,
           title='Färgargården as exported, at its site west of ward 1 (from the north-west)',
           note=(f'Everything in the files: the north, south and west curtains with the wall gate, the two new corner '
                 f'towers, lanes, garden, pens, Kiln house, apiary, Dyehouse and their vaults.\nLeft out: the shared east '
                 f'wall and its two towers (ward 1\'s, already standing at {wxr(-4, 3)}). World X = {WORLD_X0} - design x, '
                 f'Z = {WORLD_Z0} + design z; walking level Y {WALK_Y}.'),
           compass=rose,
           labels=[L(f'Gate: wall gate in the west curtain, {wxr(46, 49)}, {wzr(gate[0][1], gate[-1][1])}',
                     (gate[-1][0] + 1, g + 2, gate[-1][1] + 0.5), 'right'),
                   L(f'Dyehouse {wxr(34, 43)}', (39, g + 8, 24), 'right'),
                   L(f'Kiln house {wxr(4, 13)}', (8, g + 6, 22), 'left'),
                   L(f'Apiary {wxr(16, 31)}: gate north, lean-to west', (22.5, g + 5, 22.5), 'left'),
                   L('Sheep pens (16, two rows of 8)', (36, g, 52), 'right'),
                   L(f'Shared wall: ward 1\'s, not in the files ({wxr(-2, 1)})', (2, g, 40), 'left'),
                   L(f'North-west corner tower {wxr(44, 51)}, {wzr(-4, 3)}', (48, g + 13, -1), 'right')])
    under = World()
    for p, b in w.blocks.items():
        if p[1] <= g - 3:
            under.blocks[p] = b
    render(under, H.camera(iso('front-right', pitch=50)), f'{out}/ward_dye_export_vaults.png', scale=VIEW_SCALE,
           style=st, compass=rose,
           title=f'Färgargården as exported: the vault level (everything above Y {WALK_Y - 3} taken off)',
           note=(f'The three standard chunk vaults in the files, all on the middle row ({wzr(16, 31)}): the Kiln house\'s '
                 f'({wxr(0, 15)}) and the Dyehouse\'s two side by side ({wxr(16, 47)}).\nTheir floor slab, '
                 f'Y {lo_y + WALK_Y - g}, is the lowest row; dig to it.'),
           labels=[L(f'Dyehouse vault {wxr(32, 47)}', (40, g - 4, 24), 'right'),
                   L(f'Second Dyehouse vault, under the apiary {wxr(16, 31)}', (24, g - 4, 24), 'right'),
                   L('Joined hall under the lane', (31.5, g - 6, 20), 'right'),
                   L(f'Kiln house vault {wxr(0, 15)}', (8, g - 4, 24), 'left')])


def main(out='out/' + NAME):
    res = K.build()
    place = placement(res)
    w, left_out = files_world(res)
    void = void_cells(res, w)
    res_files = export(w, os.path.join(out, NAME), FORMATS, placement=place, name=NAME,
                       author=AUTHOR, title='Färgargården, the dye ward (whole ward, at its site)',
                       note=('Greymantle dye ward Färgargården, 3 x 4 plots (layout v5), at its site west of ward 1 '
                             f'(X {WORLD_X0} - design x, Z {WORLD_Z0} + design z, mirrored east-west): the Kiln house, the '
                             'Dyehouse and their standard chunk vaults, the apiary on the middle plot; the shared east wall and its towers are ward 1\'s '
                             'and left out. Walking level Y 93.'),
                       quiet=True, void=void)
    m = res_files['model']
    txt = os.path.join(out, NAME + '_placement.txt')
    with open(txt, encoding='utf-8') as f:
        lines = f.read().split('\n')
    lines[1:1] = note_lines(res, m, dict(m.unmapped), left_out)
    with open(txt, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    check_views(res, w)
    print(f'{len(res["world"].blocks)} world blocks, {left_out} left out (ward 1\'s wall), {len(m.states)} exported, '
          f'box {m.min}..{m.max}' + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    return res_files


if __name__ == '__main__':
    main(*sys.argv[1:2])
