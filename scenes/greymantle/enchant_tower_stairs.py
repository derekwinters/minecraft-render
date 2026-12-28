"""Enchanting bell tower, short variant: two stair options in place of the
ladder, with a retrofit list for the tower as already built.

USER (Dec 2026): the short tower was built in survival; the ladder, and the
stairs tried in game, did not work well, so better-designed stairs were
requested, either back and forth or circular. Both options
are building-spec variants of the short tower (buildings/enchant_tower.json,
`short_switchback` and `short_spiral`, both `extends: short`, built by the
same form with its `stair` measurement, parts.landing_stair):

  * switchback: the tall tower house's stair (3 treads up, a flat 2-cell
    half-landing, 3 treads back, the top one set in the floor above, a flat
    floor landing), a 2 x 5 loop in the back strip behind the enchanting
    ring where the ladder stood, one lap per storey,
  * spiral (winding): the octagon's wall lane, 3 treads up each flat face
    and a flat 5-cell landing across each chamfer, one lap over the two
    storeys: up the east and north faces to level 2, up the west and south
    faces to the enchanting room.

Current pick (USER, Dec 2026, tentative: "Probably circular"): the winding
wall stair; the switchback stays as the alternative.

Every shell size (floor heights 0 / 6 / 12, 2-thick floors, 1-thick walls,
the 9 x 9 floor, the 4-row enchanting room) is the short tower's own, read
from the build; the stair layouts and the furniture moves are PROPOSALS.

Checks (run on every render): interiors.check_stair (each step rises 0 or
1, 2 rows of headroom over every walking cell, turns only on flat landings,
floors 2 thick or open), and check_ring: the table's 15 shelves count by
the game rule and the 5 x 5 ring, 2 rows high (the shelves, the air gap
between them and the table, the table), is block for block the built
tower's, so nothing of the stair sits in the gap.

    python -m blockrender scenes/greymantle/enchant_tower_stairs.py [--current]

With --current (as the docs site renders it) only the winding wall stair,
the tower's design, is drawn (its cutaway and plans), with no comparison.

    out/enchant_stairs_<option>_cut.png     cutaway, the north and west walls and the
                                            roof off: every level and the whole stair
    out/enchant_stairs_<option>_plans.png   plans of the three levels side by side
    out/enchant_stairs_switchback_section.png   the switchback's two lanes in profile
    out/enchant_stairs_compare.png          ladder (as built), switchback and spiral,
                                            same camera and scale
    out/enchant_stairs_retrofit.md          retrofit list per option and level, from a
                                            diff of the built tower's World
    (plan panels go to out/_enchant_stairs/)

The renders use the module's own frame, as enchant_tower_short.py does (x to
the right looking in through the door): mirrored left-right against the game,
so the retrofit list names walls by compass point (the door faces north) and
by the side they are on as you walk in.
"""
import os
import sys
from collections import Counter

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))

import interiors as I                                          # noqa: E402
from blockrender import World, render, iso, ortho, L, Style    # noqa: E402
from blockrender.render import BG, INK, font                   # noqa: E402
from castlekit import Ward                                     # noqa: E402

OUT = 'out'
TILES = 'out/_enchant_stairs'      # plan panels (intermediate tiles of the plan sheets)
WARD = 'v10_ward'                  # project file (wards/v10_ward.json)
BUILDING = 'enchant'               # placement id in the ward file
BUILT = 'short'                    # USER: the variant built in game (with the ladder)
OPTIONS = (                        # PROPOSAL: (key, spec variant, name), the two stair options
    ('switchback', 'short_switchback', 'Switchback stair'),
    ('spiral', 'short_spiral', 'Winding wall stair'),
)
LEVEL_NAMES = ('Level 1: entrance', 'Level 2: workroom', 'Level 3: enchanting room')  # CODE: short's 3 storeys
PLAN_CUT = 2                # ESTIMATE (view only): plans cut 2 rows above each floor
LABEL_SIZE = 26             # ESTIMATE (view only): label font px
CUT_SCALE = 44              # ESTIMATE (view only): px per block, cutaways
CUT_YAW, CUT_PITCH = 32, 10  # ESTIMATE (view only): cutaway camera, low enough to see into each storey
SECTION_SCALE = 48          # ESTIMATE (view only): px per block, switchback section
PLAN_SCALE = 96             # ESTIMATE (view only): px per block, plans
PANEL_H = 1300              # ESTIMATE (view only): plan sheet panel height, px
SHEET_GAP = 30              # ESTIMATE (view only): plan sheet gaps, px
COMPARE_GAP = 5             # ESTIMATE (view only): blocks between the towers in the comparison
COMPARE_SCALE = 30          # ESTIMATE (view only): px per block, comparison
FURNITURE = {               # CODE: block ids that are furniture (moved, not cut) in the retrofit list
    'bookshelf', 'lectern', 'chest', 'barrel', 'crafting_table', 'cartography_table',
    'brewing_stand', 'cauldron', 'soul_sand', 'nether_wart', 'potion_bottles', 'candle',
    'dark_oak_slab', 'spruce_stairs', 'dark_oak_stairs', 'red_carpet', 'blue_carpet', 'bed',
}
FURNITURE_NAMES = {'spruce_stairs': 'chair', 'dark_oak_slab': 'desk top',   # CODE: plain names
                   'soul_sand': 'soul sand (nether wart)', 'nether_wart': 'nether wart'}


