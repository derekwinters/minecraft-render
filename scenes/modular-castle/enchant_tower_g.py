"""Enchanting bell tower, option G = F's body under E's roof.

Derek on F (USER): "I like the roof on E, I just wanted the room moved up a
level to be on the 4th level."

G is option F's tower body unchanged (enchant_tower_f.build): E's 12 polished
diorite posts, purple glass in every bay (3 rows of panes per lower storey,
full-height glass blocks round the enchanting room), four storeys (entrance
hall, store room, library, enchanting room on level 4), the 15-shelf
enchanting room (asserted) and the ladder. On top sits EXACTLY option E's roof,
built by the same code (enchant_tower.roof with OPTIONS['E']): amethyst post
caps, diorite corbel cornice, slate eaves, the 6-stage octagonal deepslate
spire, the purple glass lucarnes and the amethyst finial. F's walls end in the
same row as E's (y 25), so the eaves sit at the same height and the roof is
identical block for block (asserted), apart from the bell chamber inside it.

The bell: the lowest spire stages are hollowed into a small bell chamber over
the enchanting room's dark oak ceiling; the bell hangs from a spruce beam level
with the four lucarnes. The roof silhouette does not change. Sizes are
PROPOSALS (ESTIMATE) unless marked USER.

Run: python -m blockrender scenes/modular-castle/enchant_tower_g.py
Writes out/enchant_tower_optG_iso.png, _cutaway.png, _elevation.png,
out/enchant_tower_E_vs_G.png and the option G section of
scenes/modular-castle/enchant_tower_options.md.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import enchant_tower as ET                               # noqa: E402
import enchant_tower_f as F                              # noqa: E402
from enchant_tower import (X0, X1, Z0, Z1, XM, ZM, CHAMFER, CELL, GROUND,  # noqa: E402
                           FLOOR_T, STOREY, HEADROOM, LADDER, DIO, AMETHYST, floor_y,
                           walk_y)
from enchant_tower_f import (STOREYS, ENCH, TOP_HEADROOM, CEILING_T, EY, CEIL, TOP,  # noqa: E402
                             TABLE, GAP, VX, counts)
from blockrender import L, iso, ortho, render            # noqa: E402
from blockrender.world import chamfered, ring            # noqa: E402

OUT = 'out'

# ---------------------------------------------------------------- dimensions
# Body: option F (enchant_tower_f.py), walls y 0-25. Roof: option E
# (enchant_tower.roof), eaves y TOP + 1 = 26 as in E (USER: "I like the roof on E").
ROOF = ET.OPTIONS['E']          # E's roof settings: caps on top, no eaves trim, no hip studs
CHAMBER_STAGES = 2              # spire stages hollowed into the bell chamber (ESTIMATE)
BELL_ABOVE_BASE = 3             # bell row above the first spire row = lucarne glass row (ESTIMATE)
ELEV_SCALE = 24                 # elevation px per block (render setting)
CUT_SCALE = 30                  # cutaway px per block (render setting)
CAM = iso('front-left')         # E's standard 45 degree camera (render setting)

# derived: the chamber is the inside of the last hollowed stage, every spire row
# up to its top, so the spire skin (and the lucarnes) stay as in E
_k, _c, _ = ET.SPIRE_STAGES[CHAMBER_STAGES - 1]
_FP = chamfered(X0 + _k, X1 - _k, Z0 + _k, Z1 - _k, _c)
CHAMBER = sorted(set(_FP) - set(ring(_FP)))
SPIRE_BASE = TOP + 2                                     # first spire row (27), as E
CH_Y0 = SPIRE_BASE
CH_Y1 = SPIRE_BASE + sum(r for _, _, r in ET.SPIRE_STAGES[:CHAMBER_STAGES]) - 1   # 31
BELL = (XM, SPIRE_BASE + BELL_ABOVE_BASE, ZM)            # (7, 30, 8)
BEAM_Y = BELL[1] + 1


def roof(w):
    """E's roof (shared code), then the bell chamber hollowed inside it."""
    info = ET.roof(w, ROOF, TOP)
    assert info['spire_base'] == SPIRE_BASE
    # the stage above the chamber must cover it (no hole in the spire)
    k, c, _ = ET.SPIRE_STAGES[CHAMBER_STAGES]
    above = set(chamfered(X0 + k, X1 - k, Z0 + k, Z1 - k, c))
    assert set(CHAMBER) <= above, 'bell chamber not covered by the next spire stage'
    for y in range(CH_Y0, CH_Y1 + 1):
        for x, z in CHAMBER:
            w.remove(x, y, z)
    bx, by, bz = BELL
    for x, z in CHAMBER:                     # spruce bell beam, wall to wall along x
        if z == bz:
            w.put(x, BEAM_Y, z, 'spruce_log')
    w.put(bx, by, bz, 'bell')                # hangs from the beam, level with the lucarnes
    info.update(chamber=(CH_Y0, CH_Y1), bell=by)
    return info


