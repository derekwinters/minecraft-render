"""Mini gate between wards: the shared geometry (kit code) of the mini gate
module (scenes/greymantle/mini-gate/) and of Järngård's ward 2, which builds
gate B into ward 1's west curtain (scenes/jarngard/ward2/ward2_kit.py).

The question: if ward 1's wall is built before the castle is finished and a
second ward is added later, does the old wall (and its towers) come down, or does
it stay as an inner wall with small gate buildings between the wards? The module
answers "keep it as an inner wall": a small gate through ward 1's east curtain on a
plot seam, so the passage is the 4-wide lane between two plots of ward 1 carried on
through the wall into the matching lane of ward 2. Its three forms are Mason files
(mini_gate.mason.yaml A, mini_gate_b.mason.yaml B, mini_gate_b2.mason.yaml B2); this
kit keeps what places them on the ward: the side frame of a curtain, the seams, the
game-true local frame their files are drawn in, gate B's box, and ward 2 staked
outside the east curtain for the context views (mini_gate_context.py).

Everything is in the ward's design frame (wards/v10_ward.json) with the castle kit's
side frame of a curtain: u along the side (ward z - 22 on the east side), d from the
field face into ward 1 (d 0 the field face, d 3 the inner face, d < 0 outside, i.e.
ward 2). y 0 is the walking level (ward g 9 = world Y 93).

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

# ---------------------------------------------------------------- the gates
B_PASS_W = 4            # USER (gatehouse v2: "gate opening 4 wide"): = the lane width
B_PIER = 2              # ESTIMATE: 2-thick piers either side of gate B's passage
B_LEN = B_PASS_W + 2 * B_PIER   # COUNT: gate B is 8 along the wall (the band is 4 deep: d 0..3)
TOWER_OUT = 2           # FILE (curtain.mason.yaml: the towers stand 2 out): how far a ring tower stands out of the field face
FILE_SHIFT = (14, 0, 8)  # COUNT: a form's Mason file frame = the local frame (local_placement) + this

# ---------------------------------------------------------------- ward 2 (staked, context)
WARD2_PLOTS = (2, 4)    # ESTIMATE: ward 2 = 2 x 4 plots (32 x 64) east of ward 1, the same new
                        # land as the recorded push-out "usually 2 = 32"
WARD2_COLOURWAY = 'light'   # ESTIMATE: ward 2's new towers (ward 1's NE / SE are dark / light)
WARD2_RING = os.path.join(HERE, 'mini_gate_ward2_curtain.mason.yaml')   # ward 2's curtain and towers (Mason)
WARD2_RING_AT = (80, 16)    # FILE: that file's site corner in ward 1's design frame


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


def file_to_ward(wd, seam):
    """A form's Mason file frame -> the ward's design frame: the inverse of
    local_placement (a mirror across a diagonal, its own inverse up to the offset)
    after FILE_SHIFT taken off; the same Placement turns the blocks' facings."""
    zs, g, xf1 = local_placement(wd, seam).offset
    dx, dy, dz = FILE_SHIFT
    return Placement(offset=(xf1 + dz, -g - dy, zs + dx), rotate=1, mirror_x=True)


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


def _ward_box(wd, b):
    u0, u1, d0, d1 = b
    pts = [ward_xz(wd, u, d) for u in (u0, u1) for d in (d0, d1)]
    return P.bbox(pts)


def gate_box(wd, seam, form='tower'):
    us = seam_u(wd, seam)
    return (us - B_LEN // 2, us + B_LEN // 2 - 1, 0, wd.ring_p().wall_thick - 1)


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
    for k in ('_tower_boxes', '_ring_stamp'):   # ward 1's, if it was built
        w2.__dict__.pop(k, None)
    old = [wd.canvas(World(), i, wd.building(i)).box(*wd.building(i).footprint())
           for i in ('corner_fr', 'corner_br', TOWER_ID)]
    own_rb = Ward.ring_boxes.__get__(w2)
    w2.ring_boxes = lambda: own_rb() + old
    w2.ring_mason = lambda variant=None: WARD2_RING     # its ring and towers stamped from Mason
    w2.ring_at = WARD2_RING_AT
    rx0, rx1, rz0, rz1 = wd.ring
    w2.ring_shared = [(rx0 - TOWER_OUT, rx1 + TOWER_OUT, rz0 - TOWER_OUT, rz1 + TOWER_OUT)]   # ward 1's: not rebuilt
    return w2


def merge(base, extra):
    """Put extra's blocks into base where base has none."""
    for q, b in extra.blocks.items():
        if q not in base.blocks:
            base.blocks[q] = b
