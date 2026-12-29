"""Mini gate between wards: the builders (kit code) for mini_gate.py and
mini_gate_export.py.

The question: if ward 1's wall is built before the castle is finished and a
second ward is added later, does the old wall (and its towers) come down, or does
it stay as an inner wall with small gate buildings between the wards? This kit
draws the "keep it as an inner wall" answer: a small gate through ward 1's
east curtain on a plot seam, so the passage is the 4-wide lane between two plots
of ward 1 carried on through the wall into the matching lane of ward 2.

Three ways to make the gate (all PROPOSALS):

    A  seam-tower conversion (`convert_seam_tower`): the east seam tower as built
       (`seam_right`, castlekit form tower_seam) becomes the gate. Its ground storey
       is already a 2-wide room on the lane's centre line with a 2-wide door at the
       end of the lane, so the gate is: the outer (old field) face opened to match,
       both faces given the gatehouse's arch, the ground-storey ladder taken out and
       its hole in the floor closed. Nothing is torn down; the walk and the upper
       storey are untouched.
    B  gate tower (`gate_tower`): a new 8 x 4 two-storey gate block in the curtain
       band on a plot seam with no tower, a 4-wide passage (the gatehouse's width,
       the lane's width) under the walk, the walk running through its upper storey.
    B2 wall gate (`wall_gate`): the plainest form, a 4-wide arched passage cut
       through the curtain, the walk carried over it on the curtain itself; the
       curtain's field face (plinth, the buttress in front of it) cleared in front of it.

The wall is ward 1's curtain as built: Ward.build takes the ward file's curtain variant,
"railed" (USER, Dec 2026: the wall rounds 1 to 7, approved as the main design; the stone
wall rail "buttressed_wallrail" and "buttressed" from #104 before), so the stretches and
every before / after count include it; its walk is at g + 7 (Ward.ring_p, used here for
every proportion).

Everything is drawn in the ward's design frame (wards/v10_ward.json) with the
castle kit's side frame of the east curtain: u along the side (ward z - 22),
d from the field face into ward 1 (d 0 the old field face, d 3 the inner face,
d < 0 outside, i.e. ward 2). y 0 is the walking level (ward g 9 = world Y 93).

Source tags on every constant: USER (stated by the user), CODE / FILE (read from the
ward and style data), COUNT (derived from other numbers), ESTIMATE (a proposal).
"""
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CASTLE = os.path.dirname(HERE)                          # scenes/greymantle
sys.path.insert(0, CASTLE)
sys.path.insert(0, os.path.dirname(os.path.dirname(CASTLE)))

from blockrender import World                           # noqa: E402
from blockrender.export import Placement                # noqa: E402
from castlekit import Ward, Canvas, parts as P          # noqa: E402

# ---------------------------------------------------------------- ward and wall (data)
WARD = 'v10_ward'       # FILE: ward 1's settled layout
SIDE = 'right'          # CODE: the ward's right side = design +x = EAST (Ward.rose());
                        # the only seam tower that opens onto a lane: the west one backs
                        # onto the 3-plot animal pens, the back one onto the 3-plot food farm
TOWER_ID = 'seam_right'  # FILE: the east seam tower (on seam 2, dark colourway)
TOWER_SEAM = 2          # FILE: seam 2 = between plots (3, 1) lava house and (3, 2) farmhouse
GATE_SEAM = 1           # ESTIMATE: B / B2 shown on seam 1 = between plots (3, 0) stonemason and
                        # (3, 1) lava house (seam 3, farmhouse | food farm, works the same)
PLOT = 16               # USER: plots are 16 x 16
BORDER = 2              # USER: 2-block border on every side of a plot
LANE_W = 2 * BORDER     # COUNT: 4-wide lane between two plots (2 + 2 borders)
# The curtain (style greymantle.json, USER v5): 4 thick, d 0 parapet, d 1..2 walk,
# d 3 railing, walk at g + 6 (ward 1's railed curtain: g + 7, Ward.ring_p), solid under the walk.
FACE_OUT = 2            # FILE (buildings/curtain.json): ward 1 builds the curtain's
                        # "railed" field face (USER, Dec 2026): a battered cobblestone
                        # plinth 1 out and stepped buttresses every 10 (world coordinates ending
                        # in 0, one in front of each seam passage), 2 out at their foot; the
                        # field-face texture adds blocks at most this far out (d -2..-1)

