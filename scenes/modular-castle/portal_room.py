"""Nether portal room inside the lava house (plot (3, 2), chunk 168, -12):
checks and renders. The room is the `portal_room=True` option of
lava_house.lava_house (the builder is lava_house.portal_fit), so the lava house
is still built, rendered and exported on its own; this scene shows it with the
room and compares the two.

    python -m blockrender scenes/modular-castle/portal_room.py

Writes out/portal_room_<view>.png: iso (front), iso_back, cut (cutaway of the
back half), section (cross-section at the portal, looking back), long
(section through the portal's west column and the drop-off), plan (ground
floor) and, for reference, out/portal_room_lava_only_plan.png.

Every dimension is a named constant in lava_house.py (PORTAL_*, DROP_*,
SMITH_*, ...) with its source (BRIEF / ESTIMATE); this file only holds view
settings.
"""
import os
import sys
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

import kit as K                                          # noqa: E402
import lava_house as LH                                  # noqa: E402
from blockrender import World, render, iso, ortho, L, Style   # noqa: E402

OUT = 'out'
STYLE = Style(label_size=22)
ISO_SCALE = 36              # ESTIMATE (view only): px per block, exterior iso
CUT_SCALE = 70              # ESTIMATE (view only): px per block, cutaway
SECTION_SCALE = 90          # ESTIMATE (view only): px per block, sections
PLAN_SCALE = 100            # ESTIMATE (view only): px per block, plan
CUT_PITCH = 28              # ESTIMATE (view only): cutaway camera pitch
NB4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
HEADROOM = 3                # AGREED (4 clear rows per storey): every walked cell needs y 0..2 clear
                            #   for a 2-high player plus a block of margin; y 3 may hold a lantern


def build(portal_room=True):
    w = World()
    info = LH.lava_house(w, 0, 0, 0, K.PALETTES['light'], portal_room=portal_room)
    return w, info


def _same(a, b):
    return (a and (a.name, a.props)) == (b and (b.name, b.props))


