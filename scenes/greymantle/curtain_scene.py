"""Ward 1's curtain wall, the main design (curtain variant 'railed', USER, Dec 2026:
the wall rounds 1 to 7): the front run of ward 1's ring between the north-west
corner tower and the gatehouse, ground to lanterns, with the whole corner tower
and the whole gatehouse (both in their matching railed variants).

    python scenes/greymantle/curtain_scene.py
    python -m blockrender scenes/greymantle/curtain_scene.py

Why this run: it is the longest free run of the front wall (design x 29..56,
world X 2645..2672), it holds the lantern posts on X 2650, 2660 and 2670 (a
buttress under each), the block posts on X 2645, 2655 and 2665 and a slit in
every bay, and the corner tower at its west end is where the walk is reached.

Writes (all world-true through castlekit/handed.py: west on the right from the
field side):

    out/curtain_iso_field.png   from the field side (north-west), full height
    out/curtain_iso_ward.png    from the ward side (south-east): walk, inner railing, ladder
    out/curtain_front.png       front (field) elevation, world X / Y rulers
    out/curtain_cut_lantern.png section through a lantern post and its buttress
    out/curtain_cut_block.png   section through a block post and the slit under it
    out/curtain_cuts.png        the two sections side by side
    out/curtain_plan.png        plan cut just above the walk
    out/curtain_3d/curtain.litematic / .nbt / _viewer.html / _blocks.json /
        _placement.txt          the section in world coordinates

The blocks come from ward 1 (wards/v10_ward.json), which builds the ring from
curtain.mason.yaml and the gatehouse from gatehouse.mason.yaml; this scene only
crops and draws.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import World, Block, render, iso, ortho, Style   # noqa: E402
from blockrender.export import export                            # noqa: E402
from castlekit import Ward                                       # noqa: E402
from castlekit import handed as H                                # noqa: E402
from check_identity import RING_IDS                              # noqa: E402

WARD = 'v10_ward'
RUN_X = (29, 56)          # DERIVED (ward file): the free front run between the corner tower
                          # (design x 19..28 with its head) and the gatehouse (57..70)
CONTEXT_X = (19, 71)      # DERIVED (view only): the whole corner tower and the whole gatehouse
TOWER_CUT = (24, 21)      # ESTIMATE (view only): ward-side iso: the corner tower's blocks with design
                          # x >= 24 and z >= 21 (its south-east part) cut away to show the ladder
FIELD_OUT = 4             # DERIVED: rows in front of the field face kept (gate towers 3 out, heads 4)
WARD_IN = 7               # DERIVED (view only): rows behind the field face kept (wall 4, tower and
                          # gatehouse to 6 with their heads)
BLOCK_GRID = 5            # USER: block posts on world X ending in 5
LANTERN_GRID = 10         # USER: lantern posts on world X ending in 0
LANTERN_TOP = 4           # USER: the lantern at walk + 4 (the form sets the blocks)
GROUND_PAD = 3            # ESTIMATE (view only): grass strip around the section, in blocks
GROUND_BLOCK = 'grass_block'   # ESTIMATE (view only): the ground drawn for context, not exported
CUT_LANTERN_X = 44        # DERIVED: design x of world X 2660, a lantern post over a buttress
CUT_BLOCK_X = 39          # DERIVED: design x of world X 2655, a block post over a slit
PLAN_CUT = 1              # ESTIMATE (view only): the plan keeps the towers up to walk + 1
LABEL_SIZE = 26           # ESTIMATE (view only): label font px
ISO_SCALE = 40            # ESTIMATE (view only): px per block, isometric views
ELEV_SCALE = 36           # ESTIMATE (view only): px per block, front elevation
CUT_SCALE = 64            # ESTIMATE (view only): px per block, sections
PLAN_SCALE = 34           # ESTIMATE (view only): px per block, plan
ISO_YAW = 24              # ESTIMATE (view only): turn toward the long face
ISO_PITCH = 20            # ESTIMATE (view only): low enough to see the buttresses and corbels
WARD_PITCH = 36           # ESTIMATE (view only): higher, to see along the walk
STYLE = dict(ao=0.35, ao_width=0.5, sky=0.5, sky_full=14, sky_span=2)
                          # ESTIMATE (view only): soft edge shading; sky_full 14: the face under the
                          # corbel overhang keeps full brightness, as in the game (the mockups' look)
FORMATS = ('litematic', 'nbt', 'html', 'json')
AUTHOR = 'modular-castle'
OUT = 'out'
NAME = 'curtain'
EXPORT_DIR = os.path.join(OUT, NAME + '_3d')


def crop(w, keep):
    out = World()
    out.blocks = {p: b for p, b in w.blocks.items() if keep(*p)}
    return out


def with_ground(w, g, x0, x1, z0, z1):
    """A copy of w with a grass strip on the ground row (y = g - 1) where it is empty."""
    out = World()
    out.blocks = dict(w.blocks)
    gb = Block(GROUND_BLOCK)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            out.blocks.setdefault((x, g - 1, z), gb)
    return out


def sheet(paths, out, title):
    from PIL import Image, ImageDraw
    from blockrender.render import font
    ims = [Image.open(p).convert('RGB') for p in paths]
    w = sum(i.width for i in ims)
    h = max(i.height for i in ims)
    head = 90
    S = Image.new('RGB', (w, head + h), (236, 233, 226))
    ImageDraw.Draw(S).text((30, 24), title, fill=(30, 30, 30), font=font(40))
    x = 0
    for im in ims:
        S.paste(im, (x, head + h - im.height))      # bottoms aligned
        x += im.width
    S.save(out)
    print(f'wrote {out}  {S.width}x{S.height}')
    return out


def main():
    wd = Ward(WARD)
    w, own, infos, _ = wd.build(ids=RING_IDS, curtain=True)
    spec = wd.curtain_spec()
    title = spec.data['variants'][spec.variant].get('title', spec.variant)
    rz0 = wd.ring[2]                     # field face plane (design z)
    g = wd.g
    p = wd.ring_p()
    walk = g + p.wall_walk               # first air row above the walk (the walk's top face)
    dy = wd.dy()
    X = lambda x: wd.xz(x, rz0)[0]       # noqa: E731
    Y = lambda y: y + dy                 # noqa: E731
    x0, x1 = CONTEXT_X
    r0, r1 = RUN_X
    z0, z1 = rz0 - FIELD_OUT, rz0 + WARD_IN
    sec = crop(w, lambda x, y, z: x0 <= x <= x1 and z0 <= z <= z1 and y >= g - 1)
    lit = [x for x in range(r0, r1 + 1) if X(x) % LANTERN_GRID == 0]
    blk = [x for x in range(r0, r1 + 1) if X(x) % BLOCK_GRID == 0 and x not in lit]
    assert X(CUT_LANTERN_X) in [X(x) for x in lit] and CUT_BLOCK_X in blk, (lit, blk)
    tx0, tx1, tz0, tz1 = infos['corner_fl']['footprint']
    ttop = g + infos['corner_fl']['top']             # the tower's deck row
    gT = infos['gatehouse']['T']
    gx = infos['gatehouse']['passage']
    gxc = (gx[0] + gx[1] + 1) / 2
    pad = GROUND_PAD
    shown = with_ground(sec, g, x0 - pad, x1 + pad, z0 - pad, z1 + pad)
    st = Style(label_size=LABEL_SIZE, label_gap=12, **STYLE)
    rose = H.rose(wd.rose())
    d = rz0 - 1                          # the parapet plane (corbelled 1 out)
    lantern_y = walk + LANTERN_TOP
    lx = ', '.join(str(X(x)) for x in lit)
    bx = ', '.join(str(X(x)) for x in blk)
    note = (f'Ward 1 front wall, design x {r0}..{r1} (world X {X(r0)}..{X(r1)}), with the north-west '
            f'corner tower and the gatehouse; walk top Y {Y(walk)} (g + {p.wall_walk}, counted), '
            f'ground Y {Y(g)}; lantern posts on X {lx}, block posts on X {bx}.')
    slit = (lit[0] + lit[1]) // 2        # the slit in the first full bay (under a block post)
    outs = []

    # --- field-side iso (from the north-west: corner tower on the right, gatehouse on the left;
    # labels on the left point at the east (gate) half, on the right at the west half)
    labs = [
        H.L('Gatehouse: flat stone-brick deck, railed top, no roof',
            (gxc + 3, g + gT + 1.5, rz0 + 2), 'left'),
        H.L(f'Lantern post on X {X(lit[2])}: deepslate, two deepslate walls, lantern at walk + 4 '
            f'(Y {Y(lantern_y)})', (lit[2] + 0.5, lantern_y + 0.5, d + 0.5), 'left'),
        H.L(f'Block post on X {X(blk[2])} (every 5): one deepslate brick in the rail',
            (blk[2] + 0.5, walk + 1.5, d), 'left'),
        H.L('Parapet on two tiers of polished diorite corbels', (lit[1] + 3.5, walk - 1.5, d), 'left'),
        H.L('Slit 1 x 3, 2 deep, chiseled stone head', (lit[1] + 5.5, g + 3.5, rz0), 'left'),
        H.L('Diorite base course over the cobblestone plinth (no stair cap)',
            (lit[1] + 2.5, g + 1.5, rz0), 'left'),
        H.L('Deepslate brick wall rail, stone parapet row under it',
            (lit[0] + 2.5, walk + 1.6, d + 0.5), 'right'),
        H.L(f'Deepslate buttress under the lantern post on X {X(lit[0])}: diorite where it '
            f'meets the corbels', (lit[0] + 0.5, walk - 0.5, d), 'right'),
        H.L('Long diorite quoin on the buttress, row 2', (lit[0] + 0.5, g + 2.5, d), 'right'),
        H.L(f'Wall: ground Y {Y(g)} to walk Y {Y(walk)} ({p.wall_walk} high), 4 thick',
            (lit[0] + 3.5, g + 4.5, rz0), 'right'),
        H.L('Corner tower: deepslate rail, lantern posts on deepslate feet at the corners',
            (tx0 - 0.5, ttop + 5.4, tz0 - 0.5), 'right'),
        H.L('Diorite corbel ring under a stone parapet', ((tx0 + tx1 + 1) / 2, ttop + 0.5, tz0 - 1),
            'right'),
        H.L('Diorite band level with the wall\'s corbels, slits over diorite sills',
            ((tx0 + tx1 + 1) / 2, g + 6.5, tz0), 'right'),
        H.L('Smooth stone skirt', (tx0 + 2.5, g + 1.25, tz0 - 1), 'right'),
    ]
    path = f'{OUT}/{NAME}_iso_field.png'
    render(H.world(shown), iso('front-right', yaw=ISO_YAW, pitch=ISO_PITCH), path, labels=labs,
           title=f'Curtain wall, field side: {title}', note=note, scale=ISO_SCALE, style=st,
           compass=rose)
    outs.append(path)

    # --- ward-side iso (from the south-east: corner tower on the left, gatehouse on the right),
    # the corner tower's south-east quarter cut away to show the ladder up to the walk
    ctower = set(own['corner_fl'])
    cx_, cz_ = TOWER_CUT
    ward_w = with_ground(crop(sec, lambda x, y, z: (x, y, z) not in ctower or x < cx_ or z < cz_
                              or sec.blocks[(x, y, z)].name == 'ladder'),
                         g, x0 - pad, x1 + pad, z0 - pad, z1 + pad)
    labs = [
        H.L(f'Lantern posts every {LANTERN_GRID} (X {lx}), seen from behind',
            (lit[1] + 0.5, lantern_y + 0.5, d + 0.5), 'right'),
        H.L(f'Block posts between them (X {bx}): a post every {BLOCK_GRID}',
            (blk[1] + 0.5, walk + 1.5, d + 0.5), 'right'),
        H.L(f'Walk on Y {Y(walk)}: 3 wide (the parapet corbelled out)', (lit[1] + 3.5, walk, rz0 + 1.5),
            'right'),
        H.L('Inner railing: stone-brick wall on the walk\'s ward edge',
            (lit[1] + 6.5, walk + 0.8, rz0 + 3.5), 'right'),
        H.L('Gatehouse deck: a second standing area', (gxc + 2, g + gT + 1, rz0 + 3), 'right'),
        H.L('Ladder inside the tower: ground floor, walk and deck', (26.5, walk + 3, 21.2), 'left'),
        H.L('Walk door through the tower at the walk level', (23.5, walk, rz0 + 1.5), 'left'),
        H.L('Corner tower (south-east part cut away)', (20.5, walk + 2, 28), 'left'),
    ]
    path = f'{OUT}/{NAME}_iso_ward.png'
    render(H.world(ward_w), iso('back-left', yaw=ISO_YAW + 10, pitch=WARD_PITCH), path, labels=labs,
           title=f'Curtain wall, ward side: {title}', note=note, scale=ISO_SCALE, style=st,
           compass=rose)
    outs.append(path)

    # --- front (field) elevation, orthographic, world rulers
    DX = lambda v: X(-1 - v)             # noqa: E731  (mirrored block x -> world X)
    labs = [
        H.L(f'Lantern posts on X {lx}: lantern Y {Y(lantern_y)}', (lit[2] + 0.5, lantern_y + 0.5, d),
            'left'),
        H.L(f'Deepslate wall rail, Y {Y(walk + 1)}', (lit[1] + 2.5, walk + 1.5, d), 'left'),
        H.L(f'Deepslate buttresses only under the lantern posts (every {LANTERN_GRID})',
            (lit[2] + 0.5, g + 3.5, rz0 - 1), 'left'),
        H.L(f'Gatehouse deck Y {Y(g + gT + 1)}, its towers\' rail Y {Y(g + infos["gatehouse"]["TT"] + 2)}',
            (gxc + 3, g + gT + 2.5, rz0 - 2), 'left'),
        H.L(f'Block posts on X {bx}: one deepslate brick in the rail', (blk[0] + 0.5, walk + 1.5, d),
            'right'),
        H.L(f'Walk top Y {Y(walk)}', (blk[0] + 0.5, walk - 0.5, d), 'right'),
        H.L('A slit in every bay', (slit + 0.5, g + 3.5, rz0 - 1), 'right'),
        H.L(f'Corner tower deck Y {Y(ttop + 1)}, rail Y {Y(ttop + 2)}', (tx0 + 2.5, ttop + 2.5, tz0 - 1),
            'right'),
    ]
    path = f'{OUT}/{NAME}_front.png'
    render(H.world(shown), ortho('front'), path, labels=labs,
           title=f'Curtain wall, front (field) elevation: {title}',
           note=note + ' Rulers: world X and Y.', scale=ELEV_SCALE, style=st, ruler=True,
           ruler_hmap=DX, ruler_vmap=Y, ruler_htitle='X (world)', ruler_vtitle='Y (world)',
           ruler_every=5)
    outs.append(path)

    # --- sections (seen from the east, field side on the right)
    cuts = []
    for cx, kind in ((CUT_LANTERN_X, 'lantern'), (CUT_BLOCK_X, 'block')):
        cut = with_ground(crop(w, lambda x, y, z: x == cx and z0 <= z <= rz0 + p.wall_thick - 1
                               and y >= g - 1), g, cx, cx, z0 - pad, rz0 + p.wall_thick - 1 + pad)
        labs = [
            H.L(f'Walk on Y {Y(walk)}: 3 wide', (cx + 0.5, walk, rz0 + 1.5), 'left'),
            H.L('Inner railing (stone-brick wall)', (cx + 0.5, walk + 0.9, rz0 + 3.5), 'left'),
            H.L(f'Wall 4 thick (Z {wd.xz(0, rz0)[1]}..{wd.xz(0, rz0 + 3)[1]})',
                (cx + 0.5, g + 3.5, rz0 + 2.5), 'left'),
            H.L(f'Ground Y {Y(g)}, walk {p.wall_walk} above', (cx + 0.5, g, rz0 + 5.5), 'left'),
        ]
        if kind == 'lantern':
            labs += [
                H.L(f'Lantern, Y {Y(lantern_y)} (walk + 4)', (cx + 0.5, lantern_y + 0.4, d + 0.5), 'right'),
                H.L('Two deepslate brick walls', (cx + 0.5, walk + 2.5, d + 0.5), 'right'),
                H.L('Post body: two deepslate bricks (walk, walk + 1)', (cx + 0.5, walk + 1, d + 0.5),
                    'right'),
                H.L('Diorite block where the buttress meets the corbels',
                    (cx + 0.5, walk - 0.5, d + 0.5), 'right'),
                H.L('Deepslate buttress, 1 out up to the corbels', (cx + 0.5, g + 4.5, rz0 - 0.5), 'right'),
                H.L('Long diorite quoin, row 2', (cx + 0.5, g + 2.5, rz0 - 0.5), 'right'),
                H.L('Foot 2 out: deepslate stair on cobblestone', (cx + 0.5, g + 1, rz0 - 1.5), 'right'),
            ]
            t = f'Section through the lantern post on X {X(cx)}'
        else:
            labs += [
                H.L('Block post: one deepslate brick in the rail line',
                    (cx + 0.5, walk + 1.5, d + 0.5), 'right'),
                H.L('Stone parapet row on two diorite corbels', (cx + 0.5, walk - 0.5, d + 0.5), 'right'),
                H.L('Chiseled stone head over the slit', (cx + 0.5, g + 5.5, rz0 + 0.5), 'right'),
                H.L('Slit 1 x 3, 2 deep', (cx + 0.5, g + 3.5, rz0 + 1), 'right'),
                H.L('Diorite base course on the cobblestone plinth', (cx + 0.5, g + 1.5, rz0 + 0.5),
                    'right'),
            ]
            t = f'Section through the block post and the slit on X {X(cx)}'
        path = f'{OUT}/{NAME}_cut_{kind}.png'
        render(H.world(cut), ortho('left'), path, labels=labs, title=t,
               note=f'Slice at world X {X(cx)}, seen from the east: field (north) on the right, ward '
                    f'on the left; rulers world Z and Y',
               scale=CUT_SCALE, style=st, ruler=True, ruler_vmap=Y, ruler_vtitle='Y (world)',
               ruler_hmap=lambda v: wd.xz(0, v)[1], ruler_htitle='Z (world)', ruler_every=2,
               min_long_side=1600)
        cuts.append(path)
        outs.append(path)
    outs.append(sheet(cuts, f'{OUT}/{NAME}_cuts.png',
                      f'Sections: lantern post over a buttress (X {X(CUT_LANTERN_X)}) and block post '
                      f'over a slit (X {X(CUT_BLOCK_X)}); field side right'))

    # --- plan, the towers cut at walk + PLAN_CUT so the ladder shows
    tower = set(own['corner_fl']) | set(own['gatehouse'])
    pl = crop(shown, lambda x, y, z: (x, y, z) not in tower or y <= walk + PLAN_CUT)
    DZ = lambda v: wd.xz(0, v)[1]        # noqa: E731
    mid = slit + 2
    labs = [
        H.L(f'Walk 3 wide (Z {DZ(rz0)}..{DZ(rz0 + 2)})', (mid + 0.5, walk, rz0 + 1.5), 'right'),
        H.L('Inner railing', (mid + 3.5, walk + 1, rz0 + 3.5), 'right'),
        H.L(f'Block post (X {X(blk[0])})', (blk[0] + 0.5, walk + 2, d + 0.15), 'right'),
        H.L(f'Buttress below (2 out at the foot), X {X(lit[0])}', (lit[0] + 0.5, g + 1, rz0 - 2 + 0.5),
            'right'),
        H.L('Ladder shaft to the walk, inside the corner tower (cut at walk + 1)',
            (26.5, walk + 1, 21.9), 'right'),
        H.L('Gatehouse (cut at walk + 1)', (gxc + 3, walk + 1, rz0 + 2), 'left'),
        H.L(f'Lantern post (X {X(lit[2])})', (lit[2] + 0.5, lantern_y + 1, d + 0.5), 'left'),
    ]
    path = f'{OUT}/{NAME}_plan.png'
    render(H.world(pl), ortho('top'), path, labels=labs,
           title=f'Curtain wall, plan: {title}',
           note=f'Top view, field (north) at the bottom, west on the right; towers cut at walk + '
                f'{PLAN_CUT}. Rulers: world X and Z.', scale=PLAN_SCALE, style=st, ruler=True,
           ruler_hmap=DX, ruler_vmap=DZ, ruler_htitle='X (world)', ruler_vtitle='Z (world)',
           ruler_every=5, compass=rose)
    outs.append(path)

    # --- 3D export of the section (no ground), in world coordinates
    res = export(sec, os.path.join(EXPORT_DIR, NAME), FORMATS, placement=wd.placement(), name=NAME,
                 author=AUTHOR, title=f'Curtain wall: {title}',
                 note=f'{note} {wd.summary()}.', quiet=True)
    m = res['model']
    print(f'section: {len(sec.blocks)} blocks in the World, {len(m.states)} exported, world X '
          f'{m.min[0]}..{m.max[0]} Y {m.min[1]}..{m.max[1]} Z {m.min[2]}..{m.max[2]}, paste corner {m.min}'
          + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    return 0


if __name__ == '__main__':
    main()
