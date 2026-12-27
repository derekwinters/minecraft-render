"""Curtain form 'walk_parapet': the ring's curtain, one run per side
(kit.curtain). wall_thick rows from the field face, solid to the walk; the
field-side parapet with merlons on even ward columns and accent coping, the
walk on walk_rows, the inner railing on rail_row, a base foot on the field
face. The columns whose walk cell lies in a tower or wall building are left
to that piece.

Drawn on a kit side frame (Canvas.side): u along the side, d from the
field face. The ward passes m['us'] (the columns to build) and
m['merlon_phase'] (the side's ward offset along u).

FIELD-FACE TEXTURE (m['features'], all off by default; the default curtain
is the kit's block for block). Each feature is switched on with
{"on": true, ...} in a building spec or a named variant
(buildings/curtain.json "variants"); options not given take FEATURES below.
Everything is drawn after the plain run, on the field side only: the inner
face, the footprint's inner plane and the walk height never move.

  corbelled_parapet  the parapet (row, merlons, coping) carried 1 block out
                     beyond the field face on upside-down stairs (corbels) at
                     the row under it. every: corbel on every column (1) or
                     every other one with a top slab between (2). tiers 2: a
                     second corbel under each merlon. backing 'walk': the old
                     parapet row is cleared and the walk is 3 wide; 'solid':
                     it stays (a 2-thick parapet). moulding: a flush course
                     of that role on the face at the corbel row (None = off).
  buttresses         stepped buttresses on the field face every `spacing`
                     columns, centred on each run between towers and gate,
                     `margin` columns clear of them; heights[k] rows at
                     1 + k out. Under a corbelled parapet the first step
                     rises solid to the corbel. align 'world_grid': instead
                     of the run rhythm, a buttress on every column whose
                     world coordinate along the run (m['world_u'], as
                     wall_rail's posts) is a multiple of `grid` and at
                     least `end_gap` columns from either run end (spacing
                     and margin are then unused), e.g. grid 10 puts one
                     under each wall_rail lantern post. end_gap 1 keeps
                     them off a tower's base skirt, as the plinth's.
                     post_join (with a corbelled parapet): the corbel over
                     each buttress is a full `role` block instead of an
                     upside-down stair, so the buttress, the corbel and a
                     wall_rail post above read as one continuous column on
                     the field face (the lower steps keep their stair caps).
  plinth             battered foot: `rows` base rows 1 out of the face with a
                     base-stair cap, stopping end_gap columns short of each
                     run end (a corner tower wraps its own base skirt there).
  string_course      a band at row y: 'projecting' (upside-down trim stairs
                     1 out), 'ledge' (right-way-up stairs) or 'flush'
                     (band_role in the face row).
  recessed_panels    the face row cleared 1 deep over rows y0..y1 between
                     buttresses (needs buttresses), `inset` columns from each.
  arrow_slits        1 x h openings in the face row from row y, midway between
                     buttresses (or at the buttress rhythm without them).
  banners            banners at row y hung on the front of every other
                     buttress (on the face at the buttress rhythm without
                     buttresses, where the cell is free).
  wall_rail          (PROPOSAL, the user's idea) a lighter parapet: the merlons
                     and the polished diorite slab coping (accent_a_slab) go;
                     a continuous `rail` (stone-brick wall) stands on the
                     parapet row at walk + 1. Posts on the columns whose
                     world coordinate along the run (m['world_u']: X on the
                     front and back, Z on the sides) is a multiple of
                     `block_grid`: `post` (stone bricks) from the parapet row
                     up to walk + `block_up`, a `cap` slab on top. Those that
                     are also a multiple of `grid` are lantern posts instead:
                     `post` up to walk + `body_up`, `top_n` `post_top` walls
                     and a lantern on them.
                     The inner railing is left as it is.
"""
from .. import parts as P
from ..specs import merge

KIND = 'curtain'
NAME = 'walk_parapet'

# wall_rail (the stone-wall rail proposal)
WALL_RAIL = 'rail'          # USER (The user: "stone walls instead of diorite slabs", then "fewer
                            # blocks ... more fences instead"): a continuous stone_brick_wall rail
                            # on the parapet row at walk + 1, no merlons
BLOCK_POST_GRID = 5         # USER (The user: "keep blocks for main posts. Maybe do blocks every 5"):
                            # block posts on world coordinates ending in 0 or 5
BLOCK_POST_UP = 1           # ESTIMATE: a block post is stone bricks from the parapet row to walk + 1
                            # (level with the rail, one solid block in the rail line) ...
BLOCK_POST_CAP = None       # USER (The user: "the posts on 5 should only be one block not two"): ... with
                            # nothing on top (the last round's stone brick slab cap at walk + 2 is
                            # gone); a role here caps it again at walk + 2
