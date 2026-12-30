"""Cloudreach: shared builders for the towered Needlecrown versions.

The user asked to "try the needlecrown variations with towers on each mountain
peak" (USER). The needle keeps the main summit; these helpers find the
mountain's three lesser peaks (the west shoulder, the east subpeak and the
north shoulder, mountain/mountain.py) and grow a tower's rock foot out of
each, hugging the peak (no overhang below its top), so a variation can put
its own masonry on top. Style code, used by spiralspire_peaks/,
forkcrown_peaks/ and halo_peaks/.
"""
import math

import citykit as K
from blockrender import World

PEAK_NAMES = ('West shoulder', 'East subpeak', 'North shoulder')   # mountain/mountain.py's SUBPEAKS order


def peaks(M, t):
    """The three lesser peaks: [{name, x, z, top}], top being the peak's top block y
    (127, 116 and 101 on the unchanged mountain)."""
    out = []
    for name, s in zip(PEAK_NAMES, M.SUBPEAKS):
        x, z = M.peak_near(t, s.u, s.v)
        out.append({'name': name, 'x': x, 'z': z, 'top': K.ground(t, x, z) - 1})
    return out


def rock_foot(w, t, p, depth, rise, r_low, r_high, wobble=0.12, seed=0, hang=40):
    """Rock grown out of peak p, from `depth` below its top to `rise` above it,
    radius r_low narrowing to r_high, in the mountain's banded rock. Below the
    peak's top it sheathes the peak's tip like a skirt running down the slope
    to the ground (never inside the terrain), so the tower lands on the peak
    instead of jutting out over its narrow tip. Returns the top y of the rock."""
    px, pz, top = p['x'], p['z'], p['top']
    y0, y1 = top - depth, top + rise

    def radius(y, th):
        s = (y - y0) / (y1 - y0)
        return (r_low + (r_high - r_low) * s) * (1 + wobble * math.sin(3 * th + y * 0.17 + seed))
    solid = K.solid_of_revolution(px, pz, y0, y1, radius, int(r_low * (1 + wobble)) + 2)
    keep = K.from_peak(t, hang=hang, summit_y=top + 1)
    K.put_shell(w, {c for c in solid if keep(*c)}, K.rock_pick())
    return y1


def heading(a, b):
    """Angle (radians) from point a (x, z) to point b."""
    return math.atan2(b[1] - a[1], b[0] - a[0])


def toward(a, b, d):
    """The cell d blocks from a (x, z) toward b."""
    th = heading(a, b)
    return int(round(a[0] + d * math.cos(th))), int(round(a[1] + d * math.sin(th)))


def brace(w, p0, p1, block, band=None):
    """A slim diagonal brace (a thick line of radius 1) from p0 to p1 (x, y, z), banded every 6 blocks."""
    K.leg(w, p0, p1, 1.0, block, band, 6)


def merge(*worlds):
    """One World holding the blocks of all, later ones winning."""
    out = World()
    for w in worlds:
        out.blocks.update(w.blocks)
    return out


def tower_point(w, y):
    """A label anchor on a tower's World at height y, on the face the front-left camera sees."""
    return K.front_point(w, lambda x, yy, z: yy == y)