def build():
    w, info = F.build(roof=roof)
    info['option'] = 'G'
    return w, info


def check_roof_matches_e(w, we):
    """Every block above the wall top is E's, except inside the bell chamber."""
    hollow = {(x, y, z) for x, z in CHAMBER for y in range(CH_Y0, CH_Y1 + 1)}
    a = {p: b.name for p, b in w.items() if p[1] > TOP and p not in hollow}
    b = {p: b.name for p, b in we.items() if p[1] > TOP and p not in hollow}
    assert a == b, f'G roof differs from E at {sorted(set(a.items()) ^ set(b.items()))[:5]}'


# ---------------------------------------------------------------- labels
def iso_labels(info):
    sb = info['spire_base']
    return [
        L('Amethyst finial', (XM + 0.5, info['spire_top'] - 0.5, ZM + 0.5), 'right'),
        L("Octagonal deepslate-tile spire (E's)", (XM + 0.5, sb + 9, Z0 + 4), 'left'),
        L('Purple glass lucarnes (bell chamber behind)', (XM + 0.5, info['lucarne'] + 1.5,
                                                          Z0 + 1), 'right'),
        L('Polished diorite corbel cornice', (X0 + 0.5, TOP + 0.6, Z0 + 3), 'left'),
        L('Amethyst post caps', (X1 - CHAMFER + 0.5, TOP + 0.5, Z0 - 1), 'right'),
        L('Enchanting room (level 4): full-height glass blocks', (XM + 2, EY + 2.5, Z0),
          'right'),
        L('Polished diorite post (vertex)', (VX + 0.5, EY + 3, Z0), 'left'),
        L('Purple glass blocks on the chamfer bays', (X0 + 2.5, EY + 1.5, Z0 + 1), 'left'),
        L('Lower bays: 3 rows of purple panes, full width', (XM + 2, walk_y(2) + 2, Z0),
          'right'),
        L('Floor band: stone + diorite string course',
          (X0, floor_y(2) + 1.5, Z0 + CHAMFER + 1.5), 'left'),
        L('Diorite posts from the base course up', (X0, walk_y(1) + 1, ZM + 0.5), 'left'),
        L('Door: diorite jambs, amethyst keystone', (XM + 0.5, walk_y(0) + 1, Z0), 'right'),
        L('Cobblestone base course = ground-floor sill', (X0, GROUND + 2.5, Z0 + 4.5),
          'left'),
        L('Cobblestone plinth (16 x 16)', (CELL - 1, GROUND + 1.5, 2), 'right'),
    ]