def portal_checks(w, info, w_plain):
    """Report lines (and failures) for the portal room: every walkable cell
    keeps headroom, the stair foot / benches / smithing wall / drop-off stay
    reachable, the lava supply is untouched and the frame is right."""
    P = info['P']
    pr = info['portal']
    out, fails = [], []

    def name(x, y, z):
        bl = w.get(*P(x, y, z))
        return bl.name if bl else None

    # 1. frame: 14 obsidian, 6 portal blocks, bottom row sunk in the slab, slab under it intact
    x0, yb, z, x1, yt = pr['frame']
    names = [name(x, y, z) for x in range(x0, x1 + 1) for y in range(yb, yt + 1)]
    ob, pt = names.count('obsidian'), names.count('nether_portal')
    slab_ok = all(name(x, yb - 1, z) is not None for x in range(x0, x1 + 1))
    sunk = [name(x, yb, z) for x in range(x0, x1 + 1)] == ['obsidian'] * (x1 - x0 + 1)
    ok = (ob, pt) == (14, 6) and slab_ok and sunk and yb == LH.PORTAL_BOTTOM
    out.append(f'portal frame {x1 - x0 + 1} x {yt - yb + 1}: obsidian {ob} (14), portal blocks {pt} (6), '
               f'bottom row y {yb} sunk in the slab: {sunk}, slab y {yb - 1} intact: {slab_ok}')
    if not ok:
        fails.append('portal frame')
    # 2. every walkable ground cell has headroom; the reachable set from the door
    def clear(x, y, z):
        return name(x, y, z) is None
    def walk(x, z):
        return (LH.IN_X0 <= x <= LH.IN_X1 and LH.IN_Z0 <= z <= LH.IN_Z1 and
                name(x, -1, z) is not None and all(clear(x, y, z) for y in (0, 1)))
    seen, todo = set(), deque([(LH.DOOR_X[0], LH.IN_Z0)])
    while todo:
        c = todo.popleft()
        if c in seen or not walk(*c):
            continue
        seen.add(c)
        todo.extend((c[0] + dx, c[1] + dz) for dx, dz in NB4)
    low = [c for c in seen if not all(clear(c[0], y, c[1]) for y in range(HEADROOM))]
    out.append(f'ground: {len(seen)} walkable cells reachable from the door, {len(low)} without y 0..'
               f'{HEADROOM - 1} clear {sorted(low)[:6]}')
    if low:
        fails.append('headroom')
    # 3. key cells reachable: stair foot, approach, back exit, drop-off, smithing wall, benches, stand
    def beside(c):
        return any((c[0] + dx, c[1] + dz) in seen for dx, dz in NB4)
    key = {
        'stair foot (3, 12)': (3, 12) in seen,
        'approach (7, 9)': (7, 9) in seen,
        'back exit (7, 11)': (7, 11) in seen,
        'drop-off barrel': beside(pr['barrel'][::2]),
        'collection chest (cell above is walkable)': pr['chest'][::2] in seen,
        'smithing table': beside((12, 9)),
        'crafting table': beside((12, 10)),
        'barrel stack': beside((12, 11)),
        'west bench': beside(pr['bench'][0]) and beside(pr['bench'][1]),
        'armour stand': beside(pr['stand']),
    }
    out.append('reachable: ' + ', '.join(f'{k} {v}' for k, v in key.items()))
    fails += [k for k, v in key.items() if not v]
    # 4. the first stair tread's approach and the upper floor are as before
    sx, _, sz = info['stair'][0]
    out.append(f'stair: foot (3, 12) reachable {(3, 12) in seen}; first tread x {sx} z {sz} '
               f'beside a reachable cell {beside((sx, sz))}')
    # 5. lava supply untouched: every block that differs from the lava-only house is at z >= 9
    diff = [p for p in set(w.blocks) | set(w_plain.blocks)
            if not _same(w.blocks.get(p), w_plain.blocks.get(p))]
    zs = sorted({p[2] for p in diff})
    supply = {'lava', 'lava_cauldron', 'cauldron', 'pointed_dripstone', 'dripstone_block',
              'polished_deepslate'}
    touched = [p for p in diff if p[2] <= LH.CURB_Z or
               (w_plain.blocks.get(p) and w_plain.blocks[p].name in ('lava', 'lava_cauldron',
                                                                       'cauldron', 'polished_deepslate'))]
    out.append(f'differs from the lava-only house in {len(diff)} blocks, z {zs[0]}..{zs[-1]}; '
               f'lava / cauldron / curb cells changed: {len(touched)}')
    if touched:
        fails.append('lava supply touched')
    # 6. fire: flammable blocks (barrels) vs lava
    lava = [p for p, bl in w.items() if bl.name in ('lava', 'lava_cauldron')]
    flam = [(p, bl.name) for p, bl in w.items() if any(f in bl.name for f in LH.FLAMMABLE)
            and any(max(abs(p[i] - q[i]) for i in range(3)) <= LH.FIRE_RANGE for q in lava)]
    nearest = min(max(abs(p[i] - q[i]) for i in range(3)) for p, bl in w.items()
                  if bl.name == 'barrel' for q in lava)
    out.append(f'flammable within {LH.FIRE_RANGE} of lava: {len(flam)}; nearest barrel to lava '
               f'{nearest} blocks')
    if flam:
        fails.append('fire range')
    return out, fails


def view_iso(w, info, name, camera, labels, title, note):
    render(w, camera, f'{OUT}/portal_room_{name}.png', labels=labels, style=STYLE,
           scale=ISO_SCALE, title=title, note=note, compass=None)