# ------------------------------------------------------------------ build
class Tower:
    """One build of the tower (a spec variant) alone, in the ward frame, with
    the plot -> ward helpers and its stair (None for the ladder)."""

    def __init__(self, wd, variant):
        w, own, infos, blds = wd.build(ids=[BUILDING], variants={BUILDING: variant})
        self.w, self.info, self.b = w, infos[BUILDING], blds[BUILDING]
        self.loc = self.info['local']
        box = wd.module_box(BUILDING)
        self.ox, self.oz, self.g = box[0], box[2], wd.g
        self.X0, self.X1, self.Z0, self.Z1 = self.loc['octagon']
        self.XM, self.ZM = (self.X0 + self.X1) // 2, (self.Z0 + self.Z1) // 2
        self.levels = self.loc['levels']
        self.ceil = self.loc['ceil']
        self.table = self.loc['table']
        self.stair = self.loc.get('stair')
        self.edge = {(x - self.ox, z - self.oz) for (x, y, z) in w.blocks
                     if y == self.g + 1} - set(self.stair['interior'] if self.stair else ())

    def P(self, x, y, z):
        """Plot frame (y from the walking level) -> ward frame point."""
        return (self.ox + x, self.g + y, self.oz + z)

    def C(self, cell, y, dy=0.5):
        """Label point at the middle of a plot cell, y (plot) + dy."""
        return self.P(cell[0] + .5, y + dy, cell[1] + .5)

    def ward_path(self):
        st = self.stair
        W = lambda c: (c[0] + self.ox, c[1] + self.oz)          # noqa: E731
        return ([(W(c), s + self.g, k) for c, s, k in st['path']],
                [F + self.g for F in st['floors']],
                {W(c) for c in st['interior']}, {W(c) for c in st['solid']})

    # path queries (plot frame)
    def steps(self, k):
        lo, hi = self.levels[k], self.levels[k + 1]
        return [(c, s) for c, s, kind in self.stair['path'] if kind == 'step' and lo < s <= hi]

    def halves(self, k):
        lo, hi = self.levels[k], self.levels[k + 1]
        return [(c, s) for c, s, kind in self.stair['path'] if kind == 'turn' and lo < s < hi]

    def landing(self, k):
        return [c for c, s, kind in self.stair['path'] if kind == f'land{k}']

    def holes(self, k):
        """Stair cells with no floor block under level k's walking row."""
        F = self.levels[k]
        return sorted({c for c, _, _ in self.stair['path']
                       if self.w.blocks.get(self.P(c[0], F - 1, c[1])) is None})

    def rails(self, k):
        F = self.levels[k]
        return [c for c in sorted(self.stair['interior'])
                if (b := self.w.blocks.get(self.P(c[0], F, c[1]))) is not None and
                b.name in ('stone_brick_wall', 'spruce_fence')]