# ---------------------------------------------------------------- passage (both forms)
PASS_H = 4              # CODE: the style's clear storey (4) = the gatehouse's opening height;
                        # the arch's springers fill the top row's outer blocks, so a rider
                        # on a horse has 3 clear rows (COUNT), as through the gatehouse
PORTCULLIS = True       # ESTIMATE: a raised-portcullis row of iron bars 1 in from the ward-2
                        # face, as the gatehouse (decoration: bars do not move)
FENCE_GATES = True      # ESTIMATE: a row of spruce fence gates across the passage: they keep
                        # animals and mobs from walking through, open by hand (even mounted),
                        # no redstone, the animal pens' gate block (Bedrock-safe)
TORCH_Y = 2             # CODE: wall torches 2 up beside each arch, as the gatehouse

# ---------------------------------------------------------------- A: seam-tower conversion
A_PASS_W = 2            # COUNT: the seam tower is 4 wide with 1-thick walls, so its ground
                        # storey is 2 wide inside, on the lane's centre line; its ground door
                        # (as built) is already 2 wide there
A_GATE_D = 0            # ESTIMATE: the fence gates on the old field-face line (d 0), inside
A_TORCH_D = 1           # ESTIMATE: one more torch inside the passage, on its south wall

# ---------------------------------------------------------------- B: gate tower
B_PASS_W = 4            # USER (gatehouse v2: "gate opening 4 wide"): = the lane width
B_PIER = 2              # ESTIMATE: 2-thick piers either side of the passage
B_LEN = B_PASS_W + 2 * B_PIER   # COUNT: 8 along the wall (the band is 4 deep: d 0..3)
B_STOREYS = 2           # ESTIMATE: as the seam tower (deck g + 12): passage + gate room
B_GATE_D = 2            # ESTIMATE: fence gates on d 2 (ward-1 half of the passage)
B_MACHICOLATION = True  # ESTIMATE: corbelled parapet over the passage on both faces, over the
                        # lane only (6+ up: the ward's OVERHEAD rule is 4)
B_SLIT_H = 2            # CODE: the style's window height for the gate room's slits

# ---------------------------------------------------------------- ward 2 (staked, context)
WARD2_PLOTS = (2, 4)    # ESTIMATE: ward 2 = 2 x 4 plots (32 x 64) east of ward 1, the same new
                        # land as the recorded push-out "usually 2 = 32"
WARD2_COLOURWAY = 'light'   # ESTIMATE: ward 2's new towers (ward 1's NE / SE are dark / light)
B_COLOURWAY = 'light'   # ESTIMATE: the new gate tower (the seam tower next to it is dark)

LIGHT_SOURCES = {'torch': 14, 'wall_torch': 14, 'lantern': 15}   # Minecraft block light


# ================================================================= frames
def ward():
    return Ward(WARD)


def seam_u(wd, seam):
    """u of the plot seam before plot `seam` along the east side (first column after it)."""
    return wd.seam_u(SIDE, seam)


def canvas(w, wd, roles):
    """The east curtain's side frame on World w: local (u, y, d)."""
    return Canvas.side(w, wd.ring, SIDE, wd.g, roles)


def ward_xz(wd, u, d):
    """Side frame (u, d) -> ward block (x, z)."""
    xz, _, _ = P.side_frame(wd.ring, SIDE)
    return xz(u, d)


