"""Lothras: helpers for the needles on the mountain's lesser peaks.

Find the mountain's three lesser peaks (the west shoulder, the east subpeak and the north
shoulder, mountain/mountain.py) so each can grow a crowned needle, and draw the braces under
the bridges. City code, used by lothras.py.
"""
import math

import citykit as K

PEAK_NAMES = ('West shoulder', 'East subpeak', 'North shoulder')   # mountain/mountain.py's SUBPEAKS order


def peaks(M, t):
    """The three lesser peaks: [{name, x, z, top}], top being the peak's top block y
    (127, 116 and 101 on the unchanged mountain)."""
    out = []
    for name, s in zip(PEAK_NAMES, M.SUBPEAKS):
        x, z = M.peak_near(t, s.u, s.v)
        out.append({'name': name, 'x': x, 'z': z, 'top': K.ground(t, x, z) - 1})
    return out


def heading(a, b):
    """Angle (radians) from point a (x, z) to point b."""
    return math.atan2(b[1] - a[1], b[0] - a[0])


def brace(w, p0, p1, block, band=None):
    """A slim diagonal brace (a thick line of radius 1) from p0 to p1 (x, y, z), banded every 6 blocks."""
    K.leg(w, p0, p1, 1.0, block, band, 6)