POST_GRID = 10              # USER (the user's earlier "posts every 10", not restated in their newer note):
                            # lantern posts on world coordinates ending in 0 (a subset of the 5s)
POST_BODY = 'wall'          # ESTIMATE (as the stone arch bridge's 'stone' grid post): stone bricks
POST_TOP = 'rail'           # USER (The user: "use 2 fences instead of a block and fence to raise it"):
POST_TOP_N = 2              # two stone-brick walls over the body ...
POST_LIGHT = 'lantern'      # ESTIMATE (as the bridge post): ... and a lantern standing on the top one
POST_BODY_UP = 1            # USER (The user: "have the post be the same height as the intermediate
                            # post"): a lantern post's body is stone bricks to walk + 1, as a block
                            # post's (no slab cap), the walls at walk + 2 and walk + 3 and the lantern
                            # at walk + 4 (one lower than the last round's walk + 5; 2 gives walls
                            # at walk + 3..4 and the lantern at walk + 5)
BUTTRESS_POST_JOIN = False  # USER (The user: "the stair under the posts above the buttress should be a
                            # block"): on in the buttressed_wallrail variant only

FEATURES = {
    'corbelled_parapet': dict(on=False, every=1, tiers=1, corbel='trim_stairs', alt='trim_slab',
                              backing='walk', moulding=None),
    'buttresses': dict(on=False, spacing=8, margin=2, width=1, heights=[5, 2], cap='trim_stairs',
                       align='run', grid=10, end_gap=1, post_join=BUTTRESS_POST_JOIN, role='wall'),
    'plinth': dict(on=False, rows=1, cap='base_stairs', end_gap=1),
    'string_course': dict(on=False, y=3, mode='projecting', role='trim_stairs', band_role=None),
    'recessed_panels': dict(on=False, y0=1, y1=2, inset=1),
    'arrow_slits': dict(on=False, y=1, h=2),
    'banners': dict(on=False, y=3, role='banner'),
    'wall_rail': dict(on=False, rail=WALL_RAIL, block_grid=BLOCK_POST_GRID, block_up=BLOCK_POST_UP,
                      cap=BLOCK_POST_CAP, grid=POST_GRID, post=POST_BODY, post_top=POST_TOP,
                      top_n=POST_TOP_N, light=POST_LIGHT, body_up=POST_BODY_UP),
}


def features(m):
    """{name: options} of the features switched on in m['features']."""
    got = m.get('features') or {}
    unknown = set(got) - set(FEATURES)
    if unknown:
        raise KeyError(f'curtain: no feature {sorted(unknown)}; have {sorted(FEATURES)}')
    return {k: merge(FEATURES[k], v) for k, v in got.items() if v.get('on')}


def footprint(m, p):
    us = m['us']
    return (min(us), max(us), 0, p.wall_thick - 1) if us else (0, -1, 0, -1)


def segments(us):
    """Runs of consecutive columns in us."""
    out = []
    for u in sorted(us):
        if out and u == out[-1][-1] + 1:
            out[-1].append(u)
        else:
            out.append([u])
    return out


def rhythm(seg, spacing, width=1, margin=2):
    """Columns (first column of each) of a row of width-wide features every
    `spacing` columns, centred on the run seg, at least margin columns from
    either end."""
    a, b = seg[0] + margin, seg[-1] - margin - width + 1
    if b < a:
        return []
    n = (b - a) // spacing + 1
    start = a + ((b - a) - (n - 1) * spacing) // 2
    return [start + i * spacing for i in range(n)]


def along_run(m, us):
    """{u: world coordinate along the run} (m['world_u']; without a world,
    the ward frame u + merlon_phase)."""
    return m.get('world_u') or {u: u + m['merlon_phase'] for u in us}


def buttress_cols(seg, o, along):
    """First columns of the buttresses on the run seg: the centred rhythm, or
    (align 'world_grid') every column whose world coordinate is a multiple of
    o['grid'], the buttress's whole width at least o['end_gap'] columns from
    either end of the run (the end column touches a tower's base skirt)."""
    if o.get('align', 'run') == 'run':
        return rhythm(seg, o['spacing'], o['width'], o['margin'])
    if o['align'] != 'world_grid':
        raise ValueError(f"curtain buttresses: align {o['align']!r}; have 'run', 'world_grid'")
    g = o.get('end_gap', 1)
    on = set(seg[g:len(seg) - g])
    return [u for u in seg if along[u] % o['grid'] == 0
            and all(u + dx in on for dx in range(o['width']))]


