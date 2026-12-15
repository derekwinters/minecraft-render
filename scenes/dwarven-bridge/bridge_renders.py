"""Dwarven deepslate bridge: concept renders.

    python -m blockrender scenes/dwarven-bridge/bridge_renders.py

    out/dwarven_bridge_short_side.png      short span (one arch, shore abutments only) over water, side elevation
    out/dwarven_bridge_short_iso.png       the same, iso from the front-left
    out/dwarven_bridge_long_side.png       long span (2 piers, 3 arches) over water, side elevation
    out/dwarven_bridge_long_iso.png        the same, iso from the front-left
    out/dwarven_bridge_long_land_iso.png   the long span over a dry valley: same design, buttress footings
    out/dwarven_bridge_short_stepped_side.png   short span, stepped deck (deck_profile='stepped', a slab ramp), side elevation
    out/dwarven_bridge_short_stepped_iso.png    the same, iso from the front-left
    out/dwarven_bridge_long_stepped_side.png    long span, stepped deck, side elevation
    out/dwarven_bridge_long_stepped_iso.png     the same, iso from the front-left (over water)
    out/dwarven_bridge_short_railing_iso.png    short span, wall railing parapet (parapet='railing'), front-left
    out/dwarven_bridge_long_railing_iso.png     long span, wall railing, front-left (over water)
    out/dwarven_bridge_long_railing_side.png    long span, wall railing, side elevation
    out/dwarven_bridge_long_stepped_railing_iso.png  long span, stepped deck with the wall railing, front-left

All dimensions are the named constants in bridge.py (sources tagged there).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bridge as B                                       # noqa: E402
from blockrender import render, iso, ortho, L, Style     # noqa: E402

OUT = 'out'
LABEL_SIZE = 24              # ESTIMATE (view only): label font px
SC_SIDE_SHORT = 40           # ESTIMATE (view only): px per block, short side elevation
SC_SIDE_LONG = 26            # ESTIMATE (view only): px per block, long side elevation
ISO_YAW = 32                 # ESTIMATE (view only): turned toward the front face
TERRAIN = {'stone', 'dirt', 'grass_block', 'gravel', 'water', 'coarse_dirt'}
SC_ISO_SHORT = 30            # ESTIMATE (view only): px per block, short iso
SC_ISO_LONG = 19             # ESTIMATE (view only): px per block, long iso
style = Style(label_size=LABEL_SIZE, label_gap=14, ao=0.30)


def lift(info, x):
    """Walking-surface rise (rows, may be a half) at x: 0 on the landings and on a flat deck."""
    return info['levels'].get(int(x), 0)


def deck_row(info, x):
    """Rise of the full deck block (and the ledge) at x, whole rows."""
    return math.floor(lift(info, x))


def parapet_row(info, x):
    """Rise of the parapet's solid row at x, whole rows (a slab cell takes the next row)."""
    return math.ceil(lift(info, x))


def rows(v):
    """2.0 -> '2', 1.5 -> '1.5'."""
    return f'{v:g}'


def sub(info):
    a = info['arches']
    widths = ', '.join(str(x1 - x0 + 1) for x0, x1 in a)
    piers = f"{len(info['piers'])} piers {B.PIER_W} wide" if info['piers'] else 'no piers (shore abutments only)'
    return (f"clear span {info['span']}, road {info['deck_w']} wide, arches {widths}; {piers}; "
            f"walking surface y={walk(info)}, water surface (or valley floor) y=0; {info['count']} blocks. All sizes ESTIMATE (proposal).")


def walk(info):
    if info['deck_profile'] == 'flat':
        return B.DECK_TOP
    return f"{B.DECK_TOP} at the banks, ramping up in half-block slab steps to {rows(B.DECK_TOP + info['rise'])}"