def main():
    os.makedirs(OUT, exist_ok=True)
    w, info = build(True)
    w0, info0 = build(False)
    lines = LH.check(w, info)
    pl, fails = portal_checks(w, info, w0)
    print('\n'.join(lines + pl))
    if fails:
        sys.exit(f'FAILED: {fails}')
    P = info['P']
    px0, px1 = LH.PORTAL_X
    z = LH.PORTAL_Z
    # ---- exterior iso (front-left) and from the back (ward side)
    iso_labels = [
        L('Iron door, iron-bar transom, lintel', P(8, 1.2, LH.BLD_Z0), 'right'),
        L('Ground window z 10: polished blackstone surround, crying obsidian keystone',
          P(LH.BLD_X0, 3.5, 10.5), 'left'),
        L('Hipped deepslate-tile roof', P(10.5, 14.5, 4), 'right'),
        L('Heat vent stack', P(8, LH.VENT_TOP - 1, LH.VENT[1]), 'right'),
        L('Diorite band at the upper slab', P(LH.BLD_X0, 4.5, 6.5), 'left'),
        L('Lava supply unchanged (iron-bar windows show the glow)', P(LH.BLD_X0, 1.5, 5.5), 'left'),
        L('Yard stalagmites on dripstone', P(0.5, 1.2, 0.5), 'left'),
        L('Gravel yard, nothing flammable outside', P(14.5, 0, 3.5), 'right'),
    ]
    view_iso(w, info, 'iso', iso('front-left'), iso_labels,
             'Lava house with the Nether portal room: exterior from the front-left',
             'Portal room in the back half of the ground floor; the lava supply (z 3..8) is unchanged.')
    back = [
        L('Ground window z 10: blackstone surround, crying obsidian keystone',
          P(LH.BLD_X1, 3.5, 10.5), 'right'),
        L('Heat vent stack (back, x 7..8)', P(8, LH.VENT_TOP - 1, LH.VENT[1]), 'left'),
        L('Hipped deepslate-tile roof', P(5.5, 15, 8), 'left'),
        L('Upper windows: iron bars', P(LH.BLD_X1, 7.8, 5.5), 'right'),
    ]
    view_iso(w, info, 'iso_back', iso('back-right'), back,
             'Lava house with the Nether portal room: from the back (ward side)',
             'The portal room is in the back half of the ground floor, behind the z 10 windows with the blackstone surround.')
    # ---- cutaway of the back half: front half, west wall, east wall edge and the upper storey removed
    clip = {'z': (LH.CURB_Z + 1, None), 'y': (None, 3), 'x': (LH.BLD_X0 + 1, None)}
    cut = [
        L(f'Portal: obsidian frame {px1 - px0 + 1} x {LH.PORTAL_FRAME_H}, inner 2 x 3',
          P(px0 + .5, 3.5, z + .5), 'left'),
        L('Blackstone threshold at the approach (z 9)', P(px0 + 1.5, 0, z - .5), 'left'),
        L('Blackstone bench, west wall', P(3.5, 0.6, 9.5), 'left'),
        L('Stair along the back wall (foot x 3, z 12)', P(4.5, 1.5, 12.5), 'left'),
        L('Armour stand', P(11.5, 1.5, 12.5), 'right'),
        L('Barrels (stacked)', P(12.5, 2, 11.5), 'right'),
        L('Crafting table', P(12.5, 1, 10.5), 'right'),
        L('Smithing table', P(12.5, 1, 9.5), 'right'),
        L('Lantern at the approach (moved off the frame)', P(7.5, 3, 9.5), 'left'),
    ]
    render(w, iso('front-left', yaw=35, pitch=CUT_PITCH), f'{OUT}/portal_room_cut.png', clip=clip,
           labels=cut, style=STYLE, scale=CUT_SCALE,
           title='Portal room: cutaway of the back half of the ground floor (front half, west wall, '
                 'upper storey removed)',
           note='Portal x 6..9 at z 10, approach z 9, back exit z 11; headroom 4 clear rows (y 0..3) '
                'everywhere except the frame top (y 3).')
    # ---- the back exit seen from behind: rows z 9..11 only (stair wall and back wall removed)
    back_cut = [
        L('Nether portal, seen from the back exit', P(px0 + 2, 1.5, z + .5), 'left'),
        L('Blackstone threshold at the back exit (z 11)', P(px1 - .5, 0, z + 1.5), 'left'),
        L('Drop-off barrel (y 0) on a hopper sunk in the slab', P(LH.DROP_BARREL[0] + .5, 1, LH.DROP_BARREL[1] + .5), 'left'),
        L('Collection chest sunk in the slab, nothing above it', P(LH.DROP_CHEST[0] + .5, -0.2, LH.DROP_CHEST[1] + .5), 'left'),
        L('Barrels (stacked), crafting table, smithing table', P(12.5, 1, 10.5), 'right'),
        L('Blackstone bench, west wall', P(3.5, 0.6, 9.5), 'left'),
    ]
    render(w, iso('back-left', pitch=CUT_PITCH), f'{OUT}/portal_room_cut_back.png',
           clip={'z': (9, 11), 'y': (None, 3), 'x': (LH.IN_X0, None)}, labels=back_cut,
           style=STYLE, scale=CUT_SCALE,
           title='Portal room: the back exit and drop-off from behind (rows z 9..11 only)',
           note='Stair, armour stand (x 11, z 12) and the back wall are cut away in this view.')
    # ---- cross-section at the portal looking back
    sec = [
        L('Frame top row (y 3), under the upper slab', P(px0 + 1.5, 3.5, z), 'left'),
        L('Inner portal 2 x 3 (y 0..2), glows softly', P(px0 + 2, 1, z), 'right'),
        L('Obsidian frame columns x 6 / x 9', P(px0 + .5, 1.5, z), 'left'),
        L('Bottom frame row sunk into the slab (y -1)', P(px0 + 2, -0.5, z), 'right'),
        L('Ground slab y -2..-1 (frame bottom replaces the top row)', P(4.5, -1.5, z), 'left'),
        L('Side passage x 4..5 (headroom to y 3)', P(4.5, 1.5, z), 'left'),
        L('Side passage x 10..11', P(10.5, 1.5, z), 'right'),
        L('Blackstone bench against the west wall (x 3)', P(LH.IN_X0 + .5, 0.5, z), 'left'),
        L('Crafting table, east wall (x 12)', P(LH.IN_X1 + .5, 0.5, z), 'right'),
        L('Window z 10: blackstone surround, crying obsidian keystone', P(LH.BLD_X0 + .5, 3.5, z), 'left'),
        L('Diorite band y 4..5', P(LH.BLD_X1 + .5, 4.5, z), 'right'),
    ]
    render(w, ortho('front'), f'{OUT}/portal_room_section.png', clip={'z': (z, None)}, ruler=True,
           grid=True, labels=sec, style=STYLE, scale=SECTION_SCALE,
           ruler_vfmt=lambda y: f'{y:+d}', ruler_vtitle='y above ground floor (g)',
           title=f'Portal room: cross-section at z = {z} through the frame, looking toward the back wall')
    # ---- long section through the portal's west column, looking west
    long_ = [
        L('Back exit z 11: threshold, then the stair wall (z 12)', P(px0, 0.1, z + 1.5), 'right'),
        L('Drop-off barrel (y 0)', P(px0, 0.5, LH.DROP_BARREL[1] + .5), 'right'),
        L('Hopper sunk in the slab (y -1), pointing -x', P(px0, -0.5, LH.DROP_BARREL[1] + .5), 'right'),
        L('Frame column x 6, y -1..3', P(px0, 1.5, z + .5), 'right'),
        L('Approach z 9: threshold in the floor top row', P(px0, 0.1, z - .5), 'left'),
        L('Curb at the strip end z 8 (y 3), lava supply beyond', P(px0, 3.5, LH.CURB_Z + .5), 'left'),
        L('Stair, 6 rises along the back wall', P(px0, 2.5, LH.IN_Z1 + .5), 'right'),
        L('Upper slab y 4..5', P(px0, 4.5, 9.5), 'left'),
    ]
    render(w, ortho('right'), f'{OUT}/portal_room_long.png', clip={'x': (None, px0)}, ruler=True,
           grid=True, labels=long_, style=STYLE, scale=SECTION_SCALE,
           ruler_vfmt=lambda y: f'{y:+d}', ruler_vtitle='y above ground floor (g)',
           title=f'Portal room: long section at x = {px0} (the frame\'s west column), looking west, front at the left')
    # ---- plan, ground floor
    plan = [
        L('Iron door (front)', P(7.5, 1, LH.BLD_Z0 + .5), 'right'),
        L('Lava strips unchanged: cauldrons under the curb', P(4.5, 1, 5.5), 'left'),
        L('Curb row z 8 (y 3)', P(10.5, 0, 8.5), 'right'),
        L('Approach z 9: blackstone threshold', P(7.5, 0, 9.5), 'left'),
        L('Nether portal, frame x 6..9 at z 10', P(7.5, 3, 10.5), 'right'),
        L('Back exit z 11: threshold', P(8.5, 0, 11.5), 'right'),
        L('Drop-off barrel + hopper + chest (sunk)', P(5.5, 1, 11.5), 'left'),
        L('Blackstone bench', P(3.5, 1, 9.5), 'left'),
        L('Smithing table', P(12.5, 1, 9.5), 'right'),
        L('Crafting table', P(12.5, 1, 10.5), 'right'),
        L('Barrels', P(12.5, 2, 11.5), 'right'),
        L('Hanging lantern at the approach (moved from z 10)', P(7.5, 3.5, 9.5), 'left'),
        L('Armour stand', P(11.5, 1.5, 12.5), 'right'),
        L('Stair foot (x 3, z 12)', P(3.5, 0, 12.5), 'left'),
        L('Stair up along the back wall', P(7.5, 3, 12.5), 'left'),
        L('Side passage x 4..5, z 9..11', P(4.5, 0, 10.5), 'left'),
        L('Side passage x 10..11', P(10.5, 0, 10.5), 'right'),
    ]
    render(w, ortho('top'), f'{OUT}/portal_room_plan.png',
           clip={'x': (2, 13), 'z': (2, 13), 'y': (-2, 3)}, ruler=True, grid=True, labels=plan,
           style=STYLE, scale=PLAN_SCALE,
           title='Portal room: ground-floor plan, cut at y 3; front (door) at the bottom')


if __name__ == '__main__':
    main()