def texture(c, m, p, us):
    """Draw the switched-on field-face features on the columns us. Returns
    label accents [(text, (u, y, d), side)] in the local frame."""
    F = features(m)
    if not F or not us:
        return []
    walk, phase = p.wall_walk, m['merlon_phase']
    acc = []                                     # labels anchored in the first run
    s0 = segments(us)[0]
    cp = F.get('corbelled_parapet')
    bt = F.get('buttresses')
    bays = []                                    # (buttress columns, segment) per run
    along = along_run(m, us)
    for seg in segments(us):
        bays.append((buttress_cols(seg, bt or FEATURES['buttresses'], along), seg))
    if bt:
        hs = list(bt['heights'])
        if cp:                                   # the first step rises to the corbel row
            hs[0] = walk - 1
        for cols, _ in bays:
            for u in cols:
                cells = [(u + dx, -(k + 1)) for dx in range(bt['width']) for k in range(len(hs))]
                P.foundation(c, cells, batter_every=p.batter_every)
                P.buttress(c, u, hs, role=bt['role'], cap=bt['cap'], top_solid=bool(cp),
                           width=bt['width'])
        u = _mid(bays[:1])
        if u is not None:
            every = (f'every {bt["spacing"]}' if bt.get('align', 'run') == 'run' else
                     f'on coordinate {along[u]} (every {bt["grid"]})')
            joined = ', joined to the post' if cp and bt.get('post_join') else ''
            acc.append((f'Buttress {every}: {len(hs)} steps, stair caps{joined}',
                        (u + 0.5, 1.5, -len(hs)), 'left'))
    if 'plinth' in F:
        o = F['plinth']
        g = o['end_gap']
        cols = [u for seg in segments(us) for u in seg[g:len(seg) - g]]
        P.foundation(c, [(u, -1) for u in cols], batter_every=p.batter_every)
        P.plinth(c, cols, rows=o['rows'], cap=o['cap'])
        acc.append(('Battered plinth: base + base stairs, 1 out', (s0[len(s0) // 7] + 0.5,
                                                                    o['rows'] + 0.5, -1), 'left'))
    if 'recessed_panels' in F and bt:
        o = F['recessed_panels']
        for cols, _ in bays:
            for a, b in zip(cols, cols[1:]):
                P.recess(c, range(a + bt['width'] + o['inset'], b - o['inset']), o['y0'], o['y1'])
        u = _mid(bays[:1], between=True)
        if u is not None:
            acc.append(('Recessed panel, 1 deep', (u + 0.5, o['y1'] + 0.5, 0), 'right'))
    if 'arrow_slits' in F:
        o = F['arrow_slits']
        def slit_cols(bs):
            return _between(bs) if bt else [u for cols, _ in bs for u in cols]
        for u in slit_cols(bays):
            P.slit(c, u, o['y'], 0, h=o['h'])
        first = slit_cols(bays[:1])
        if first:
            u = first[len(first) // 2]
            acc.append((f'Arrow slit 1 x {o["h"]}', (u + 0.5, o['y'] + o['h'] / 2, 0), 'right'))
    if 'string_course' in F:
        o = F['string_course']
        P.string_course(c, us, o['y'], o['mode'], o['role'], o['band_role'])
        acc.append((f'String course ({o["mode"]}) at g+{o["y"]}',
                    (s0[3 * len(s0) // 4] + 0.5, o['y'] + 0.5, -1 if o['mode'] != 'flush' else 0),
                    'right'))
    if cp:
        if cp['backing'] == 'walk':
            for u in us:
                c.clear(u, walk, 0, u, walk + 2, 0)
        if cp['moulding']:
            for u in us:
                c.put(u, walk - 1, 0, cp['moulding'])
        if cp['tiers'] >= 2:
            P.corbel_row(c, [u for u in us if (u + phase) % 2 == 0], walk - 2, -1, cp['corbel'])
        P.corbel_row(c, us, walk - 1, -1, cp['corbel'], alt=cp['alt'], every=cp['every'],
                     phase=phase, skip_taken=False)
        if bt and bt.get('post_join'):           # the corbel over each buttress a full block
            for cols, _ in bays:
                for u in cols:
                    for dx in range(bt['width']):
                        c.put(u + dx, walk - 1, -1, bt['role'])
        P.parapet(c, us, walk, -1, phase)
        um = s0[len(s0) // 2]
        acc.append(('Parapet corbelled 1 out on upside-down stairs',
                    (um + 0.5, walk - 0.5, -1), 'right'))
        if cp['backing'] == 'walk':
            acc.append(('Walk 3 wide behind the overhang', (um + 0.5, walk, 0.5), 'left'))
    if 'banners' in F:
        o = F['banners']
        y = o['y']
        out = 1 + (sum(1 for h in hs if h > y) if bt else 0)   # in front of the buttress
        hung = []
        for cols, _ in bays:
            hung.append([])
            for i, u in enumerate(cols):
                if i % 2 == 0 and c.get(u, y, -out) is None:
                    P.banner(c, u, y, -out, '+z', o['role'])
                    hung[-1].append(u)
        if hung and hung[0]:
            acc.append(('Banner on every other buttress', (hung[0][0] + 0.5, y + 0.5,
                                                           -out + 0.5), 'left'))
    if 'wall_rail' in F:
        acc += _wall_rail(c, m, p, us, F['wall_rail'], -1 if cp else 0)
    return acc


def _wall_rail(c, m, p, us, o, d):
    """The wall_rail feature on the parapet plane d (-1 under a corbelled
    parapet, else 0): above the parapet row (walk) the merlons and coping on
    the parapet plane(s) are cleared and a `rail` wall stands at walk + 1 on
    plane d; block posts on world coordinates that are multiples of
    o['block_grid'] (stone bricks to walk + block_up, an optional cap above),
    lantern posts on multiples of o['grid']."""
    walk = p.wall_walk
    along = along_run(m, us)
    acc = []
    for u in us:
        for dd in sorted({0, d}):
            if c.get(u, walk, dd) is not None:
                c.clear(u, walk + 1, dd, u, walk + 2, dd)
        if c.get(u, walk, d) is not None:
            c.put(u, walk + 1, d, o['rail'])
    lit = [u for u in us if along[u] % o['grid'] == 0]
    blocks = [u for u in us if along[u] % o['block_grid'] == 0 and u not in lit]
    for u in blocks:
        for y in range(walk, walk + o['block_up'] + 1):
            c.put(u, y, d, o['post'])
        if o['cap']:
            c.put(u, walk + o['block_up'] + 1, d, o['cap'])
    top = walk + o['body_up']
    n = o['top_n']
    for u in lit:
        for y in range(walk, top + 1):
            c.put(u, y, d, o['post'])
        for i in range(1, n + 1):
            c.put(u, top + i, d, o['post_top'])
        c.put(u, top + n + 1, d, o['light'])
    s0 = segments(us)[0]
    bs = [u for u in blocks if u in s0]
    free = [u for u in s0 if along[u] % o['block_grid'] in (2, 3)]   # midway between posts
    if free:
        u = free[len(free) // 3]
        acc.append(('Stone-brick wall rail, no merlons', (u + 0.5, walk + 1.5, d + 0.5), 'left'))
    if bs:
        u = bs[len(bs) // 2]
        what = 'stone bricks, slab cap' if o['cap'] else 'one stone block'
        acc.append((f'Block post every {o["block_grid"]} (coordinate {along[u]}): {what}',
                    (u + 0.5, walk + o['block_up'] + (1.25 if o['cap'] else 0.5), d + 0.5),
                    'right'))
    first = [u for u in lit if u in s0]
    if first:
        u = first[len(first) // 2]
        walls = 'two wall blocks' if n == 2 else f'{n} wall block{"s" * (n != 1)}'
        acc.append((f'Lantern post every {o["grid"]} (coordinate {along[u]}): '
                    f'{walls} on a block post', (u + 0.5, top + n + 1.4, d + 0.5), 'right'))
    return acc


def _between(bays):
    return [(a + b) // 2 for cols, _ in bays for a, b in zip(cols, cols[1:])]


def _mid(bays, between=False):
    cols = _between(bays) if between else [u for cs, _ in bays for u in cs]
    return cols[max(0, (len(cols) - 1) // 2)] if cols else None


def build(c, m, p):
    us = m['us']
    P.foundation(c, [(u, d) for u in us for d in range(p.wall_thick)], batter=(0, -1),
                 batter_every=p.batter_every)
    P.wall_run(c, us, p, phase=m['merlon_phase'])
    walk = p.wall_walk
    if not us:
        return dict(footprint=(0, -1, 0, -1), walk=walk, us=us, at=(0, 0, 0), accents=[])
    tex = texture(c, m, p, us)
    um = us[len(us) // 2]
    if tex:
        return dict(footprint=footprint(m, p), walk=walk, us=us, at=(um + 0.5, walk + 1, 0),
                    accents=tex, features=sorted(features(m)))
    return dict(
        footprint=footprint(m, p), walk=walk, us=us, at=(um + 0.5, walk + 1, 0),
        accents=[('Coping on merlons and crenels ({A})', (um + 0.5, walk + 2.3, 0), 'right'),
                 ('2-wide walk at g+6 (rows 1..2)', (um + 0.5, walk, p.walk_rows[1] + 0.5),
                  'right'),
                 ('Inner railing: stone-brick wall on row 3',
                  (um + 0.5, walk + 0.6, p.rail_row + 0.5), 'left'),
                 ('Cobble foot + plinth (field face)', (um + 0.5, 0.5, 0), 'left')])
