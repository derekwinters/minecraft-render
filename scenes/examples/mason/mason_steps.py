"""Render the Mason language ladder: one .mason file per step (or a
.mason.yaml file, a step written in Mason's YAML form).

    python -m blockrender scenes/examples/mason/mason_steps.py
    python -m blockrender.tools.run_scene scenes/examples/mason/mason_steps.py step01_box

With no arguments it renders every .mason file in this folder (the theme*
files to out/mason_<theme>_iso.png and _front.png only). Each
step writes out/mason_<step>_iso.png, _front.png and _top.png (plus
_section.png for a raised or sunk box or more than one storey, and
_rear.png for a chimney at the back, a shed roof, a wing, a back door or a building stood behind the house, _side.png for a patio, balcony or jetty, _inside.png
and _upper.png for stairs, _stairs.png for outside stairs, _left.png or _right.png for a side door). Every
dimension lives in the .mason file itself (all are proposals: this is a
language example, not a building that exists).
"""
import glob
import math
import os
import re
import sys

from blockrender import L, Style, iso, ortho, render
from blockrender.world import World
from blockrender.mason.walls import band_floors, band_rows, setback_floors
from blockrender.mason import CHUNK, compile_file
from blockrender.mason.roof import coping_slab, deck_spire_square
from blockrender.mason.others import footprint
from blockrender.mason.ground import level
from blockrender.mason.bridge import smooth_soffits
from blockrender.mason.site import Against, OnLot
from blockrender.mason.over import Over
from blockrender.palette import STAIRS_FOR
from blockrender.mason.theme import find_theme
from blockrender.mason.swap import swapped_text

HERE = os.path.dirname(os.path.abspath(__file__))
CHUNK_LINE = (70, 90, 150)       # colour of the dashed chunk-edge guides
PAIR_GAP = 4                     # blocks between two sites side by side (a proposal)


def chunk_guides(site):
    """Dashed lines on every chunk edge, the site's outline included, on
    the ground: on a cliff, each part at its level (the line back from the
    front broken at the cliff's face)."""
    xs = range(0, site.width + 1, CHUNK)
    zs = range(0, site.depth + 1, CHUNK)
    g = site.ground
    if g and g.river:                                   # each line on the ground where it runs: x lines across, z lines broken by level
        lv = lambda x: level(site, min(max(x, 0), site.width - 1), 0) + 0.02   # noqa: E731
        out = [((x, lv(x if x < g.left or x <= g.right else x - 1), 0),
                (x, lv(x if x < g.left or x <= g.right else x - 1), site.depth), CHUNK_LINE) for x in xs]
        for z in zs:
            for x in range(site.width):
                out.append(((x, lv(x), z), (x + 1, lv(x), z), CHUNK_LINE))
        return out
    if g:
        low, high = level(site, 0, 0) + 0.02, level(site, 0, site.depth - 1) + 0.02
        on = lambda z: low if z < g.back or (z == g.back and z == 0) else high   # noqa: E731
        return ([((x, low, 0), (x, low, g.back), CHUNK_LINE) for x in xs]
                + [((x, high, g.back), (x, high, site.depth), CHUNK_LINE) for x in xs]
                + [((0, on(z), z), (site.width, on(z), z), CHUNK_LINE) for z in zs])
    y = 0.02
    return ([((x, y, 0), (x, y, site.depth), CHUNK_LINE) for x in xs]
            + [((0, y, z), (site.width, y, z), CHUNK_LINE) for z in zs])