def check_ring(built, t):
    """The enchanting setup still works: 15 shelves by the game rule (a shelf
    2 away, at the table's row or one up, counts when the block halfway to the
    table is air), and the 5 x 5 x 2 ring box (table, gap, shelves) is block
    for block the built tower's, so no stair, slab or rail sits in it."""
    tx, ty, tz = t.table
    valid = 0
    for dy in (0, 1):
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                if max(abs(dx), abs(dz)) != 2:
                    continue
                s = t.w.blocks.get(t.P(tx + dx, ty + dy, tz + dz))
                if s is None or s.name != 'bookshelf':
                    continue
                mid = t.P(tx + (dx > 0) - (dx < 0), ty + dy, tz + (dz > 0) - (dz < 0))
                if t.w.blocks.get(mid) is None:
                    valid += 1
    assert valid == 15, f'{valid} valid bookshelves, expected 15'
    for dy in (0, 1):
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if (dx, dz) != (0, 0):
                    assert t.w.blocks.get(t.P(tx + dx, ty + dy, tz + dz)) is None, \
                        f'air gap blocked at {(tx + dx, ty + dy, tz + dz)}'
    for dy in (-2, -1, 0, 1, 2):
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                p = t.P(tx + dx, ty + dy, tz + dz)
                a, b = built.w.blocks.get(p), t.w.blocks.get(p)
                assert (a and (a.name, a.props)) == (b and (b.name, b.props)), \
                    f'ring box changed at {p}: {a} -> {b}'
    return valid


def check(built, t, name):
    path, floors, interior, solid = t.ward_path()
    lines = I.check_stair(t.w, path, floors, floors, interior, solid, name, flat_turns=True)
    shelves = check_ring(built, t)
    lines.append(f'Enchanting ring: {shelves} valid shelves, 1-block air gap clear, ring box '
                 f'(5 x 5, floor to 2 rows up) identical to the built tower')
    print('\n'.join(lines))
    return lines


# ------------------------------------------------------------------ views
def cut_world(t, dx=0):
    """View only: the tower without its north and west walls (and the door's
    lantern posts), cut under the ceiling, moved dx along x."""
    out = World()
    top = t.g + t.ceil - 1
    for (x, y, z), b in t.w.blocks.items():
        px, pz = x - t.ox, z - t.oz
        if y > top:
            continue
        if (px, pz) in t.edge and (px - t.XM) + (pz - t.ZM) < 0:
            continue
        if pz < t.Z0:
            continue
        out.blocks[(x + dx, y, z)] = b
    return out


def level_label(t, k):
    return f'{LEVEL_NAMES[k]}, floor +{t.levels[k]}'