def local_placement(wd, seam):
    """A game-true local frame for the module views: x along the wall with north on the
    right seen from ward 2 (local x = seam z - 1 - ward z, so the seam lies between local
    x -1 and 0), z = d (z 0 the old field face, ward 2 at negative z, ward 1 at positive
    z), y 0 the walking level. A mirror and a quarter turn of the design frame (which the
    library would otherwise draw mirrored: castlekit/handed.py)."""
    zs = wd.ring[2] + seam_u(wd, seam)          # ward z of the seam's first column
    xf = wd.ring[1]                             # the east field face, ward x 89
    return Placement(offset=(zs, -wd.g, xf + 1), rotate=1, mirror_x=True)


def local_pt(wd, seam):
    """Continuous ward-frame point -> the local frame of local_placement."""
    zs = wd.ring[2] + seam_u(wd, seam)
    xf = wd.ring[1]
    return lambda q: (zs - q[2], q[1] - wd.g, xf + 1 - q[0])


def side_pt(wd):
    """Continuous side-frame point (u, y, d) -> ward frame (for labels)."""
    c = canvas(World(), wd, None)
    return lambda u, y, d: c.point(u, y, d)


ROSE = {'+x': 'N', '-z': 'E', '-x': 'S', '+z': 'W'}     # local frame directions


# ================================================================= bases
def tower_box(wd):
    """Side-frame box (u0, u1, d0, d1) of the east seam tower."""
    b = wd.building(TOWER_ID)
    u, h = b.m['u'], b.m['width'] // 2
    return u - h, u + h - 1, -b.m['proj'], wd.ring_p().wall_thick - 1


def stretch(wd, seam, half=14, out=8, inn=8, pads=True, ids=(TOWER_ID,), skip=None):
    """A stretch of the east curtain round a seam, as built: the ward's curtain (and the
    seam tower, when ids has it) cut to u seam-half..seam+half-1, with ground on both
    sides: ward 1's pads and gravel lanes from the ward build, and ward 2's (a grass pad
    with the matching gravel lane) staked outside, d -out..-1. skip: side-frame boxes
    (u0, u1, d0, d1) the curtain leaves to a new gate. Returns (world, own, infos)."""
    if skip:
        rb = wd.ring_boxes
        extra = [_ward_box(wd, b) for b in skip]
        wd.ring_boxes = lambda: rb() + extra
    w, own, infos, _ = wd.build(ids=list(ids), curtain=True, pads=pads)
    if skip:
        del wd.ring_boxes
    us = seam_u(wd, seam)
    u0, u1 = us - half, us + half - 1
    keep = {ward_xz(wd, u, d) for u in range(u0, u1 + 1) for d in range(-out, wd.ring_p().wall_thick + inn)}
    for pos in list(w.blocks):
        if (pos[0], pos[2]) not in keep:
            del w.blocks[pos]
    ward2_ground(w, wd, range(u0, u1 + 1), range(-out, 0))
    base = wd.style.roles()('base')
    for x, z in keep:                       # the row under the wall's own foundation
        if w.get(x, wd.g - 2, z) is None:
            w.put(x, wd.g - 2, z, base)
    for k in list(own):
        own[k] = {q for q in own[k] if q in w.blocks}
    return w, own, infos


def _ward_box(wd, b):
    u0, u1, d0, d1 = b
    pts = [ward_xz(wd, u, d) for u in (u0, u1) for d in (d0, d1)]
    return P.bbox(pts)


def lane_us(wd):
    """Every u of the east side that lies in a lane between two plots (both wards share
    the plot grid along this side)."""
    out = set()
    for s in range(1, wd.n[1]):
        us = seam_u(wd, s)
        out |= set(range(us - BORDER, us + BORDER))
    return out


def ward2_ground(w, wd, us, ds):
    """Ward 2's ground outside the east curtain on (u, d) cells: the pad (grass) with the
    gravel lane on the plot seams, one row of dirt under it. Leaves any block alone."""
    roles = wd.style.roles()
    lanes = lane_us(wd)
    g = wd.g
    for u in us:
        for d in ds:
            x, z = ward_xz(wd, u, d)
            if w.get(x, g - 1, z) is None:
                w.put(x, g - 1, z, roles('lane') if u in lanes else roles('pad'))
            if w.get(x, g - 2, z) is None:
                w.put(x, g - 2, z, 'dirt')