def cut_labels(info):
    tx, ty, tz = TABLE
    bx, by, bz = BELL
    return [
        L(f'Bell chamber inside the spire (y {CH_Y0}-{CH_Y1})', (XM - 3, CH_Y0 + 1, ZM + 2),
          'left'),
        L(f'Bell (y {by}) on a spruce beam, level with the lucarnes', (bx + 0.5, by + 0.5,
                                                                        bz + 0.5), 'right'),
        L(f'Chamber floor: dark oak ceiling (y {CEIL}) + slate eaves (y {TOP + 1})',
          (X1 - 2, TOP + 1, ZM + 1), 'right'),
        L(f'{STOREYS[3]} ({TOP_HEADROOM} rows headroom)', (X0 + 1.5, EY + 3.5, ZM + 1),
          'left'),
        L('Purple glass blocks, full height', (XM - 1.5, EY + 2, Z1), 'right'),
        L('Enchanting table', (tx + 0.5, ty + 0.8, tz + 0.5), 'right'),
        L('Bookshelf ring: 15 in all (back half shown)', (tx - 1.5, ty + 2, tz + 1.5),
          'left'),
        L('Floor: 2 thick', (X0 + 1.5, floor_y(3) + 1, ZM), 'left'),
        L(STOREYS[2] + ' (bookcase)', (XM - 1.5, walk_y(2) + 1, Z1 - 1), 'left'),
        L('Floor: 2 thick', (X0 + 1.5, floor_y(2) + 1, ZM), 'left'),
        L(STOREYS[1], (X0 + 2.5, walk_y(1) + 1.5, ZM + 1), 'left'),
        L('Floor: 2 thick', (X0 + 1.5, floor_y(1) + 1, ZM), 'left'),
        L(STOREYS[0], (X0 + 3, walk_y(0) + 2, ZM + 2), 'left'),
        L('Ground floor: 2 thick', (X0 + 1.5, floor_y(0) + 1, ZM), 'left'),
        L('Ladder: ground floor to the enchanting room', (LADDER[0] + 0.5, walk_y(2) + 2,
                                                          LADDER[1] + 0.9), 'right'),
        L('3 rows of purple panes per lower storey', (XM + 2, walk_y(1) + 1.5, Z1), 'right'),
    ]


def elev_labels(info):
    labs = []
    for k, name in enumerate(STOREYS):
        h = TOP_HEADROOM if k == ENCH else HEADROOM
        labs.append(L(f'{name}: floor y {floor_y(k)}-{floor_y(k) + 1}, walk y {walk_y(k)}, '
                      f'{h} rows headroom', (X1 + 0.5, walk_y(k) + 1.5, Z0), 'right'))
    labs.append(L(f'Ceiling + top course: y {CEIL}', (X1 + 0.5, CEIL + 0.5, Z0), 'right'))
    labs.append(L(f"E's roof: eaves y {TOP + 1}, spire y {info['spire_base']}-"
                  f"{info['spire_top'] - 3}, finial to y {info['spire_top']}",
                  (XM + 1.5, TOP + 12, Z0), 'right'))
    labs.append(L(f'Bell chamber y {CH_Y0}-{CH_Y1}, bell y {BELL[1]} behind the lucarne',
                  (XM + 0.5, info['lucarne'] + 1.5, Z0), 'right'))
    labs.append(L(f'Storey = {FLOOR_T} floor + {HEADROOM} headroom = {STOREY}',
                  (X0 + 0.5, floor_y(1) + 1, Z0), 'left'))
    labs.append(L(f'Top storey = {FLOOR_T} floor + {TOP_HEADROOM} headroom + '
                  f'{CEILING_T} ceiling', (X0 + 0.5, floor_y(ENCH) + 1, Z0), 'left'))
    labs.append(L(f'Tower {ET.TOWER} x {ET.TOWER}, chamfer {CHAMFER}',
                  (X0 + 0.5, walk_y(0) + 0.5, Z0 + 4), 'left'))
    return labs


# ---------------------------------------------------------------- notes
MD_MARKER = '<!-- option G (generated by enchant_tower_g.py) -->'


