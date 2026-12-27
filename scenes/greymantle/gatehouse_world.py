"""Design -> Minecraft world coordinates for the v10 ward, set in ONE place.

The ward is designed in vision.py's frame (x left -> right across the front,
z into the ward, front curtain at low z, walking level g = 9). This module
places it in the user's world. Every number the world guide prints goes
through here, so a different walking Y or gate direction is one change:

    GATEHOUSE_WALK_Y=70 GATEHOUSE_FACING=E \
        python scenes/greymantle/gatehouse_guide_world.py OUT_DIR

The transform keeps the gate plot on chunk GATE_CHUNK and turns the design
so that its front (field side, design -z) faces GATE_FACING:

    world (X, Z) = chunk centre + R(design (x, z) - gate plot centre)
    world Y      = design y + DY

R is a quarter-turn rotation (no mirror). With the gate facing north R is
the identity, i.e. a pure translation X = x + DX, Z = z + DZ.

Minecraft: +X east, -X west, +Z south, -Z north; F3 shows X / Y / Z.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import kit as K                               # noqa: E402
import vision as V                            # noqa: E402

# ---------------------------------------------------------------- inputs
GATE_CHUNK = (167, -14)     # USER: "chunk 167, -14 is going to be the castle entrance/gate"
                            # = blocks X 2672..2687, Z -224..-209 (the gate-court plot)
GATE_FACING = os.environ.get('GATEHOUSE_FACING', 'N').upper()
                            # ASSUMPTION (to confirm with the user): the gate faces north
WALK_Y = int(os.environ.get('GATEHOUSE_WALK_Y', '64'))
                            # ASSUMPTION (to confirm with the user): design g (walking level,
                            # gate passage floor surface) = world Y 64, floor blocks at Y 63
CHUNK = 16                  # Minecraft chunk size (fixed)

# ---------------------------------------------------------------- design anchors (CODE)
DESIGN_G = V.PAD_G                          # 9: walking level of every plot and of the wall
DESIGN_PLOT = V.plot_box(*V.GATE_PLOT)      # (56, 71, 24, 39): gate plot (2, 0), borders incl.

# ---------------------------------------------------------------- derived
QUARTER = {'N': 0, 'E': 1, 'S': 2, 'W': 3}[GATE_FACING]   # clockwise quarter turns (from above)
DY = WALK_Y - DESIGN_G                                      # 55 for Y 64
_PC2 = (DESIGN_PLOT[0] + DESIGN_PLOT[1], DESIGN_PLOT[2] + DESIGN_PLOT[3])     # 2 x plot centre
_CC2 = (2 * GATE_CHUNK[0] * CHUNK + CHUNK - 1, 2 * GATE_CHUNK[1] * CHUNK + CHUNK - 1)


def _rot(dx, dz, k=QUARTER):
    """Rotate a horizontal vector k quarter turns clockwise seen from above
    in Minecraft (north -> east -> south -> west)."""
    for _ in range(k % 4):
        dx, dz = -dz, dx
    return dx, dz


def xz(x, z):
    """Design block (x, z) -> world block (X, Z)."""
    # work in doubled units so the half-block centres stay integers
    dx, dz = _rot(2 * x - _PC2[0], 2 * z - _PC2[1])
    return (dx + _CC2[0]) // 2, (dz + _CC2[1]) // 2


def Y(y):
    return y + DY


def W(x, y, z):
    return (*xz(x, z), Y(y))


# translation part (for the north-facing case these are the whole transform)
DX = xz(0, 0)[0] if QUARTER == 0 else None     # 2616 for facing N
DZ = xz(0, 0)[1] if QUARTER == 0 else None     # -248 for facing N

# which world axis each design horizontal axis runs along, and the sign
_ex, _ez = _rot(1, 0), _rot(0, 1)
AX_X = 'X' if _ex[0] else 'Z'                  # world axis of design x
AX_Z = 'X' if _ez[0] else 'Z'                  # world axis of design z


def fx(x):
    """World coordinate (on axis AX_X) of design column x."""
    X, Z = xz(x, DESIGN_PLOT[2])
    return X if AX_X == 'X' else Z


def fz(z):
    """World coordinate (on axis AX_Z) of design row z."""
    X, Z = xz(DESIGN_PLOT[0], z)
    return X if AX_Z == 'X' else Z


def _rng(a, b):
    lo, hi = min(a, b), max(a, b)
    return f'{lo}' if lo == hi else f'{lo}..{hi}'


def tx(a, b=None):
    """'X 2673..2685' for design x a..b."""
    return f'{AX_X} {_rng(fx(a), fx(a if b is None else b))}'


def tz(a, b=None):
    return f'{AX_Z} {_rng(fz(a), fz(a if b is None else b))}'


def ty(a, b=None):
    return f'Y {_rng(Y(a), Y(a if b is None else b))}'


def txz(x, z):
    """'X 2679, Z -227' for a design column (world X first)."""
    X, Z = xz(x, z)
    return f'X {X}, Z {Z}'


_COMPASS = {(0, -1): 'north', (1, 0): 'east', (0, 1): 'south', (-1, 0): 'west'}


def compass(d):
    """Design direction '+x' / '-x' / '+z' / '-z' -> 'north' / 'east' / ..."""
    v = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}[d]
    return _COMPASS[_rot(*v)]


def rose():
    """blockrender compass dict: design axis direction -> N / E / S / W."""
    out = {}
    for d in ('-z', '+x', '+z', '-x'):          # N-side first: drawn as the bold arm
        out[d] = compass(d)[0].upper()
    first = [k for k, v in out.items() if v == 'N'][0]
    return {first: 'N', **{k: v for k, v in out.items() if k != first}}


def diag(*dirs):
    """Compass name for a combination of design directions, e.g.
    diag('-z', '-x') -> 'north-west' (north / south first)."""
    names = [compass(d) for d in dirs]
    names.sort(key=lambda n: 0 if n in ('north', 'south') else 1)
    return '-'.join(names)


def wbox(b):
    """Design box (x0, x1, z0, z1) -> world box (X0, X1, Z0, Z1), X0 <= X1, Z0 <= Z1."""
    a, c = xz(b[0], b[2]), xz(b[1], b[3])
    return min(a[0], c[0]), max(a[0], c[0]), min(a[1], c[1]), max(a[1], c[1])


def chunks(wb):
    """World box -> chunk range (cx0, cx1, cz0, cz1)."""
    return (wb[0] // CHUNK, wb[1] // CHUNK, wb[2] // CHUNK, wb[3] // CHUNK)


def site_boxes():
    """The ward's main pieces as (key, name, design box, world box), from
    vision.py / kit.py (CODE). Boxes are footprints (field faces, wall
    bodies); corbels and parapets overhang 1 more (see the scene's extents)."""
    out = []

    def add(key, name, b):
        out.append((key, name, tuple(b), wbox(b)))
    add('ward', 'Ward (4 x 4 plot grid)', V.GRID)
    add('ring', 'Curtain, field faces (4 thick)', V.RING)
    add('ring_in', 'Curtain, inner faces', (V.RING[0] + K.WALL_THICK - 1, V.RING[1] - K.WALL_THICK + 1,
                                            V.RING[2] + K.WALL_THICK - 1, V.RING[3] - K.WALL_THICK + 1))
    for k, dirs in (('fl', ('-z', '-x')), ('fr', ('-z', '+x')), ('br', ('+z', '+x')),
                    ('bl', ('+z', '-x'))):
        add('corner_' + k, f'{diag(*dirs).capitalize()} corner tower (8 x 8)', V.corner_box(k))
    for side, d in (('left', '-x'), ('right', '+x'), ('back', '+z')):
        add('seam_' + side, f'{compass(d).capitalize()} seam tower', V.seam_box(side))
    gb = K.gatehouse_box(*V.gate_cell())
    add('gate', 'Gatehouse footprint (body + flanking towers)', gb)
    cx0, cz0 = V.gate_cell()
    bz0 = cz0 + K.GATE_FRONT
    add('gate_body', f'Gatehouse body ({K.GATE_W} x {K.GATE_D})', (gb[0], gb[1], bz0, gb[3]))
    ax0 = gb[0] + (K.GATE_W - K.ARCH_W) // 2
    add('passage', f'Gate passage ({K.ARCH_W} wide)', (ax0, ax0 + K.ARCH_W - 1, bz0, gb[3]))
    add('gate_plot', 'Gate plot (2, 0) = the gate chunk', DESIGN_PLOT)
    add('gate_usable', 'Gate plot usable area (12 x 12)', V.usable_box('court'))
    ub = V.usable_box('court')
    if gb[0] < ub[0]:                            # none since v2 (12-wide body = usable width)
        add('spill', 'Gatehouse spill into the lane', (gb[0], ub[0] - 1, ub[2], gb[3]))
    return out


def chunk_of(X):
    return X // CHUNK


def short_fmt(f):
    """Horizontal ruler text: the full world number every 5 blocks, only its
    last two digits in between, none right next to a full number (4-digit
    numbers do not fit one block)."""
    def fmt(v):
        w = f(v)
        if w % 5 == 0 or abs(w) < 100:
            return str(w)
        if w % 5 in (1, 4):
            return ''
        return f'{abs(w) % 100:02d}'
    return fmt


def ruler_kwargs(view='top'):
    """render(...) ruler arguments that print world coordinates."""
    h, v = {'top': (fx, fz), 'front': (fx, Y), 'right': (fz, Y)}[view]
    ht = {'top': AX_X, 'front': AX_X, 'right': AX_Z}[view]
    vt = AX_Z if view == 'top' else 'Y'
    return dict(ruler_hmap=h, ruler_vmap=v, ruler_hfmt=short_fmt(h),
                ruler_htitle=f'{ht} (world; full number every 5, last two digits of the others)',
                ruler_vtitle=f'{vt} (world)')


def summary():
    return (f'gate plot chunk {GATE_CHUNK}, facing {GATE_FACING}, walking level Y {WALK_Y} '
            f'(DY {DY:+d}' + (f', DX {DX:+d}, DZ {DZ:+d})' if QUARTER == 0 else ')'))


if __name__ == '__main__':
    print(summary())
    for k, n, b, wb in site_boxes():
        print(f'{k:12s} design {b}  world X {wb[0]}..{wb[1]}, Z {wb[2]}..{wb[3]}  chunks {chunks(wb)}  {n}')
    print('gate plot', txz(DESIGN_PLOT[0], DESIGN_PLOT[2]), '..', txz(DESIGN_PLOT[1], DESIGN_PLOT[3]))
