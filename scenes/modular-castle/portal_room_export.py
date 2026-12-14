"""The lava house (plot (3, 2)), with and without the Nether portal room, as 3D
files in the ward's world coordinates: Litematica, structure .nbt, responsive
HTML viewer, OBJ and a placement note, plus a README.

    python scenes/modular-castle/portal_room_export.py [OUT_DIR]

Writes, in OUT_DIR (default out/portal_room_3d/):

    lava_house.*                       the lava house alone (as before)
    lava_house_portal_room.*           the lava house with the portal room fitted
    ..._with_curtain.*                 the same plus the curtain / towers within CONTEXT_REACH
    README.md

The lava house is lava_house.lava_house (portal_room=False / True) built at the
plot's origin with the ward's walking level, over the ward's own pads and ring
(Ward.build(pads=True, curtain=True)), so lanes and curtain are as in the ward.
Nothing below the pad's top layer is exported outside the building's own
footprint (the script's yard dirt at y -3..-2 is dropped; the ground slab and
footing stay).
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

import kit as K                                      # noqa: E402
import lava_house as LH                              # noqa: E402
from blockrender import World                        # noqa: E402
from blockrender.export import export                # noqa: E402
from castlekit import Ward                           # noqa: E402

WARD = 'v10_ward'
BID = 'lava_house'
FORMATS = ('litematic', 'nbt', 'html', 'obj')
AUTHOR = 'modular-castle'
CONTEXT_REACH = 6           # ESTIMATE (view only): ring blocks this far round the module
RING_IDS = ['gatehouse', 'seam_left', 'seam_right', 'seam_back',
            'corner_fl', 'corner_fr', 'corner_br', 'corner_bl']


def sub(w, pos):
    out = World()
    out.blocks = {p: w.blocks[p] for p in pos}
    return out


def build(wd, portal_room):
    """(world, mine, ctx, info): the ward's ring and pads, the lava house on
    its plot. `mine` = the house and yard blocks (plus the plot's pad layer
    outside the ring columns), `ctx` = nearby ring blocks."""
    w, own, infos, blds = wd.build(ids=RING_IDS, pads=True, curtain=True)
    x0, x1, z0, z1 = wd.module_box(BID)
    g = wd.g
    ring = set(own['curtain'])
    for k in RING_IDS:
        ring |= own.get(k, set())
    ring_cols = {(x, z) for x, _, z in ring}
    scratch = World()
    info = LH.lava_house(scratch, x0, z0, g, K.PALETTES['light'], portal_room=portal_room)
    mine = set()
    for (x, y, z), b in scratch.items():
        inside = LH.BLD_X0 <= x - x0 <= LH.BLD_X1 and LH.BLD_Z0 <= z - z0 <= LH.BLD_Z1
        if y < g - (2 if inside else 1):
            continue
        if (x, z) in ring_cols:
            continue
        w.put(x, y, z, b.name, **b.props)
        mine.add((x, y, z))
    r = CONTEXT_REACH
    ctx = {p for p in ring if x0 - r <= p[0] <= x1 + r and z0 - r <= p[2] <= z1 + r
           and p not in own.get('gatehouse', ())}
    return w, mine, ctx, info


def readme(wd, stem_a, stem_b, ma, mb, ca, cb):
    wk = wd.world()
    x0, x1, z0, z1 = wd.module_box(BID)
    (X0, Z0), (X1, Z1) = wd.xz(x0, z0), wd.xz(x1, z1)
    plot = tuple(wd.placements[BID]['plots'][0])
    chunk = (min(X0, X1) // 16, min(Z0, Z1) // 16)
    lx = lambda v: wd.xz(x0 + v, z0)[0]              # noqa: E731
    lz = lambda v: wd.xz(x0, z0 + v)[1]              # noqa: E731
    wy = wk['walk_y']
    size = lambda m: ' x '.join(str(m.max[i] - m.min[i] + 1) for i in (0, 1, 2))   # noqa: E731
    row = lambda k, m: f'| {k} | **X {m.min[0]}, Y {m.min[1]}, Z {m.min[2]}** | {size(m)} | {len(m.states):,} |'  # noqa: E731
    px0, px1 = LH.PORTAL_X
    return f'''# Lava house with the Nether portal room, as 3D files

Plot {plot} = chunk **{chunk[0]}, {chunk[1]}** (X {min(X0, X1)}..{max(X0, X1)}, Z {min(Z0, Z1)}..{max(Z0, Z1)}),
walking level Y {wy}, ground (pad) top Y {wy - 1}, gate facing north. +X east, -Z north, +Z south.
The files show the build as it is in the game. The door is on the north (front) wall; the portal
room is in the back (south) half of the ground floor.

Two variants, both built by `lava_house.lava_house` (the portal room is its `portal_room=True` option):

| File | What it is |
|---|---|
| `{stem_a}.*` | the lava house alone, unchanged |
| `{stem_b}.*` | the lava house with the portal room |
| `*_with_curtain.*` | the same plus the curtain and towers within {CONTEXT_REACH} blocks, for context |
| `*_viewer.html` | 3D viewer for any browser, phone friendly (drag, pinch, layer slider). Start here |
| `*.litematic`, `*.nbt`, `*.obj` / `.mtl` | Litematica, vanilla structure block, plain 3D model |
| `*_placement.txt` | numbers written by the exporter |

## Where it goes (paste corner = minimum X, Y, Z)

| File | Paste corner | Size (E-W x up x N-S) | Blocks |
|---|---|---|---|
{row(stem_a, ma)}
{row(stem_b, mb)}
{row(stem_a + '_with_curtain', ca)}
{row(stem_b + '_with_curtain', cb)}

Y {ma.min[1]} is the ground slab's lower row (Y {wy - 2}); the building footprint X {lx(LH.BLD_X0)}..{lx(LH.BLD_X1)}, Z {lz(LH.BLD_Z0)}..{lz(LH.BLD_Z1)}
sits on it. The two east yard columns (cell x 14..15) are under the east curtain and are not in the plot files. Nothing else goes below the pad top (Y {wy - 1}). Paste the portal-room file over the
lava-house file to add the room (the lava supply blocks are identical in both).

## The portal room (ESTIMATE layout, brief: WORKSHOP_VAULTS.md portal room)

Coordinates below are world coordinates. Portal plane along X, facing north / south.

- Obsidian frame 4 x 5 at X {lx(px0)}..{lx(px1)}, Z {lz(LH.PORTAL_Z)}, Y {wy + LH.PORTAL_BOTTOM}..{wy + LH.PORTAL_BOTTOM + LH.PORTAL_FRAME_H - 1}: the bottom row sits in the
  ground slab (Y {wy + LH.PORTAL_BOTTOM}), the top row touches the upper slab. Inner portal X {lx(px0 + 1)}..{lx(px1 - 1)}, Y {wy}..{wy + 2}. Light the portal by hand (flint and steel);
  the exported `nether_portal` blocks are the lit state.
- Approach at Z {lz(LH.PORTAL_Z - 1)}, back exit at Z {lz(LH.PORTAL_Z + 1)}: polished blackstone brick thresholds in the floor's top row.
- Drop-off: barrel at X {lx(LH.DROP_BARREL[0])}, Y {wy}, Z {lz(LH.DROP_BARREL[1])} on a hopper (Y {wy + LH.DROP_HOPPER_Y}) pointing west into a chest at X {lx(LH.DROP_CHEST[0])},
  Y {wy + LH.DROP_HOPPER_Y}, Z {lz(LH.DROP_CHEST[1])} (the cell above the chest is walkable floor; the chest top is slightly below the floor).
- East wall: smithing table, crafting table and a barrel pair at X {lx(12)}, Z {lz(9)}..{lz(11)}. Armour stand (entity, place by hand) at X {lx(LH.ARMOUR_STAND[0])}, Z {lz(LH.ARMOUR_STAND[1])}.
  Polished blackstone bench on the west wall, X {lx(LH.IN_X0)}, Z {lz(9)}..{lz(10)}.
- The back-room hanging lantern at z 10 moved to the approach (z 9) so it does not hang inside the frame.
- Both ground windows at the portal row get a polished blackstone brick surround and a crying obsidian keystone.
- Soft glow only: the portal, two crying obsidian keystones and the lantern.

## Not in the files (place by hand)

- The armour stand (entity). Chest, barrels and hopper are empty.
- Lava: place the 20 lava sources last (see lava_house.md); fill cauldrons from the dripstone or by bucket.
- Pointed dripstone and the weathering are exported as drawn.

## Loading

Litematica: copy the `.litematic` to `.minecraft/schematics/`, load it, and set the placement origin to the paste corner above (rotation none,
mirror none). Structure block: put the `.nbt` in `<world>/generated/minecraft/structures/`, load with a structure block placed outside the box.
Java data version 3953; newer 1.21.x read it.
'''


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('out', nargs='?', default=os.path.join('out', 'portal_room_3d'))
    a = ap.parse_args(argv)
    wd = Ward(WARD)
    pl = wd.placement()
    wk = wd.world()
    print(wd.summary())
    models = {}
    for portal in (False, True):
        stem = 'lava_house_portal_room' if portal else 'lava_house'
        w, mine, ctx, info = build(wd, portal)
        note = (f'Lava house{" with the Nether portal room" if portal else ""}: plot '
                f'{tuple(wd.placements[BID]["plots"][0])}, walking level Y {wk["walk_y"]}, '
                f'gate facing {wk["facing"]}.')
        r1 = export(sub(w, mine), os.path.join(a.out, stem), FORMATS, placement=pl, name=stem,
                    author=AUTHOR, title=stem.replace('_', ' '), note=note, quiet=True)
        r2 = export(sub(w, mine | ctx), os.path.join(a.out, stem + '_with_curtain'), FORMATS,
                    placement=pl, name=stem + '_with_curtain', author=AUTHOR,
                    title=stem.replace('_', ' ') + ' with the curtain',
                    note=note + ' Curtain and towers alongside for context.', quiet=True)
        models[portal] = (r1['model'], r2['model'])
        m = r1['model']
        print(f'{stem}: {len(m.states)} blocks, paste corner {m.min}, box {m.min}..{m.max}; '
              f'with curtain {len(r2["model"].states)}'
              + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    with open(os.path.join(a.out, 'README.md'), 'w') as f:
        f.write(readme(wd, 'lava_house', 'lava_house_portal_room', models[False][0],
                       models[True][0], models[False][1], models[True][1]))
    return 0


if __name__ == '__main__':
    sys.exit(main())