def cut_labels(t, key):
    lv, out = t.levels, []
    tx, ty, tz = t.table
    for k in range(3):
        out.append(L(level_label(t, k), t.P(t.X1 - 0.5, lv[k] + 0.5, t.ZM + 2.5), 'right'))
    out.append(L('Enchanting table: 15 shelves, air gap untouched (checked)',
                 t.P(tx + .5, ty + .8, tz + .5), 'right'))
    if key == 'switchback':
        for k in range(2):
            c, s = t.steps(k)[1]
            out.append(L(f'3 treads up east (storey {k + 1})', t.C(c, s, -.3), 'left'))
            c, s = t.halves(k)[0]
            out.append(L(f'Half-landing at +{s} (flat turn)', t.C(c, s, -.3), 'right'))
            c, s = t.steps(k)[-2]
            out.append(L('3 treads back west, the top one set in the floor', t.C(c, s, -.3),
                         'left'))
        out.append(L('Floor landing: turns into the next flight', t.C(t.landing(1)[0], lv[1], 0),
                     'left'))
    else:
        flights = (('east wall', 'north wall, over the door'), ('west wall', 'south wall'))
        for k in range(2):
            st = t.steps(k)
            a, b = flights[k]
            c, s = st[1]
            out.append(L(f'3 treads up the {a}', t.C(c, s, -.3), 'left' if k else 'right'))
            c, s = st[4]
            out.append(L(f'3 treads up the {b}', t.C(c, s, -.3), 'left'))
            hl = t.halves(k)
            c, s = hl[len(hl) // 2]
            out.append(L(f'Landing across the chamfer at +{s} (flat)', t.C(c, s, -.3),
                         'right' if k else 'left'))
        out.append(L('Level 2 landing across the chamfer', t.C(t.landing(1)[2], lv[1], 0),
                     'left'))
        out.append(L('Door: 4 rows clear under the flight', t.P(t.XM + .5, 1, t.Z0 + 1.5),
                     'left'))
    out.append(L('Arrival in the enchanting room', t.C(t.landing(2)[0], lv[2], 0), 'right'))
    return out


def section(t, st):
    """The switchback in profile: a slice through its two lanes, looking south
    from the door side (the inner lane in front, the wall lane behind)."""
    lane_in = t.steps(0)[0][0][1]
    labels = [L(level_label(t, k), t.P(t.X0 + 1.5, t.levels[k], lane_in + .5), 'left')
              for k in range(3)]
    for k in range(2):
        c, s = t.steps(k)[1]
        labels.append(L(f'Storey {k + 1}: 3 treads up east (inner lane)', t.C(c, s, -.5), 'left'))
        c, s = t.halves(k)[0]
        labels.append(L(f'Half-landing at +{s}, polished andesite (flat turn)', t.C(c, s, -.5),
                        'right'))
        c, s = t.steps(k)[3]
        labels.append(L(f'Storey {k + 1}: 3 treads back west (wall lane), the top one in the '
                        f'floor', t.C(c, s, -.5), 'right'))
    F = t.levels[1]
    labels.append(L('Floors 2 thick; the opening above each flight', t.P(t.X0 + 1.5, F - 1, lane_in),
                    'left'))
    render(t.w, ortho('front'), f'{OUT}/enchant_stairs_switchback_section.png',
           clip={'x': (t.ox + t.X0, t.ox + t.X1), 'z': (t.oz + lane_in, t.oz + t.Z1 - 1),
                 'y': (t.g - 2, t.g + t.ceil)},
           ruler=True, grid=True, labels=labels, style=st, scale=SECTION_SCALE,
           ruler_vmap=lambda y: y - t.g, ruler_vtitle='rows above the ground floor',
           title='Switchback stair: section through its two lanes, looking south (door side and back wall '
                 'removed)',
           note='Each step rises 1; 2 rows of headroom minimum (checked)')


def plan_labels(t, key, k, moved):
    F, out = t.levels[k], []
    side = lambda c: 'left' if c[0] < t.XM else 'right'          # noqa: E731  fewer crossings
    if k < 2:
        c, s = t.steps(k)[0]
        out.append(L(f'Stair up ({len(t.steps(k))} treads to level {k + 2})', t.C(c, s), side(c)))
        hl = t.halves(k)
        c, s = hl[len(hl) // 2]
        out.append(L(f'Half-landing at +{s} (flat turn)', t.C(c, s), side(c)))
    land = t.landing(k)
    c = land[len(land) // 2]
    n = len(land)
    out.append(L(f'Floor landing ({n} cell{"s" if n > 1 else ""})', t.C(c, F, 0), side(c)))
    if k:
        holes = t.holes(k)
        if holes:
            c = holes[len(holes) // 2]
            out.append(L(f'Opening in the floor ({len(holes)} cells), stair down',
                         t.C(c, F - 2, 0), side(c)))
        c, s = t.steps(k - 1)[-1]
        out.append(L('Top tread, flush with the floor', t.C(c, s, 0), side(c)))
    r = t.rails(k)
    if r:
        c = r[len(r) // 2]
        out.append(L(f'Guard rail ({"stone brick wall" if k == 0 else "spruce fence"})',
                     t.C(c, F, 1), side(c)))
    if k == 0:
        out.append(L('Front door (north)', t.P(t.XM + .5, F + 1, t.Z0 + .5), 'left'))
    if k == 2:
        tx, ty, tz = t.table
        out.append(L('Table + 15 shelves; the 1-block gap stays air (checked)',
                     t.P(tx + .5, ty + 1, tz + .5), 'right'))
        out.append(L('Ring entrance', t.P(tx + .5, ty, tz - 1.5), 'left'))
    seen = {}
    for name, cell in moved.get(k, []):
        seen.setdefault(name, cell)
    for name, cell in list(seen.items())[:3]:
        out.append(L(f'Moved: {name}', t.C(cell, F, 1), side(cell)))
    return out


def plans(t, key, title, st, wd, moved):
    os.makedirs(TILES, exist_ok=True)
    paths = []
    for k, F in enumerate(t.levels):
        clip = {'x': (t.ox + t.X0, t.ox + t.X1), 'z': (t.oz + t.Z0, t.oz + t.Z1),
                'y': (t.g + F - 2, t.g + F + PLAN_CUT)}
        p = f'{TILES}/{key}_plan_{k + 1}.png'
        render(t.w, ortho('top'), p, clip=clip, labels=plan_labels(t, key, k, moved),
               style=st, scale=PLAN_SCALE, compass=wd.rose(),
               title=f'{title}: {level_label(t, k)} (cut at floor +{PLAN_CUT})')
        paths.append((p, level_label(t, k)))
    sheet(paths, f'Enchanting bell tower (short), {title.lower()}: the three levels',
          f'{OUT}/enchant_stairs_{key}_plans.png')


def sheet(paths, title, out):
    ims = [Image.open(p).convert('RGB') for p, _ in paths]
    s = PANEL_H / max(im.height for im in ims)                 # one factor: plans stay 1:1
    ims = [im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS) for im in ims]
    cap_h = 70
    W = sum(im.width for im in ims) + SHEET_GAP * (len(ims) + 1)
    Hh = PANEL_H + cap_h + 2 * SHEET_GAP + 60
    img = Image.new('RGB', (W, Hh), BG)
    d = ImageDraw.Draw(img)
    d.text((SHEET_GAP, SHEET_GAP), title, font=font(40), fill=INK)
    x = SHEET_GAP
    for im, (_, caption) in zip(ims, paths):
        y = SHEET_GAP + 60
        d.text((x + 10, y + 10), caption, font=font(34), fill=INK)
        img.paste(im, (x, y + cap_h))
        x += im.width + SHEET_GAP
    img.save(out)
    print(f'wrote {out}  {W}x{Hh}')


def compare(built, opts, st, wd):
    world = World()
    dx = (built.X1 - built.X0 + 1) + COMPARE_GAP
    towers = [(built, 'Ladder (as built)')] + [(t, name) for _, t, name in opts]
    labels = []
    for i, (t, name) in enumerate(towers):
        world.blocks.update(cut_world(t, i * dx).blocks)
        side = 'right' if i == len(towers) - 1 else 'left'
        labels.append(L(name, (t.ox + t.XM + i * dx, t.g + t.ceil - 1, t.oz + t.Z1), side))
    lx, lz = built.loc['ladder']
    labels.append(L('Ladder: one column through both floors', built.C((lx, lz), built.levels[1] + 2),
                    'left'))
    render(world, iso('front-left', yaw=CUT_YAW, pitch=CUT_PITCH), f'{OUT}/enchant_stairs_compare.png',
           labels=labels, scale=COMPARE_SCALE, style=st,
           title='Enchanting bell tower (short): ladder, switchback and winding stair',
           note='Left to right: ladder (as built), switchback, winding wall stair; same camera '
                'and scale; north and west walls and the roof off (view only)')


# ------------------------------------------------------------------ retrofit
def level_of(t, y):
    """Level index (0..2) of a plot row: a level owns its own floor slab."""
    for k in range(len(t.levels) - 1, -1, -1):
        if y >= t.levels[k] - 2:
            return k
    return 0


def nice(b):
    n = b.name.replace('_', ' ')
    if b.name == 'stone_brick_wall' or b.name == 'spruce_fence':
        return n + ' (guard rail)'
    return n


def diff(built, t):
    """{level: (removed Counter, added Counter, moved [(name, from, to)], removed
    cells, added cells)} from the built World to the option's."""
    out = {k: [Counter(), Counter(), [], [], []] for k in range(3)}
    keys = set(built.w.blocks) | set(t.w.blocks)
    rem, add = {}, {}
    for p in keys:
        a, b = built.w.blocks.get(p), t.w.blocks.get(p)
        if (a and (a.name, a.props)) == (b and (b.name, b.props)):
            continue
        y = p[1] - t.g
        if a is not None:
            rem[p] = a
        if b is not None:
            add[p] = b
    for p, a in sorted(rem.items()):
        k = level_of(t, p[1] - t.g)
        out[k][0][nice(a)] += 1
        out[k][3].append((p, a))
    for p, b in sorted(add.items()):
        k = level_of(t, p[1] - t.g)
        out[k][1][nice(b)] += 1
        out[k][4].append((p, b))
    for k in range(3):                         # furniture moved: same block off and on one level
        gone = [(p, a) for p, a in out[k][3] if a.name in FURNITURE]
        new = [(p, b) for p, b in out[k][4] if b.name in FURNITURE]
        for p, a in gone:
            match = [q for q in new if q[1].name == a.name]
            if match:
                q = min(match, key=lambda q: abs(q[0][0] - p[0]) + abs(q[0][2] - p[2]))
                new.remove(q)
                out[k][2].append((FURNITURE_NAMES.get(a.name, a.name.replace('_', ' ')), p, q[0]))
    return out


COMPASS = {'+x': 'east', '-x': 'west', '+z': 'south', '-z': 'north'}   # CODE: ward.rose()


def placed(b):
    """A placed block in words: a stair's facing as the way up (the game's
    stair facing; the ward places the tower unrotated), a slab's half."""
    out = b.name
    if 'facing' in b.props and 'stairs' in b.name:
        out += f' climbing {COMPASS[b.props["facing"]]}'
    elif 'facing' in b.props:
        out += f' facing {COMPASS[b.props["facing"]]}'
    if b.props.get('half') == 'top':
        out += ' (top half)'
    return out


def cell_name(t, p):
    """A ward point as (east, south, up): blocks east of the west wall's
    outer face, south of the north wall's, above the ground floor."""
    return f'({p[0] - t.ox - t.X0}, {p[2] - t.oz - t.Z0}, {p[1] - t.g:+d})'


def retrofit_md(built, opts, checks):
    pl = Ward(WARD).placement()
    lines = [
        '# Enchanting bell tower (short): stair retrofit',
        '',
        'Generated by `scenes/greymantle/enchant_tower_stairs.py` from a diff of the tower as '
        'built (the `short` variant, with the ladder) against each stair option. Counts are '
        'blocks to break or place; "moved" pairs a piece of furniture broken on a level with '
        'the same block placed on that level.',
        '',
        'Current pick (Dec 2026, tentative): the winding wall stair (`short_spiral`); '
        'the switchback (`short_switchback`) stays as the alternative.',
        '',
        'Positions are (east, south, up): blocks east of the outside of the west wall (0..10), '
        'south of the outside of the north (door) wall (0..10), and rows above the ground '
        'floor\'s walking level (the floor blocks you stand on are row -1). The door faces '
        'north, so walking in you face south: east is on your LEFT, west on your right. '
        'Levels: 1 = ground (+0), 2 = workroom (+6), 3 = enchanting room (+12); each level '
        'owns the 2-thick floor under it.',
        '',
    ]
    for key, t, name in opts:
        d = diff(built, t)
        tot_r = sum(sum(d[k][0].values()) for k in range(3))
        tot_a = sum(sum(d[k][1].values()) for k in range(3))
        lines += [f'## {name} (`{t.b.variant}`)', '', SUMMARY[key], '',
                  f'Totals: break {tot_r} blocks, place {tot_a} blocks.', '']
        alladd = Counter()
        for k in range(3):
            alladd.update(d[k][1])
        lines += ['Materials to bring (all levels):', '']
        lines += [f'- {n}: {c}' for n, c in sorted(alladd.items(), key=lambda x: -x[1])]
        lines.append('')
        for k in range(3):
            r, a, mv, rc, ac = d[k]
            if not r and not a:
                lines += [f'### {level_label(t, k)}', '', 'No change.', '']
                continue
            lines += [f'### {level_label(t, k)}', '']
            lines += ['| Break | Count |', '|---|---|']
            lines += [f'| {n} | {c} |' for n, c in sorted(r.items(), key=lambda x: -x[1])] or \
                ['| (nothing) | 0 |']
            lines += ['', '| Place | Count |', '|---|---|']
            lines += [f'| {n} | {c} |' for n, c in sorted(a.items(), key=lambda x: -x[1])] or \
                ['| (nothing) | 0 |']
            lines.append('')
            if mv:
                lines.append('Furniture moved: ' + '; '.join(
                    f'{n} {cell_name(t, p)} -> {cell_name(t, q)}' for n, p, q in mv) + '.')
                lines.append('')
            lines.append('Break at: ' + ', '.join(
                f'{cell_name(t, p)} {b.name}' for p, b in rc) + '.')
            lines.append('')
            lines.append('Place at: ' + ', '.join(f'{cell_name(t, p)} {placed(b)}'
                                                  for p, b in ac) + '.')
            lines.append('')
        lines += ['Checks:', '', '```'] + [s for s in checks[key]
                                           if not s.startswith('  ')] + ['```', '']
    lines += ['World coordinates, if the tower stands where the ward places it: (0, 0, +0) is '
              f'X {pl.pos(built.ox + built.X0, built.g, built.oz + built.Z0)[0]}, '
              f'Y {pl.pos(0, built.g, 0)[1]}, '
              f'Z {pl.pos(built.ox + built.X0, built.g, built.oz + built.Z0)[2]}; '
              'east = +X, south = +Z.', '']
    return '\n'.join(lines)


SUMMARY = {
    'switchback': (
        'A 2 x 5 switchback against the south wall (the far wall from the door), where the '
        'ladder stood, stacked the same on both storeys. From the floor landing in the '
        'south-west corner (far right as you walk in): 3 treads up east, a flat 2-cell '
        'half-landing at +3 against the east end, 3 treads back west along the wall, the top '
        'one set flush in the floor above, then the floor landing turns you into the next '
        'flight. 6 treads per storey, 12 in all; 2 rows of headroom minimum (on the 2nd tread, '
        'under the floor above), most cells 4 or more. Each floor gets a 6-cell opening. Only '
        'the nether wart (level 2) and the enchanting lectern move. On level 3 the ring\'s back '
        'row of bookshelves (1 high) is the edge of the opening on that side.'),
    'spiral': (
        'A winding stair hugging the octagon\'s wall, one full lap over the two storeys, '
        'turning left all the way up (counter-clockwise from above). Each flat face carries '
        '3 treads and each chamfer a flat 5-cell landing (the stair only turns on landings). '
        'Ground floor: start in the south-east corner, up the east wall (on your left as you '
        'walk in), landing across the north-east chamfer at +3, up the north wall over the '
        'door (4 rows clear under it) to level 2\'s landing in the north-west corner; then up '
        'the west wall, landing across the south-west chamfer at +9, up the south wall into '
        'the enchanting room\'s south-east corner. 6 treads per storey, 12 in all; 2 rows of '
        'headroom minimum. Each upper floor gets a 9-cell opening along the wall. Level 2\'s '
        'wall furniture and the ground floor\'s east-wall desk and barrels move.'),
}


# ------------------------------------------------------------------ main
CURRENT = 'spiral'          # USER (Dec 2026): the winding wall stair is the tower's stair


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    current = '--current' in args
    os.makedirs(OUT, exist_ok=True)
    wd = Ward(WARD)
    st = Style(label_size=LABEL_SIZE, label_gap=12)
    built = Tower(wd, BUILT)
    opts, checks = [], {}
    for key, variant, name in OPTIONS:
        t = Tower(wd, variant)
        assert t.levels == built.levels and t.ceil == built.ceil, 'shell changed'
        checks[key] = check(built, t, name)
        opts.append((key, t, name))
    for key, t, name in opts:
        if current and key != CURRENT:
            continue
        d = diff(built, t)
        moved = {k: [(n, ((q[0] - t.ox), (q[2] - t.oz))) for n, _, q in d[k][2]]
                 for k in range(3)}
        render(cut_world(t), iso('front-left', yaw=CUT_YAW, pitch=CUT_PITCH),
               f'{OUT}/enchant_stairs_{key}_cut.png', labels=cut_labels(t, key),
               scale=CUT_SCALE, style=st, compass=wd.rose(),
               title=(f'Enchanting bell tower: the {name.lower()}' if current else
                      f'Enchanting bell tower (short): {name.lower()} in place of the ladder'),
               note='Cutaway: north and west walls and the roof off (view only). 6 treads '
                    'per storey, flat landings at every turn, 2+ rows of headroom (checked)')
        plans(t, key, name, st, wd, moved)
        if key == 'switchback':
            section(t, st)
    if not current:
        compare(built, opts, st, wd)
    md = retrofit_md(built, opts, checks)
    with open(f'{OUT}/enchant_stairs_retrofit.md', 'w') as f:
        f.write(md)
    print(f'wrote {OUT}/enchant_stairs_retrofit.md')


if __name__ == '__main__':
    main()
