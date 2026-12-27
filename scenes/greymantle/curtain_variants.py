"""Curtain wall field-face texture variants: the ring (curtain, gatehouse,
seam and corner towers; no pads) built from the ward file with each named
variant of buildings/curtain.json, exported in world coordinates and
rendered as a close-up of the front wall.

    python scenes/greymantle/curtain_variants.py              # export + render
    python scenes/greymantle/curtain_variants.py --no-render  # exports only
    python scenes/greymantle/curtain_variants.py --only corbelled full
    python -m blockrender scenes/greymantle/curtain_variants.py

Writes, for each variant (and the plain wall, no variant, as 'baseline'):

    out/curtain_variants/<variant>/ring_<variant>.litematic / .nbt /
        _viewer.html / _blocks.json / _placement.txt
    out/curtain_variants_<variant>_closeup.png    front wall, corner tower -> gate
    out/curtain_variants_<variant>_profile.png    section through a buttress column (field side right;
                                                  design x 38, the wall rail's at x 44)
    out/curtain_variants_compare.png              the close-ups side by side
    out/curtain_variants_profiles.png             the sections side by side
    out/curtain_variants_wallrail_vs_current.png  the parapet top of ward 1's previous wall
                                                  (buttressed) next to the stone wall rail
                                                  ward 1 builds now
                                                  (block posts every 5, lantern posts on two walls every 10
                                                  with a buttress under each)

and prints each variant's block count, world extents and the extra
materials compared with the baseline. The variants are defined in
buildings/curtain.json ("variants"); the features in
castlekit/forms/curtain_walk.py (FEATURES). The baseline is the plain wall
as first built; ward 1 (wards/v10_ward.json) builds 'buttressed_wallrail'
(USER, Dec 2026: the user approved the stone wall rail design for ward 1); it
built 'buttressed' before (USER, Dec 2026: the user's choice); the others are
PROPOSALS. 'buttressed_wallrail' (the user's idea, Dec 2026) is the buttressed wall with the merlons and diorite slab
coping replaced by a continuous stone-brick wall rail, a stone-brick block
post (one stone block in the rail line, no cap: the user, "the posts on 5
should only be one block not two") on every world X (Z on the sides)
ending in 5 and a lantern post on
every one ending in 0: the block post's stone-brick body with two
stone-brick walls and a lantern on it (The user: "the post the same height as
the intermediate post and use 2 fences"); its buttresses stand under the
lantern posts (world coordinates ending in 0) instead of every 8 (USER,
Dec 2026: the user chose "Under the lantern posts, every 10"), each joined to
its post by a full stone-brick block where the corbel stair was (The user:
"the stair under the posts above the buttress should be a block").
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

from blockrender import World, render, iso, ortho, Style      # noqa: E402
from blockrender.export import Model, export                 # noqa: E402
from castlekit import Ward                                   # noqa: E402
from castlekit import handed as H                            # noqa: E402
from check_identity import RING_IDS                          # noqa: E402

WARD = 'v10_ward'
BASELINE = 'baseline'                       # the plain wall (no variant, variants={'curtain': None})
with open(os.path.join(HERE, 'wards', WARD + '.json')) as _f:
    WARD_VARIANT = json.load(_f)['curtain'].get('variant')   # the one the ward builds (buttressed_wallrail)
VARIANTS = (BASELINE, 'corbelled', 'buttressed', 'buttressed_wallrail', 'banded', 'full')
WALLRAIL = 'buttressed_wallrail'  # USER (Dec 2026): stone wall rail for the diorite slabs and merlons;
                            # USER, Dec 2026: the user approved the stone wall rail design for ward 1
PREVIOUS = 'buttressed'     # USER (Dec 2026): what ward 1 built before the wall rail (vs-current sheet)
BLOCK_GRID = 5              # USER (The user: "maybe do blocks every 5"): block posts on X ending in 0 or 5 (labels)
LANTERN_GRID = 10           # USER (the user's earlier "posts every 10"): lantern posts on X ending in 0 (labels)
LANTERN_TOP = 4             # USER (The user: "have the post be the same height as the intermediate post
                            # and use 2 fences"): the lantern at walk + 4 on two stone-brick walls
                            # (labels; the form's POST_BODY_UP and POST_TOP_N set the blocks)
FORMATS = ('litematic', 'nbt', 'html', 'json')
AUTHOR = 'modular-castle'
OUT = 'out'
EXPORT_DIR = os.path.join(OUT, 'curtain_variants')
CLOSE_X = (28, 57)          # DERIVED (view only): the front run between the corner tower
                            # (design x 20..27) and the gatehouse (58..69)
CLOSE_IN = 4                # ESTIMATE (view only): rows behind the field face shown
SECTION_X = 38              # ESTIMATE (view only): design column of the section (a buttress)
SECTION_X_OF = {'buttressed_wallrail': 44}   # DERIVED (view only): the wall rail's buttresses
                            # stand under the lantern posts (USER: the user chose it) (world X 2650, 2660, 2670 here); x 44 is
                            # world X 2660, a buttress and a lantern post
SECTION_IN = 5              # ESTIMATE (view only): rows behind the field face in the section
LABEL_SIZE = 26             # ESTIMATE (view only): label font px
CLOSE_SCALE = 52            # ESTIMATE (view only): px per block, close-up
SECTION_SCALE = 70          # ESTIMATE (view only): px per block, section
CLOSE_YAW = 32              # ESTIMATE (view only): turn toward the field face
SHEET_W = 3200              # ESTIMATE (view only): width of the side-by-side sheets
CLOSE_PITCH = 22            # ESTIMATE (view only): lower than isometric to see the corbels
TOP_ROWS = 4                # ESTIMATE (view only): parapet close-up: rows shown below the walk
TOP_PITCH = 38              # ESTIMATE (view only): parapet close-up: higher, to see the rail on top
TOP_SCALE = 58              # ESTIMATE (view only): parapet close-up px per block
TILES = os.path.join(OUT, '_curtain_wallrail')   # the vs-current sheet's tiles


def build(wd, variant):
    v = None if variant == BASELINE else variant
    w, own, infos, blds = wd.build(ids=RING_IDS, curtain=True, variants={'curtain': v})
    infos['curtain_blocks'] = own['curtain']
    return w, infos, wd.curtain_spec(v)


def title_of(spec, variant):
    if variant == BASELINE:
        return 'Baseline: the plain wall (no variant)'
    t = spec.data['variants'][variant].get('title', variant)
    if variant == WARD_VARIANT:
        return f'{t} (ward 1)'
    return f'{t} (ward 1 before)' if variant == PREVIOUS else t


def export_variant(wd, variant, w, spec, quiet=True):
    pl = wd.placement()
    name = f'ring_{variant}'
    feats = spec.form.features(spec.m) if hasattr(spec.form, 'features') else {}
    note = (f'Curtain ring, variant {variant!r}: {title_of(spec, variant)}. '
            f'Features: {", ".join(sorted(feats)) or "none (the plain wall)"}. {wd.summary()}. '
            f'Curtain, gatehouse, seam and corner towers; no pads.')
    return export(w, os.path.join(EXPORT_DIR, variant, name), FORMATS, placement=pl, name=name,
                  author=AUTHOR, title=f'Curtain ring: {title_of(spec, variant)}', note=note,
                  quiet=quiet)


def crop(w, keep):
    out = World()
    out.blocks = {p: b for p, b in w.blocks.items() if keep(*p)}
    return out


def closeup(wd, variant, w, infos, spec, st):
    rz0 = wd.ring[2]
    x0, x1 = CLOSE_X
    mine = infos['curtain_blocks']                   # the curtain's blocks only
    sub = crop(w, lambda x, y, z: (x, y, z) in mine and x0 <= x <= x1 and
               z <= rz0 + CLOSE_IN - 1 and y >= wd.g)
    R = spec.roles
    acc = infos['curtain']['front']['accents']
    swap = {'left': 'right', 'right': 'left'}        # world-true view: the form's sides swap
    labs = [H.L(R.text(t), pt, swap.get(side, side)) for t, pt, side in acc
            if x0 <= pt[0] <= x1 + 1 and not t.startswith('Walk')]   # the walk: see the section
    if variant == BASELINE:
        labs = [H.L(R.text(t), pt, swap.get(side, side)) for t, pt, side in acc[:1]] + [
            H.L('Plain field face: stone bricks, cobble foot', (40.5, wd.g + 2.5, rz0), 'right'),
            H.L('Parapet flush with the face', (44.5, wd.g + 6.5, rz0), 'left')]
    path = f'{OUT}/curtain_variants_{variant}_closeup.png'
    # world-true (castlekit/handed.py): from outside the front (north) wall, west on the right
    render(H.world(sub), iso('front-right', yaw=CLOSE_YAW, pitch=CLOSE_PITCH), path, labels=labs,
           title=f'Curtain texture: {title_of(spec, variant)}',
           note=f'Front wall between the corner tower and the gatehouse (design x {x0}..{x1}, '
                f'curtain blocks only), from ground level Y {wd.world()["walk_y"]}; '
                f'style {wd.style.name}',
           scale=CLOSE_SCALE, style=st, compass=H.rose(wd.rose()))
    return path


def parapet_top(wd, variant, w, infos, spec, st):
    """The front parapet seen from higher up, walk and inner rail included:
    the slab coping (ward 1's previous wall) or the wall rail and lantern posts (ward 1 now)."""
    rz0 = wd.ring[2]
    x0, x1 = CLOSE_X
    walk = wd.g + wd.style.p.wall_walk
    mine = infos['curtain_blocks']
    sub = crop(w, lambda x, y, z: (x, y, z) in mine and x0 <= x <= x1 and
               z <= rz0 + CLOSE_IN - 1 and y >= walk - TOP_ROWS)
    phase = wd.ring[0]
    X = lambda x: wd.xz(x, rz0)[0]                    # noqa: E731
    mer = [x for x in range(x0, x1 + 1) if (x + phase) % 2 == 0]
    labs = []
    if variant == WALLRAIL:
        lit = [x for x in range(x0, x1 + 1) if X(x) % LANTERN_GRID == 0]
        blk = [x for x in range(x0, x1 + 1) if X(x) % BLOCK_GRID == 0 and x not in lit]
        free = [x for x in range(x0, x1 + 1) if x not in lit and x not in blk]
        labs.append(H.L('Stone-brick wall rail, no merlons', (free[2] + 0.5, walk + 1.5, rz0 - 0.5), 'right'))
        b, l = blk[len(blk) // 2], lit[-1]            # one of each; the note lists them all
        labs.append(H.L(f'Block post on X {X(b)} (every 5): one stone block',
                        (b + 0.5, walk + 1.5, rz0 - 0.5), 'right'))
        labs.append(H.L(f'Lantern post on X {X(l)} (every 10): two wall blocks on a block post',
                        (l + 0.5, walk + LANTERN_TOP + 0.4, rz0 - 0.5), 'left'))
        bl = lit[len(lit) // 2]                       # a buttress under a lantern post
        labs.append(H.L(f'Buttress joined to the lantern post on X {X(bl)}',
                        (bl + 0.5, walk - 2.5, rz0 - 1), 'left'))
        extra = (f'; block posts on X {", ".join(str(X(x)) for x in blk)}, '
                 f'lantern posts on X {", ".join(str(X(x)) for x in lit)}')
    else:
        extra = ''
        crn = [x for x in range(x0, x1 + 1) if (x + phase) % 2]
        labs += [H.L('Polished diorite slab on each crenel', (crn[2] + 0.5, walk + 1.25, rz0 - 0.5), 'right'),
                 H.L('Merlons with a diorite slab coping', (mer[-3] + 0.5, walk + 2.25, rz0 - 0.5), 'left')]
    labs.append(H.L('Inner railing (unchanged)', ((x0 + x1) // 2 + 0.5, walk + 0.9, rz0 + 3.5), 'left'))
    os.makedirs(TILES, exist_ok=True)
    path = os.path.join(TILES, f'parapet_{variant}.png')
    render(H.world(sub), iso('front-right', yaw=CLOSE_YAW, pitch=TOP_PITCH), path, labels=labs,
           title=f'Parapet: {title_of(spec, variant)}',
           note=f'Front wall top, design x {x0}..{x1} (world X {X(x0)}..{X(x1)}, west on the right), '
                f'the top {TOP_ROWS} rows of wall, walk and parapet{extra}',
           scale=TOP_SCALE, style=st, compass=H.rose(wd.rose()))
    return path


def profile(wd, variant, w, spec, st):
    rz0 = wd.ring[2]
    sx = SECTION_X_OF.get(variant, SECTION_X)
    sub = crop(w, lambda x, y, z: x == sx and rz0 - 3 <= z <= rz0 + SECTION_IN - 1
               and y >= wd.g - 1)
    Y = lambda y: y + wd.dy()                        # noqa: E731
    cp = 'corbelled_parapet' in (spec.form.features(spec.m) if variant != BASELINE else {})
    labs = [H.L(f'Walk on Y {Y(wd.g + wd.style.p.wall_walk)}' + (', 3 wide' if cp else ''),
              (sx + 0.5, wd.g + wd.style.p.wall_walk, rz0 + 2.5), 'right'),
            H.L(f'Field face (Z {wd.xz(0, rz0)[1]})', (sx + 0.5, wd.g + 1.5, rz0), 'right')]
    if variant == WALLRAIL:
        walk = wd.g + wd.style.p.wall_walk
        labs += [H.L('Lantern post: two wall blocks on a block post',
                     (sx + 0.5, walk + LANTERN_TOP + 0.4, rz0 - 0.5), 'right'),
                 H.L('Buttress joined to the post: the corbel a full block',
                     (sx + 0.5, walk - 0.5, rz0 - 1), 'right')]
    path = f'{OUT}/curtain_variants_{variant}_profile.png'
    render(H.world(sub), ortho('left'), path, labels=labs,    # world-true, seen from the east
           title=f'Section: {variant}',
           note=f'Slice through design x {sx} (world X {wd.xz(sx, rz0)[0]}), seen from the east; field (north) side on the right, ward side on the left', scale=SECTION_SCALE, style=st)
    return path


def sheet(paths, out, cols, title):
    from PIL import Image, ImageDraw
    from blockrender.render import font
    ims = [Image.open(p).convert('RGB') for p in paths]
    w = max(i.width for i in ims)
    h = max(i.height for i in ims)
    rows = (len(ims) + cols - 1) // cols
    head = 90
    S = Image.new('RGB', (cols * w, head + rows * h), (236, 233, 226))
    d = ImageDraw.Draw(S)
    d.text((30, 24), title, fill=(30, 30, 30), font=font(40))
    for k, im in enumerate(ims):
        S.paste(im, ((k % cols) * w, head + (k // cols) * h))
    if S.width > SHEET_W:
        S = S.resize((SHEET_W, round(S.height * SHEET_W / S.width)), Image.LANCZOS)
    S.save(out)
    print(f'wrote {out}  {S.width}x{S.height}')
    return out


def materials_diff(base, other):
    keys = sorted(set(base) | set(other))
    return {k: other.get(k, 0) - base.get(k, 0) for k in keys if other.get(k, 0) != base.get(k, 0)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--only', nargs='+', choices=VARIANTS)
    ap.add_argument('--no-render', action='store_true')
    ap.add_argument('--no-export', action='store_true')
    a = ap.parse_args(argv)
    names = a.only or VARIANTS
    wd = Ward(WARD)
    st = Style(label_size=LABEL_SIZE, label_gap=12)
    mats, close, prof, tops = {}, [], [], {}
    print(wd.summary())
    for v in names:
        w, infos, spec = build(wd, v)
        if not a.no_export:
            res = export_variant(wd, v, w, spec)
            m = res['model']
            mats[v] = m.materials()
            print(f'{v:11s} {len(m.states):6d} blocks, world X {m.min[0]}..{m.max[0]} '
                  f'Y {m.min[1]}..{m.max[1]} Z {m.min[2]}..{m.max[2]}, paste corner {m.min}'
                  + (f'; NOT EXPORTED {dict(m.unmapped)}' if m.unmapped else ''))
        if not a.no_render:
            close.append(closeup(wd, v, w, infos, spec, st))
            prof.append(profile(wd, v, w, spec, st))
            if v in (PREVIOUS, WALLRAIL):
                tops[v] = parapet_top(wd, v, w, infos, spec, st)
    if BASELINE in mats:
        for v in names:
            if v != BASELINE and v in mats:
                print(f'{v}: materials vs baseline: {materials_diff(mats[BASELINE], mats[v])}')
    if len(close) > 1:
        sheet(close, f'{OUT}/curtain_variants_compare.png', 2,
              'Curtain field-face texture: ' + ' / '.join(names))
        sheet(prof, f'{OUT}/curtain_variants_profiles.png', len(prof),
              f'Wall sections through a buttress column (design x {SECTION_X}; '
              f'{WALLRAIL} at x {SECTION_X_OF[WALLRAIL]}, under a lantern post; field side right)')
    if len(tops) == 2:
        sheet([tops[PREVIOUS], tops[WALLRAIL]], f'{OUT}/curtain_variants_wallrail_vs_current.png', 1,
              'Parapet: ward 1 before (merlons, diorite slab coping) vs ward 1 now (stone wall rail and posts)')
    return 0


if __name__ == '__main__':
    # under `python -m blockrender <scene>` argv holds the scene path, not options
    main(sys.argv[1:] if sys.argv[0].endswith('curtain_variants.py') else [])