def ground_labels(b, view):
    """Ground that isn't flat: its line at the cliff's face, with the
    clifftop's level and the water's (or the low ground's)."""
    g, s = b.site.ground, b.site
    if not g:
        return []
    if g.river:                                         # at the left bank's face, or the water's middle from above
        fact = f"water's top row y = {-g.datum - 1}, banks y = {g.banks - g.datum}" + (', sloping' if g.sloping else '')
        if view == 'top':
            return [L(line(b, 'ground', fact), (g.left + g.river / 2, -g.datum, 1.5), side='right')]
        x = g.left - 1 - (g.banks // 2 if g.sloping else 0)
        return [L(line(b, 'ground', fact), (x + 0.5, level(s, x, 0) - 0.5, 0), side='left')]
    high, low = g.cliff - g.datum, -g.datum
    fact = f'clifftop y = {high}, ' + (f"water's top row y = {low - 1}" if g.water else f'low ground y = {low}')
    if view == 'top':
        return [L(line(b, 'ground', fact), (s.width - 2.5, high, g.back + 0.5), side='right')]
    at = (0.5, high - 1.5, g.back) if view == 'front' else (0, high - 1.5, g.back + 2.5)   # its face, or its left end
    return [L(line(b, 'ground', fact), at, side='left')]


def dock_labels(b, view):
    """A dock: its line at the walkway, a finger, a slip, the piles and a mooring post."""
    d = b.dock
    if not d:
        return []
    top, y, out = view == 'top', d.y, []
    zo = min(z for _, z in d.deck if z >= b.site.ground.back - d.wide)   # the walkway's outer row
    xm = d.x + (d.fingers[0][0] - d.x if d.fingers else d.long) // 2
    out.append(L(line(b, 'dock', f'deck y = {y}'), (xm + 0.5, y + 1, zo + (1.5 if top else 0)), side='left'))
    if d.fingers and view != 'dock':
        a, b_ = d.fingers[1] if len(d.fingers) > 1 else d.fingers[0]
        tip = min(z for x, z in d.deck if x == a)
        out.append(L(f'Finger pier {d.finger} wide, {d.slip_long} long; mooring posts at its tip',
                     (b_ + 1, y + 1, tip + 0.5) if not top else (b_ + 0.5, y + 1, tip + 2.5), side='right'))
        s0, s1 = d.water[0]
        out.append(L(f'Slip: water {d.slip_wide} wide between two fingers', ((s0 + s1 + 1) / 2, y, zo - 2.5),
                     side='right'))
    if view == 'dock':
        px, pz = d.piles[1]
        out.append(L(f'Piles: {nice(b.world.get(px, y - 1, pz).name)}, every 3, on the bed',
                     (px + 0.5, y - 1.5, pz), side='left'))
    if d.rail and view == 'iso':
        rx, rz = d.rail[len(d.rail) // 3]
        out.append(L(f'Rail on the water edge: {nice(b.world.get(rx, y + 1, rz).name)}', (rx + 0.5, y + 1.5, rz + 0.5),
                     side='left'))
    return out


def on_the_ground(b, lb):
    """The site's label, on the ground at its corner (on a cliff, the low
    ground's or the water's top)."""
    if not b.site.ground or not lb.text.startswith(b.words.get('site', 'site') + ':'):
        return lb
    x, y, z = lb.at
    return L(lb.text, (x, y + level(b.site, int(x), int(min(z, b.site.depth - 1))), z), side=lb.side)


def roof_point(b):
    """The middle of the roof's front (or left) slope, for its label."""
    x, r = b.box, b.roof
    if r.finial_top:                                  # the finial on the spire's top, in the middle
        sx, sz, d = deck_spire_square(x.storey_box(x.storeys - 1), r) if r.spire else (x.x0, x.z0, x.width)
        return (sx + d / 2, r.finial_top + 0.5, sz + d / 2)
    if r.spire:                                       # the spire's eave, over the middle of its front
        sx, sz, d = deck_spire_square(x.storey_box(x.storeys - 1), r)
        return (sx + d / 2, r.ridge_y + r.drum + 2.5, sz)           # its first ring's front, over the merlons
    if r.deck_roof:                                   # the roof on the deck: its top, in the middle
        return ((x.x0 + x.x1 + 1) / 2, r.deck_roof_top + 0.5, (x.z0 + x.z1 + 1) / 2 + 1)
    if r.parapet:                                     # the slabs (or the floor's top), inside the ring
        return ((x.x0 + x.x1 + 1) / 2, r.ridge_y + (1 if x.lid else 0.5), (x.z0 + x.z1 + 1) / 2)
    if r.style == 'spire':                            # halfway up its front
        k = (x.width + 1) // 4                        # rings in from the overhang
        return ((x.x0 + x.x1 + 1) / 2, x.top + 2 * k + 1.5, x.z0 - 1 + k)
    if r.style == 'flat':                             # the middle of its front edge
        return ((x.x0 + x.x1 + 1) / 2, r.ridge_y + 0.25, x.z0 - 1)
    if r.style == 'shed':                             # halfway up its one slope
        zm = (x.z0 + x.z1) // 2                       # it climbs 1 for every 2 back
        return ((x.x0 + x.x1 + 1) / 2, x.top + (zm - x.z0 + 2) / 2 + 0.5, zm + 0.5)
    if r.crow and r.ridge_along == 'z':                 # the top step of the front gable
        return ((x.x0 + x.x1 + 1) / 2, r.ridge_y + 1.5, x.z0)
    if r.ridge_along == 'x':
        return ((x.x0 + x.x1 + 1) / 2, r.ridge_y - 0.5, x.z0 + 0.5)
    if r.ridge:                                       # the file turned it: the ridge's front end
        return ((x.x0 + x.x1 + 1) / 2, r.ridge_y + 0.25, x.storey_box(x.storeys - 1).z0 - 1)
    return (x.x0 + 0.5, r.ridge_y - 0.5, (x.z0 + x.z1 + 1) / 2)


def roof_fact(roof, box=None):
    """What Mason worked out about a roof, for its label."""
    if roof.finial_top:
        return f'its point at y = {roof.spire_top or roof.ridge_y}, the finial to y = {roof.finial_top}'
    if roof.spire:
        return f'its point at y = {roof.spire_top}'
    if roof.deck_roof:
        return f'deck at y = {roof.ridge_y}; the {roof.deck_roof} on it, its top at y = {roof.deck_roof_top}'
    if roof.parapet and box is not None and box.lid:
        return f'deck: the floor under the roof, its top at y = {roof.ridge_y}; parapet at y = {roof.ridge_y + 1}'
    if roof.parapet:
        return f'slabs at y = {roof.ridge_y}'
    if roof.style == 'spire':
        return f'its point at y = {roof.ridge_y}'
    if roof.style == 'flat':
        return f'slabs at y = {roof.ridge_y}, on the walls'
    if roof.style == 'shed':
        return f'{roof.high} edge at y = {roof.ridge_y}'
    return f'ridge at y = {roof.ridge_y}' + (', 2 up for each 1 in' if roof.steep else '')


def nice(block):
    """A palette name as Mason writes it: 'oak_log' -> 'oak log'."""
    return block.replace('_', ' ')


def blocks(n):
    """1 -> '1 block', 2 -> '2 blocks'."""
    return f'{n} block' + ('s' if n != 1 else '')


def on_edges(out):
    """In an elevation, left-hand leaders cross the y ruler: aim them at a
    whole y (a block edge) so they pass between its numbers, not through them."""
    return [L(lb.text, (lb.at[0], round(lb.at[1]), lb.at[2]), side=lb.side)
            if lb.side == 'left' else lb for lb in out]


def line(b, word, extra=''):
    """A label that quotes the file's line for `word`, so the picture and the
    file read the same; `extra` adds what Mason worked out, in brackets. In
    a file with a theme, what the theme gave the line is said too (and what
    the file's swap made of it)."""
    said, themed = b.said.get(word), b.themed.get(word) if 'theme' in b.said else None
    head = b.words.get(word, word)
    if themed and b.swaps:                            # the theme's block, then the file's swap
        themed = ', '.join(p if p == q else f'{q} for {p}' for p, q in
                           zip(themed.split(', '), swapped_text(themed, b.swaps).split(', ')))
    if themed and not said:                           # the whole line from the theme
        head, said = f'{word} (theme)', themed
    elif themed:                                      # the line's block from the theme: just that
        extra = f'theme: {themed}'
    return f'{head}: {said or "(left out)"}' + (f'  ({extra})' if extra else '')


def labels(b, view):
    """A few labels: the site's edge, the box, and each part the file adds,
    and each other building's own lines."""
    out = (run_labels(b, view) if b.run else bridge_labels(b, view) if b.bridge else
           grounds_labels(b, view) if 'box' not in b.said else
           _labels(b, view) + buttress_labels(b, view) + batter_labels(b, view) + outside_stairs_labels(b, view)
           + placed_window_labels(b, view) + frontispiece_labels(b, view)) \
        + passage_labels(b, view) + other_labels(b, view) + ground_labels(b, view) + dock_labels(b, view)
    if 'box' in b.said and view != 'front':          # trees round a house (a yard alone labels its own)
        out += [lb for lb in yard_thing_labels(b, view) if lb.text.startswith('trees')]
    out = [on_the_ground(b, lb) for lb in out]
    return on_edges(out) if view == 'front' else out


def placed_window_labels(b, view):
    """Windows the line places (step 120 on): each front window at a block
    with its block and x, each at a row with its row and y, the towers'
    slits, and windows a row or more up from the floor."""
    win, x = b.windows, b.box
    if not win or view == 'top' or not (win.at or win.rows or win.up > 1 or win.wall_slits):
        return []
    out, fronts = [], sorted(c for c in win.cells if c[2] == x.z0)
    if 'front' in win.at and 'front' not in win.rows:
        low = min(c[1] for c in fronts) if fronts else None
        what = 'Between the columns' if win.columns else 'Front window at'
        for k in win.at['front']:
            got = [c for c in fronts if c[0] == x.x0 + k and c[1] == low]
            if got:
                cx, cy, cz = got[0]
                out.append(L(f'{what} {k} from the left corner (x = {cx})' if not win.columns else
                             f'{what}: {k} from the left corner (x = {cx})', (cx + 0.5, cy + 0.5, cz), side='left'))
    for wall in [w for w in win.rows if w != 'towers'] if view == 'front' else ():
        cells = [c for c in win.cells if c[2] == min(c2[2] for c2 in win.cells)] if wall == 'front' else []
        for cx, cy, cz in sorted(cells, key=lambda c: c[1]):
            out.append(L(f'Front window at row {cy - x.base} (y = {cy})', (cx + 0.5, cy + 0.5, cz), side='left'))
    if 'towers' in win.rows and b.tower and b.tower.boxes:
        tb = min(b.tower.boxes, key=lambda t: (t.x0, t.z0))   # the front left tower's front face
        for r in win.rows['towers']:
            out.append(L(f"{'Slit' if win.slits else 'Window'} at row {r} (y = {x.base + r})",
                         (tb.x0 + tb.width / 2, x.base + r + 0.5, tb.z0), side='left'))
    for sl in [sl for sl in win.wall_slits if sl.wall == 'front']:   # a wall's slits of their own (step 134)
        for r in sl.rows:
            cx, cy, cz = min(c for c in sl.cells if c[1] == x.base + r)
            tall = sl.tall or win.of(0, 'tall')
            out.append(L(f"{'Open slits' if sl.open else 'Slits'} {tall} tall at {', '.join(map(str, sl.at))} "
                         f"from the left corner, row {r} (y = {cy} to {cy + tall - 1})",
                         (cx + 0.5, cy + tall / 2, cz), side='left'))
    if win.up > 1 and fronts:
        cx, cy, cz = fronts[0]
        out.append(L(f'{win.up} up: from y = {cy}, the floor at y = {x.base}', (cx + 0.5, cy + 0.5, cz), side='left'))
    return out


def other_labels(b, view):
    """The labels of each other building on the site ('shed box: ...'): the
    ones quoting its own lines."""
    out = [lb for title, o in b.others.items() if view == 'top' or not behind(b, o) for lb in _labels(o, view)
           if lb.text.startswith(title + ' ') and 'the middle of the wall' not in lb.text]
    for o in b.others.values():                       # one on the roof: where it stands, on the deck
        if o.on_roof and view != 'top':
            x = o.box
            out.append(L(line(o, 'at', f'on the deck at y = {x.base}'), (x.x1 + 0.5, x.base + 0.5, x.z0), side='right'))
    out += [lb for o, lb in zip(placed(b), placed_labels(b)) if view == 'top' or view == 'iso' and not hidden(b, o)]
    if view == 'top':
        return out
    cam = iso('front-' + iso_side(b)) if view == 'iso' else ortho(view)
    owner = {lb.text: o for lb in out for title, o in b.others.items() if lb.text.startswith(title + ' ')}
    return [lb for lb in map(lambda lb: in_sight(b, lb, owner.get(lb.text), cam), out) if lb]


def in_sight(b, lb, o, cam):
    """A label for the building `o`, if its point can be seen in the view
    `cam`; else the same at the matching point on its other side (a corner
    hidden by the house: the other front corner, its label in the other
    column), or None when that is hidden too (the view from behind and the
    plan label it)."""
    if o is None:
        return lb
    cells = occluders(b, o)
    x, y, z = lb.at
    for at in ((x, y, z), (o.box.x0 + o.box.x1 + 1 - x, y, z)):
        if seen(at, cam, cells):
            return lb if at == lb.at else L(lb.text, at, side={'left': 'right', 'right': 'left'}[lb.side])
    return None


def occluders(b, o):
    """The blocks of every building on the site but `o`: the house's are
    those over its footprint and a block round it (its eaves), from the
    ground up; another's are its own. A block `o` shares (a shared wall) is
    its own."""
    mine, cells = o.world.blocks, set()
    for p in [b] + list(b.others.values()):
        if p is o:
            continue
        if p is b:
            cols = {(x, z) for x0, x1, z0, z1 in footprint(b)
                    for x in range(x0 - 1, x1 + 2) for z in range(z0 - 1, z1 + 2)}
            cells |= {q for q in b.world.blocks if (q[0], q[2]) in cols and q[1] >= 0 and q not in mine}
        else:
            cells |= {q for q in p.world.blocks if q not in mine}
    return cells


def seen(at, cam, cells, reach=96, step=0.05):
    """Whether a label's point `at` can be seen in the view `cam`: no block
    of `cells` (another building) lies between it and the viewer. Walked
    along the line toward the viewer, in world blocks, not pixels."""
    dx, dy, dz = (-float(c) for c in cam.far)
    x, y, z = at
    for k in range(1, int(reach / step)):
        t = k * step
        if (math.floor(x + dx * t), math.floor(y + dy * t), math.floor(z + dz * t)) in cells:
            return False
    return True


def behind(b, o):
    """A building stood behind the house's back wall ('at: back left'): its
    front out of sight from the front, its own lines labelled in the plan."""
    return isinstance(o.at, (OnLot, Against)) and o.box.z0 >= b.box.z1


def hidden(b, o):
    """A building stood behind the house, within its width: hidden from the
    front, its labels go in the view from behind and the plan."""
    return behind(b, o) and o.box.x0 <= b.box.x1 and o.box.x1 >= b.box.x0


def placed(b):
    """The other buildings stood by a corner of the plot, against another
    ('at: back right') or over others ('at: over the house, back right')."""
    return [o for o in b.others.values() if isinstance(o.at, (OnLot, Against, Over))]


def placed_labels(b, rear=False):
    """Each building stood by a corner of the plot or against another: its
    `at:` line, at its roof, with where it came to stand (seen from behind,
    `rear`, the house's left is on the picture's right)."""
    out = []
    for o in placed(b):
        x = o.box
        aim = (((x.x0 + x.x1 + 1) / 2, x.base + 1.5, x.z1 + 1) if rear else roof_point(o) if o.roof   # its back wall
               else ((x.x0 + x.x1 + 1) / 2, x.top + 1, (x.z0 + x.z1 + 1) / 2))
        out.append(L(line(o, 'at', f'x = {x.x0} to {x.x1}, z = {x.z0} to {x.z1}'), aim,
                     side='left' if ((x.x0 + x.x1) / 2 < (b.box.x0 + b.box.x1) / 2) != rear else 'right'))
    return out


def shared_door_labels(b):
    """In the cut through the middle: each other building's door in a side
    wall, through the wall it shares with the house."""
    out = []
    for title, o in b.others.items():
        for place, (dx, dy, dz) in (o.door.at if o.door else {}).items():
            if place in ('left', 'right'):
                out.append(L(line(o, 'door', f'through the {place} wall, shared with the house'),
                             (dx + 0.5, dy + 1, dz + 0.5), side='right'))
    return out


def run_labels(b, view):
    """A wall run's labels: the site, the run, its walls, its walk, the
    towers' floors and each tower line, at the parts they made."""
    s, x, r, top = b.site, b.box, b.run, view == 'top'
    h, k = x.height, b.walk.corbel if b.walk else 0
    kind = f'round a square, {r.thick} thick' if r.ring else f'{r.thick} thick'
    out = [L(line(b, 'site', f'{s.width} x {s.depth} blocks'), (0, 0, 0) if not top else (0, 0, s.depth / 2),
             side='left'),
           L(line(b, 'wall run', f'{kind}, its top row y = {h - 1}'),
             (x.x0 + x.width * 0.4, h - 1.5, x.z0) if not top else (x.x0 + x.width * 0.4, h, x.z0 + 0.5), side='left')]
    if 'walls' in b.said and not top:
        bits = (['the foot on the field face'] if x.foot else []) + \
            ([f'battered {x.batter} high, a block out, clear of the towers'] if x.batter else [])
        out.append(L(line(b, 'walls', ', '.join(bits)),
                     (x.x0 + x.width * 0.3, 0.5, x.z0), side='left'))
    if b.walk:
        mid = x.x0 + x.width // 2 + 0.5
        bits = ([f'parapet at y = {h}'] if b.walk.parapet else []) + \
            ([f'merlons at y = {h + b.walk.rows}'] if b.walk.crenellated else []) + (['rail inside'] if b.walk.rail else []) + \
            ([f'a rail on it at y = {h + 1}'] if b.walk.top_rail else []) + \
            ([f'coped with {nice(coping_slab(b.walk.coping, x.walls))}'] if b.walk.coping else [])
        out.append(L(line(b, 'walk', ', '.join(bits)),
                     (mid, h + (1.5 if b.walk.crenellated or b.walk.top_rail else 0.5), x.z0 - k) if not top else
                     (mid, h + 2, x.z0 + r.thick / 2), side='right'))
        lamps = sorted((lx, lz) for (lx, ly, lz), blk in b.world.items() if blk.name == 'lantern' and ly == h + 4)
        if lamps and not top:                         # the first lantern post along the front
            lx, lz = min(lamps, key=lambda c: (c[1], c[0]))
            out.append(L(f'Lantern post every {b.walk.lanterns}: a block, two walls, the lantern at y = {h + 4}',
                         (lx + 0.5, h + 4.5, lz), side='left'))
        posts = sorted(px for (px, py, pz), blk in b.world.items() if py == h + 1 and pz == x.z0 - k
                       and blk.name in (x.walls, 'cracked_' + x.walls, 'mossy_' + x.walls)
                       and b.world.get(px, py + 1, pz) is None) if b.walk.posts else []
        if posts and not top:                         # a plain post in the rail
            out.append(L(f'Block post every {b.walk.posts}: a block of the walls in the rail', (posts[len(posts) // 2] + 0.5, h + 1.5, x.z0 - k),
                         side='right'))
    for i, (word, tw) in enumerate(tower_lines(b)):
        right = i % 2 == 0                              # the lines in turn on either side
        tb = min((t for t, k in b.towers if k is tw),   # the frontmost of the line, on its label's side
                 key=lambda t: (t.z0, -t.x0 if right else t.x0))
        corb = f', corbels a block out at y = {tb.top}, merlons at y = {tb.top + 2}' if tw.top_corbels else ''
        out.append(L(line(b, word, f'its top y = {tb.top}{corb}'),
                     (tb.x0 + tb.width / 2, tb.top - 1.5, tb.z0) if view == 'front' or right else
                     (tb.x0, tb.top - 1.5, tb.z0 + tb.depth / 2) if not top else
                     (tb.x0 + tb.width / 2, tb.top + 1, tb.z0 + tb.depth / 2), side='right' if right else 'left'))
    if 'floor' in b.said and b.towers and not top:
        tb = b.towers[0][0]
        out.append(L(line(b, 'floor', f'the towers\' floors, the top at y = {tb.storey_base(1) - 1}'),
                     (tb.x0 + 0.5, tb.storey_base(1) - 1.5, tb.z0), side='left'))
    return out


def grounds_labels(b, view):
    """A site with a yard and no building: the site, the yard, and its plots, pens and paths."""
    s, top = b.site, view == 'top'
    up = 1 if top else 0
    out = [L(line(b, 'site', f'{s.width} x {s.depth} blocks'), (0, 0, 0) if not top else (0, 0, s.depth / 2),
             side='left')]
    out += yard_labels(b, view) if b.yard else []
    if view == 'front':
        return out
    pl, pe, pa = b.plots, b.pens, b.paths
    if pl:
        (x0, z0), (x1, _) = pl.cells[0][0], pl.cells[len(pl.cells) - 1][-1]
        out.append(L(line(b, 'plots', f'x = {x0} to {x1}, {len(pl.cells)} plots, water between each pair'),
                     (x0 + 0.5, 0.5 + up / 2, z0 + 0.5 * top), side='left'))
        if pl.paths:
            px, pz = pl.paths[0]
            out.append(L(f'Path between the plots: {nice(b.world.get(px, -1, pz).name)}, x = {px}',
                         (px + 0.5, up, pz + 0.5), side='right'))
    if pe:
        x0, x1, z0, z1 = pe.boxes[0]
        out.append(L(line(b, 'pens', f'{len(pe.boxes)} pens, the first inside x = {x0} to {x1}, z = {z0} to {z1}'),
                     (x1 + 1, 0.5 + up / 2, (z0 + z1) / 2) if not top else (x1 + 1.5, 1, (z0 + z1) / 2), side='right'))
        gx, gz = pe.gate_cells[0]
        out.append(L(f'Gate of each pen, on its {pe.gates}', (gx + 0.5, 0.5 + up / 2, gz + 0.5), side='left'))
    if pa:
        cx, cz = pa.cells[len(pa.cells) // 3]
        if pa.routes:                                 # the first path's start
            cx, cz = pa.routes[0].cells[0]
        bits = [f'{pa.wide} wide'] + ([f'lantern posts every {pa.posts}'] if pa.posts else [])
        out.append(L(line(b, 'paths', ', '.join(bits)), (cx + 0.5, up, cz + 0.5), side='right'))
        hs = pa.heights
        if pa.lanterns:
            lx, lz = pa.lanterns[0]
            ly = hs.get((lx, lz), 0)
            out.append(L(f'Lantern post: {nice(pa.post_block)}, x = {lx}, z = {lz}', (lx + 0.5, ly + 2.5, lz + 0.5),
                         side='left'))
        slab = next((c for c, k in sorted(pa.steps.items()) if k == 'slab'), None)
        stair = next((c for c, k in sorted(pa.steps.items()) if k == 'stair'), None)
        if slab and not top:
            out.append(L(f'Half step: a slab where the next block is 1 higher, y = {hs[slab]}',
                         (slab[0] + 0.5, hs[slab] + 0.5, slab[1] + 0.5), side='left'))
        if stair and not top:
            out.append(L('Climbing 1 a block: a flight of stairs', (stair[0] + 0.5, hs[stair], stair[1] + 0.5),
                         side='left'))
    return out + yard_thing_labels(b, view)


def yard_thing_labels(b, view):
    """A yard's fountains, stores and lantern posts: each line at what it stood."""
    out, top, seen = [], view == 'top', set()
    for key in b.said:
        word = key.split(' ')[0] if key.split(' ')[0] in ('fountain', 'stores', 'trees') else \
            'lantern posts' if key.startswith('lantern posts') else ''
        if not word:
            continue
        thing = b.yard_things[len(seen)]
        seen.add(key)
        text = f"{b.words[key]}: {b.said[key]}"
        if word == 'fountain':
            wx, wz = thing.water[len(thing.water) // 2]
            out.append(L(text, (wx + 0.5, 0.9, wz + 0.5), side='right'))
        elif word == 'stores':
            sx, sz = thing.cells[0]
            out.append(L(text, (sx + 0.5, thing.high, sz + 0.5), side='left'))
        elif word == 'trees':
            tx, tz = thing.cells[0]
            out.append(L(text, (tx + 0.5, thing.top + 1, tz + 0.5),
                         side='right' if tx > b.site.width / 2 else 'left'))
        else:
            lx, lz = thing.cells[0]
            out.append(L(text, (lx + 0.5, 2.5, lz + 0.5), side='left'))
    return out


def bridge_labels(b, view):
    """A bridge's labels: the site, the deck, the body's walls, the deck's
    floor, its arches or piers and its walk, at the parts they made."""
    s, x, top = b.site, b.box, view == 'top'
    deck = x.height - 1
    out = [L(line(b, 'site', f'{s.width} x {s.depth} blocks'), (0, 0, 0) if not top else (0, 0, s.depth / 2),
             side='left'),
           L(line(b, 'bridge', f'the deck\'s row y = {deck}, walking at y = {x.height}'),
             (x.x0 + x.width * 0.6, deck + 0.5, x.z0) if not top else (x.x0 + x.width * 0.6, x.height, x.z0 + 0.5),
             side='right')]
    if 'floor' in b.said and not top:
        out.append(L(line(b, 'floor', 'the deck'), (x.x0 + 1.5, deck + 0.5, x.z0), side='left'))
    a, p = b.arches, b.piers
    if a and not top:
        x0, x1 = a.spans[0]
        crown = f"its crown's underside y = {deck - 1.5}, in slabs and stairs" if a.smooth else \
            f'its crown open to y = {deck - 3}'
        out.append(L(line(b, 'arches', f'the first x = {x0} to {x1}, {crown}'),
                     ((x0 + x1 + 1) / 2, deck - (1.5 if a.smooth else 2.5), x.z0), side='left'))
    if p and not top:
        x0, x1 = p.spans[0]
        out.append(L(line(b, 'piers', f'the first x = {x0} to {x1}, solid ends {p.ends[0][1] - p.ends[0][0] + 1} long'),
                     ((x0 + x1 + 1) / 2, max(0.5, deck - 1.5), x.z0), side='left'))
    river = s.ground and s.ground.river
    if 'walls' in b.said and not top and river:         # the ends are in the banks: at the first pier, over the water
        px = p.spans[0][0] if p else a.spans[0][1] + 1
        out.append(L(line(b, 'walls', 'the piers and the solid ends, from the riverbed'),
                     (px + 0.5, 0.5, x.z0), side='left'))
    elif 'walls' in b.said and not top:
        ex = p.ends[0] if p else (x.x0, (a.spans[0][0] - 1) if a else x.x1)
        out.append(L(line(b, 'walls', 'the body, the solid ends' if p else 'the body'),
                     (ex[0] + 0.5, 0.5, x.z0), side='left'))
    if b.walk and not top:
        out.append(L(line(b, 'walk', 'on both edges of the deck'), (x.x1 - 1.5, x.height + 0.5, x.z0), side='right'))
    return out


def smooth_arch_labels(b):
    """A smooth arch close up: the crown's slabs, a run of blocks, a stair,
    the stair on the springing line, the ring."""
    a, x = b.arches, b.box
    x0, under = a.spans[0][0], x.height - 2.5
    cols = smooth_soffits(a.wide, under)
    nice_of = lambda cx, y: nice(b.world.get(cx, y, x.z0).name)   # noqa: E731
    out, seen = [], set()
    for i, (l, r) in enumerate(cols[:len(cols) // 2 + 1]):
        cx, lo = x0 + i, min(l, r)
        kind = 'jamb' if i == 0 else 'slab' if l == r and lo % 1 else 'block' if l == r else 'stair'
        if kind in seen:
            continue
        seen.add(kind)
        y = math.floor(lo)
        text = {'jamb': f'A stair on the springing line, {nice_of(cx, y)}',
                'slab': f'Top slabs, half a block lower each run: {nice_of(cx, y)}',
                'block': 'A run of whole blocks, its underside y = ' + str(int(lo)),
                'stair': f'A stair a column, a block lower each: {nice_of(cx, y)}'}[kind]
        out.append(L(text, (cx + 0.5, y + (0.75 if kind != 'block' else 0), x.z0), side='left' if i < 3 else 'right'))
    if a.ring:
        out.append(L(f'The ring round the opening: {nice(a.ring)}', (x0 - 0.5, 0.5, x.z0), side='left'))
    return out


def buttress_labels(b, view):
    """A box's buttresses: the walls line, at the first one along the front."""
    x = b.box
    if not x.buttresses or view == 'top':
        return []
    for bx in range(x.x0 + x.buttress_every, x.x1, x.buttress_every):
        if b.world.get(bx, x.base + 1, x.z0 - 1):
            return [L(line(b, 'walls', f'a buttress every {x.buttress_every} where the wall is whole'),
                      (bx + 0.5, x.base + 1.5, x.z0 - 1), side='left')]
    return []


def outside_stairs_labels(b, view):
    """Outside stairs: the stairs line at the left flight's top stair, and
    its landing and door in the cut along it."""
    st = b.stairs
    if not st or not st.outside or view == 'top':
        return []
    tread = [c for c in st.cells if b.world.get(*c).name.endswith('_stairs')]
    sx, sy, sz = tread[len(tread) // (2 * len(st.outside))]
    out = [L(line(b, 'stairs', f'{len(tread) // len(st.outside)} up on each side, from the terrace at y = '
                               f'{tread[0][1]}'), (sx + 0.5, sy + 1, sz + 0.5), side='left')]
    if view == 'stairs':
        lx, ly, lz = next(c for c in st.cells if not b.world.get(*c).name.endswith('_stairs'))
        out.append(L(f'Landing at y = {ly}, the parapet open beside it', (lx + 0.5, ly + 1, lz + 0.5), side='right'))
        out.append(L(f'Under the landing: the way to the door out of the tier, y = {tread[0][1]}',
                     (lx + 0.5, tread[0][1] + 1, lz + 0.5), side='right'))
    return out


def batter_labels(b, view):
    """A box's batter: the walls line, at the batter's left end along the front."""
    x = b.box
    if not x.batter or view == 'top' or x.buttresses:   # with buttresses, their label says the line
        return []
    return [L(line(b, 'walls', f'battered {x.batter} high, a block out, its top row stairs'),
              (x.x0 + 1.5, x.batter - 0.5, x.z0 - 1), side='left')]


def passage_labels(b, view):
    """A gate passage: its line, at the top of its opening on the field face."""
    p = b.passage
    if not p or not p.cells:
        return []
    side = p.side in ('front', 'back')
    along = sorted({c[0] if side else c[1] for c in p.cells})
    near = min(c[1] for c in p.cells) if p.side == 'front' else None
    if p.side != 'front':                             # round a square, another side: from above only
        return [L(line(b, 'passage', f'{p.side}'), (along[0] + 0.5, b.box.height + 1, along[0] + 0.5),
                  side='right')] if view == 'top' else []
    y = b.box.base + p.tall
    fact = f'x = {along[0]} to {along[-1]}, y = {b.box.base} to {y - 1}'
    at = (along[0] + p.wide / 2, y - 0.5, near) if view != 'top' else (along[0] + p.wide / 2, y + 1, near + 0.5)
    return [L(line(b, 'passage', fact), at, side='right')]


def frontispiece_labels(b, view):
    """A frontispiece (step 133 on): its line at its top's middle, its left
    tower and slit, and its passage, each with where Mason put it."""
    f = b.frontispiece
    if not f or not f.cells:
        return []
    (x0, x1), (zf, zb), base = f.cells['x'], f.cells['z'], b.box.base
    near = zf if view != 'top' else zf + 0.5
    top = base + f.tall + (1 if f.parapet else 0)
    out = [L(line(b, 'frontispiece', f'x = {x0} to {x1}, y = {base} to {base + f.tall - 1}, z = {zf}'
                  + (f' to {zb}' if zb > zf else '')),
             ((x0 + x1 + 1) / 2, top + 0.5 if view != 'top' else top + 1, near), side='right')]
    if f.cells['towers'] and view != 'top':
        a, b2 = f.cells['towers'][0]
        out.append(L(f'Frontispiece tower: x = {a} to {b2}, its top row y = {base + f.tower_tall - 1}',
                     (a + 0.5, base + f.tower_tall - 0.5, near), side='left'))
        for r in f.slits:
            out.append(L(f'Frontispiece slit at row {r} (y = {base + r} to {base + r + f.slit_tall - 1})',
                         (a + f.tower_wide / 2, base + r + f.slit_tall / 2, near), side='left'))
    if f.passage and view != 'top':
        pw, pt = f.passage
        xs = sorted({x for x, _ in f.cells['passage']})
        what = (', a portcullis ' + f.portcullis + ' at z = ' + str(zf + 1) if f.portcullis else '') + \
            (f', doors at z = {zf + f.doors_in}' if f.doors_in else '')
        out.append(L(f'Frontispiece passage: x = {xs[0]} to {xs[-1]}, y = {base} to {base + pt - 1}{what}',
                     (xs[0] + pw / 2, base + pt / 2, near), side='right'))
    return out


def tower_lines(b):
    """(word, Tower) of each of a wall run's tower lines, in order."""
    seen, out = [], []
    for _, tw in b.towers:
        if not any(tw is s for s in seen):
            seen.append(tw)
    words = [w for w in b.said if w == 'tower' or w.startswith('tower ')]
    return list(zip(words, seen))


def _labels(b, view):
    s, x, roof, pl = b.site, b.box, b.roof, b.plinth
    mid = (x.x0 + x.x1 + 1) / 2
    wall_mid = x.base + x.height / 2
    top = view == 'top'
    under = 'under the roof' if roof is not None and top else ''
    out = [L(line(b, 'site', f'{s.width} x {s.depth} blocks'),
             (0, 0, 0) if not top else (0, 0, s.depth / 2), side='left'),
           L(line(b, 'box', under.strip()),
             (x.x1 + 0.5, (x.base + x.height if x.setback else x.top) - 0.5, x.z0) if view == 'front' else
             ((x.x0, x.base + 1.5, x.z0 + 1.5) if b.patio and b.patio.wide and b.patio.side == 'front' else   # a narrow
              (x.x0 + 2.5, x.base + 1.5, x.z0)) if view == 'iso' else   # patio's posts stand in front of the wall
             (x.x1 + 1, x.top + 1, (x.z0 + x.z1 + 1) / 2),
             side='right')]
    if 'plan' in b.said:                              # round or an octagon: a slant of its wall
        from blockrender.mason.plan import cells as plan_cells
        c = plan_cells(x)
        rows = [sum(1 for _, z in c if z == zz) for zz in range(x.z0, x.z1 + 1)]
        sx = min(px for px, pz in c if pz == x.z0 + 1)  # the slant's first block, a row in
        out.append(L(line(b, 'plan', f"rows {', '.join(map(str, rows))}"),
                     (sx + 0.5, x.top + 1, x.z0 + 1.5) if top else (sx + 0.5, x.base + 1.5, x.z0 + 1),
                     side='left'))
    if 'theme' in b.said:                             # the look: one line for the whole house
        out.append(L(line(b, 'theme', 'the file ' + os.path.relpath(find_theme('', 0, b.theme, HERE))),
                     (x.x1 + 0.5, x.top + 0.5, x.z0), side='right'))
    if 'swap' in b.said and not top:                  # a swap: at the walls' face, the right side's
        out.append(L(f"{b.words['swap']}: {b.said['swap']}", (x.x1 + 1, x.base + 2.5, (x.z0 + x.z1 + 1) / 2)
                     if view == 'iso' else (x.x1 - 1.5, x.base + 2.5, x.z0), side='right'))
        if 'walls' in b.themed and not (x.upstairs and x.storeys > 1) and not top:
            out.append(L(line(b, 'walls'), (x.x0, x.base + 2.5, (x.z0 + x.z1 + 1) / 2) if view == 'iso'
                         else (x.x0 + 2.5, x.base + 1.5, x.z0), side='left'))
    if x.upper_corners and not top:                   # the posts upstairs: aim at the upper storey's
        ub, up = x.storey_box(1), x.storey_base(1)     # front-left post, and say where they start
        out.append(L(line(b, 'corners', f'{nice(x.upper_corners)} from y = {up - 1}, '
                                        f'{nice(x.corners)} below'),
                     (ub.x0 + 0.5, up + 1.5, ub.z0), side='left'))
    elif x.quoins and not top:                        # quoins: a front-left corner, in its second course
        ty = x.base + x.quoin_rows + (x.quoin_rows if x.quoin_way == 'every other row' else 0) + 0.5
        fact = (f'courses of {x.quoin_rows} from y = {x.base}' if x.quoin_way == 'long and short'
                else f'at y = {x.base}, {x.base + 2}, {x.base + 4}, ...')
        tw = b.tower if b.tower and not b.tower.corbelled else None
        at = (x.x0, ty, x.z0)
        if tw:                                        # the box's corners are in the towers: a tower's
            tb = tw.boxes[0] if tw.boxes else tw.box
            fact, at = fact + ", every tower's corners too", (tb.x0, ty, tb.z0)
        out.append(L(line(b, 'corners', fact), at, side='left'))
    elif (x.corners != x.walls or 'theme' in b.said and 'corners' in b.said) and not (top and roof is not None):
        out_ = x.corners_out                          # a pilaster: its front face, a block out
        out.append(L(line(b, 'corners', 'pilasters 2 x 2, a block out' if out_ else
                          f'a {nice(x.pier)} pier at y = {max(x.base, 0)}' if x.pier else ''),
                     (x.x0 - out_ + 0.5, wall_mid, x.z0 - out_)
                     if not top else (x.x0 - out_ + 0.5, x.top + 1, x.z0 - out_ + 0.5), side='left'))
    if x.wall_thick > 1 and view != 'top':            # thick walls: at the front wall, a storey up
        r = x.storey_box(0)
        out.append(L(line(b, 'walls', f'the ground storey\'s room inside them x = {r.x0 + x.wall_thick} to '
                                      f'{r.x1 - x.wall_thick}'), (r.x0 + 1.5, x.base + x.height - 1.5, r.z0), side='left'))
    if x.open and not top:                            # an open wall: its first post, mid-height
        sides = 'all round' if len(x.open) == 4 else 'at the ' + ' and '.join(x.open)
        timber = x.posts and set(x.open) & set(x.posts_at or x.open)   # posts stand in it: the beam is theirs
        fact = (f'open {sides}: a {nice(x.beam_block)} beam at y = {x.top}' if x.beam_block else
                f'open {sides}: {nice(x.posts)} posts and beam at y = {x.top}' if timber else
                f'open {sides}: posts, a beam at y = {x.top}' if x.beam else
                f'open {sides}: posts to y = {x.top}, the roof on them')
        out.append(L(line(b, 'walls', fact),
                     (x.x0 + 0.5, x.top - 0.5, x.z0) if not x.beam else
                     ((x.x0 + x.x1 + 1) / 2, x.top + 0.5, x.z0) if 'front' in x.open
                     else (x.x0, x.top + 0.5, (x.z0 + x.z1 + 1) / 2), side='left'))
    if pl is not None:
        if view == 'iso' or (view == 'front' and not b.patio):   # a patio hides it from the front
            out.append(L(line(b, 'raised'),
                         (x.x1 + 0.5, 0.7, x.z0) if view == 'front' else (x.x0, x.base / 2, x.z0 + 1.5),
                         side='right' if view == 'front' else 'left'))
        sx, sy, sz = b.steps[-1]                      # the lowest step
        if not (top and roof is not None and not b.patio):   # under the eaves from above
            name = ('Step up from the patio' if b.patio.ground else 'Step down from the patio') if b.patio else 'Front step' if b.door else \
                'Front step (no door yet)'
            out.append(L(name, (sx + 0.5, 0.2 if view == 'front' else sy + 0.5,
                                sz + 0.5 if top else sz), side='right'))
    p = b.patio
    if p and p.side != 'front':                       # along a side wall
        out += side_patio_labels(b, view, top)
        p = None
    px0 = p.x0 if p else x.x0                         # a patio as wide as it says: its left end
    if p and not (top and (b.balcony or p.roofed)):   # covered from above
        out.append(L(line(b, 'patio', 'on the ground' if p.ground else 'at floor level'),
                     (px0 + 1.5, x.base - (0.5 if view == 'front' else 0), p.z0 + 1.5 if top else p.z0)
                     if view != 'iso' else (px0 + 1.5, 0, p.z0 + 0.5) if p.ground else
                     (px0 + 1.5, x.base - p.roofed / 2, p.z0 + 1.5 * (not p.roofed)),
                     side='left'))
    if p and p.roofed:                                # its roof, then a post
        low, high = p.roof_y
        mid = (p.x0 + p.x1 + 1) / 2 if p.wide else mid
        said = (f'Patio roof: flat, {nice(b.world.get(px0, high - 1, p.z0).name)} under slabs, y = {low} to {high}'
                if p.flat else f'Patio roof: {nice(b.world.get(px0, low, p.z0).name)} and slabs, y = {low} to {high}')
        if p.flat and p.cornice:                      # its front edge in stairs
            said += f', a {nice(b.world.get(px0, high, p.z0).name.removesuffix("_stairs"))} cornice at the front'
        out.append(L(line(b, 'patio', f'its roof at y = {low} to {high}') if top else said,
                     (mid, high + 1, p.z0 + 1.5) if top
                     else (mid, low + 0.5, p.z0), side='right' if top else 'left'))
        if not top:
            px, pz = p.posts[-1]
            parts = ([f'its base {nice(p.base_block)}'] if p.base_block else []) + \
                ([f'its capital {nice(p.capital_block)}'] if p.capital_block else [])
            out.append(L(f"{'Column' if p.post_block else 'Post'}: {nice(b.world.get(px, x.base + 1, pz).name)}, {low - x.base} high"
                         + ''.join(', ' + q for q in parts),
                         (px + 0.5, x.base + (low - x.base) / 2, pz + 0.5), side='right'))
    if p and p.railed and not top:                    # the railing's front, left of the step
        rx, ry, rz = next(c for c in p.rails if c[0] == px0 + (2 if not p.wide else 0))
        out.append(L(f'Railing: {nice(p.fence)}, open at the front step', (rx + 0.5, ry + 0.5, rz), side='left'))
    if x.cellar and not top:                          # behind the dirt at the site's front edge
        out.append(L(line(b, 'cellar', 'its walls on the site\'s edge' if x.cellar_whole else 'under the house'), (mid, x.cellar_floor + 1.5, 0), side='right'))
    if b.sunk and not top:                            # aim above the grass, where the leader shows
        out.append(L(line(b, 'sunk', 'the walls start below the grass'),
                     (x.x1 + 0.5 if view == 'front' else x.x1 - 0.5, 0.4, x.z0), side='right'))
    if b.door and not (top and roof is not None):   # under the eaves from above
        # the back door shows from behind; a side door from its own side, in the iso view
        seen = [(place, cell) for place, cell in b.door.at.items()
                if place in ('front', 'wing front') or (view == 'iso' and place == iso_side(b))]
        for k, (place, (dx, dy, dz)) in enumerate(seen):
            if place in ('left', 'right'):
                out += side_door_labels(b, place)
                continue
            out.append(L(line(b, 'door', door_fact(b)) if k == 0 else 'Wing front door',
                         (dx + b.door.wide / 2, dy + 0.5 + k if not top else dy + 2, dz + 0.1), side='right'))
    if b.windows and not (top and roof is not None):
        lefts = [p for p in b.windows.cells if p[0] == x.x0 and p[1] == x.base + 1]
        if view == 'iso' and lefts:                   # the left wall: clear of the eaves
            wx, wy, wz = lefts[-1]
            at, side = (wx, wy + 0.5, wz + 0.5), 'left'
        else:                                         # the front wall's right window, the ground storey's first
            fronts = (x.z0, b.wing.box.z0) if b.wing else (x.z0,)   # the rightmost front window
            front = [p for p in b.windows.cells if p[2] in fronts]
            front = [p for p in front if p[1] == x.base + 1] or front
            wx, wy, wz = max(front, key=lambda p: (-p[1], p)) if front else (None, None, None)
            at, side = (wx + 0.5, wy + 0.5, wz) if front else None, 'right'
        each = 'on each storey' if x.storeys > 1 and not b.windows.upstairs and not set(b.windows.rows) - {'towers'} else ''
        if at:                                        # none in a wall seen here: the rear view or plan says them
            out.append(L(line(b, 'windows', each), at, side=side))
        ups = [p for p in b.windows.cells if p[1] > x.base + 1 and p[2] == x.storey_box(1).z0]   # upper front
        if ups and b.windows.upstairs:
            ux, uy, uz = ups[len(ups) // 2]
            n = b.windows.of(1, 'per_wall')
            at = b.windows.upstairs.get('at', {}).get('front')
            many = f"the front's at {', '.join(map(str, at))}" if at else \
                f"{n} {'window' if n == 1 else 'windows'} to a wall"
            size = f"{b.windows.of(1, 'wide')} wide, " if 'wide' in b.windows.upstairs else ''
            out.append(L(f"Upstairs: {many}, {size}{blocks(b.windows.of(1, 'tall'))} tall",
                         (ux + 0.5, uy + 0.5, uz), side='right'))
    uz = x.storey_box(1).z0                           # the upper storey's front wall
    if x.storeys > 1 and not top:
        up = x.storey_base(1)
        each = f'{x.height} tall, {x.upper} upstairs' if x.upper else f'each {x.height} tall'
        if x.heights:                                 # a height for each storey in turn
            each = ', '.join(map(str, x.heights[:-1])) + f' and {x.heights[-1]} tall'
        if x.setback_sides:                           # each side's own, tier by tier
            sides = dict(x.setback_sides)
            if sides.get('left') == sides.get('right') and 'left' in sides:   # both sides alike: 'at the sides'
                sides = {'sides': sides.pop('left'), **{k: v for k, v in sides.items() if k != 'right'}}
            each += ', the tiers ' + ', '.join(f"{' then '.join(map(str, a))} in at the {s}"
                                               for s, a in sides.items() if any(a)) + ', terraces round them'
        elif x.setback:                               # where the first tier set back starts
            each += f', each tier {x.setback} in, a terrace round it'
        out.append(L(line(b, 'storeys', each if x.setback else f'{each}, a floor between'),
                     (x.x1 + 0.5, up + 1.5, uz) if view == 'front' else (x.x0 + 1.5, up + 2.5, uz),
                     side='right' if view == 'front' else 'left'))
    if x.upstairs and x.storeys > 1 and not top:      # the upper storey's walls and the beam under them
        up = x.storey_base(1)
        out.append(L(line(b, 'walls', weathering(b)),
                     (x.x1 - 2.5, up + 1.5, uz) if view == 'iso' else (x.x0 + 1.5, up + 2.5, uz),
                     side='right' if view == 'iso' else 'left'))
        out.append(L(f'Beam: {nice(x.corners_of(1))}, y = {up - 1}', (x.x0 + 2.5, up - 0.5, uz), side='left'))
    if x.foot and not top and not ('theme' in b.said and 'walls' in b.themed):   # the walls' bottom row
        out.append(L(f'Foot of the walls: {nice(x.foot)}, ' + (f'y = {x.base} to {x.base + x.foot_rows - 1}' if x.foot_rows > 1 else f'y = {x.base}'), (x.x0 + 1.5, x.base + 0.5, x.z0),
                     side='left'))
    if x.band and x.band_at == 'setback' and not top:   # at every set-back: the walls line is labelled already
        fl = setback_floors(x)
        rows = [(x.storey_base(i) - x.thick, x.storey_base(i) - 1) for i in fl]
        bb = x.storey_box(fl[0] - 1)
        layers = ' then '.join(nice(k) for k in (x.band,) + tuple(x.band_more))
        out.append(L(f'Set-back bands: {layers}, y = ' + ', '.join(f'{a} to {c}' for a, c in rows)
                     + (', a plinth over each' if x.band_plinth else ''),
                     (bb.x1 - 1.5, rows[0][1] + 0.5, bb.z0), side='right'))
    elif x.band and not top:                          # a row round the walls at the upper floor
        fl = band_floors(x)                           # at every floor: the lowest, the rows of each said
        rows = band_rows(x, fl[0])
        by, bb = rows[-1], x.storey_box(fl[0] if x.band_at == 'at' else fl[0] - 1)
        at = f'band at y = {by}' if len(fl) == 1 else \
            'bands at y = ' + ', '.join(f'{r[0]}' + (f' to {r[-1]}' if len(r) > 1 else '') for r in map(lambda i: band_rows(x, i), fl))
        out.append(L(line(b, 'walls', at), (bb.x1 - 1.5, by + 0.5, bb.z0), side='right'))
    if x.crown and not top:                           # the band at the top, and its corbels
        tb, lo = x.storey_box(x.storeys - 1), x.top - x.crown_high + 1
        out.append(L(line(b, 'walls', f'band at y = {lo}' + (f' to {x.top}' if lo < x.top else '')),
                     (tb.x1 - 1.5, x.top + 0.5, tb.z0), side='right'))
        if x.corbels:
            out.append(L(f'Corbel course: {nice(x.corbels)} stairs a block out, y = {lo - 1}',
                         (tb.x0 + 1.5, lo - 0.5, tb.z0 - 1), side='left'))
    if x.posts and not top:                           # the first post along the front wall
        pb = x.storey_box(1 if x.posts_up else 0)
        py = x.storey_base(1 if x.posts_up else 0)
        out.append(L(f'Wall post: {nice(x.posts)}, every {x.posts_every} blocks' + (' upstairs' if x.posts_up else '')
                     + (f" in the {' and '.join(x.posts_at)}" if x.posts_at else ''),
                     (pb.x0, py + 1.5, pb.z0 + x.posts_every + 0.5) if view == 'iso'   # on the left wall,
                     else (pb.x0 + x.posts_every + 0.5, py + 1, pb.z0), side='left'))   # clear of the walls label
    if b.trim and not top:                            # the front door's lintel, or the first one
        tx, ty, tz = next((p for p in b.trim if p[2] == x.z0 and p[1] == x.base + 2), b.trim[0])
        out.append(L(line(b, 'trim', 'over each opening, under each window'), (tx + 0.5, ty + 0.5, tz),
                     side='left'))
    if x.jetty and view == 'iso':                     # the overhang's front edge
        out.append(L(line(b, 'jetty'), (x.x1 - 0.5, x.storey_base(1) - 0.5, uz), side='right'))
    if b.balcony:
        bal = b.balcony
        bx, by, bz = bal.door
        out.append(L(line(b, 'balcony', f'floor at y = {by - 1}, ' + ('on posts' if bal.posts else 'over the patio')),
                     (x.x0 + 1.5, by + 1, bal.z0 + 0.5) if top else (x.x0 + 1.5, by + 0.5, bal.z0 + 0.5),
                     side='left'))
        if bal.posts and not top:
            px, pz = bal.posts[-1]
            low = x.base if b.patio else 0
            out.append(L(f'Post: {nice(bal.fence)}, {by - 1 - low} high', (px + 0.5, by - 1.5, pz + 0.5),
                         side='right'))
        if not (top and roof is not None):
            out.append(L('Door onto the balcony', (bx + 0.5, by + 0.5, bz + 0.1) if not top
                         else (bx + 0.5, by + 2, bz + 0.1), side='right'))
    if b.wing and b.wing.cross:                       # behind the box: its gable over the box's roof
        wb = b.wing.box
        out.append(L(line(b, 'wing', f'ridge at y = {b.wing.roof_y}, x = {wb.x0} to {wb.x1}'),
                     ((wb.x0 + wb.x1 + 1) / 2, b.wing.roof_y + 0.5, wb.z0 + 1.5), side='right'))
    elif b.wing:
        wb = b.wing.box
        wx = (wb.x0 + 1 + wb.x1 + 1) / 2 if b.wing.right else (wb.x0 + wb.x1) / 2
        low = b.wing.box.storeys < x.storeys and roof is not None   # a lower wing: where its roof stops
        if low and not top:
            shared = x.x1 if b.wing.right else x.x0
            over = b.windows and any(p[0] == shared and p[1] > x.base + 1 for p in b.windows.cells)
            under = ', under the upper windows' if over else ''
            if b.wing.shed_y:                         # a lean-to: the middle of its front edge
                lo, hi = b.wing.shed_y
                out.append(L(f'Shed on the wing: y = {lo} to {hi}{under}', (wx, (lo + hi) / 2 + 0.5, wb.z0 - 1),
                             side='left'))
            else:
                out.append(L(f'Wing roof: ridge at y = {b.wing.roof_y}{under}',
                             (wx, b.wing.roof_y + 0.5, (wb.z0 + wb.z1 + 1) / 2), side='right'))
        out.append(L(line(b, 'wing', '' if low else 'back in line with the box'),
                     (wx, wb.top + 1, (wb.z0 + wb.z1 + 1) / 2) if top else (wx, wb.base + 0.5, wb.z0),
                     side='right'))
    if b.dormers and b.dormers.cells:                 # the rightmost dormer's window
        dx, dy, dz = max(b.dormers.cells)
        out.append(L(line(b, 'dormers', f'windows y = {dy} to {x.top + 1}'),
                     (dx + 0.5, x.top + 1.5, dz + (0.5 if top else 0)), side='right'))
    if b.tower:                                       # its own storey, then its roof
        tb = b.tower.box
        tx = (tb.x0 + tb.x1 + 1) / 2
        ty = tb.storey_base(x.storeys)
        if b.tower.outside and not top:               # its own walls from the ground: beside its window
            tx, ty = tb.x0 + 1.5, tb.base + 1.5
        if b.tower.corbelled:                         # hung off the corner: its front face
            ty = tb.base
        out.append(L(line(b, 'tower', f'walls y = {tb.base} to {tb.top}, on corbels at y = {tb.base - 1}'
                          if b.tower.corbelled else f'walls to y = {tb.top}'),
                     (tx, b.tower.roof_y + 1, (tb.z0 + tb.z1 + 1) / 2) if top else (tx, ty + 1, tb.z0), side='left'))
        if not top:                                   # from above, its roof is where the tower is
            what = 'spire, its point' if b.tower.spire else 'crenellated, merlons' if b.tower.crenellated else 'hip, top'
            coped = (f', on corbels at y = {tb.top}, a block out' if b.tower.top_corbels else '') + \
                ((f', coped with {nice(coping_slab(b.tower.coping, tb.walls_of(b.tower.storeys - 1)))} at y = '
                  f'{b.tower.roof_y + 1}') if b.tower.coping else '')
            out.append(L(f"Tower roof: {what} at y = {b.tower.roof_y}{coped}",
                         (tx, b.tower.roof_y + 0.5, (tb.z0 + tb.z1 + 1) / 2), side='left'))
    if b.chimney:
        c = b.chimney
        out.append(L(line(b, 'chimney', f'top at y = {c.top}' + (f', its cap at y = {c.top + 1}' if c.capped else '')),
                     (c.x + 0.5, c.top + (1 if top else 0.5) + 0.75 * c.capped, c.z + (0.5 if top else 0)),
                     side='left' if top and c.wall == 'left' else 'right'))   # from above: clear of the box's
    if b.yard:
        out += yard_labels(b, view)
    if roof is not None and roof.parapet:             # the ring of wall round the slabs
        coped = (f', {roof.parapet_rows} rows' if roof.parapet_rows > 1 else '') + \
            (f', coped with {nice(coping_slab(roof.coping, x.walls_of(x.storeys - 1)))}' if roof.coping else '')
        said = line(b, 'roof', 'slabs behind it') if view == 'front' and not roof.spire else (f'Parapet: {nice(x.walls)}, merlons on it at y = {x.storey_box(x.storeys - 1).top + 1 + roof.parapet_rows}{coped}' if roof.crenellated
                                                                               else f'Parapet: {nice(x.walls)}, no overhang{coped}')
        out.append(L(said,
                     (x.x0 + 1.5, roof.ridge_y + (1 if top else 0.5), x.z0),   # z0: a block edge, clear of the ruler
                     side='left'))
    if roof is not None and roof.corbel and not top:  # the course under the deck's edge, on the right
        cb = roof.corbel_block or x.walls
        out.append(L(f'Corbels: {nice(STAIRS_FOR.get(cb, cb))}, the deck {blocks(roof.corbel)} out '
                     f'all round at y = {x.top}', (x.x1 + 1.5, x.top - 0.5, x.z0 - 1), side='right'))
    if roof is not None and roof.parapet_corbels and not top:   # the course in the walls' top row, on the right
        cb = x.walls if roof.parapet_corbels == 'yes' else roof.parapet_corbels
        out.append(L(f'Corbels: {nice(STAIRS_FOR.get(cb, cb))} a block out at y = {x.top}, the parapet on them',
                     (x.x1 + 1.5, x.top + 0.5, x.z0 - 1), side='right'))
    if roof is not None and roof.drum and not top:   # the drum's front face
        sx, sz, d = deck_spire_square(x.storey_box(x.storeys - 1), roof)
        out.append(L(f'Drum: {nice(x.walls_of(x.storeys - 1))}, {roof.drum} tall, {d} x {d}, hollow' + (f', its walls {roof.drum_thick} thick' if roof.drum_thick > 1 else ''),
                     (sx + d / 2, roof.ridge_y + roof.drum / 2 + 0.5, sz), side='right'))
    if roof is not None and not (roof.parapet and view == 'front' and not roof.spire):   # the slabs hide behind it
        out.append(L(line(b, 'roof', roof_fact(roof, b.box)),
                     roof_point(b), side='right' if top or roof.style == 'flat' or roof.ridge else 'left'))
    return out


def yard_labels(b, view):
    """Labels for the yard: its line at the path, then the lane, the fence and the gate."""
    yd, s, top = b.yard, b.site, view == 'top'
    up = 1 if top else 0                              # from above: on the ground's top face
    out = []
    if yd.paths:                                      # the path's middle
        px, pz = yd.paths[len(yd.paths) // 2]
        zs = [z for _, z in yd.paths]
        out.append(L(line(b, 'yard', f'path z = {min(zs)} to {max(zs)}'),
                     (px + 0.5, 0, pz + 0.5) if view != 'front' else (px + 0.5, 0, pz), side='right'))
    else:
        out.append(L(line(b, 'yard'), (s.width / 2, 0, yd.lane + 0.5), side='right'))
    if yd.lane and yd.lane_block and view != 'front':   # the lane's right side, halfway back
        out.append(L(f'Lane: {nice(yd.lane_block)}, {blocks(yd.lane)} wide round the site',
                     (s.width - 3.5, 0, yd.lane / 2) if view == 'iso' else (s.width - 0.5, 0, s.depth / 2), side='right'))
    if yd.lane and not yd.lane_block and view == 'top':   # no lane: where the yard's edge is
        out.append(L(f"Yard's edge: {blocks(yd.lane)} in from the site's edge, no lane",
                     (s.width - yd.lane - 0.5, up, s.depth / 2), side='right'))
    if view == 'front':                               # the yard is flat: from the front, its line alone
        return out
    if yd.ring:
        lo = yd.lane
        what = nice(yd.fence_block or b.box.walls) + ('' if yd.fence_block or not b.box.foot else
                                                       f' on {nice(b.box.foot)}')   # a wall of the house's walls
        name = 'Fence' if yd.fence == 'fence' else 'Wall'
        where = 'along the ' + ' and '.join(yd.sides) if yd.sides else 'round the yard'
        where += f', to the {yd.to}, ending at its corners' if yd.to else ''
        fx, fz = min(yd.ring, key=lambda c: abs(c[0] - lo) + abs(c[1] - s.depth / 2))   # on the left side, halfway
        out.append(L(f'{name}: {what}, {blocks(yd.tall)} tall, {where}',
                     (fx + 0.5, yd.tall / 2 + up / 2, fz) if view == 'iso' else (fx + 0.5, yd.tall, fz + 0.5),
                     side='left'))
    if yd.gate:
        gx, gz = yd.gap[len(yd.gap) // 2]
        xs = [x for x, _ in yd.gap]
        where = (f'{len(xs)} wide, x = {xs[0]}' + (f' to {xs[-1]}' if len(xs) > 1 else '')
                 if yd.gate_wide or yd.gate_at else 'where the path comes in')
        out.append(L(f'Gate: {nice(yd.gate_block)}, {where}', (gx + 0.5, 0.5 + up / 2, gz + 0.5 * top),
                     side='right' if view == 'iso' else 'left'))
    return out


def door_fact(b):
    """What Mason worked out about the front door, for its label."""
    x = b.door.at.get('front', (0,))[0]
    return f'2 high, x = {x} and {x + 1}' if b.door.wide == 2 else f'2 high, x = {x}' if any(b.door.shift) else '2 high'


def weathering(b):
    """What weathering did, for the walls' label: how many blocks of each kind."""
    if not b.box.weathered:
        return ''
    names = [blk.name for _, blk in b.world.items()]
    return f"{sum(n.startswith('cracked_') for n in names)} cracked, {sum(n.startswith('mossy_') for n in names)} mossy"


def iso_side(b):
    """The side the iso view looks from: the one with the wing or the side door."""
    right = b.wing.right if b.wing else bool(b.door) and 'right' in b.door.at and 'left' not in b.door.at
    right = right or any(o.box.x0 >= b.box.x1 for o in b.others.values())   # a building on the right
    return 'right' if right else 'left'


def side_door_labels(b, place):
    """Labels for a door in a side wall and its step: in the iso view, and
    in the elevation from that side."""
    dx, dy, dz = b.door.at[place]
    face = dx + (place == 'right')                    # the wall's outside face
    out = [L(line(b, 'door', f'{place}: the middle of the wall'),
             (face, dy + 1, dz + 0.5), side=place)]
    if b.plinth or b.sunk:
        sx, sy, sz = [p for p in b.steps if not b.box.x0 <= p[0] <= b.box.x1][-1]
        out.append(L(f'{place.capitalize()} step ' + ('down to' if b.plinth else 'up to') + ' the grass',
                     (sx + 0.5, sy + 0.5, sz + 0.5), side=place))
    return out


def door_side_labels(b, place):
    """Labels for the elevation from the side with a side door."""
    x, roof = b.box, b.roof
    wx = x.x0 if place == 'left' else x.x1 + 1
    out = [L(lb.text, lb.at, side='right') for lb in side_door_labels(b, place)]   # one column: a bigger picture
    out.append(L(line(b, 'box'), (wx, x.top - 0.5, x.z0 + 0.5), side='right'))
    if b.windows:
        out.append(L(line(b, 'windows', 'none beside the door'), (wx, x.base + 1.5, x.z1 - 0.5), side='right'))
    if roof is not None:
        out.append(L(line(b, 'roof', roof_fact(roof, b.box)), (wx, roof.ridge_y + 0.5, (x.z0 + x.z1 + 1) / 2),
                     side='right'))
    return out


def rear_labels(b):
    """Labels for the view from behind: the chimney's side, or a shed roof's high back."""
    x, c, roof = b.box, b.chimney, b.roof
    out = []
    if c:
        out.append(L(line(b, 'chimney', '2 above the ridge'),
                     (c.x + 0.5, c.top + 1, c.z + 0.5), side='right' if c.right else 'left'))
    covered = {cx for o in b.others.values() if hidden(b, o) for cx in range(o.box.x0, o.box.x1 + 1)}   # behind a building
    back = [p for p in b.windows.cells if p[2] == x.z1 and p[0] not in covered] if b.windows else []
    if back:
        wx, wy, wz = back[0]
        clear = b.door is not None and ('back' in b.door.at or 'back' in b.door.up)
        out.append(L('Back windows' + (' (clear of the back door)' if clear else ''),
                     (wx + 0.5, wy + 0.5, wz + 1), side='right'))
    if b.door and 'back' in b.door.at:
        dx, dy, dz = b.door.at['back']
        out.append(L(line(b, 'door', 'the back one in the middle of the back wall'),
                     (dx + 0.5, dy + 1, dz + 1), side='left'))
        if b.plinth or b.sunk:
            sx, sy, sz = [p for p in b.steps if p[2] > x.z1][-1]
            out.append(L('Back step ' + ('down to' if b.plinth else 'up to') + ' the grass',
                         (sx + 0.5, sy + 0.5, sz + 0.5), side='left'))
    out += upper_door_labels(b, 'back')
    out += placed_labels(b, rear=True)
    if b.wing:
        wb = b.wing.box
        out.append(L(line(b, 'wing', f'{b.wing.deep} out behind the box' if b.wing.cross else
                          'its back wall in line with the box\'s'),
                     ((wb.x0 + wb.x1 + 1) / 2, wb.base + 1.5, wb.z1 + 1), side='right'))
    if x.weathered:                                   # the back wall: the most stone in one view
        out.append(L(line(b, 'walls', weathering(b)), (x.x1 - 0.5, x.base + 1.5, x.z1 + 1), side='left'))
    if roof is not None and roof.style == 'shed':
        mid = (x.x0 + x.x1) // 2
        wall_top = max(y for (xx, y, z), blk in b.world.items() if (xx, z) == (mid, x.z1)
                       and blk.name == x.walls)
        out.append(L(f'Back wall, filled up to the roof (y = {wall_top})',
                     ((x.x0 + x.x1 + 1) / 2, x.top + 2.5, x.z1 + 1), side='right'))
    over = any(isinstance(o.at, Over) for o in b.others.values())   # a storey over the house hides its roof's back
    if roof is not None and not over:
        rx = (x.x0 + x.x1 + 1) / 2 if not covered else next(c for c in range(x.x0, x.x1 + 1) if c not in covered) + 0.5
        out.append(L(line(b, 'roof', roof_fact(roof, b.box)),
                     (rx, roof.ridge_y + (0.5 if roof.style == 'shed' else -0.5),
                      x.z1 + (1.5 if roof.style == 'shed' else 0.5)), side='left'))
    return out


def upper_door_labels(b, place):
    """Labels for a door upstairs in one wall, and its ledge (the lowest storey's)."""
    at = b.door.up_at.get((place, 1)) if b.door else None
    if not at:
        return []
    (dx, dy, dz), (ox, oz) = at, {'front': (0, 0), 'back': (0, 1), 'left': (0, 0.5), 'right': (1, 0.5)}[place]
    lx, ly, lz = [c for c in b.door.ledges if (c[0] - dx) ** 2 + (c[2] - dz) ** 2 <= 2][0]
    return [L(line(b, 'door', f'the {place} wall upstairs, y = {dy} and {dy + 1}'), (dx + 0.5, dy + 1, dz + oz), side='left'),
            L(f'Ledge under it: {nice(b.box.upper_floor)}, the floor carried out', (lx + 0.5, ly + 0.5, lz + 0.5),
              side='right')]


def tower_plan_labels(b):
    """Labels for the ground storey's plan: the tower outside and the doorway into it."""
    tb, (bx, tx, z), x = b.tower.box, b.tower.doorway, b.box
    side = 'left' if tx < bx else 'right'
    return [L(line(b, 'tower', f'x = {tb.x0} to {tb.x1}, z = {tb.z0} to {tb.z1}'),
              ((tb.x0 + tb.x1 + 1) / 2, x.base + 2, (tb.z0 + tb.z1 + 1) / 2), side=side),
            L(f'Doorway into the tower, on each storey (z = {z})', ((bx + tx + 1) / 2, x.base + 2, z + 0.5),
              side='right' if side == 'left' else 'left')]


def opening_label(b, me, who, wall, rows):
    """The `open to:` line that took a wall out, with how wide and high the opening is."""
    o = b if me == 'house' else b.others[me]
    xs, zs = [x for x, _ in wall], [z for _, z in wall]
    span = f'x = {min(xs)} to {max(xs)}' if len(set(xs)) > 1 else f'z = {min(zs)} to {max(zs)}'
    ys = ' and '.join(f'{low} to {high}' for low, high in rows)
    return line(o, 'open to', f'the wall between open, {span}, y = {ys}')


def opening_plan_labels(b):
    """Labels for the ground storey's plan: each wall taken out, and the posts kept at its ends."""
    out = []
    for me, who, wall, rows in b.openings:
        (ax, az), (zx, zz) = wall[0], wall[-1]
        mid = ((ax + zx + 1) / 2, rows[0][0] + 1, (az + zz + 1) / 2)
        out.append(L(opening_label(b, me, who, wall, rows), mid, side='right'))
        end = (ax - 0.5, rows[0][0] + 1, az + 0.5) if ax != zx else (ax + 0.5, rows[0][0] + 1, az - 0.5)
        ends = f'x = {ax - 1} and {zx + 1}' if ax != zx else f'z = {az - 1} and {zz + 1}'
        out.append(L(f'Kept at its ends: the corners, {ends}', end, side='left'))
    return out


def opening_cut_labels(b):
    """Labels for the view through the opening: the wall taken out, and the lintel left over it."""
    out = []
    for me, who, wall, rows in b.openings:
        (ax, az), (zx, zz) = wall[0], wall[-1]
        mx, mz = (ax + zx + 1) / 2, min(az, zz)          # the wall's front face, the cut
        out.append(L(opening_label(b, me, who, wall, rows), (mx, rows[0][0] + 1, mz + 0.5), side='right'))
        lid = b.world.get(wall[0][0], rows[0][1] + 1, wall[0][1])
        if lid:
            out.append(L(f'Lintel: {nice(lid.name)} at y = {rows[0][1] + 1}, over the opening',
                         (mx, rows[0][1] + 1.5, mz), side='left'))
    return out


def section_labels(b):
    """Labels for the cut through the middle of the box, seen from the front."""
    x, pl = b.box, b.plinth
    # The floor goes on the right, the ground on the left at its edge (on_edges
    # keeps its leader between the y ruler's numbers): on one side, they crossed.
    out = [L('Ground: grass at y = -1', (0.5, 0, 0), side='left'),
           L(f'Floor: {nice(x.floor)} at y = {x.base - 1}', ((x.x0 + x.x1 + 1) / 2, x.base - 0.5, 0),
             side='right'),
           L(f'Wall, cut: {x.height} tall from y = {x.base}', (x.x0 + 0.5, x.base + x.height / 2, 0),
             side='left')]
    if x.upstairs and x.storeys > 1:
        out.append(L(f'Wall upstairs, cut: {nice(x.upstairs)}', (x.x0 + 0.5, x.storey_base(1) + 2.5, 0),
                     side='left'))
    if x.upper:                                       # the half storey: its knee wall, cut
        out.append(L(f'Knee wall: {x.upper} high, the room under the roof',
                     (x.x0 + 0.5, x.storey_base(1) + x.upper / 2, 0), side='left'))
    if b.sunk:
        out.append(L(f'Below the ground: {blocks(b.sunk)} of wall, dirt around it',
                     (x.x1 + 0.5, -0.5, 0), side='right'))
    for i in range(1, x.storeys):
        y = x.storey_base(i) - 1
        if x.thick > 1 and i == 1:                    # a thick floor: its line, at the first
            out.append(L(line(b, 'floor', f'its rows y = {y - x.thick + 1} to {y}, {nice(x.walls)} under the top'),
                         ((x.x0 + x.x1 + 1) / 2 + 1, y + 0.5, 0), side='right'))
            continue
        out.append(L(f'Floor between storeys: {nice(x.upper_floor)} at y = {y}',
                     ((x.x0 + x.x1 + 1) / 2 + 1, y + 0.5, 0), side='right'))
    if x.lid:
        out.append(L(f'Floor under the roof: {nice(x.lid)} at y = {x.top}, the walls round it',
                     ((x.x0 + x.x1 + 1) / 2 + 1, x.top + 0.5, 0), side='right'))
    if b.stairs:
        st = b.stairs
        zmid = (x.z0 + x.z1) // 2                      # the lowest stair the cut shows
        sx, sy, sz = next(c for c in st.cells if c[2] >= zmid)
        out.append(L(line(b, 'stairs', f'{len(st.cells)} up, {st.way}'),
                     (sx + 0.5, sy + 1, sz + 0.5), side='left'))
    if x.cellar:
        cf = x.cellar_floor
        out.append(L(line(b, 'cellar', f'floor at y = {cf}, {x.cellar} clear'),
                     (x.x0 + 2.5, cf + 1, 0), side='left'))   # whole ys: in order, top to bottom
        out.append(L(f'Cellar wall: {nice(x.cellar_walls)}, below the ground', (x.x0 + 0.5, cf + 2, 0), side='left'))
        lx, ly, lz = b.cellar_ladder[1]
        out.append(L(f'Ladder down, {len(b.cellar_ladder)} high (back right corner)',
                     (lx + 0.5, ly + 0.5, lz + 0.9), side='right'))
    if b.ladder:
        lx, ly, lz = b.ladder[len(b.ladder) // 2]
        out.append(L(f'Ladder up, {len(b.ladder)} high (' + ('at the back wall, by its left end)' if x.shape else 'inside the back left corner)'),
                     (lx + 0.5, ly + 0.5, lz + 0.9), side='left'))
    if pl is not None:
        out.append(L(f'Plinth: {nice(pl.block)}, {blocks(pl.height)} above the ground',
                     (x.x1 + 0.5, x.base - 0.5, 0), side='right'))
    c = b.chimney
    if c and c.fire and not c.inside and c.z == (x.z0 + x.z1) // 2:    # the cut goes through it
        fx, fy, fz = c.fire
        out.append(L(line(b, 'chimney', 'fire in the wall'), (fx + 0.5, fy + 0.5, fz), side='right'))
    return on_edges(out)


def side_patio_labels(b, view, top):
    """Labels for a patio along a side wall: its line at the deck's outer
    edge, its roof and a post."""
    x, p = b.box, b.patio
    (ox, oz), (wx, _) = p.posts[0], (x.x0 if p.side == 'left' else x.x1, 0)
    mz = (x.z0 + x.z1 + 1) / 2
    side = 'left' if p.side == 'left' else 'right'
    if not p.roofed:
        return [L(line(b, 'patio', 'at floor level'), ((ox + wx + 1) / 2, x.base, mz), side=side)]
    low, high = p.roof_y
    out = [L(line(b, 'patio', f'its roof at y = {low} to {high}, falling away from the wall'),
             ((ox + wx + 1) / 2, high + 0.5, mz if top else x.z0), side=side)]
    if not top:
        px, pz = p.posts[0]
        out.append(L(f'Post: {nice(p.fence)}, {low - x.base} high, at its outer corner',
                     (px + 0.5, x.base + (low - x.base) / 2, pz), side=side))
    return out


def side_patio_section_labels(b, zcut):
    """The cut across a side patio, seen from the front: the deck, its roof's
    rows falling away from the wall, a post."""
    x, p = b.box, b.patio
    low, high = p.roof_y
    cols = [c for c in (p.posts[0][0],)]
    wx = x.x0 if p.side == 'left' else x.x1
    side = 'left' if p.side == 'left' else 'right'
    step = 1 if p.side == 'left' else -1
    what = 'a block up for every one' if p.steep else 'and slabs'
    out = [L(line(b, 'patio', f'deck at y = {x.base - 1}, {p.depth} out'), (cols[0] + 0.5 + step, x.base - 0.5, zcut),
             side=side),
           L(f'Patio roof: {nice(p.roof_block or STAIRS_FOR.get(p.block, "oak_stairs"))} {what}, from y = {high} '
             f'at the wall to y = {low}', (wx - step + 0.5, high + 0.5, zcut), side=side)]
    return on_edges(out)


def side_labels(b):
    """Labels for the cut through the door, seen from the left: the patio's profile."""
    x, p, d = b.box, b.patio, b.door
    mx = (x.x0 + x.x1) // 2                           # the cut: the front door is in the middle
    sx, sy, sz = b.steps[-1] if b.steps else (mx, x.base, x.z0)
    out = []
    if p:
        out.append(L(line(b, 'patio', 'on the ground, y = -1' if p.ground else f'at y = {x.base - 1}, level with the floor'),
                     (mx, (-0.5 if p.ground else x.base - 0.5), p.z0 + 0.5), side='right'))
    if d and 'front' in d.at:                         # the floor shows behind it
        out.append(L(line(b, 'door', 'opens onto the patio' if p else door_fact(b)),
                     (mx, x.base + 1, x.z0 + 0.5), side='right'))
    if b.steps:
        out.append(L(('Step up from the patio' if p.ground else 'Step down from the patio') if p else 'Front step',
                     (sx, sy + 0.3, sz + 0.5), side='right'))
    if p and p.roofed:
        low, high = p.roof_y
        out.append(L(f'Patio roof: flat, y = {low} to {high}, level with the floor' if p.flat else
                     f'Patio roof: down from y = {high} at the wall to y = {low} at the post',
                     (mx, high + 0.5, x.z0 - 1), side='right'))
        out.append(L(f"{'Column' if p.post_block else 'Post'}: {low - x.base} high, under the roof's front edge",
                     (mx, x.base + 2, p.z0 + 0.5), side='right'))
    if x.cellar:
        out.append(L(line(b, 'cellar', f'floor at y = {x.cellar_floor}'),
                     (mx, x.cellar_floor + 1.5, (x.z0 + x.z1 + 1) / 2), side='right'))
    if x.jetty:                                       # the overhang, from underneath
        up = x.storey_base(1)
        out.append(L(line(b, 'jetty', f'its floor at y = {up - 1}, {x.jetty} out'),
                     (mx, up - 1, x.z0 - x.jetty + 0.5), side='right'))
        out.append(L(f'Upper front wall, over the jetty', (mx, up + 2.5, x.z0 - x.jetty), side='right'))
    r = b.roof
    if r and r.steep and r.ridge_along == 'x':        # its profile: the front slope, cut
        k = 2                                         # two rows in from the overhang
        out.append(L(line(b, 'roof', f'2 up for each 1 in, ridge at y = {r.ridge_y}'),
                     (mx, x.top + 2 * k + 0.5, x.storey_box(x.storeys - 1).z0 - 1 + k + 0.5), side='right'))
    if r and r.ridge_along == 'z':                    # cut along its ridge, a gable at each end
        out.append(L(line(b, 'roof', f'ridge at y = {r.ridge_y}'),
                     (mx, r.ridge_y + 0.25, x.z1 - 0.5), side='right'))
    if b.balcony:
        bx, by, bz = b.balcony.door
        out.append(L(line(b, 'balcony', f'floor at y = {by - 1}, level with the upper floor'),
                     (bx, by - 0.5, b.balcony.z0 + 1.5), side='right'))
        out.append(L('Door onto the balcony', (bx, by + 1, bz + 0.5), side='right'))
        if b.balcony.posts:
            low = x.base if p else 0
            out.append(L(f'Post: {by - 1 - low} high, from the {"deck" if p else "ground"} '
                         'to the balcony floor', (mx, low + 3, b.balcony.z0 + 0.5), side='right'))
    return on_edges(out)


def inside_labels(b):
    """Labels for the ground storey with its front wall and the floor above
    cut away: the stairs."""
    x, st = b.box, b.stairs
    if st.winding:                                    # the tower cut in half: the back half's way up
        zmid = (x.z0 + x.z1) // 2
        seen = [c for c in st.cells if c[2] > zmid and c[0] <= (x.x0 + x.x1) // 2 and c[1] >= x.base]
        sx, sy, sz = next(c for c in seen if b.world.get(*c).name.endswith('_stairs'))
        lx, ly, lz = next(c for c in seen if not b.world.get(*c).name.endswith('_stairs'))
        tx, ty, tz = max(seen, key=lambda c: c[1])
        return [L(line(b, 'stairs', f'{len(st.cells)} blocks, {st.way}'), (sx + 0.5, sy + 1, sz + 0.5), side='left'),
                L(f'Landing: {nice(b.world.get(lx, ly, lz).name)} where the way turns, y = {ly}',
                  (lx + 0.5, ly + 1, lz + 0.5), side='right'),
                L(f'Top stair in view at y = {ty}', (tx + 0.5, ty + 1, tz + 0.5), side='right')]
    bx, by, bz = st.cells[0]
    tx, ty, tz = st.cells[-1]
    out = [L(line(b, 'stairs', f'{len(st.cells)} up, {st.way}'), (bx + 0.5, by + 1, bz + 0.5), side='left'),
           L(f'Top stair at y = {ty}: the next step is the floor above', (tx + 0.5, ty + 1, tz + 0.5),
             side='right')]
    if st.turning:                                    # the landing: the one full block in the flight
        lx, ly, lz = next(c for c in st.cells if not b.world.get(*c).name.endswith('_stairs'))
        out.append(L(f'Landing: {nice(b.world.get(lx, ly, lz).name)} in the corner, y = {ly}',
                     (lx + 0.5, ly + 1, lz + 0.5), side='right'))
    return out


def hearth_labels(b):
    """Labels for the ground storey seen from inside, looking at the hearth."""
    x, c = b.box, b.chimney
    fx, fy, fz = c.fire
    face = (fx + (c.x < fx), fy + 0.5, fz + 0.5) if c.wall in ('left', 'right') else (fx + 0.5, fy + 0.5, fz)
    out = [L(line(b, 'chimney'), face, side='left'),
           L(f'Hearth: {nice(b.world.get(*c.fire).name)} in the wall, y = {fy}', face, side='right'),
           L(f'Lintel over the fire: {nice(b.world.get(fx, fy + 1, fz).name)}' if (fx, fy + 1, fz) in b.trim
             else 'Wall over the fire', (face[0], fy + 1.5, face[2]), side='right')]
    if b.windows:
        side = [p for p in b.windows.cells if p[1] == x.base + 1 and (p[0] == fx if c.wall in ('left', 'right')
                                                                       else p[2] == fz)]
        out.append(L(line(b, 'windows', 'none beside the hearth' if not side else 'clear of the hearth'),
                     (face[0], x.base + 1.5, x.z1 - 0.5 if c.wall in ('left', 'right') else face[2]), side='left'))
    return out


def chimney_labels(b):
    """Labels for the cut through an inside chimney, seen from the front."""
    x, c = b.box, b.chimney
    out = [L(line(b, 'chimney', f'top at y = {c.top}'), (c.x + 0.5, c.top + 0.5, c.z), side='right')]
    if b.roof:
        out.append(L(f'Up through the roof, to 2 above the ridge (y = {b.roof.ridge_y})',
                     (c.x + 0.5, b.roof.ridge_y + 0.5, c.z), side='right'))
    for i in range(1, x.storeys):
        y = x.storey_base(i) - 1
        out.append(L(f'Through the floor between storeys, y = {y}', (c.x + 0.5, y + 0.5, c.z), side='right'))
    if c.fire:
        fx, fy, fz = c.fire
        out.append(L(f'Hearth: {nice(b.world.get(*c.fire).name)} in its foot, y = {fy}, open above',
                     (fx + 0.5, fy + 0.5, fz), side='right'))
    return on_edges(out)


def arch_labels(b):
    """Labels for the front wall on its own, close up: the arches."""
    x, out = b.box, []
    door = b.door and b.door.arched and b.door.at.get('front')
    if door:
        dx, dy, dz = door
        out.append(L(line(b, 'door'), (dx + 1, dy + 1, dz), side='left'))
        out.append(L(f'Arch over the doors: {nice(b.door.arch)} (y = {dy + 2})',
                     (dx + 1, dy + 2.25, dz), side='left'))
    fronts = sorted(c for c in b.windows.cells if c[2] == x.z0) if b.windows and b.windows.arched else []
    if fronts:
        wx, wy, wz = fronts[-1]
        top = wy + b.windows.of(wy > x.base + 1, 'tall') - 1
        out.append(L(line(b, 'windows'), (wx + 0.5, wy + 0.5, wz), side='right'))
        out.append(L(f'Arch: {nice(b.windows.arch)}, the top row (y = {top})',
                     (wx, top + 0.25, wz), side='right'))
    if b.trim:
        tx, ty, tz = max((p for p in b.trim if p[2] == x.z0), key=lambda p: p[1])
        out.append(L(line(b, 'trim', 'over each arch'), (tx + 0.5, ty + 0.5, tz), side='right'))
    return out


def upper_labels(b):
    """Labels for the plan of the floor between storeys: the opening over the stairs."""
    x, st = b.box, b.stairs
    up = x.storey_base(1) - 1
    if st.winding:                                    # the floor cut open along the way
        from blockrender.mason.plan import inside as room
        holes = sorted(c for c in room(x) if b.world.get(c[0], up, c[1]) is None or
                       b.world.get(c[0], up, c[1]).name != x.upper_floor)
        fx, fz = next(c for c in sorted(room(x), key=lambda c: (c[1], c[0])) if c not in holes)
        hx, hz = holes[len(holes) // 2]
        return [L(f'Floor between storeys: {nice(x.upper_floor)} at y = {up}', (fx + 0.5, up + 1, fz + 0.5), side='left'),
                L(f'Open over the way, a storey high ({len(holes)} blocks)', (hx + 0.5, up + 1, hz + 0.5), side='right')]
    hx, hy, hz = st.cells[-1]
    lx, ly, lz = st.cells[0]
    ex, ez = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}[b.world.get(hx, hy, hz).props['facing']]
    return [L(f'Floor between storeys: {nice(x.upper_floor)} at y = {up}',
              (x.x0 + 1.5, up + 1, x.z0 + 1), side='left'),        # on a block edge, clear of the ruler
            L(f'Open over every stair but the lowest ({len(st.cells) - 1} blocks)',
              (hx - 0.5, up + 1, hz + 0.5), side='right'),
            L('Over the lowest stair: floor', (lx + 0.5, up + 1, lz), side='left'),
            L('Step off the top stair here', (hx + 0.5 + ex, up + 1, hz + 0.5 + ez), side='right')]


# Computed labels (not a file line) and the line each belongs to, by the
# words they start with: a label shows only when its line is new in the step.
COMPUTED = (('Front window at', 'windows'), ('Set-back bands:', 'walls'), ('Between the columns', 'windows'), ('Slit at row', 'windows'), ('Open slits ', 'windows'), ('Slits ', 'windows'),
            ('Window at row', 'windows'), ('2 up:', 'windows'), ('3 up:', 'windows'), ('Lantern post every', 'walk'), ('Block post every', 'walk'), ('Finger pier', 'dock'), ('Slip: ', 'dock'), ('Piles: ', 'dock'), ('Rail on the water', 'dock'),
            ('Falling 1 a block', 'paths'), ('A level leg', 'paths'), ('The face: ', 'paths'), ('In a tunnel', 'paths'),
            ('Path between the plots', 'plots'), ('Gate of each pen', 'pens'), ('Lantern post:', 'paths'), ('Half step:', 'paths'), ('Climbing 1 a block', 'paths'), ('Under the landing', 'stairs'), ('Front step', 'raised'), ('Step down from the patio', 'patio'), ('Step up from the patio', 'patio'), ('Left step', 'door'),
            ('Right step', 'door'), ('Back step', 'door'), ('Back windows', 'windows'),
            ('Wing front door', 'door'), ('Patio roof', 'patio'), ('Column', 'patio'), ('Railing', 'patio'), ('Beam', 'walls'),
            ('Foot of the walls', 'walls'), ('Door onto the balcony', 'balcony'), ('Parapet', 'roof'),
            ('Back wall, filled', 'roof'), ('Ground', 'site'), ('Floor:', 'box'), ('Wall, cut', 'box'),
            ('Wall upstairs', 'walls'), ('Wall post', 'walls'), ('Below the ground', 'sunk'), ('Floor between', 'storeys'), ('Floor under the roof', 'floor'), ('Corbel course', 'walls'),
            ('Cellar wall', 'cellar'), ('Ladder down', 'cellar'), ('Ladder up', 'storeys'),
            ('Plinth', 'raised'), ('Top stair', 'stairs'), ('Open over', 'stairs'),
            ('Over the lowest', 'stairs'), ('Top stair in view', 'stairs'), ('Step off', 'stairs'), ('Landing', 'stairs'), ('Hearth', 'chimney'),
            ('Lintel over the fire', 'chimney'), ('Up through the roof', 'chimney'), ('Through the floor', 'chimney'), ('Wall over the fire', 'chimney'),
            ('Upper front wall', 'jetty'), ('Upstairs:', 'windows'), ('Wing roof', 'wing'),
            ('Shed on the wing', 'roof'), ('Tower roof', 'tower'), ('Knee wall', 'box'),
            ('Arch over the doors', 'door'), ('Arch:', 'windows'), ('Ledge under it', 'door'),
            ('Doorway into the tower', 'tower'), ('Lane:', 'yard'), ('Fence:', 'yard'), ('Wall:', 'yard'),
            ('Gate:', 'yard'), ('Corbels:', 'roof'), ("Yard's edge", 'yard'), ('Drum:', 'roof'),
            ('Frontispiece', 'frontispiece'))


def label_word(b, lb):
    """The file line a label belongs to: the one it quotes, or for a computed
    label, the line that made it ('Post' belongs to the balcony or patio)."""
    said = {written: word for word, written in b.words.items()}
    said.update({o.words[word]: f'{title} {word}' for title, o in b.others.items() for word in o.words})
    head = lb.text.split(':')[0].removesuffix(' (theme)')
    if head in said:
        return said[head]
    if head in b.themed:                              # a line the theme gave
        return head
    if lb.text.startswith('Post'):
        return 'balcony' if b.balcony and b.balcony.posts else 'patio'
    if b.openings and lb.text.startswith(('Kept at its ends', 'Lintel: ')):   # the wall an `open to:` took out
        me = b.openings[0][0]
        return 'open to' if me == 'house' else f'{me} open to'
    return next((word for start, word in COMPUTED if lb.text.startswith(start)), '')


def parent_of(path):
    """The step a file builds on, from its first note ('the step 31 house'), or None."""
    with open(path) as f:
        m = re.search(r'the step (\d+)(b?) (?:house|wall|cliff)', f.read())
    if not m:
        return None
    found = sorted(p for p in glob.glob(os.path.join(HERE, f'step{int(m[1]):02d}{m[2]}_*.mason*')) if p.endswith(ENDINGS))
    return found[0] if found else None


def new_lines(path, b):
    """The lines a step adds or changes against the step it builds on (all of
    them for the first step)."""
    parent = parent_of(path)
    mine = {f'{t} {word}': said for t, o in b.others.items() for word, said in o.said.items()}
    if parent is None:
        return set(b.said) | set(b.themed) | set(mine)
    a = compile_file(parent)
    was = a.said | {f'{t} {word}': said for t, o in a.others.items() for word, said in o.said.items()}
    return {word for word, said in (b.said | mine).items() if was.get(word) != said}


def only_new(b, labs, new, own=False):
    """The labels for the site, the box and the step's new lines. A view drawn
    for an older feature (`own`: a hearth, a cut through the door) keeps its
    labels when the step adds nothing to it."""
    boxes = {'site', 'ground', 'box', 'wall run'} | {f'{title} box' for title in b.others}
    kept = [lb for lb in labs if label_word(b, lb) in new | boxes]
    if own and not any(label_word(b, lb) in new for lb in kept):
        kept = labs
    return [part for lb in kept for part in split_long(lb)]


def split_long(lb, longest=56):
    """A long label 'roof: ...  (ridge at y = 17)' as two, one under the
    other at the same point: the line, then what Mason worked out. A narrow
    label column keeps the picture big and the text readable on a phone."""
    said, gap, fact = lb.text.partition('  (')
    if len(lb.text) <= longest:
        return [lb]
    out = []
    while len(said) > longest + 10 and ', ' in said[:longest]:   # a long line: broken at its commas
        cut = said[:longest].rindex(', ') + 1
        out.append(L(said[:cut], lb.at, side=lb.side))
        said = said[cut + 1:]
    out.append(L(said, lb.at, side=lb.side))
    return out + ([L(fact[:1].upper() + fact[1:-1], lb.at, side=lb.side)] if gap else [])


def canvas(labs):
    """The image's long side: wider when both label columns are long, so
    the house keeps its size between them."""
    widest = [max([len(lb.text) for lb in labs if lb.side == side] or [0]) for side in ('left', 'right')]
    return max(1800, 18 * sum(widest))


ENDINGS = ('.mason', '.mason.yaml', '.mason.yml')   # a step in Mason lines, or in its YAML form


def stem(path):
    """'step113_yaml.mason.yaml' -> 'step113_yaml'."""
    name = os.path.basename(path)
    return name[:-len(next(e for e in sorted(ENDINGS, key=len, reverse=True) if name.endswith(e)))]


def step_file(name):
    """A step's file: its .mason file, or its YAML form when it has no
    .mason (a .mason.yaml beside a .mason file is its twin, not a step)."""
    return next((p for p in (os.path.join(HERE, name + e) for e in ENDINGS) if os.path.exists(p)),
                os.path.join(HERE, name + '.mason'))


def render_step(path):
    b = compile_file(path)
    step = stem(path)
    num, _, what = step.partition('_')                # 'step11b_shed' -> 'Mason step 11b: shed'
    kind = num.rstrip('0123456789b')                  # 'step' or 'theme'
    title = f'Mason {kind} {num[len(kind):].lstrip("0")}: {what.replace("_", " ")}'
    w = b.world
    new = new_lines(path, b)
    lab = {view: only_new(b, labels(b, view), new) for view in ('iso', 'front', 'top')}
    if kind == 'theme':                               # only the lines the theme gave a block to
        lab = {view: [lb for lb in labs if lb.text.startswith(('theme:', 'The file', 'swap:')) or label_word(b, lb) in
                      set(b.themed) | {'box'} and lb.text.split(':')[0].removesuffix(' (theme)') in
                      set(b.words.values()) | set(b.themed)] for view, labs in lab.items()}
    side = 'front-' + iso_side(b)                    # the wing or side door in view
    render(w, iso(side), f'out/mason_{step}_iso.png', style=Style(ao=0.3), title=title,
           labels=lab['iso'], min_long_side=canvas(lab['iso']))
    render(w, ortho('front'), f'out/mason_{step}_front.png', ruler=True, grid=True,
           title=f'{title}: front elevation', labels=lab['front'], min_long_side=canvas(lab['front']))
    if kind == 'theme':                               # a theme is about the look: two views say it
        render_pair(path, b, step, title)
        return
    render(w, ortho('top'), f'out/mason_{step}_top.png', ruler=True, grid=True,
           title=f'{title}: plan from above', labels=lab['top'], min_long_side=canvas(lab['top']),
           guides=chunk_guides(b.site))
    if b.paths and b.paths.cuts:                      # a path cut into the ground: close up, and cut along it
        render_cut(b, w, step, title)
    if b.arches and b.arches.smooth:                  # the first opening close up: its slabs and stairs
        x0, x1 = b.arches.spans[0]
        labs = on_edges(smooth_arch_labels(b))
        render(w, ortho('front'), f'out/mason_{step}_arch.png', ruler=True, grid=True,
               clip={'x': (x0 - 3, x1 + 3), 'z': (b.box.z0, b.box.z1)},
               title=f'{title}: the first opening close up, from the front', labels=labs, min_long_side=canvas(labs))
    if b.dock:                                        # cut along the walkway's outer row: the piles
        d = b.dock
        zo = b.site.ground.back - d.wide
        labs = on_edges(only_new(b, dock_labels(b, 'dock'), new, own=True))
        render(w, ortho('front'), f'out/mason_{step}_dock.png', ruler=True, grid=True, clip={'z': (zo, zo), 'x': (d.x - 2, d.x + d.long + 1)},
               title=f'{title}: cut along the walkway\'s outer row, seen from the front', labels=labs,
               min_long_side=canvas(labs))
    if b.box.base != 0 or b.box.storeys > 1 or b.box.cellar:   # cut through the middle
        zmid = (b.box.z0 + b.box.z1) // 2
        render(w, ortho('front'), f'out/mason_{step}_section.png', ruler=True, grid=True,
               clip={'z': (zmid, None)}, title=f'{title}: cut through the middle, seen from the front',
               labels=only_new(b, section_labels(b) + shared_door_labels(b), new, own=True))
    if b.stairs and b.stairs.winding:                 # cut in half from top to bottom: the way round
        zmid = (b.box.z0 + b.box.z1) // 2
        inside = only_new(b, inside_labels(b), new, own=True)
        render(w, iso('front-right'), f'out/mason_{step}_inside.png', style=Style(ao=0.3),
               clip={'z': (zmid + 1, None), 'x': (None, (b.box.x0 + b.box.x1) // 2), 'y': (None, b.box.top)},
               title=f'{title}: the back left quarter, the rest and the roof cut away', labels=inside, min_long_side=canvas(inside))
        render(w, ortho('top'), f'out/mason_{step}_upper.png', ruler=True, grid=True,
               clip={'y': (b.box.storey_base(1) - 1, b.box.storey_base(1) - 1)},
               title=f'{title}: plan of the floor between storeys, cut out on its own', labels=only_new(b, upper_labels(b), new, own=True))
    elif b.stairs and b.stairs.outside:               # cut along the left flight, seen from the left
        sx = min(c[0] for c in b.stairs.cells)
        cut = only_new(b, outside_stairs_labels(b, 'stairs'), new, own=True)
        render(w, ortho('right'), f'out/mason_{step}_stairs.png', ruler=True, grid=True, clip={'x': (None, sx)},
               title=f'{title}: cut along the left outside stairs, seen from the right', labels=cut,
               min_long_side=canvas(cut))
    elif b.stairs:                                    # the front wall and upper storey cut away
        render(w, iso('front-left'), f'out/mason_{step}_inside.png', style=Style(ao=0.3),
               clip={'y': (None, b.box.storey_base(1) - 2), 'z': (b.box.z0 + 1, None),
                     'x': (b.box.x0 + 1, None)},
               title=f'{title}: inside the ground storey, front and left walls and floor above cut away',
               labels=only_new(b, inside_labels(b), new, own=True))
        render(w, ortho('top'), f'out/mason_{step}_upper.png', ruler=True, grid=True,
               clip={'y': (b.box.storey_base(1) - 1, b.box.storey_base(1) - 1)},
               title=f'{title}: plan of the floor between storeys, cut out on its own', labels=only_new(b, upper_labels(b), new, own=True))
    c = b.chimney
    if c and c.fire and not c.inside:                 # the hearth, from inside: the walls in front cut away
        x = b.box
        clip = {'y': (x.base - 1, x.storey_base(1) - 2), 'z': (x.z0 + 1, x.z1 + 1),   # the room, and the
                'x': (x.x0 - 1, x.x1 + 1)}                                           # chimney behind it
        if c.wall in ('left', 'right'):
            clip['x'] = (x.x0 - 1, x.x0 + 2) if c.wall == 'left' else (x.x1 - 2, x.x1 + 1)   # a slice by the wall
        render(w, iso('front-right' if c.wall == 'left' else 'front-left'), f'out/mason_{step}_hearth.png',
               style=Style(ao=0.3), clip=clip, labels=only_new(b, hearth_labels(b), new, own=True),
               title=f'{title}: the hearth from inside, a slice by its wall')
    if c and c.inside:                                # cut through the stack, seen from the front
        render(w, ortho('front'), f'out/mason_{step}_chimney.png', ruler=True, grid=True,
               clip={'z': (c.z, None)}, title=f'{title}: cut through the chimney, seen from the front',
               labels=only_new(b, chimney_labels(b), new, own=True))
    if (b.windows and b.windows.arched) or (b.door and b.door.arched):   # the front wall, close up (its
        x = b.box                                     # recessed panels' face too)
        arch = on_edges(only_new(b, arch_labels(b), new, own=True))
        render(w, ortho('front'), f'out/mason_{step}_arch.png', ruler=True, grid=True,
               clip={'z': (x.z0, x.z0 + (x.panels or 0)), 'y': (x.base, x.top + 1), 'x': (x.x0, x.x1)},
               title=f'{title}: the front wall on its own', labels=arch, min_long_side=canvas(arch))
    if b.patio and b.patio.side != 'front':           # cut across the side patio, from the front
        zcut = (b.box.z0 + b.box.z1) // 2
        render(w, ortho('front'), f'out/mason_{step}_side.png', ruler=True, grid=True, clip={'z': (zcut, None)},
               title=f'{title}: cut across the patio, seen from the front',
               labels=only_new(b, side_patio_section_labels(b, zcut), new, own=True))
    elif b.patio or b.balcony or b.box.jetty:         # cut through the door, from the left
        render(w, ortho('left'), f'out/mason_{step}_side.png', ruler=True, grid=True,
               clip={'x': ((b.box.x0 + b.box.x1) // 2, None)},
               title=f'{title}: cut through the door, seen from the left', labels=only_new(b, side_labels(b), new, own=True))
    for place in ('left', 'right'):                   # a side door: the elevation from its side
        if b.door and place in b.door.at:
            render(w, ortho(place), f'out/mason_{step}_{place}.png', ruler=True, grid=True,
                   clip={'z': (b.box.z0 - 3, b.box.z1 + 3)}, title=f'{title}: {place} elevation', labels=only_new(b, door_side_labels(b, place), new, own=True))
    for place in b.door.up if b.door else ():        # a door upstairs: the elevation of its wall
        if place != 'front' and place not in b.door.at:
            up = on_edges(only_new(b, upper_door_labels(b, place), new, own=True))
            render(w, ortho(place), f'out/mason_{step}_{place}.png', ruler=True, grid=True,
                   title=f'{title}: {place} elevation', labels=up, min_long_side=canvas(up))
    if b.tower and b.tower.outside:                   # the ground storey cut, from above: the doorway
        plan = only_new(b, tower_plan_labels(b), new, own=True)   # (the ground storey, cut)
        render(w, ortho('top'), f'out/mason_{step}_plan.png', ruler=True, grid=True,
               clip={'y': (b.box.base, b.box.base + 1)}, labels=plan, min_long_side=canvas(plan),
               title=f'{title}: plan of the ground storey\'s walls, cut through the doors')
    if b.openings and not (b.tower and b.tower.outside):   # the ground storey cut, from above: the opening
        plan = only_new(b, opening_plan_labels(b), new, own=True)
        render(w, ortho('top'), f'out/mason_{step}_plan.png', ruler=True, grid=True,
               clip={'y': (None, b.box.base + 1)}, labels=plan, min_long_side=canvas(plan),
               title=f'{title}: plan of the ground storey\'s walls, cut through the opening')
        x = b.box                                     # and from the front, the house's front cut away
        cut = only_new(b, opening_cut_labels(b), new, own=True)
        render(w, iso('front-left'), f'out/mason_{step}_opening.png', style=Style(ao=0.3),
               clip={'z': (min(z for _, _, wall, _ in b.openings for _, z in wall), None)}, labels=cut,
               min_long_side=canvas(cut), title=f'{title}: the opening, the house in front of it cut away')
    f = b.frontispiece
    if f and f.cells:                                 # the frontispiece close up, and cut through its passage
        (x0, x1), (zf, zb), y0 = f.cells['x'], f.cells['z'], b.box.base
        top = y0 + max(f.tall, f.tower_tall) + 2
        near = on_edges(only_new(b, frontispiece_labels(b, 'front'), new, own=True))
        render(w, ortho('front'), f'out/mason_{step}_frontispiece.png', ruler=True, grid=True,
               clip={'x': (x0 - 2, x1 + 2), 'y': (y0 - 1, top), 'z': (zf, zb)},
               title=f'{title}: the frontispiece on its own, from the front', labels=near, min_long_side=canvas(near))
        if f.passage:
            xs = sorted({x for x, _ in f.cells['passage']})
            xm = xs[len(xs) // 2]
            zs = [z for _, z in f.cells['passage']]
            cut = [L(f'Passage: z = {zf} to {max(zs)}, through the frontispiece and the front wall',
                     (xm + 0.5, y0 + f.passage[1] - 0.5, (zf + max(zs) + 1) / 2), side='right')]
            if f.portcullis:
                cut.append(L(f'Portcullis {f.portcullis}, a block in (z = {zf + 1})',
                             (xm + 0.5, y0 + 0.5, zf + 1.5), side='left'))
            if f.doors_in:
                cut.append(L(f'Doors {f.doors_in} in (z = {zf + f.doors_in})',
                             (xm + 0.5, y0 + 1, zf + f.doors_in + 0.5), side='right'))
            render(w, ortho('left'), f'out/mason_{step}_passage.png', ruler=True, grid=True,
                   clip={'x': (xm, None), 'y': (y0 - 1, top), 'z': (zf - 2, max(zs) + 3)},
                   title=f'{title}: cut through the passage, seen from the left', labels=cut, min_long_side=canvas(cut))
    if b.box.wall_thick > 1:                          # the ground storey's walls cut, from above: their thickness
        x, t = b.box, b.box.wall_thick
        cut = [L(f'Walls {t} thick, the door and windows through them', (x.x0 + t / 2, x.base + 2, x.z0 + t / 2 + 2),
                 side='left'),
               L(f'Room inside: {x.width - 2 * t} x {x.depth - 2 * t}', (x.x0 + x.width / 2, x.base + 1, x.z0 + x.depth / 2),
                 side='right')]
        render(w, ortho('top'), f'out/mason_{step}_walls.png', ruler=True, grid=True,
               clip={'y': (x.base + 1, x.base + 1)}, labels=cut, min_long_side=canvas(cut),
               title=f'{title}: plan of the ground storey\'s walls, cut through the windows')
    shed = b.roof is not None and b.roof.style == 'shed'
    back_door = b.door is not None and ('back' in b.door.at or 'back' in b.door.up)
    behind = any(o.box.z0 >= b.box.z1 for o in placed(b))   # a building stood behind the house
    if (b.chimney and b.chimney.back) or shed or b.wing or back_door or b.box.weathered or behind:   # look from behind
        c = b.chimney                                 # a chimney in a side wall's middle: the other side
        right = b.wing.right if b.wing else not c or (c.wall != 'right' if c.wall else c.right)
        rear = only_new(b, rear_labels(b), new, own=True)
        render(w, iso('back-right' if right else 'back-left'), f'out/mason_{step}_rear.png',
               style=Style(ao=0.3), title=f'{title}: from behind', labels=rear,
               min_long_side=canvas(rear))


def cut_reach(b):
    """The x and z the cut paths span, and a few blocks round them."""
    cells = b.paths.cuts + b.paths.rails
    xs, zs = [x for x, _ in cells], [z for _, z in cells]
    return (min(xs) - 3, max(xs) + 3), (min(zs) - 4, max(zs) + 3)


def cut_labels(b, view):
    """A path cut into the ground: a stair, a landing, the parapet on the
    face, the tunnel and its mouth, each at its block."""
    pa, hs, out = b.paths, b.paths.heights, []
    cut = set(pa.cuts)
    stair = next((c for c in pa.cuts if pa.steps.get(c) == 'stair'), None)
    landing = next((c for c in pa.cuts if c not in pa.steps and hs[c] > min(hs[k] for k in cut)), None)
    low = min(cut, key=lambda c: (hs[c], -c[0]))
    face = view == 'cut'
    if stair:
        out.append(L(f'Falling 1 a block: stairs, cut in, y = {hs[stair] - 1}',
                     (stair[0] + 0.5, hs[stair] - 0.5, stair[1] + (0.5 if face else 0)), side='left'))
    if landing:
        out.append(L(f'A level leg: a landing, top y = {hs[landing]}',
                     (landing[0] + 0.5, hs[landing], landing[1] + (0.5 if face else 0)), side='left'))
    rail = next((r for r in pa.rails if (r[0], r[1] + 1) in cut and hs[(r[0], r[1] + 1)] > hs[low]), None)
    if rail and face:
        h = hs[(rail[0], rail[1] + 1)]
        out.append(L('The face: a parapet a block high',
                     (rail[0] + 0.5, h + 0.8, rail[1]), side='right'))
    if any(r.tunnels for r in pa.routes):
        out.append(L(f'In a tunnel: 3 rows clear, floor y = {hs[low] - 1}',
                     (low[0] + 0.5, hs[low] + 1.5, low[1] + (0 if face else 0.5)), side='right'))
    return out


def render_cut(b, w, step, title):
    """A path cut into the ground: an iso close up of the cut, and a
    front elevation cut through the path's rows."""
    xr, zr = cut_reach(b)
    labs = cut_labels(b, 'cut')
    render(w, iso('front-left'), f'out/mason_{step}_cut.png', style=Style(ao=0.3), clip={'x': xr, 'z': zr},
           title=f'{title}: the cut, close up', labels=labs, min_long_side=canvas(labs))
    z0 = min(z for _, z in b.paths.cuts)
    labs = on_edges(cut_labels(b, 'section'))
    render(w, ortho('front'), f'out/mason_{step}_section.png', ruler=True, grid=True,
           clip={'x': xr, 'z': (z0, zr[1])}, title=f'{title}: cut along the path, seen from the front',
           labels=labs, min_long_side=canvas(labs))


def render_pair(path, b, step, title):
    """For a theme file built on another ('the theme 2 house') in another
    theme, turning the theme's marks off ('not weathered') or swapping its
    blocks ('swap:'), both houses on their sites side by side, the other
    on the left."""
    with open(path) as f:
        m = re.search(r'the theme (\d+) house', f.read())
    found = m and glob.glob(os.path.join(HERE, f'theme{int(m[1]):02d}_*.mason'))
    a = found and compile_file(found[0])
    nots = [word for word, said in b.said.items() if re.search(r'\bnot\b', said)]
    if not a or a.theme == b.theme and not nots and 'swap' not in b.said:   # two themes, the theme's marks
        return                                        # turned off, or a swap
    w, dx = World(), b.site.width + PAIR_GAP
    for (x, y, z), blk in a.world.items():
        w.put(x, y, z, blk.name, **blk.props)
    for (x, y, z), blk in b.world.items():
        w.put(x + dx, y, z, blk.name, **blk.props)
    if a.theme == b.theme and 'swap' in b.said:       # the theme's blocks on the left, swapped on the right
        x = b.box
        labs = [L(f'theme: {a.theme}  ({os.path.basename(found[0])})', (x.x0 + 0.5, a.roof.ridge_y + 1, x.z0 + 2.5),
                  side='left'),
                L(f"{b.words['swap']}: {b.said['swap']}", (x.x1 + dx + 1, x.base + 2.5, (x.z0 + x.z1 + 1) / 2),
                  side='right')]
        say = f"{os.path.basename(found[0])} (left) and the same house with its blocks swapped (right)"
    elif a.theme != b.theme:
        labs = [L(f'theme: {h.theme}  ({os.path.basename(p)})', (h.box.x0 + off + 0.5, h.roof.ridge_y + 1, h.box.z0 + 2.5),
                  side=side) for h, p, off, side in ((a, found[0], 0, 'left'), (b, path, dx, 'right'))]
        say = 'the same lines in two themes'
    else:                                             # the marks: the theme's on the left, turned off on the right
        x = b.box
        at = {'walls': (x.x0 + 0.5, x.base + 2.5, x.z0), 'roof': (x.x0 + 1.5, b.roof.ridge_y - 1.5, x.z0)}
        labs = [L(f'{word} (theme): {a.themed[word]}', at[word], side='left')
                for word in nots if word in a.themed and word in at]
        labs += [L(f'{word}: {b.said[word]}', (at[word][0] + dx, *at[word][1:]), side='right')
                 for word in nots if word in at]
        say = f"{os.path.basename(found[0])} (left) and the theme's marks turned off (right)"
    render(w, iso('front-left'), f'out/mason_{step}_pair.png', style=Style(ao=0.3), labels=labs,
           title=f'{title}: {say}', min_long_side=canvas(labs))


if __name__ == '__main__':
    # Step names given on the command line (python -m blockrender.tools.run_scene
    # passes them after the scene path); none means every step.
    names = [a for a in sys.argv[1:] if not a.endswith('.py')] or sorted({stem(p) for p in glob.glob(os.path.join(HERE, '*.mason*'))
                                                                          if p.endswith(ENDINGS)})
    for name in names:
        render_step(step_file(name))
