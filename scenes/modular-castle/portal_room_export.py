"""The lava house with the Nether portal room (variant `portal_room` of
buildings/lava_house.json, form cauldron_hall) as 3D files in the ward's world
coordinates: Litematica, structure .nbt, responsive HTML viewer, OBJ, a placement
note and a README. Same format and mapping as lava_house_export.py.

    python scenes/modular-castle/portal_room_export.py [OUT_DIR]

Writes in OUT_DIR (default out/portal_room_3d/):

    lava_house_portal_room.*                the house with the portal room + its plot's pad layer
    lava_house_portal_room_with_curtain.*   the same plus the curtain and towers near it
    lava_house_placement_diff.txt           every block the portal room changes vs the plain house
    README.md
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender.export import export                # noqa: E402
from castlekit import Ward                           # noqa: E402
import lava_house_export as A                        # noqa: E402

WARD = A.WARD
BID = A.BID
VARIANT = 'portal_room'
STEM = 'lava_house_portal_room'
FORMATS = A.FORMATS
AUTHOR = A.AUTHOR


def build(wd, variant=VARIANT):
    """As lava_house_export.build, with the spec variant `variant` (None = plain house)."""
    w, own, infos, blds = wd.build(ids=A.RING_IDS + [BID], pads=True, curtain=True,
                                   variants={BID: variant} if variant else None)
    x0, x1, z0, z1 = wd.module_box(BID)
    ring = set(own['curtain'])
    for k in A.RING_IDS:
        ring |= own.get(k, set())
    ring_cols = {(x, z) for x, _, z in ring}
    g = wd.g
    mine = set(own[BID]) | {p for p in own.get('pads', ()) if p[1] == g - 1 and
                            x0 <= p[0] <= x1 and z0 <= p[2] <= z1 and (p[0], p[2]) not in ring_cols}
    r = A.CONTEXT_REACH
    ctx = {p for p in ring if x0 - r <= p[0] <= x1 + r and z0 - r <= p[2] <= z1 + r
           and p not in own.get('gatehouse', ())}
    return w, mine, ctx, infos[BID], blds[BID]


def diff(wd):
    """[(world x, y, z, plain block or None, portal block or None)] for every changed cell."""
    wa, _, _, _, _ = build(wd, None)
    wb, _, _, _, _ = build(wd, VARIANT)
    rows = []
    for p in sorted(set(wa.blocks) | set(wb.blocks)):
        a, b = wa.blocks.get(p), wb.blocks.get(p)
        key = lambda q: None if q is None else (q.name, tuple(sorted(q.props.items())))   # noqa: E731
        if key(a) != key(b):
            X, Z = wd.xz(p[0], p[2])
            rows.append((X, p[1] + wd.dy(), Z, a, b))
    return rows


def fmt(b):
    if b is None:
        return 'air'
    return b.name + ('[' + ','.join(f'{k}={v}' for k, v in sorted(b.props.items())) + ']' if b.props else '')


def readme(wd, info, model, model_ctx, rows):
    wk = wd.world()
    walk = wk['walk_y']
    pr = info['portal']
    fx0, yb, fz, fx1, top = pr['frame']
    cell = pr['cells']
    gx0, _, gz0, _ = wd.module_box(BID)
    Xw = lambda c: wd.xz(gx0 + c[0], gz0 + c[1])      # noqa: E731  plot-frame cell -> (X, Z)
    fr = [Xw(c) for c in cell['frame']]
    fX = sorted({a for a, _ in fr})                 # the frame's X (plane along Z) ...
    fZ = (min(z for _, z in fr), max(z for _, z in fr))
    inner = sorted(z for _, z in fr)[1:-1]
    ap, ex, co = Xw(cell['approach'][0]), Xw(cell['exit'][0]), Xw(cell['corridor'])
    side = lambda x: 'west' if x < fX[0] else 'east'     # noqa: E731
    bw, cw, sw = Xw(cell['barrel']), Xw(cell['chest']), Xw(cell['stand'])
    plot = tuple(wd.placements[BID]['plots'][0])
    chunk = (wd.xz(gx0, gz0)[0] // 16, wd.xz(gx0, gz0)[1] // 16)
    mn, mx, mc, xc = model.min, model.max, model_ctx.min, model_ctx.max
    size = lambda a, b: ' x '.join(str(b[i] - a[i] + 1) for i in (0, 1, 2))   # noqa: E731
    mats = sorted(model.materials().items(), key=lambda kv: -kv[1])
    mrows = '\n'.join(f'| {k.replace("minecraft:", "")} | {v:,} |' for k, v in mats)
    wk0 = [Xw(c) for c in cell['work']]               # smithing, crafting, barrels
    return f'''# Lava house with the Nether portal room, as 3D files

The portal room is an option of the lava house on plot {plot} (chunk **{chunk[0]}, {chunk[1]}**): the real lava house in the
ward style (form `cauldron_hall`, with its smelting hall), plus a Nether portal room on the UPPER storey's back room. The
default house (`lava_house/` files of the lava-house build) is not changed; only blocks at Y {walk + 5} and above differ.
Walking level Y {walk}, plot pad top Y {walk - 1}, gate facing north, iron door on the west wall. +X east, -Z north, +Z south.
The files show the build as it looks in the game.

| File | What it is |
|---|---|
| `{STEM}_viewer.html` | 3D model for any browser, phone friendly (drag, pinch, layer slider). Start here |
| `{STEM}.litematic` | Litematica schematic |
| `{STEM}.nbt` | Vanilla structure-block file |
| `{STEM}.obj` / `.mtl` | Plain 3D model |
| `{STEM}_placement.txt` | numbers written by the exporter |
| `{STEM}_with_curtain.*` | the same plus the curtain run beside it, for context |
| `portal_room_changes.txt` | every block the portal room changes compared with the plain lava house |

## Where it goes

| | Portal-room house | With the curtain |
|---|---|---|
| Paste corner (minimum X, Y, Z) | **X {mn[0]}, Y {mn[1]}, Z {mn[2]}** | **X {mc[0]}, Y {mc[1]}, Z {mc[2]}** |
| World box | X {mn[0]}..{mx[0]}, Y {mn[1]}..{mx[1]}, Z {mn[2]}..{mx[2]} | X {mc[0]}..{xc[0]}, Y {mc[1]}..{xc[1]}, Z {mc[2]}..{xc[2]} |
| Size (E-W x up x N-S) | {size(mn, mx)} | {size(mc, xc)} |
| Blocks (air not counted) | {len(model.states):,} | {len(model_ctx.states):,} |

Same paste corner as the plain lava house (X 2688, Y 92, Z -208), so you can paste this file over the plain one.

## Where the portal is, and why

The smelting hall fills the ground back room (furnace row, hopper chain in the floor layer, stair), so the ground floor has
no free place for a 4 x 5 frame with a sunk bottom row, headroom and approach cells on both sides (the cauldron hall's central aisle
must stay open). The portal is on the upper storey instead, in the back room above the smelting hall.

- Obsidian frame 4 x 5, plane along Z (it faces west and east): X {fX[0]}, Z {fZ[0]}..{fZ[1]}, Y {walk + yb}..{walk + top}. The bottom row (Y {walk + yb})
  replaces the upper slab's top row (the slab's lower row, Y {walk + yb - 1}, stays, so the ground floor's ceiling is unchanged). The top row meets the roof deck.
  Inner portal Z {inner[0]}..{inner[-1]}, Y {walk + yb + 1}..{walk + top - 1}. Light the portal by hand (flint and steel); the files show the lit portal blocks.
- Approach on the {side(ap[0])} side (X {ap[0]}) and back exit on the {side(ex[0])} side (X {ex[0]}): polished blackstone brick thresholds in the floor's top row (Y {walk + yb}).
  A 1-wide corridor at Z {co[1]} runs round the frame's north end, so both sides, the stair arrival and the lava gallery stay connected.
- Drop-off barrel at X {bw[0]}, Y {walk + 6}, Z {bw[1]} on a hopper (Y {walk + yb}) pointing {'south' if cw[1] > bw[1] else 'north'} into a chest at X {cw[0]}, Y {walk + yb}, Z {cw[1]}
  (the cell above the chest is walkable floor, so it opens).
- Work wall (smithing table, crafting table, two stacked barrels) along the {'south' if wk0[0][1] > fZ[1] else 'north'} wall of the back room, Z {wk0[0][1]}:
  smithing table X {wk0[0][0]}, crafting table X {wk0[1][0]}, barrels X {wk0[2][0]} (Y {walk + 6} and {walk + 7}). Armour stand (an entity, place by hand) at X {sw[0]}, Z {sw[1]}.
- Not built: the blackstone bench (its wall holds the work wall) and the window surrounds with crying obsidian keystones of the first design
  (the upper windows belong to the lava house's own accent set). Fire: the barrels are at least 4 blocks from any lava (checked, fire range 3). Soft glow only (the portal).

The lava supply, the cauldron hall, the smelting hall, the stair and the stairwell are the plain lava house's, untouched.

## Loading

Litematica: copy `{STEM}.litematic` to `.minecraft/schematics/`, **M** > **Load Schematics**, then **Schematic Placements** > the placement >
**Configure**, origin **X {mn[0]}, Y {mn[1]}, Z {mn[2]}** (curtain file: **X {mc[0]}, Y {mc[1]}, Z {mc[2]}**), rotation none, mirror none. If the curtain is
already built, paste the alone file, or keep schematic air from replacing blocks.
Structure block: copy `{STEM}.nbt` to `<world>/generated/minecraft/structures/`, place a structure block outside the box (X {mn[0] - 2}, Y {mn[1]}, Z {mn[2]}), mode Load, name `minecraft:{STEM}`,
relative position 2, 0, 0.
Place the 20 lava buckets last (see the lava house README). Java data version 3953; newer 1.21.x read the files.

## Materials (including the pad layer)

| block | count |
|---|---|
{mrows}

## Source

Spec variant `portal_room` in `buildings/lava_house.json` (every number has a source: BRIEF or ESTIMATE), overlay
`castlekit/forms/lava_house_portal.py`, called from the `cauldron_hall` form only when the variant is selected. {len(rows)} cells differ from the plain house.
'''


def export_all(wd, out, quiet=True):
    w, mine, ctx, info, b = build(wd)
    pl = wd.placement()
    wk = wd.world()
    title = 'Lava house with the Nether portal room'
    note = (f'{title}: {b.form_name} in style {wd.style.name}, variant {VARIANT}. Walking level Y '
            f'{wk["walk_y"]}, plot pad top Y {wk["walk_y"] - 1}, gate facing {wk["facing"]}. '
            f'Plot {tuple(wd.placements[BID]["plots"][0])}.')
    os.makedirs(out, exist_ok=True)
    res = export(A.sub(w, mine), os.path.join(out, STEM), FORMATS, placement=pl, name=STEM,
                 author=AUTHOR, title=title, note=note, quiet=quiet)
    res2 = export(A.sub(w, mine | ctx), os.path.join(out, STEM + '_with_curtain'), FORMATS,
                  placement=pl, name=STEM + '_with_curtain', author=AUTHOR,
                  title=title + ' and the curtain', note=note + ' Curtain and towers alongside for context.',
                  quiet=quiet)
    rows = diff(wd)
    with open(os.path.join(out, 'portal_room_changes.txt'), 'w') as f:
        f.write('World X, Y, Z: plain lava house -> with the portal room\n')
        for X, Y, Z, a, b2 in rows:
            f.write(f'{X} {Y} {Z}: {fmt(a)} -> {fmt(b2)}\n')
    with open(os.path.join(out, 'README.md'), 'w') as f:
        f.write(readme(wd, info, res['model'], res2['model'], rows))
    return res, res2, info, b, rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('out', nargs='?', default=os.path.join('out', 'portal_room_3d'))
    a = ap.parse_args(argv)
    wd = Ward(WARD)
    print(wd.summary())
    res, res2, info, b, rows = export_all(wd, a.out)
    m = res['model']
    print(f'{len(m.states)} blocks, paste corner {m.min}, box {m.min}..{m.max}; with curtain '
          f'{len(res2["model"].states)}, corner {res2["model"].min}; {len(rows)} cells differ from the plain house'
          + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main())