# ================================================================= A: seam-tower conversion
def convert_seam_tower(w, wd):
    """Turn the east seam tower (already in w) into a mini gate: see the module doc.
    Returns info (passage box, label points) in the side frame."""
    b = wd.building(TOWER_ID)
    p = wd.ring_p()
    c = canvas(w, wd, b.roles)
    u0, u1, d0, d1 = tower_box(wd)
    pu0, pu1 = u0 + 1, u1 - 1                    # the 2-wide inside = the passage
    assert pu1 - pu0 + 1 == A_PASS_W
    walk = p.wall_walk
    # 1. the ground storey's ladder out (it stands in the passage), its floor hole closed
    slab = p.slab_rows(1)
    ladder = None
    for u in range(pu0, pu1 + 1):
        for d in range(d0 + 1, d1):
            for y in range(0, walk):
                bl = c.get(u, y, d)
                if bl is not None and bl.name == 'ladder':
                    c.remove(u, y, d)
                    ladder = (u, d)
    if ladder:
        for y in slab:
            c.put(ladder[0], y, ladder[1], 'floor')
    # 2. both faces opened to the passage width, PASS_H high, with the gatehouse's arch;
    #    the inner face's old door pair and its head go
    for df in (d0, d1):
        c.clear(pu0, 0, df, pu1, PASS_H - 1, df)
        P.arch(c, pu0, pu1, 0, PASS_H, df, ring='accent_a', key='feature',
               springer='accent_b_stairs', teeth='bars')
    ceiling(c, p, pu0, pu1, d0 + 1, d1 - 1)
    # 3. raised portcullis 1 in from the ward-2 face; fence gates on the old field face
    if PORTCULLIS:
        for u in range(pu0, pu1 + 1):
            c.put(u, PASS_H - 1, d0 + 1, 'bars')
    if FENCE_GATES:
        for u in range(pu0, pu1 + 1):
            c.put(u, 0, A_GATE_D, 'timber_gate', facing='-z')
    # 4. light: torches beside both arches (outside) and one inside
    for df, out, wall in ((d0, -1, '+z'), (d1, 1, '-z')):
        for u in (u0, u1):
            P.torch(c, u, TORCH_Y, df + out, wall)
    P.torch(c, pu1, TORCH_Y, A_TORCH_D, '+x')
    pt = side_pt(wd)
    return dict(
        box=(u0, u1, d0, d1), passage=(pu0, pu1, d0, d1), opening=(A_PASS_W, PASS_H),
        ladder=ladder, walk=walk,
        pts=dict(arch_out=pt(pu0 + 1, PASS_H + 0.5, d0), arch_in=pt(pu0 + 1, PASS_H + 0.5, d1 + 1),
                 gates=pt(pu0 + 1, 0.5, A_GATE_D + 0.5), bars=pt(pu0 + 1, PASS_H - 0.5, d0 + 1.5),
                 patch=pt(ladder[0] + 0.5, slab[-1] + 1, ladder[1] + 0.5) if ladder else None,
                 walk_door=pt(u0, walk + 1.5, 1.5), walk_door2=pt(u1 + 1, walk + 1.5, 1.5),
                 deck=pt(pu0 + 1, b_top(wd) + 1, d0 + 1), torch_in=pt(pu1 + 0.5, TORCH_Y + 0.5, A_TORCH_D + 0.5),
                 lane1=pt(pu0 + 1, 0, d1 + 4), lane2=pt(pu0 + 1, 0, d0 - 4),
                 floor=pt(pu0 + 1, 0, (d0 + d1 + 1) / 2)))


def b_top(wd):
    p = wd.ring_p()
    return wd.building(TOWER_ID).m['storeys'] * p.storey - 1


