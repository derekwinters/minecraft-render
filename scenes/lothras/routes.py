"""Lothras: the routes a player walks through the city, for the walkability check.

Each route joins two points on floors that must be connected without jumping
(blockrender.walk): across every bridge, between every pair of tiers of every
needle, across the two joined districts, and up every needle stairwell from its
foot door on the hillside to the crown floor. Endpoints are taken from the
city's design (tiers, peaks, bridge plans, stairwell doors), not from how a
stair or a deck is built, so the same list checks any version of the city.

A route's endpoints are target points; the check snaps each to the nearest
stand on that floor (houses and trees are placed at random, so an exact cell
may be built over).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import citykit as K
import peaktowers as P

SNAP = 6                 # an endpoint snaps to a stand on its floor at most this far from its target
INSET = 3                # bridge endpoints sit this far onto the floor beyond each end of the deck


@dataclass
class Route:
    name: str
    start: tuple          # (x, floor top y, z): a target point
    end: tuple
    wide: bool = True     # at least 2 blocks wide all the way


def _toward(a, b, d):
    """The cell d blocks from cell a toward point b (x, z), plus the unit direction."""
    (ax, az), (bx, bz) = a, b
    L = math.hypot(bx - ax, bz - az)
    ux, uz = (bx - ax) / L, (bz - az) / L
    return (int(round(ax + ux * d)), int(round(az + uz * d))), (ux, uz)


def _side(cx, cz, side, dx, dz):
    """The cell at offset (dx, dz) from (cx, cz) as seen on a side: '-z' as given, the others turned a
    quarter turn at a time (the city's stair sides)."""
    (ax, az), (bx, bz) = {'-z': ((1, 0), (0, 1)), '+x': ((0, 1), (-1, 0)), '+z': ((-1, 0), (0, -1)),
                          '-x': ((0, -1), (1, 0))}[side]
    return cx + dx * ax + dz * bx, cz + dx * az + dz * bz


def routes(city, t, a, towers):
    """The routes of a built city. city: the lothras module (its design constants); a, towers:
    build_city's anchors."""
    sx, sz = a['cx'], a['cz']
    out = []
    peaks = {name: p for name, (p, spec, ta) in towers.items()}

    # the bridges, from a point on the peak crown's floor to one on the central tier's
    for name, ti, ci, turn in city.BRIDGES:
        p = peaks[name]
        fy, pr, _ = city.PEAK_NEEDLES[name]['tiers'][ti]
        cfy, cr, _ = city.TIERS[ci]
        th = P.heading((sx, sz), (p['x'], p['z'])) + math.radians(turn)
        land = (int(round(sx + (cr - 1) * math.cos(th))), int(round(sz + (cr - 1) * math.sin(th))))
        start = K.rim_toward((p['x'], p['z']), pr, land, 1)
        s, _ = _toward(start, (p['x'], p['z']), INSET)
        e, _ = _toward(land, (sx, sz), INSET)
        out.append(Route(f'bridge: {name} y {fy} to the central tier y {cfy}', (s[0], fy, s[1]), (e[0], cfy, e[1])))

    # the joined districts: from the peak crown's floor across the shared floor to the central tier
    for name, pi, ci in city.MERGES:
        p = peaks[name]
        fy, pr, _ = city.PEAK_NEEDLES[name]['tiers'][pi]
        cr = city.TIERS[ci][1]
        tiers = city.PEAK_NEEDLES[name]['tiers']
        inner = tiers[pi + 1][1] if pi + 1 < len(tiers) else 0      # the terrace wall of the crown's next tier
        s, _ = _toward((p['x'], p['z']), (sx, sz), (pr + inner) // 2 + 1)
        cnext = city.TIERS[ci + 1][1] if ci + 1 < len(city.TIERS) else 0
        e, _ = _toward((sx, sz), (p['x'], p['z']), (cr + cnext) // 2)
        out.append(Route(f'district: {name} y {fy} into the central tier', (s[0], fy, s[1]), (e[0], fy, e[1])))

    # the stairs between the tiers of every needle: from the lower floor at the front of its stair side
    # (inside the parapet) to the upper floor where a flight climbing along the terrace wall arrives
    sides = getattr(city, 'STAIR_SIDE', {})
    needles = [('central', sx, sz, city.TIERS)] + \
        [(name, p['x'], p['z'], city.PEAK_NEEDLES[name]['tiers']) for name, p in peaks.items()]
    for name, cx, cz, tiers in needles:
        side = sides.get(name, '-z')
        for (fy, r, _), (nfy, nr, _) in zip(tiers, tiers[1:]):
            lo = _side(cx, cz, side, 0, -(r - 2))
            hi = _side(cx, cz, side, nr // 2, -(nr - 2))
            out.append(Route(f'tier stair: {name} y {fy} to y {nfy}', (lo[0], fy, lo[1]), (hi[0], nfy, hi[1])))

    # the needle stairwells: from inside the foot door, up the spiral, out of the stair house
    for name, n in [('central', a)] + [(nm, ta) for nm, (p, spec, ta) in towers.items()]:
        st = n['stairs']
        dx, dy, dz = st['door']
        ux = int(math.copysign(1, dx - n['cx'])) if dx != n['cx'] else 0
        uz = int(math.copysign(1, dz - n['cz'])) if dz != n['cz'] else 0
        inside = (dx - ux, dy, dz - uz)
        crown = (n['cx'] + ux * 6, n['fy'], n['cz'] + uz * 6)
        out.append(Route(f'stairwell: {name} needle, foot door y {dy} to the crown y {n["fy"]}', inside, crown))
    return out


def box(route, pad=60):
    """A search box round a route: its endpoints padded by pad blocks sideways, 20 down and 30 up."""
    (ax, ay, az), (bx, by, bz) = route.start, route.end
    return ((min(ax, bx) - pad, min(ay, by) - 20, min(az, bz) - pad),
            (max(ax, bx) + pad, max(ay, by) + 30, max(az, bz) + pad))