def labels_common(info, iso_view=False):
    zf, dk, span = info['zf'], info['dk'], info['span']
    kx, ky, kz = info['keystones'][-1]     # last arch: keeps the right-hand leaders apart
    a0, a1 = info['arches'][0]
    tl = info['tower_ledge']
    out = [
        L('Gate tower: cobbled base, tuff corners, copper crown band, one gold cap',
          (-2.5, tl + 1.5, zf - B.ABUT_OUT), 'left'),
        L('Abutment: tuff frame columns, brick panel, cobbled base', (-0.5, 4.5, zf - B.ABUT_OUT), 'left'),
        L('Chiseled tuff keystone', (kx + 0.5, ky + 0.5, kz), 'right'),
        L('Tuff brick arch ring (segmental)', (a0 + 1.5, B.SPRING_Y + 2, zf), 'left'),
        L('Polished tuff deck ledge on deepslate brick corbels',
          (kx + 3.5, dk + deck_row(info, kx + 3) + 0.5, zf), 'right'),
        parapet_label(info),
    ]
    if not iso_view:     # the tower lantern hides behind the merlons in the iso views
        out.insert(1, L('Lantern on the gate tower', (-1.5, tl + 2.5, zf - 0.5), 'left'))
    return out


def parapet_label(info):
    zf, span = info['zf'], info['span']
    a1 = info['arches'][0][1]
    # flat: over the first arch; stepped: near the right bank, so the leader
    # does not run along the parapet
    x = a1 - 1 if info['deck_profile'] == 'flat' else span - 3
    if info['parapet'] == 'merlon':
        return L('Parapet: deepslate bricks, merlon every other block',
                 (a1 - 0.5, B.DECK_TOP + 1.5, zf) if info['deck_profile'] == 'flat'
                 else (x + 0.5, B.DECK_TOP + parapet_row(info, x) + 0.5, zf), 'right')
    assert x not in info['rail_posts']     # point at the rail, not at a post
    return L('Railing: deepslate brick wall on the deck ledge, tuff brick wall posts',
             (x + 0.5, B.DECK_TOP + parapet_row(info, x) + B.RAIL_CURB + 0.4, zf + 0.5), 'right')


def section_terrain(w, info):
    """For the elevation: cut the terrain at the abutments' outer face so the
    banks show as a section and do not hide the bridge; keep every bridge block."""
    cut = info['zf'] - B.ABUT_OUT
    for (x, y, z), b in list(w.blocks.items()):
        if z < cut and b.name in TERRAIN:
            w.remove(x, y, z)
    return w


def side(w, info, name, scale, title, extra=()):
    section_terrain(w, info)
    render(w, ortho('front'), f'{OUT}/dwarven_bridge_{name}_side.png', scale=scale, ruler=True, grid=True,
           style=style, title=title, note=sub(info),
           labels=labels_common(info) + list(extra))


def iso_view(w, info, path, title, scale, extra=()):
    render(w, iso('front-left', yaw=ISO_YAW), path, scale=scale, style=style, title=title, note=sub(info),
           labels=labels_common(info, iso_view=True) + list(extra))


def pier_labels(info, ground):
    p0, p1 = info['piers'][0]
    mid = (p0 + p1) / 2 + 0.5
    zf = info['zf']
    lab = [L('Lantern post over each pier: polished deepslate, copper cap',
             (mid, B.DECK_TOP + parapet_row(info, mid) + 3.5, zf), 'right')]
    if ground == 'water':
        lab.append(L('Pier with pointed cutwater, polished deepslate cap', (mid, B.CUT_TOP + 1.5, zf - 2.5), 'right'))
    else:
        lab.append(L('Pier on a square buttress footing (land)', (mid, B.CUT_TOP + 1.5, zf - 1), 'right'))
    return lab


def main():
    os.makedirs(OUT, exist_ok=True)
    # short span: shore abutments only
    w, info = B.build_bridge(B.SHORT_SPAN, ground='water')
    side(w, info, 'short', SC_SIDE_SHORT, f'Dwarven bridge, short span ({B.SHORT_SPAN}): side elevation')
    iso_view(w, info, f'{OUT}/dwarven_bridge_short_iso.png',
             f'Dwarven bridge, short span ({B.SHORT_SPAN}) over water', SC_ISO_SHORT,
             [L('Walkway: deepslate tiles, polished deepslate border, granite checker line',
                (info['span'] / 2, info['dk'] + 1, 3.5), 'right')])
    # long span: piers
    w, info = B.build_bridge(B.LONG_SPAN, ground='water')
    side(w, info, 'long', SC_SIDE_LONG, f'Dwarven bridge, long span ({B.LONG_SPAN}): side elevation',
         pier_labels(info, 'water'))
    iso_view(w, info, f'{OUT}/dwarven_bridge_long_iso.png',
             f'Dwarven bridge, long span ({B.LONG_SPAN}) over water', SC_ISO_LONG, pier_labels(info, 'water'))
    # long span over land
    w, info = B.build_bridge(B.LONG_SPAN, ground='land')
    iso_view(w, info, f'{OUT}/dwarven_bridge_long_land_iso.png',
             f'Dwarven bridge, long span ({B.LONG_SPAN}) over a dry valley: same design', SC_ISO_LONG,
             pier_labels(info, 'land'))
    stepped()
    railing()