def diff(before, after):
    """(removed, added, changed) between two Worlds: positions only in before, only in
    after, and in both with a different block."""
    rb, ra = before.blocks, after.blocks
    removed = {q for q in rb if q not in ra}
    added = {q for q in ra if q not in rb}
    changed = {q for q in rb if q in ra and rb[q] != ra[q]}
    return removed, added, changed


def change_map(before, after, mark_removed='red_concrete', mark_new='lime_concrete'):
    """The after World with every new or replaced block drawn in `mark_new` and every
    removed one put back in `mark_removed` (for the before / after sheet)."""
    removed, added, changed = diff(before, after)
    w = World()
    w.blocks = dict(after.blocks)
    for q in added | changed:
        if after.blocks[q].name in ('torch', 'wall_torch'):
            continue                       # torches stay torches (they read as markers)
        w.put(*q, mark_new)
    for q in removed:
        w.put(*q, mark_removed)
    return w


# ================================================================= B: gate tower / B2: wall gate
def gate_box(wd, seam, form='tower'):
    us = seam_u(wd, seam)
    return (us - B_LEN // 2, us + B_LEN // 2 - 1, 0, wd.ring_p().wall_thick - 1)


def gate_tower(w, wd, seam, roles=None):
    """B: an 8 x 4 two-storey gate tower in the curtain band on `seam` (the curtain must
    leave its columns free: stretch(..., skip=[gate_box(...)]))."""
    p = wd.ring_p()
    roles = roles or wd.style.roles(B_COLOURWAY)
    c = canvas(w, wd, roles)
    u0, u1, d0, d1 = gate_box(wd, seam)
    us = seam_u(wd, seam)
    pu0, pu1 = us - B_PASS_W // 2, us + B_PASS_W // 2 - 1
    walk = p.wall_walk
    top = B_STOREYS * p.storey - 1                       # 11: deck walks at 12, as the seam tower
    P.foundation(c, P.cells(u0, u1, d0, d1), batter=(0, -1), batter_every=p.batter_every)
    P.shell(c, u0, u1, d0, d1, 0, top, 'wall')
    for k in range(1, B_STOREYS + 1):
        P.floor_slabs(c, u0, u1, d0, d1, p.slab_rows(k), 'floor')
    c.fill(u0, 0, d0, pu0 - 1, p.slab_rows(1)[0] - 1, d1, 'wall')     # solid piers
    c.fill(pu1 + 1, 0, d0, u1, p.slab_rows(1)[0] - 1, d1, 'wall')
    ceiling(c, p, pu0, pu1, d0 + 1, d1 - 1)
    P.band(c, u0, u1, d0, d1, 0, 'base')
    P.band(c, u0, u1, d0, d1, top, 'accent_b')
    P.crenellate_alt(c, u0, u1, d0, d1, top + 1, 'wall')
    P.cap_merlons(c, u0, u1, d0, d1, top + 1, 'trim_slab')
    # the walk runs straight through the upper storey (the gate room)
    for uf in (u0, u1):
        for d in p.walk_rows:
            c.clear(uf, walk, d, uf, walk + p.walk_door_h - 1, d)
        for y in range(walk, walk + p.walk_door_h):
            c.put(uf, y, d0, 'accent_a')
        for d in (d0, *p.walk_rows):
            c.put(uf, walk + p.walk_door_h, d, 'accent_a')
    # ladder from the gate room to the deck, against the field-side wall at the far end
    lu = u1 - 1
    for y in range(walk, top + 1):
        c.put(lu, y, d0 + 1, 'ladder', wall='-z')
    # slits in the gate room over the arch's jambs, both faces
    for df in (d0, d1):
        for u in (pu0 - 1, pu1 + 1):
            P.slit(c, u, walk + 1, df, h=B_SLIT_H)
    _passage(c, pu0, pu1, d0, d1, B_GATE_D)
    if B_MACHICOLATION:
        for df, o, f in ((d0 - 1, -1, '+z'), (d1 + 1, 1, '-z')):
            for u in range(pu0, pu1 + 1):
                c.put(u, top - 1, df, 'accent_a_stairs', facing=f, half='top')
                c.put(u, top, df, 'wall')
                if (u - pu0) % 3 == 0:
                    c.put(u, top + 1, df, 'wall')
                    c.put(u, top + 2, df, 'trim_slab')
    mid = sorted({(pu0 + pu1) // 2, pu0 + pu1 - (pu0 + pu1) // 2})
    for df, o, wall in ((d0, -1, '+z'), (d1, 1, '-z')):
        for u in mid:
            P.banner(c, u, walk + 1, df + o, wall)
    c.put(u0 + 1, walk + 2, d1 - 1, 'torch', wall='+z')       # gate room light
    pt = side_pt(wd)
    return dict(box=(u0, u1, d0, d1), passage=(pu0, pu1, d0, d1), opening=(B_PASS_W, PASS_H),
                top=top, walk=walk,
                pts=dict(arch_out=pt(pu0 + 1, PASS_H + 0.5, d0), arch_in=pt(pu0 + 1, PASS_H + 0.5, d1 + 1),
                         gates=pt(pu0 + 1, 0.5, B_GATE_D + 0.5), bars=pt(pu0 + 1, PASS_H - 0.5, d0 + 1.5),
                         walk_door=pt(u0, walk + 1.5, 1.5), walk_door2=pt(u1 + 1, walk + 1.5, 1.5),
                         deck=pt(u0 + 2, top + 1.5, d0 + 1), mach=pt(pu0 + 2, top, d0 - 1),
                         mach_in=pt(pu0 + 2, top, d1 + 2),
                         room=pt(u0 + 2, walk + 1, d0 + 2), ladder=pt(lu + 0.5, walk + 3, d0 + 1.5),
                         slit=pt(pu0 - 0.5, walk + 2, d0), banner=pt(mid[0] + 0.5, walk + 1, d0 - 1),
                         lane1=pt(pu0 + 1, 0, d1 + 4), lane2=pt(pu0 + 1, 0, d0 - 4),
                         floor=pt(pu0 + 2, 0, (d0 + d1 + 1) / 2)))


def wall_gate(w, wd, seam, roles=None):
    """B2: a 4-wide arched passage straight through the curtain on `seam`; the curtain over
    it (solid rows PASS_H..5) carries the walk unchanged. The curtain's field-face texture
    (the plinth, and the buttress in front of the passage) is taken out in front of the
    passage below the corbelled parapet, and the lane's gravel laid where it stood."""
    p = wd.ring_p()
    roles = roles or wd.style.roles(B_COLOURWAY)
    c = canvas(w, wd, roles)
    us = seam_u(wd, seam)
    pu0, pu1 = us - B_PASS_W // 2, us + B_PASS_W // 2 - 1
    d0, d1 = 0, p.wall_thick - 1
    _clear_face(c, wd, pu0, pu1, d0)
    _passage(c, pu0, pu1, d0, d1, B_GATE_D)
    mid = sorted({(pu0 + pu1) // 2, pu0 + pu1 - (pu0 + pu1) // 2})
    pt = side_pt(wd)
    return dict(box=(pu0 - 1, pu1 + 1, d0, d1), passage=(pu0, pu1, d0, d1),
                opening=(B_PASS_W, PASS_H), walk=p.wall_walk,
                pts=dict(arch_out=pt(pu0 + 1, PASS_H + 0.5, d0), arch_in=pt(pu0 + 1, PASS_H + 0.5, d1 + 1),
                         gates=pt(pu0 + 1, 0.5, B_GATE_D + 0.5), bars=pt(pu0 + 1, PASS_H - 0.5, d0 + 1.5),
                         walk=pt(mid[0] + 0.5, p.wall_walk, 1.5),
                         lane1=pt(pu0 + 1, 0, d1 + 4), lane2=pt(pu0 + 1, 0, d0 - 4),
                         floor=pt(pu0 + 2, 0, (d0 + d1 + 1) / 2)))


def ceiling(c, p, pu0, pu1, d0, d1):
    """Floor blocks from PASS_H up to the first floor slab over the passage, where empty:
    with the ring's walk at g + 7 (curtain variant railed) the walk storey's slab sits a
    row higher than the storey grid's, so the passage keeps its PASS_H headroom."""
    for u in range(pu0, pu1 + 1):
        for d in range(d0, d1 + 1):
            for y in range(PASS_H, p.slab_rows(1)[0]):
                if c.get(u, y, d) is None:
                    c.put(u, y, d, 'floor')


def _clear_face(c, wd, pu0, pu1, d0):
    """Take the curtain's field-face texture (FACE_OUT deep) out in front of a passage
    pu0..pu1, from the lane up to under the parapet's corbels (row wall_walk - 1, kept), and
    put the lane back under it."""
    top = wd.ring_p().wall_walk - 2
    c.clear(pu0, 0, d0 - FACE_OUT, pu1, top, d0 - 1)
    for u in range(pu0, pu1 + 1):
        for d in range(d0 - FACE_OUT, d0):
            c.put(u, -1, d, 'lane')


def _passage(c, pu0, pu1, d0, d1, gate_d):
    """The gatehouse's passage on the side canvas: cut PASS_H high through d0..d1, solid
    lintel rows over it (the wall is solid there already), arches with teeth on both faces,
    raised portcullis, fence gates, torches beside both arches."""
    c.clear(pu0, 0, d0, pu1, PASS_H - 1, d1)
    for df in (d0, d1):
        P.arch(c, pu0, pu1, 0, PASS_H, df, ring='accent_a', key='feature',
               springer='accent_b_stairs', teeth='bars')
    if PORTCULLIS:
        for u in range(pu0, pu1 + 1):
            c.put(u, PASS_H - 1, d0 + 1, 'bars')
    if FENCE_GATES:
        for u in range(pu0, pu1 + 1):
            c.put(u, 0, gate_d, 'timber_gate', facing='-z')
    for df, out, wall in ((d0, -1, '+z'), (d1, 1, '-z')):
        for u in (pu0 - 1, pu1 + 1):
            P.torch(c, u, TORCH_Y, df + out, wall)


# ================================================================= checks
SOLID_PASS = ('air', 'torch', 'wall_torch', 'iron_bars', 'spruce_fence_gate', 'ladder',
              'lantern', 'red_banner')


def light_levels(w, cells, radius=15):
    """Block light (Minecraft rule: a source's level drops 1 per block of taxicab distance
    through non-opaque cells) at each cell of `cells` [(x, y, z)], from the torches and
    lanterns in w. Opaque = any block not in SOLID_PASS."""
    from collections import deque
    srcs = [(q, LIGHT_SOURCES[b.name]) for q, b in w.blocks.items() if b.name in LIGHT_SOURCES]
    best = {}
    for q0, lv in srcs:
        seen = {q0: lv}
        dq = deque([q0])
        while dq:
            q = dq.popleft()
            v = seen[q]
            if v <= 1:
                continue
            for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                n = (q[0] + dx, q[1] + dy, q[2] + dz)
                b = w.blocks.get(n)
                if b is not None and b.name not in SOLID_PASS:
                    continue
                if seen.get(n, 0) >= v - 1:
                    continue
                seen[n] = v - 1
                dq.append(n)
        for q, v in seen.items():
            if v > best.get(q, 0):
                best[q] = v
    return {q: best.get(q, 0) for q in cells}


def passage_cells(wd, info, y_top=None):
    """Ward-frame air cells of the passage floor-level walking space (y 0 and 1)."""
    pu0, pu1, d0, d1 = info['passage']
    out = []
    for u in range(pu0, pu1 + 1):
        for d in range(d0, d1 + 1):
            x, z = ward_xz(wd, u, d)
            out += [(x, wd.g, z), (x, wd.g + 1, z)]
    return out


def clear_rows(w, wd, info):
    """Clear rows over the passage floor on every passage column, counting fence gates as
    passable: min over the passage of the free rows from y 0 up."""
    pu0, pu1, d0, d1 = info['passage']
    res = []
    for u in range(pu0, pu1 + 1):
        for d in range(d0, d1 + 1):
            x, z = ward_xz(wd, u, d)
            n = 0
            while n < 10:
                b = w.get(x, wd.g + n, z)
                if b is not None and b.name not in ('spruce_fence_gate', 'torch', 'wall_torch'):
                    break
                n += 1
            res.append(n)
    return min(res), max(res)


def lane_through(w, wd, info, reach=6):
    """True if the passage lines up with open lane cells on both sides: the cells straight
    in front of the passage (ward 1 side d d1+1..d1+reach, ward 2 side d0-reach..d0-1) at the
    walking level are free and stand on gravel (the lane)."""
    pu0, pu1, d0, d1 = info['passage']
    lanes = lane_us(wd)
    for u in range(pu0, pu1 + 1):
        if u not in lanes:
            return False
        for d in list(range(d1 + 1, d1 + reach + 1)) + list(range(d0 - reach, d0)):
            x, z = ward_xz(wd, u, d)
            if w.get(x, wd.g, z) is not None and w.get(x, wd.g, z).name not in ('torch', 'wall_torch'):
                return False
            gb = w.get(x, wd.g - 1, z)
            if gb is None or gb.name != 'gravel':
                return False
    return True


def walk_continuous(w, wd, u0, u1):
    """True if the curtain walk (d 1..2) is open and floored at the walk (g + 7) for every u in u0..u1."""
    p = wd.ring_p()
    for u in range(u0, u1 + 1):
        for d in p.walk_rows:
            x, z = ward_xz(wd, u, d)
            yw = wd.g + p.wall_walk
            if w.get(x, yw - 1, z) is None:
                return False
            for y in (yw, yw + 1):
                b = w.get(x, y, z)
                if b is not None and b.name not in ('ladder', 'torch', 'wall_torch'):
                    return False
    return True


# ================================================================= ward 2 (staked)
def ward2(wd):
    """Ward 2 as a second Ward on the same plot grid: WARD2_PLOTS plots east of ward 1,
    sharing ward 1's east curtain as its west side (not rebuilt), new curtain on its north,
    south and east sides, new corner towers on its two east corners (ward 1's NE and SE
    corner towers are its west corners), a seam tower on the middle of its east side (68
    long > the spec's 48 between towers). Every new piece is a PROPOSAL."""
    w2 = copy.copy(wd)
    w2.data = copy.deepcopy(wd.data)
    ni, nj = WARD2_PLOTS
    w2.origin = (wd.grid_box[1] + 1, wd.origin[1])
    w2.n = (ni, nj)
    x0, z0 = w2.origin
    w2.grid_box = (x0, x0 + w2.plot * ni - 1, z0, z0 + w2.plot * nj - 1)
    out = w2.data['curtain']['offset_out']
    gb = w2.grid_box
    w2.ring = (gb[0] - out, gb[1] + out, gb[2] - out, gb[3] + out)
    w2.data['grid']['plots'] = [ni, nj]
    w2.data['curtain']['sides'] = ['front', 'back', 'right']
    w2.data['curtain']['colourway'] = WARD2_COLOURWAY
    keep = {'corner_fr', 'corner_br', 'seam_right'}
    w2.data['buildings'] = [dict(b, colourway=WARD2_COLOURWAY) for b in wd.data['buildings']
                            if b['id'] in keep]
    w2.placements = {p['id']: p for p in w2.data['buildings']}
    for k in ('_tower_boxes',):
        w2.__dict__.pop(k, None)
    old = [wd.canvas(World(), i, wd.building(i)).box(*wd.building(i).footprint())
           for i in ('corner_fr', 'corner_br', TOWER_ID)]
    own_rb = Ward.ring_boxes.__get__(w2)
    w2.ring_boxes = lambda: own_rb() + old
    return w2


def merge(base, extra):
    """Put extra's blocks into base where base has none."""
    for q, b in extra.blocks.items():
        if q not in base.blocks:
            base.blocks[q] = b