def md_section(w=None, info=None, e_counts=None, f_counts=None):
    if w is None:
        w, info = build()
    c = counts(w)
    e = e_counts or counts(ET.build('E')[0])
    f = f_counts or counts(F.build()[0])
    tx, ty, tz = TABLE
    contents = ('door, barrels, chest, banner, lantern', 'chests and barrels, lantern',
                'bookcase (10 shelves) on the back wall, lectern, chest, lantern',
                'enchanting table, 15 shelves, lectern, 2 chests, 5 lanterns')
    st = '\n'.join(
        f'| {k + 1}. {STOREYS[k]} | {floor_y(k)}-{floor_y(k) + 1} | {walk_y(k)} | '
        f'{walk_y(k)}-{walk_y(k) + (TOP_HEADROOM if k == ENCH else HEADROOM) - 1} | {ct} |'
        for k, ct in enumerate(contents))

    def row(name, key, extra=lambda d: ''):
        return (f"| {name} | {c[key]}{extra(c)} | {e[key]}{extra(e)} | {f[key]}{extra(f)} | "
                f"{c[key] - e[key]:+d} | {c[key] - f[key]:+d} |")
    glass = lambda d: f" ({d['pane']} + {d['block']})"          # noqa: E731
    return f"""{MD_MARKER}
## Option G: F's body under E's roof

Derek on F (USER): "I like the roof on E, I just wanted the room moved up a
level to be on the 4th level." Scene: `enchant_tower_g.py`
(`enchant_tower.build('G')` delegates to it). Renders:
`enchant_tower_optG_iso.png`, `enchant_tower_optG_cutaway.png`,
`enchant_tower_optG_elevation.png`, `enchant_tower_E_vs_G.png`.

- **Body = option F, unchanged**: E's 12 diorite posts, purple glass in every
  bay (3 rows of panes per lower storey, full-height glass blocks round the
  enchanting room), four storeys with the enchanting room on level 4 and the
  library on level 3, same furniture, ladder and 15-shelf check.
- **Roof = option E, exactly**: amethyst post caps, diorite corbel cornice,
  slate eaves at y {TOP + 1}, the {len(ET.SPIRE_STAGES)}-stage octagonal deepslate-tile spire, the four
  purple glass lucarnes and the amethyst finial, built by the same code as E
  (`enchant_tower.roof`). F's walls end at y {TOP}, the same row as E's, so the
  eaves sit at the same height over the wall top and every roof block matches
  E (asserted in code), except the hollow bell chamber inside. No belfry lantern.
- **Bell inside the spire**: the lowest {CHAMBER_STAGES} spire stages are hollow inside
  (y {CH_Y0}-{CH_Y1}; the slate skin stays 1-2 blocks thick all round), forming a bell chamber over
  the enchanting room. Its floor is the dark oak ceiling (y {CEIL}) plus the slate
  eaves row (y {TOP + 1}). The bell hangs at x {BELL[0]}, y {BELL[1]}, z {BELL[2]} from a spruce beam (y {BEAM_Y})
  across the chamber, level with the lucarne glass (y {info['lucarne'] + 1}), so the roof
  silhouette is unchanged. From outside the bell sits behind the lucarne glass
  and is barely visible (subtle by design); the cutaway shows the chamber. In game it can be rung with redstone, or reached by a
  ladder and trapdoor through the enchanting-room ceiling if wanted (not modelled).

### Storeys (y = block rows; plinth bottom row y {GROUND})

| Storey | Floor rows | Walk level | Headroom rows | Contents |
|---|---|---|---|---|
{st}
| Ceiling / top course | {CEIL} | | | dark oak ceiling inside, diorite top course + amethyst caps outside |
| Roof (E) | | | | eaves y {TOP + 1}, spire y {info['spire_base']}-{info['spire_top'] - 3}, finial to y {info['spire_top']} |
| Bell chamber | {TOP + 1} (eaves) | | y {CH_Y0}-{CH_Y1} | bell at y {BELL[1]} on a spruce beam (y {BEAM_Y}) |

Enchanting table at x {tx}, y {ty}, z {tz} (walk level y {EY}); 15 bookshelves on the
ring 2 blocks out, entrance gap at x {GAP[0]}, z {GAP[1]}; `check_enchanting()` counts
**{info['shelves']} valid shelves**. Ladder at x {LADDER[0]}, z {LADDER[1]}, ground floor to the
enchanting room. Overall height {info['spire_top'] + 1} blocks (y {GROUND}-{info['spire_top']}), the same as E.

| Item | Value | Source |
|---|---|---|
| Body, storeys, glass, enchanting room | as option F | see F |
| Roof | option E's, eaves y {TOP + 1} | USER ("I like the roof on E") |
| Bell chamber | inside of spire stages 1-{CHAMBER_STAGES}, y {CH_Y0}-{CH_Y1} | ESTIMATE |
| Bell | x {BELL[0]}, y {BELL[1]}, z {BELL[2]}, under a spruce beam | ESTIMATE |

### Key block counts (whole module, terrain excluded)

| Block | G | E | F | G - E | G - F |
|---|---|---|---|---|---|
{row('Polished diorite (+ stairs, wall)', 'diorite')}
{row('Purple glass (panes + blocks)', 'glass', glass)}
{row('Amethyst blocks', 'amethyst')}
{row('Amethyst clusters', 'cluster')}
{row('Bookshelves', 'bookshelf')}
| **Total blocks** | **{c['total']:,}** | **{e['total']:,}** | **{f['total']:,}** | {c['total'] - e['total']:+,d} | {c['total'] - f['total']:+,d} |

The spire above the bell chamber is modelled solid, as in E.
"""