def step_label(info, view):
    """Side view: the parapet's first step up from the left bank (the slab ramp
    is behind it). Iso: a slab of the ramp down right of the middle (the middle
    one of those slab cells), on the back border, which shows over the front
    parapet."""
    hl, zf = info['half_levels'], info['zf']
    if view == 'side':
        x = next(x for x in sorted(hl) if parapet_row(info, x + 1) == parapet_row(info, x) + 1)
        return L(f"Slab ramp: ledge and corbels follow the walkway, parapet steps by whole "
                 f"rows, +{rows(info['rise'])} at the middle",
                 (x + 0.5, B.DECK_TOP + parapet_row(info, x) + 0.5, zf), 'left')
    mid = (info['span'] - 1) / 2
    slabs = [x for x in sorted(hl) if x > mid and hl[x] % 2]
    x = slabs[(len(slabs) - 1) // 2]     # clear of the gate tower and the pier lantern posts
    border = info['zb'] - 1
    return L("Walkway ramp: deepslate tile slabs, polished deepslate slab border, "
             "brick slab checker (stand-in for polished granite)",
             (x + 0.5, info['dk'] + deck_row(info, x) + 1.5, border + 0.5), 'right')


def stepped():
    """deck_profile='stepped': the pale oak bridge's multi-level walkway as a dwarven slab ramp."""
    for name, span, sc_side, sc_iso in (('short', B.SHORT_SPAN, SC_SIDE_SHORT, SC_ISO_SHORT),
                                         ('long', B.LONG_SPAN, SC_SIDE_LONG, SC_ISO_LONG)):
        kind = 'short span' if name == 'short' else 'long span'
        extra = (lambda i: pier_labels(i, 'water')) if name == 'long' else (lambda i: [])
        w, info = B.build_bridge(span, ground='water', deck_profile='stepped')
        side(w, info, f'{name}_stepped', sc_side,
             f'Dwarven bridge, {kind} ({span}), stepped deck: side elevation',
             extra(info) + [step_label(info, 'side')])
        w, info = B.build_bridge(span, ground='water', deck_profile='stepped')
        iso_view(w, info, f'{OUT}/dwarven_bridge_{name}_stepped_iso.png',
                 f'Dwarven bridge, {kind} ({span}) over water, stepped deck', sc_iso,
                 extra(info) + [step_label(info, 'iso')])


def railing():
    """parapet='railing': the user's "fences in the bridge's materials" as wall blocks."""
    w, info = B.build_bridge(B.SHORT_SPAN, ground='water', parapet='railing')
    iso_view(w, info, f'{OUT}/dwarven_bridge_short_railing_iso.png',
             f'Dwarven bridge, short span ({B.SHORT_SPAN}) over water, wall railing', SC_ISO_SHORT)
    w, info = B.build_bridge(B.LONG_SPAN, ground='water', parapet='railing')
    iso_view(w, info, f'{OUT}/dwarven_bridge_long_railing_iso.png',
             f'Dwarven bridge, long span ({B.LONG_SPAN}) over water, wall railing', SC_ISO_LONG,
             pier_labels(info, 'water'))
    w, info = B.build_bridge(B.LONG_SPAN, ground='water', parapet='railing')
    side(w, info, 'long_railing', SC_SIDE_LONG,
         f'Dwarven bridge, long span ({B.LONG_SPAN}), wall railing: side elevation', pier_labels(info, 'water'))
    w, info = B.build_bridge(B.LONG_SPAN, ground='water', deck_profile='stepped', parapet='railing')
    iso_view(w, info, f'{OUT}/dwarven_bridge_long_stepped_railing_iso.png',
             f'Dwarven bridge, long span ({B.LONG_SPAN}) over water, stepped deck, wall railing', SC_ISO_LONG,
             pier_labels(info, 'water') + [step_label(info, 'iso')])


if __name__ == '__main__':
    main()