def main():
    w, info = build()
    we, _ = ET.build('E')
    wf, _ = F.build()
    check_roof_matches_e(w, we)
    title = "Enchanting bell tower, option G (F's body, E's roof)"
    render(w, CAM, f'{OUT}/enchant_tower_optG_iso.png', labels=iso_labels(info),
           title=f'{title}: enchanting room on level 4, more glass')
    render(w, iso('front-left', yaw=ET.CUT_YAW, pitch=ET.CUT_PITCH),
           f'{OUT}/enchant_tower_optG_cutaway.png', labels=cut_labels(info),
           clip={'z': (ZM, None)}, scale=CUT_SCALE,
           title=f'{title}: cutaway (front half removed)')
    render(w, ortho('front'), f'{OUT}/enchant_tower_optG_elevation.png',
           labels=elev_labels(info), ruler=True, scale=ELEV_SCALE,
           title=f'{title}: front elevation and storey heights')
    ce, cf, cg = counts(we), counts(wf), counts(w)
    F.pair_sheet(we, w, ce, cg, key='G', cam=CAM,
                 title="Enchanting bell tower: option E vs option G (F's body, E's roof)",
                 heads=[(ET.OPTIONS['E']['title'],
                         ['Enchanting room on level 3, bell stage on top',
                          'Lower storeys: twin 1 x 2 lancets per face',
                          f"Diorite {ce['diorite']}  Purple glass {ce['glass']}  "
                          f"Amethyst {ce['amethyst']}"]),
                        (ET.OPTIONS['G']['title'],
                         ["Enchanting room on level 4, E's roof, bell in the spire",
                          'Lower storeys: 3-row purple glass in every bay',
                          f"Diorite {cg['diorite']}  Purple glass {cg['glass']}  "
                          f"Amethyst {cg['amethyst']}"])])
    F.update_md(md_section(w, info, ce, cf), MD_MARKER, 'G')
    print(f"G: shelves {info['shelves']}, bell {BELL}, chamber y {CH_Y0}-{CH_Y1}, "
          f"diorite {cg['diorite']}, glass {cg['glass']} ({cg['pane']} panes + "
          f"{cg['block']} blocks), amethyst {cg['amethyst']}, clusters {cg['cluster']}, "
          f"total {cg['total']}, spire top {info['spire_top']}")


if __name__ == '__main__':
    main()
