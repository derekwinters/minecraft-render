"""Which pictures a compiled Mason building gets, and drawing one.

`plan(b, s)` lists the views of the Build `b` with the Settings `s`
(load.py), in a fixed order, each with its camera, cut, title and labels
(labels.py), all worked out from what the building contains:

standard (the default set):
    iso      the isometric view from the front corner on the side with
             the wing, the side door or another building
    rear     the isometric view from behind, when there is something to
             see there: a back door, a chimney at the back (the house's
             or another building's), a shed roof, a wing, or a building
             behind the house
    front    the front elevation with rulers
    section  the cut across the box, seen from the front (through a
             hearth in a side wall, else through the middle), for a box
             with more than one storey, a cellar, or a floor raised or sunk
    rooms    each furnished building's ground storey (furniture.py) cut
             out on its own, front and left walls and ceiling cut away
             (rooms, rooms_<building>); rooms_upstairs (and
             rooms_storey3 ...) the same for a furnished storey above;
             rooms_plan the furnished ground storeys cut at floor +2
    compare  the building beside another one built in Python, when its
             sidecar names one (`compare`)
    pair     a theme example beside the file it builds on (focus 'theme')

all (adds the close-ups the Mason ladder shows each feature in):
    top, inside, upper, hearth, chimney, arch, side, left, right, back,
    plan, opening; and rear for weathered walls too; and

    plans    plan_ground (the whole site), plan_storey2, ... (each storey
             above), plan_roof (a flat roof's deck), plan_cellar: each
             storey cut from above (`plans` asks for them all)
    cutaway  the site cut across the house's middle, its front half
             taken away, in 3D
    cuts     each [cuts.<name>] of the sidecar: a camera and a clip of its
             own

A sidecar's `files` names a view's picture (`files = {rear =
'house_iso_rear'}`), so an output keeps a name it had before.

`draw(b, view, path)` renders one view. Nothing here depends on the
time, the process or the order of a set or dict: the same building and
settings give the same views and, through the renderer, the same bytes.
"""
import importlib.util
import math
import os
import re
from dataclasses import dataclass, field, replace

from ..render import L, Style, iso, mirrored, ortho, point_hidden, render
from ..world import World
from . import labels as T
from .swap import table as swap_table
from .tidy import HIDDEN_SKIP, arrange
from .load import load
from .reading import MasonError

CHUNK_LINE = (70, 90, 150)       # colour of the dashed chunk-edge guides
PAIR_GAP = 4                     # blocks between two sites side by side (a proposal)
_HOOKS = {}                      # {path: module} of each comparison's Python file, loaded once


@dataclass
class View:
    """One picture: `name` is the file's suffix (out/<name>_<view>.png)."""
    name: str
    camera: tuple                # ('iso', 'front-left') or ('ortho', 'front')
    title: str
    labels: list = field(default_factory=list)
    options: dict = field(default_factory=dict)   # clip, guides, scale: passed to render
    make: object = None          # for a view of another world: a function -> (World, labels)
    standard: bool = True        # in the default set
    by_name: bool = False        # drawn only when asked for by name (or 'plans'), not with 'all'


def chunk_guides(site):
    """Dashed lines on every chunk edge, the site's outline included, on
    the ground: on a cliff, each part at its level (the line back from the
    front broken at the cliff's face)."""
    from .site import CHUNK
    from .ground import level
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


def section_z(b):
    """Where the section cuts: through a hearth in a side wall, else the box's middle."""
    c, x = b.chimney, b.box
    if c and c.fire and not c.inside and c.wall in ('left', 'right'):
        return c.fire[2]
    return (x.z0 + x.z1) // 2


def cut_strays(b, z):
    """The blocks a section cut at z would show floating: the eaves of a
    tower's roof or spire hanging back past the cut while the tower itself
    stands wholly in front of it (a tower outside at the front corner)."""
    t = b.tower
    tbs = [tb for tb in ((t.boxes or [t.box]) if t else []) if tb is not None and tb.z1 < z]
    return {p for tb in tbs for p, _ in b.world.items()
            if tb.x0 - 3 <= p[0] <= tb.x1 + 3 and p[1] > tb.top and z <= p[2] <= tb.z1 + 3}


def without(world, cells):
    """A copy of `world` without the blocks at `cells`."""
    out = World()
    out.blocks = {p: blk for p, blk in world.items() if p not in cells}
    return out


def wants_rear(b, every=False):
    """Whether the view from behind shows something the front does not."""
    shed = b.roof is not None and b.roof.style == 'shed'
    back_door = b.door is not None and ('back' in b.door.at or 'back' in b.door.up)
    behind = any(o.box.z0 >= b.box.z1 for o in T.placed(b))
    back_door = back_door or any(o.door and 'back' in o.door.at for o in b.others.values())
    chimney = any(getattr(o, 'chimney', None) and o.chimney.back for o in (b, *b.others.values()))
    return bool(chimney or shed or b.wing or back_door or behind
                or (every and b.box.weathered))


def rear_corner(b):
    c = b.chimney                                     # a chimney in a side wall's middle: the other side
    right = b.wing.right if b.wing else not c or (c.wall != 'right' if c.wall else c.right)
    return 'back-right' if right else 'back-left'


def unique(labs):
    """The labels without a repeat: a line said twice (the walls' line for their
    band and for their block) is labelled once, at its first point, and what a
    theme gave a line is said once."""
    seen, themes, out = set(), set(), []
    for lb in labs:
        text = lb.text
        head, sep, note = text.rpartition('; theme: ')
        if sep and note in themes:                    # 'Band at y = 4; theme: stone bricks, ...'
            text = head
        elif sep:
            themes.add(note)
        if text not in seen:
            seen.add(text)
            out.append(L(text, lb.at, side=lb.side) if text != lb.text else lb)
    return out


def extra_labels(s, view):
    """The sidecar's own labels for `view`."""
    return [L(lb['text'], tuple(lb['at']), side=lb.get('side', 'right')) for lb in s.labels
            if view in lb.get('views', ['iso'])]


def plan(b, s):
    """Every view of the Build `b` (Settings `s`), in order; `standard` marks the default set."""
    title, x, w = s.title, b.box, b.world
    b.iso_from = s.iso                                # the sidecar's corner for the iso, if it names one
    b.mirror_view = bool(s.placement.get('mirror_x'))   # placed mirrored: every picture drawn mirrored (view_camera)
    parent_path = s.builds_on or T.parent_of(s.path)
    parent = load(parent_path) if parent_path else None
    theme = s.focus == 'theme'
    new = T.new_lines(b, None if theme else parent)

    def only(labs, view, own=False):
        return unique(T.only_new(b, labs, new, own) + extra_labels(s, view))

    lab = {v: only(T.labels(b, v) + (sign_labels(b) if v != 'top' else []), v) for v in ('iso', 'front', 'top')}
    if theme:                                         # only the lines the theme gave a block to
        def themed(labs):
            kept = [lb for lb in labs if lb.text.startswith(('theme:', 'The file', 'swap:')) or T.label_word(b, lb) in
                    set(b.themed) | {'box'} and lb.text.split(':')[0].removesuffix(' (theme)') in
                    set(b.words.values()) | set(b.themed)]
            at = {lb.at for lb in kept}               # and the pieces a long one was split into
            return [lb for lb in labs if lb in kept or lb.at in at and not T.label_word(b, lb)]
        lab = {v: themed(labs) for v, labs in lab.items()}
    iso_opts = {'scale': s.scale} if s.scale else {}
    out = [View('iso', ('iso', 'front-' + T.iso_side(b)), title, lab['iso'], dict(iso_opts))]
    rear_std = wants_rear(b)
    if not theme and wants_rear(b, every=True):
        out.append(View('rear', ('iso', rear_corner(b)), f'{title}: from behind',
                        only(T.rear_labels(b), 'rear', own=True), dict(iso_opts), standard=rear_std))
    out.append(View('front', ('ortho', 'front'), f'{title}: front elevation', lab['front'],
                    {'scale': s.front_scale} if s.front_scale else {}))
    if theme:                                         # a theme is about the look: two views say it
        pair = pair_view(b, s, parent_path, parent, title)
        return renamed(b, arrange(b, out + ([pair] if pair else []), {lb['text'] for lb in s.labels}))
    out.append(View('top', ('ortho', 'top'), f'{title}: plan from above', lab['top'],
                    {'guides': chunk_guides(b.site), **({'scale': s.top_scale} if s.top_scale else {})},
                    standard=False))
    cuts = b.paths.cuts if b.paths else ()
    if cuts:                                          # a path cut into the ground: close up, and cut along it
        xr, zr = T.cut_reach(b)
        out.append(View('cut', ('iso', 'front-left'), f'{title}: the cut, close up',
                        unique(T.cut_labels(b, 'cut') + extra_labels(s, 'cut')), {'clip': {'x': xr, 'z': zr}}))
        out.append(View('section', ('ortho', 'front'), f'{title}: cut along the path, seen from the front',
                        T.on_edges(unique(T.cut_labels(b, 'section') + extra_labels(s, 'section'))),
                        {'clip': {'x': xr, 'z': (min(z for _, z in cuts), zr[1])}}))
    elif x.base != 0 or x.storeys > 1 or x.cellar:    # cut across the box
        z = section_z(b)
        where = 'through the hearth' if z != (x.z0 + x.z1) // 2 else 'through the middle'
        strays = cut_strays(b, z)
        out.append(View('section', ('ortho', 'front'), f'{title}: cut {where}, seen from the front',
                        only(T.section_labels(b, z) + T.shared_door_labels(b) +
                             [lb for lb in partition_labels(b) if lb.at[2] >= z], 'section', own=True),
                        {'clip': {'z': (z, None)}, **({'drop': strays} if strays else {})}))
    out += room_views(b, s, title, only)
    if b.dock:                                        # cut along the walkway's outer row: the piles
        d = b.dock
        zo = b.site.ground.back - d.wide
        out.append(View('dock', ('ortho', 'front'), f"{title}: cut along the walkway's outer row, seen from the front",
                        T.on_edges(only(T.dock_labels(b, 'dock'), 'dock', own=True)),
                        {'clip': {'z': (zo, zo), 'x': (d.x - 2, d.x + d.long + 1)}}))
    if b.arches and b.arches.smooth:                  # the first opening close up: its slabs and stairs
        x0, x1 = b.arches.spans[0]
        out.append(View('arch', ('ortho', 'front'), f'{title}: the first opening close up, from the front',
                        T.on_edges(unique(T.smooth_arch_labels(b) + extra_labels(s, 'arch'))),
                        {'clip': {'x': (x0 - 3, x1 + 3), 'z': (x.z0, x.z1)}}))
    if x.wall_thick > 1:                              # the ground storey's walls cut, from above: their thickness
        t, cy, through = x.wall_thick, *walls_cut(b)
        cut = [L(f'Walls {t} thick' + (f', the {through} through them' if through else '') + f' (cut at y = {cy})',
                 (x.x0 + t / 2, cy + 1, x.z0 + t / 2 + 2), side='left'),
               L(f'Room inside: {x.width - 2 * t} x {x.depth - 2 * t}', (x.x0 + x.width / 2, cy, x.z0 + x.depth / 2),
                 side='right')]
        what = f'cut through the {through}' if through else f'cut at y = {cy}'
        out.append(View('walls', ('ortho', 'top'), f"{title}: plan of the ground storey's walls, {what}",
                        unique(cut + extra_labels(s, 'walls')), {'clip': {'y': (cy, cy)}}))
    out += close_ups(b, s, title, only)
    out += plan_views(b, s, title, only)
    house = not (b.run or b.bridge) and 'box' in b.said
    if house or x.storeys > 1 or x.cellar or b.things or furnished(b):   # cut across behind the middle, in 3D
        out.append(cutaway_view(b, s, title, only))
    if house:
        out += storey_cutaways(b, s, title, only)
    out = [v for v in out if v.name not in s.cuts] + cut_views(b, s, title, only)   # a cut of the sidecar's wins
    if s.compare:
        out.append(compare_view(b, s, title))
    out = renamed(b, arrange(b, out, {lb['text'] for lb in s.labels}))
    if s.rulers == 'in game':                         # the rulers in in-game numbers: the placement's offset added
        off = tuple(s.placement.get('offset', (0, 0, 0)))
        for v in out:
            if v.camera[0] == 'ortho':
                v.options['in_game'] = off
    return out + sheet_views(s, out, title)


def renamed(b, views):
    """The views, each label naming a block that swaps after the file
    (a variant's, the command line's) by the block it became: 'Corners:
    oak logs' -> 'Corners: spruce logs'. In one pass, so 'oak planks' made
    'dark oak planks' is not renamed again."""
    more = getattr(b, 'more_swaps', ())
    if not more:
        return views
    to, _ = swap_table(more)
    names = {T.nice(old): T.nice(new[0]) for old, new in to.items()}
    if not names:
        return views
    pattern = re.compile(r'\b(' + '|'.join(re.escape(n) for n in sorted(names, key=len, reverse=True)) + r')(s?)\b',
                         re.IGNORECASE)

    def one(m):
        new = names[m[1].lower()]
        return (new[:1].upper() + new[1:] if m[1][:1].isupper() else new) + m[2]
    for v in views:
        v.labels = [replace(lb, text=pattern.sub(one, lb.text)) for lb in v.labels]
    return views


PLAN_CUT = 2                     # rows over each floor a storey's plan is cut at
CUTAWAY_CUT = 1                  # rows over each floor a storey's cutaway is cut at: a door's 2 rows
PLAN_MARGIN = 2                  # blocks round the building an upper storey's plan shows


def site_labels(b):
    """A label quoting each `things:` and `flowers:` line, at what it stood
    or planted."""
    out = []
    for key, t in b.things:
        at = thing_point(t)
        out.append(L(f"{b.words[key]}: {b.said[key]}", at, side='left' if at[0] < b.site.width / 2 else 'right'))
    for key, bed in b.flowers:
        fx, fz = bed.cells[len(bed.cells) // 2]
        from .ground import level
        out.append(L(f"{b.words[key]}: {b.said[key]}", (fx + 0.5, level(b.site, fx, fz) + 0.6, fz + 0.5),
                     side='left' if fx < b.site.width / 2 else 'right'))
    return out


BRIEF = re.compile(r', (?:\d|facing |lying |on |going |lit\b)')


def brief(labs, keep=()):
    """The labels cut to what each thing is ('things: campfire' for the
    whole line), one per thing, so a plan or cut names what it shows
    without a column of placings; the full lines are on the standard views.
    A text in `keep` (a sidecar's own label) stays as it is written."""
    out, seen = [], set()
    for lb in labs:
        if lb.text in keep:
            if lb.text not in seen:
                seen.add(lb.text)
                out.append(lb)
            continue
        if not re.match(r'[\w ]+: ', lb.text):        # the rest of a long label split_long broke
            continue
        text = BRIEF.split(lb.text, 1)[0].rstrip(',')
        word, _, what = text.partition(': ')
        if what[:1].isdigit():                        # a line that starts with its placing: the word alone
            text = word
        if text not in seen:
            seen.add(text)
            out.append(replace(lb, text=text))
    return out


def view_camera(view, mirror=False):
    """The render Camera of a view's ('iso', corner) or ('ortho', side);
    `mirror`: the file's frame is the world's mirrored (its placement has
    mirror_x), so the picture is drawn mirrored and shows the build as the
    3D files place it (render.mirrored)."""
    kind, corner = view
    cam = iso(corner) if kind == 'iso' else ortho(corner)
    return mirrored(cam) if mirror else cam


def ordered(labs, camera, keep=(), mirror=False):
    """The labels, cut short (brief; but the texts in `keep`), top to bottom
    as the camera sees their points, each on its side of the picture, so
    leaders don't cross."""
    labs = brief(labs, keep)
    kind, corner = camera
    flat = {'top': (0, 2), 'front': (0, 1), 'back': (0, 1), 'left': (1, 2), 'right': (1, 2)}
    if kind == 'ortho':                               # things one behind another, as one label
        axes, merged = flat[corner], {}
        for lb in labs:
            spot = tuple(round(lb.at[i], 1) for i in axes)
            if spot in merged:
                head = merged[spot]
                word = lb.text.partition(': ')[0]
                more = lb.text.partition(': ')[2] if head.text.startswith(word + ': ') else lb.text
                merged[spot] = replace(head, text=f"{head.text}, {more}")
            else:
                merged[spot] = lb
        labs = list(merged.values())
    if kind == 'ortho' and corner == 'top':
        key = lambda lb: -lb.at[2]                    # noqa: E731
    elif kind == 'ortho':
        key = lambda lb: -lb.at[1]                    # noqa: E731
    else:
        key = lambda lb: -(lb.at[1] + 0.3 * (lb.at[0] + lb.at[2]))   # noqa: E731
    right = view_camera(camera, mirror).right
    across = lambda p: sum(float(a) * float(r) for a, r in zip(p, right))   # noqa: E731  (screen x)
    xs = sorted(across(lb.at) for lb in labs)
    mid = (xs[0] + xs[-1]) / 2 if xs else 0         # each label on the side of the picture its point is on
    return sorted((replace(lb, side='left' if across(lb.at) < mid else 'right') for lb in labs), key=key)


def within(labs, clip):
    """The labels whose points lie inside a clip ({'x': (lo, hi), ...}, None for no end)."""
    def inside(lb):
        for i, axis in enumerate('xyz'):
            lo, hi = clip.get(axis, (None, None))
            if lo is not None and lb.at[i] < lo or hi is not None and lb.at[i] > hi + 1:
                return False
        return True
    return [lb for lb in labs if inside(lb)]


def plan_views(b, s, title, only):
    """A plan of each storey of the house, not in the standard set (ask for
    `plans`, or each by name): plan_ground, the whole site cut PLAN_CUT
    over the ground floor; plan_storey2, plan_storey3, ... the building and
    PLAN_MARGIN round it, cut as far over each floor; plan_roof, a flat
    roof's deck cut under the roof of what stands on it (its walls' top
    row), else PLAN_CUT over the deck; plan_cellar the cellar's, cut as far
    over its floor. Each with the furniture of its storey, the ground's with
    the yard's things too."""
    x, out = b.box, []
    if b.run or b.bridge:
        return out
    near = {'x': (x.x0 - PLAN_MARGIN, x.x1 + PLAN_MARGIN), 'z': (x.z0 - PLAN_MARGIN, x.z1 + PLAN_MARGIN)}

    def add(name, what, cut, labs, clip):
        labs = within(labs, dict(clip, y=(None, cut)))       # only what the cut leaves to see
        over = lintels(b, cut)
        out.append(View(name, ('ortho', 'top'), f'{title}: {what} (cut at y = {cut})',
                        ordered(only(labs, name, own=True), ('ortho', 'top'), mirror=b.mirror_view),
                        {'clip': dict(clip, y=(None, cut)), **({'drop': over} if over else {})},
                        standard=False, by_name=True))

    cut = x.base + PLAN_CUT
    add('plan_ground', 'plan of the ground storey and the yard', cut,
        furniture_labels(b, {0}, ground=True) + partition_labels(b, {0}) + stairs_down_labels(b) + site_labels(b), {})
    for k in range(1, x.storeys):
        cut = x.storey_base(k) + PLAN_CUT
        add(f'plan_storey{k + 1}', f'plan of storey {k + 1}', cut,
            within(furniture_labels(b, {k}) + partition_labels(b, {k}), near), near)
    for name, o in b.others.items():                  # another building's upper storeys: plan_<name>_storey2, ...
        if o.run or o.bridge or o.on_roof:
            continue
        ox = o.box
        around = {'x': (ox.x0 - PLAN_MARGIN, ox.x1 + PLAN_MARGIN), 'z': (ox.z0 - PLAN_MARGIN, ox.z1 + PLAN_MARGIN)}
        for k in range(1, ox.storeys):
            cut = ox.storey_base(k) + PLAN_CUT
            mine = [lb for lb in furniture_labels(b, {k}) + partition_labels(b, {k}) if lb.text in
                    {T.line(o, key) for key, _ in o.furniture + list(o.partitions)}]
            add(f'plan_{slug(name)}_storey{k + 1}', f'plan of {name}, storey {k + 1}', cut, within(mine, around), around)
    if b.roof and b.roof.style == 'flat' and x.lid:
        on = [o for o in b.others.values() if o.on_roof]
        cut = on[0].box.top if on else x.top + PLAN_CUT
        labs = [lb for o in on for _, t in o.furniture for lb in [L(T.line(o, _), thing_point(t), side='right')]]
        add('plan_roof', 'plan of the roof deck', cut, labs, near)
    if x.cellar:
        cut = x.base - x.cellar + PLAN_CUT - 1
        add('plan_cellar', 'plan of the cellar', cut, [], near)
    return out


def cutaway_view(b, s, title, only):
    """The site cut across where the section cuts (through the house's
    middle), the front half taken away, seen in 3D from the front left: each
    storey's rooms from inside. Not in the standard set (ask for `cutaway`)."""
    z = section_z(b)
    clip = {'z': (z, None)}
    labs = within(furniture_labels(b) + partition_labels(b) + site_labels(b), clip)
    return View('cutaway', ('iso', 'front-left'), f'{title}: cut away in front of z = {z}, the rooms from inside',
                ordered(only(labs, 'cutaway', own=True), ('iso', 'front-left'), mirror=b.mirror_view), {'clip': clip},
                standard=False, by_name=True)


def storey_cutaways(b, s, title, only):
    """A cutaway of each storey, not in the standard set (ask for
    `cutaways`, or each by name): cutaway_ground, cutaway_storey2, ...
    the site cut CUTAWAY_CUT rows over the storey's floor (its doors
    whole), everything over taken off, seen in 3D from the front left: a
    plan in 3D, its rooms seen from above, with that storey's furniture and
    partitions labelled where the cut leaves them in sight; and
    cutaway_cellar, the cellar with the ground floor over it taken off."""
    x, out = b.box, []

    def add(name, what, top, labs):
        clip = {'y': (None, top)}
        cam = iso('front-left')
        left = b.world.clipped(**clip)
        if b.others:
            for o in b.others.values():
                if o.world is not b.world:
                    left.blocks.update(o.world.clipped(**clip).blocks)
        labs = [lb for lb in within(labs, clip) if not point_hidden(left, cam, lb.at, HIDDEN_SKIP)]
        out.append(View(name, ('iso', 'front-left'), f'{title}: {what}, cut at y = {top}',
                        ordered(only(labs, name, own=True), ('iso', 'front-left'), mirror=b.mirror_view), {'clip': clip},
                        standard=False, by_name=True))

    for k in range(x.storeys):
        top = x.storey_base(k) + CUTAWAY_CUT
        name, what = ('cutaway_ground', 'the ground storey') if k == 0 else (f'cutaway_storey{k + 1}', f'storey {k + 1}')
        add(name, what, top, furniture_labels(b, {k}, ground=k == 0) + partition_labels(b, {k}) +
            (site_labels(b) if k == 0 else []))
    if x.cellar:
        add('cutaway_cellar', 'the cellar', x.base - 2, stairs_down_labels(b, foot=True))
    return out


def stairs_down_labels(b, foot=False):
    """A label at the stairs down to the cellar (`cellar: ..., stairs
    down`): at their top step, or with `foot` their lowest."""
    x = b.box
    if not (x.cellar and x.cellar_stairs and b.cellar_ladder):
        return []
    c = min(b.cellar_ladder, key=lambda c: c[1]) if foot else max(b.cellar_ladder, key=lambda c: c[1])
    return [L(f'Stairs down: {len(b.cellar_ladder)} up along the back wall', (c[0] + 0.5, c[1] + 1, c[2] + 0.5),
              side='right')]


def lintels(b, cut):
    """The blocks of each partition over its doorway, up to the plan's cut
    at y = `cut`: a plan leaves them out, so it shows the doorway."""
    out = []
    for o in (b, *b.others.values()):
        for _, p in getattr(o, 'partitions', ()):
            for x, y, z in p.opening[1::2]:           # the doorway's top cell: the wall over it
                out += [(x, yy, z) for yy in range(y + 1, cut + 1) if (x, yy, z) in set(p.cells)]
    return out


def partition_labels(b, storeys=None):
    """A label quoting each 'partition:' line, at its wall on each of the
    storeys `storeys` it stands on (all when None): on the wall's top, a
    block off its doorway, or its middle when it has none."""
    out = []
    for o in (b, *b.others.values()):
        for key, p in getattr(o, 'partitions', ()):
            rows = {}
            for c in p.cells:
                rows.setdefault(next((k for k in range(o.box.storeys)
                                      if o.box.storey_base(k) <= c[1] < o.box.storey_base(k) + o.box.height_of(k)),
                                     o.box.storeys - 1), []).append(c)   # a loft's: the top storey's
            for k, cells in sorted(rows.items()):
                if storeys is not None and k not in storeys:
                    continue
                low = min(c[1] for c in cells)
                floor = [c for c in cells if c[1] == low]
                cx, _, cz = floor[len(floor) // 2]
                mid = (o.box.x0 + o.box.x1 + 1) / 2
                out.append(L(T.line(o, key), (cx + 0.5, low + 1, cz + 0.5), side='left' if cx + 0.5 < mid else 'right'))
    return out


def cut_views(b, s, title, only):
    """The sidecar's own cuts ([cuts.<name>]): each its camera and clip,
    the furniture and the yard's things inside the clip labelled, and the
    sidecar's labels for it. Not in the standard set (ask for each by name).
    `as_written = true`: only the sidecar's labels for it, word for word and on
    the sides they name (no captions, no crowd tidying)."""
    out = []
    for name, cut in sorted(s.cuts.items()):
        kind, corner = cut['camera'].split()
        clip = {axis: tuple(None if v == '' else v for v in span) for axis, span in cut.get('clip', {}).items()}
        labs = within(furniture_labels(b, own=True) + site_labels(b), clip) if cut.get('labels', True) else []
        opts = {'clip': clip} if clip else {}
        away = cut.get('away') or []                  # a box taken away, like a quarter of a tower (or a list of boxes)
        for box in ([away] if isinstance(away, dict) else away):
            span = {axis: tuple(None if v == '' else v for v in box.get(axis, ('', ''))) for axis in 'xyz'}
            inside = lambda v, lo_hi: (lo_hi[0] is None or v >= lo_hi[0]) and (lo_hi[1] is None or v <= lo_hi[1])   # noqa: E731
            opts['drop'] = opts.get('drop', set()) | {p for p in b.world.blocks
                                                      if all(inside(v, span[a]) for v, a in zip(p, 'xyz'))}
            labs = [lb for lb in labs if not all(inside(v, span[a]) for v, a in zip(lb.at, 'xyz'))]
        kept = cut.get('only')                        # inside its box only the blocks named stay (a plan of the hopper lines)
        if kept:
            span = {axis: tuple(None if v == '' else v for v in kept.get(axis, ('', ''))) for axis in 'xyz'}
            keep = {'_'.join(n.split()) for n in kept.get('blocks', [])}
            opts['drop'] = opts.get('drop', set()) | {
                p for p, blk in b.world.blocks.items() if blk.name not in keep and all(
                    (span[a][0] is None or v >= span[a][0]) and (span[a][1] is None or v <= span[a][1])
                    for v, a in zip(p, 'xyz'))}
        if cut.get('walls_away'):                     # the walls on those sides of the middle taken away
            gone = walls_on(b, cut['walls_away'])
            opts['drop'] = opts.get('drop', set()) | {p for p in b.world.blocks if (p[0], p[2]) in gone}
            labs = [lb for lb in labs if (int(lb.at[0] // 1), int(lb.at[2] // 1)) not in gone]
        if cut.get('without'):                        # these blocks left out of the view everywhere (or in a box)
            for entry in cut['without']:              # a block's name, or {blocks = [...], y = [lo, hi], ...}
                names = [entry] if isinstance(entry, str) else entry.get('blocks', [])
                gone = {'_'.join(n.split()) for n in names}
                span = _span(entry) if isinstance(entry, dict) else _span({})
                opts['drop'] = opts.get('drop', set()) | {p for p, blk in b.world.blocks.items()
                                                          if blk.name in gone and _in(p, span)}
        if cut.get('keep') or cut.get('tint'):
            opts = kept_and_tinted(b.world, cut, clip, opts, (kind, corner))
        if cut.get('guides'):                         # dashed boxes and lines, in the file's frame (guide_lines)
            opts['guides'] = guide_lines(cut['guides'])
        if cut.get('marks') or cut.get('tint'):
            opts['overlay'] = marks_overlay(cut.get('marks', []), opts.pop('tint_faces', []))
        if cut.get('note'):                           # a line of words under the title
            opts['note'] = cut['note'].strip()
        if cut.get('scale'):                          # px per block (default: fit the canvas)
            opts['scale'] = cut['scale']
        if cut.get('yaw') and kind == 'iso':          # an iso turned off the corner's 45 degrees
            opts['yaw'] = cut['yaw']
        if cut.get('pitch') and kind == 'iso':        # an iso looking down more (or less) steeply
            opts['pitch'] = cut['pitch']
        if cut.get('style'):                          # the look: {ao = 0.3, sky = 0.7, ...} (render.Style)
            opts['style'] = Style(**cut['style'])
        heading = cut.get('title', name.replace('_', ' '))   # '' for none (a view drawn on a sheet)
        head = f"{title}: {heading}" if heading else ''
        if cut.get('as_written'):                     # only the sidecar's labels, word for word, on their sides
            opts['as_written'] = True
            out.append(View(name, (kind, corner), head, extra_labels(s, name), opts, standard=False, by_name=True))
            continue
        out.append(View(name, (kind, corner), head,
                        ordered(only(labs, name, own=True), (kind, corner),
                                {lb['text'] for lb in s.labels if name in lb.get('views', ['iso'])} | own_captions(b),
                                b.mirror_view), opts,
                        standard=False, by_name=True))
    return out


def _span(box):
    """A box's {axis: (lo, hi)} with None for an open end."""
    return {axis: tuple(None if v == '' else v for v in box.get(axis, ('', ''))) for axis in 'xyz'}


def _in(p, span):
    return all((span[a][0] is None or v >= span[a][0]) and (span[a][1] is None or v <= span[a][1])
               for v, a in zip(p, 'xyz'))


TOWARD = {'front': (0, 0, -1), 'back': (0, 0, 1), 'left': (-1, 0, 0), 'right': (1, 0, 0), 'top': (0, 1, 0)}
TINT = (150, 40, 30, 45)         # the cut faces' tint (a section's)


def kept_and_tinted(world, cut, clip, opts, camera):
    """A cut's `keep` (boxes and blocks never taken away: the clip becomes
    the blocks it leaves out, less those) and `tint` (an ortho cut's faces
    where it cuts: each kept block's face toward the camera whose
    neighbour there the clip or an away box takes away)."""
    opts = dict(opts)
    keeps = [(_span(k), {'_'.join(n.split()) for n in k.get('blocks', [])}) for k in cut.get('keep', [])]
    span = {axis: clip.get(axis, (None, None)) for axis in 'xyz'}
    aways = [_span(bx) for bx in ([cut['away']] if isinstance(cut.get('away'), dict) else cut.get('away') or [])]

    def kept(p, blk):
        return any(_in(p, sp) and (not names or blk.name in names) for sp, names in keeps)

    def cut_away(p):
        return not _in(p, span) or any(_in(p, a) for a in aways)
    drop = set(opts.get('drop', ()))
    if keeps:
        drop |= {p for p in world.blocks if not _in(p, span)}
        drop = {p for p in drop if not kept(p, world.blocks[p])}
        opts.pop('clip', None)
    opts['drop'] = drop
    if cut.get('tint') and camera[0] == 'ortho':
        d = TOWARD[camera[1]]
        faces = []
        for p, blk in world.blocks.items():
            n = (p[0] + d[0], p[1] + d[1], p[2] + d[2])
            if p in drop or not _in(p, span) and not kept(p, blk) or not cut_away(n):
                continue
            if n in world.blocks and n not in drop and _in(n, span) and not any(_in(n, a) for a in aways):
                continue
            x, y, z = p
            if d[0]:
                fx = x + (d[0] > 0)
                faces.append([(fx, y, z), (fx, y + 1, z), (fx, y + 1, z + 1), (fx, y, z + 1)])
            elif d[2]:
                fz = z + (d[2] > 0)
                faces.append([(x, y, fz), (x + 1, y, fz), (x + 1, y + 1, fz), (x, y + 1, fz)])
            else:
                faces.append([(x, y + 1, z), (x + 1, y + 1, z), (x + 1, y + 1, z + 1), (x, y + 1, z + 1)])
        opts['tint_faces'] = faces
    return opts


def guide_lines(guides):
    """A cut's guides -> render's dashed lines: a box on a level, a line, a
    closed outline (tables), or a line as [[x, y, z], [x, y, z], [r, g, b]]."""
    out = []
    for g in guides:
        if not isinstance(g, dict):                   # [from, to, colour]
            out.append((tuple(g[0]), tuple(g[1]), tuple(g[2])))
            continue
        col = tuple(g.get('colour', (200, 60, 40)))
        if 'box' in g:
            (x0, x1), (z0, z1), y = g['box']['x'], g['box']['z'], g['y']
            pts = [(x0, y, z0), (x1 + 1, y, z0), (x1 + 1, y, z1 + 1), (x0, y, z1 + 1)]
        elif 'points' in g:
            pts = [tuple(p) for p in g['points']]
        else:
            out.append((tuple(g['from']), tuple(g['to']), col))
            continue
        out += [(pts[i], pts[(i + 1) % len(pts)], col) for i in range(len(pts))]
    return out


MARK_R = 18                      # px: a mark's disc
MARK_FONT = 19


def marks_overlay(marks, faces):
    """Draw the tinted cut faces, then each mark: a filled disc with its
    text, a ring round it if `ringed`."""
    from PIL import Image, ImageDraw
    from ..render import font

    def draw(canvas, to_canvas):
        if faces:
            lay = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            for quad in faces:
                d.polygon([to_canvas(p) for p in quad], fill=TINT)
            canvas.alpha_composite(lay)
        d = ImageDraw.Draw(canvas)
        fnt = font(MARK_FONT)
        for mk in marks:
            cx, cy = to_canvas(tuple(mk['at']))
            text = str(mk['text'])
            rr = MARK_R + (2 if len(text) > 1 else 0)
            if mk.get('ringed'):
                d.ellipse((cx - rr - 7, cy - rr - 7, cx + rr + 7, cy + rr + 7), outline=(20, 20, 20), width=4)
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=tuple(mk.get('colour', (40, 110, 200))),
                      outline=(255, 255, 255), width=3)
            tw = d.textlength(text, font=fnt)
            d.text((cx - tw / 2, cy - 11), text, font=fnt, fill=(255, 255, 255))
    return draw


def walls_on(b, sides):
    """The wall cells (x, z) on `sides` ('front and left') of the building's
    middle: the cells of its walls (a kind's own, else the box's rim) past
    the middle line, across a corner along the diagonal."""
    x = b.box
    cells = getattr(b, 'wall_cells', None) or {(cx, cz) for cx in range(x.x0, x.x1 + 1) for cz in range(x.z0, x.z1 + 1)
                                                if cx in (x.x0, x.x1) or cz in (x.z0, x.z1)}
    xm, zm = (x.x0 + x.x1) // 2, (x.z0 + x.z1) // 2
    sx = -1 if 'left' in sides else 1 if 'right' in sides else 0
    sz = -1 if 'front' in sides else 1 if 'back' in sides else 0
    return {(cx, cz) for cx, cz in cells if sx * (cx - xm) + sz * (cz - zm) > 0}


def sheet_views(s, views, title):
    """The sidecar's sheets ([sheets.<name>]): views drawn side by side in
    one picture (or one under another, `down = true`), each under its
    caption. A view named 'other.mason.yaml:cut' is that file's (a variant
    or another building file in the same folder), drawn from its own
    world with its own sidecar's cut and labels."""
    out = []
    named = {v.name: v for v in views}
    for name, sh in sorted(s.sheets.items()):
        parts = []
        for ref in sh['views']:
            if ':' in ref:
                parts.append(other_view(s, name, *ref.split(':', 1)))
                continue
            if ref not in named:
                raise MasonError(f"{s.path}: the sheet {name!r} names no view {ref!r}: make it a cut "
                                 f"([cuts.{ref}])")
            parts.append(named[ref])
        out.append(View(name, ('sheet', ''), f"{title}: {sh.get('title', name.replace('_', ' '))}",
                        options={'parts': parts, 'captions': sh.get('captions', [v.title for v in parts]),
                                 'down': bool(sh.get('down')), 'columns': sh.get('columns'),
                                 'notes': sh.get('notes'), 'subtitle': sh.get('subtitle'),
                                 'footer': sh.get('footer', [])},
                        standard=False, by_name=True))
    return out


def other_view(s, sheet, file, view):
    """The view `view` of the building file `file` (beside s.path), for a
    sheet: a View that draws that file's world."""
    from .load import settings
    path = os.path.join(os.path.dirname(s.path), file)
    if not os.path.isfile(path):
        raise MasonError(f"{s.path}: the sheet {sheet!r} names {file!r}, which isn't beside it")
    ob, os_ = load(path), settings(path)
    os_.sheets = {}                                   # its own sheets aren't drawn here
    got = {v.name: v for v in plan(ob, os_)}
    if view not in got:
        raise MasonError(f"{s.path}: the sheet {sheet!r} names no view {view!r} of {file}: make it a cut "
                         f"([cuts.{view}]) in its sidecar")
    v = got[view]
    world, labs = v.make() if v.make else (ob.world, v.labels)
    return replace(v, make=lambda: (world, labs))


SHEET_PANEL = 1300               # px: each view's height on a sheet
SHEET_GAP = 30                   # px between and round the views
SHEET_HEAD, SHEET_CAPTION = 60, 70   # px: the title's band, each caption's
SHEET_TITLE_LINE = 52            # px: each further line of a wrapped title


def sheet_title(title, width):
    """A sheet's title as lines that fit a sheet `width` px wide (never
    narrower than MIN_TEXT_W) and the height they add to the title's band:
    a long title wraps instead of widening the sheet."""
    from ..render import MIN_TEXT_W, font, wrap_text
    lines = wrap_text(title, font(40), max(width, MIN_TEXT_W + 2 * SHEET_GAP) - 2 * SHEET_GAP)
    return lines, SHEET_TITLE_LINE * (len(lines) - 1)


def draw_title(d, lines, x, y):
    from ..render import INK, font
    for i, line in enumerate(lines):
        d.text((x, y + SHEET_TITLE_LINE * i), line, font=font(40), fill=INK)


def draw_sheet(b, v, path):
    """Draw a sheet's views (into out/_<its file name>/), then set them
    side by side at one scale, each under its caption, under the title."""
    from PIL import Image, ImageDraw
    from ..render import BG, INK, font
    tiles = os.path.join(os.path.dirname(path), '_' + os.path.splitext(os.path.basename(path))[0])
    os.makedirs(tiles, exist_ok=True)
    ims = []
    for i, part in enumerate(v.options['parts'], 1):
        p = os.path.join(tiles, f'{i}_{part.name}.png')
        draw(b, part, p)
        ims.append(Image.open(p).convert('RGB'))
    if v.options.get('columns'):
        return grid_sheet(v, ims, path)
    if v.options.get('down'):                         # one under another, each as wide as the widest
        k = SHEET_PANEL * 2 / max(im.width for im in ims)
        ims = [im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS) for im in ims]
        width = max(im.width for im in ims) + 2 * SHEET_GAP
        height = SHEET_HEAD + sum(im.height + SHEET_CAPTION + SHEET_GAP for im in ims) + 2 * SHEET_GAP
    else:
        k = SHEET_PANEL / max(im.height for im in ims)    # one factor: the views keep one scale
        ims = [im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS) for im in ims]
        width = sum(im.width for im in ims) + SHEET_GAP * (len(ims) + 1)
        height = SHEET_PANEL + SHEET_CAPTION + 2 * SHEET_GAP + SHEET_HEAD
    probe = ImageDraw.Draw(Image.new('RGB', (1, 1)))  # the title wraps to the sheet
    views_w = width
    lines, more = sheet_title(v.title, width)
    width = max(width, int(max(probe.textlength(t, font=font(40)) for t in lines)) + 2 * SHEET_GAP)
    sub = SHEET_NOTE if v.options.get('subtitle') else 0   # a line under the title
    img = Image.new('RGB', (width, height + sub + more), BG)
    d = ImageDraw.Draw(img)
    draw_title(d, lines, SHEET_GAP, SHEET_GAP)
    if sub:
        d.text((SHEET_GAP, SHEET_GAP + SHEET_HEAD + more), v.options['subtitle'], font=font(24, bold=False),
               fill=(70, 70, 70))
    sub += more
    x, y = SHEET_GAP + (width - views_w) // 2, SHEET_GAP + SHEET_HEAD + sub   # centred under a wider title
    for im, caption in zip(ims, v.options['captions']):
        d.text((x + 10, y + 10), caption, font=font(34), fill=INK)
        img.paste(im, (x, y + SHEET_CAPTION))
        if v.options.get('down'):
            y += im.height + SHEET_CAPTION + SHEET_GAP
        else:
            x += im.width + SHEET_GAP
    img.save(path)


SHEET_NOTE, SHEET_LINE = 40, 46   # px: a note's band under a view, a footer line's


def trimmed(im, bg, pad=SHEET_GAP):
    """A view cut to what it draws (its blocks, rulers, labels and title)
    and `pad` round it: a grid's cells hold no empty canvas."""
    from PIL import Image, ImageChops
    box = ImageChops.difference(im, Image.new('RGB', im.size, bg)).getbbox()
    if not box:
        return im
    x0, y0, x1, y1 = box
    return im.crop((max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)))


def grid_sheet(v, ims, path):
    """A sheet's views in a grid of `columns`, each at its own scale in a
    cell as big as the biggest view, its caption over it and its note
    under it; the subtitle under the title and the footer's lines in a box
    at the bottom (a line starting with spaces in plain type)."""
    from PIL import Image, ImageDraw
    from ..render import BG, INK, font
    o = v.options
    ncol = o['columns']
    ims = [trimmed(im, BG) for im in ims]
    notes = o.get('notes') or [''] * len(ims)
    cw, ch = max(im.width for im in ims), max(im.height for im in ims)
    rows = (len(ims) + ncol - 1) // ncol
    nf = font(22, bold=False)
    probe = ImageDraw.Draw(Image.new('RGB', (1, 1)))

    def wrap(text):                                   # a note's lines, each no wider than a cell
        lines, cur = [], ''
        for word in text.split():
            if cur and probe.textlength(cur + ' ' + word, font=nf) > cw - 20:
                lines.append(cur)
                cur = word
            else:
                cur = (cur + ' ' + word).strip()
        return lines + ([cur] if cur else [])
    wrapped = [wrap(n) for n in notes]
    note_h = 12 + 28 * max(len(w_) for w_ in wrapped) if any(notes) else 0
    cell_h = SHEET_CAPTION + ch + note_h
    foot = SHEET_LINE * len(o['footer']) + 40 if o['footer'] else 0
    width = grid_w = ncol * cw + (ncol + 1) * SHEET_GAP
    lines, more = sheet_title(v.title, width)        # the title wraps to the sheet
    width = max(width, int(max(probe.textlength(t, font=font(40)) for t in lines)) + 2 * SHEET_GAP)
    head = SHEET_GAP + SHEET_HEAD + more + (SHEET_NOTE if o.get('subtitle') else 0)
    height = head + rows * (cell_h + SHEET_GAP) + foot + SHEET_GAP
    img = Image.new('RGB', (width, height), BG)
    d = ImageDraw.Draw(img)
    draw_title(d, lines, SHEET_GAP, SHEET_GAP)
    if o.get('subtitle'):
        d.text((SHEET_GAP, SHEET_GAP + SHEET_HEAD + more), o['subtitle'], font=font(24, bold=False),
               fill=(70, 70, 70))
    for i, (im, caption, note) in enumerate(zip(ims, o['captions'], wrapped)):
        r, c = divmod(i, ncol)
        x = SHEET_GAP + (width - grid_w) // 2 + c * (cw + SHEET_GAP)   # centred under a wider title
        y = head + r * (cell_h + SHEET_GAP)
        d.text((x + 10, y + 10), caption, font=font(34), fill=INK)
        img.paste(im, (x + (cw - im.width) // 2, y + SHEET_CAPTION))
        for k, line in enumerate(note):
            tw = d.textlength(line, font=nf)
            d.text((x + (cw - tw) / 2, y + SHEET_CAPTION + ch + 8 + 28 * k), line, font=nf, fill=(60, 60, 60))
    if o['footer']:
        y = head + rows * (cell_h + SHEET_GAP)
        d.rounded_rectangle((SHEET_GAP, y, width - SHEET_GAP, y + foot - 10), radius=14, fill=(255, 255, 255),
                            outline=(190, 186, 178), width=2)
        for i, t in enumerate(o['footer']):
            d.text((SHEET_GAP + 24, y + 20 + SHEET_LINE * i), t, font=font(26, bold=not t.startswith('   ')),
                   fill=(40, 40, 40))
    img.save(path)


def furnished(b):
    """The buildings of the site with a 'furniture:' line, the house first."""
    return [o for o in (b, *b.others.values()) if o.furniture]


def thing_point(t):
    """A label's point on a Thing: the middle of its top (a hanging
    lantern's body), so the leader meets it; a thing said more than once,
    with a gap between, at the one nearest that middle."""
    cells = [c for c in t.cells]
    if t.what == 'oven':                              # its arch, over the fire in its mouth
        fire = t.mouth[0]
        return (fire[0] + 0.5, fire[1] + 1.6, fire[2] + 0.5)
    top = max(c[1] for c in cells)
    row = [c for c in cells if c[1] == top]
    x = sum(c[0] for c in row) / len(row) + 0.5
    z = sum(c[2] for c in row) / len(row) + 0.5
    if (math.floor(x), math.floor(z)) not in {(c[0], c[2]) for c in row}:   # a thing said 2 times: the middle is
        c = min(row, key=lambda c: ((c[0] + 0.5 - x) ** 2 + (c[2] + 0.5 - z) ** 2, c))   # between them: the nearest
        x, z = c[0] + 0.5, c[2] + 0.5
    lift = 0.6 if t.what == 'lantern' else 1
    return (x, top + lift, z)


def furniture_labels(b, storeys=None, right=False, ground=False, own=False):
    """A label quoting each 'furniture:' line on the storeys `storeys`
    (all when None), at its thing; the left half of the site's things on
    the left (with `right`, seen from behind... the camera's right side
    first). With `own`, a line that gives its caption (`label "..."`) is
    labelled with the caption, word for word."""
    out = []
    for o in furnished(b):
        if ground and o.on_roof:                      # on the ground only: not a building on a roof
            continue
        for key, t in o.furniture:
            if storeys is not None and t.storey not in storeys:
                continue
            at = thing_point(t)
            mid = (o.box.x0 + o.box.x1 + 1) / 2
            text = (own and getattr(o, 'captions', {}).get(key)) or T.line(o, key)
            out.append(L(text, at, side='left' if at[0] < mid else 'right'))
    return out


def own_captions(b):
    """The captions the 'furniture:' lines give (`label "..."`), kept word for word in a cut."""
    return {c for o in furnished(b) for key, _ in o.furniture for c in [getattr(o, 'captions', {}).get(key)] if c}


def sign_labels(b):
    """A label quoting each 'sign:' line, at the sign's board (a banner's cloth)."""
    out = []
    for o in (b, *b.others.values()):
        for key, sg in o.signs:
            x, y, z = sg.cells[-1]
            out.append(L(T.line(o, key), (x + 0.5, y + 0.4, z + 0.5),
                         side='left' if x < (b.site.width / 2) else 'right'))
    return out


def inside_box(labs, x):
    """The labels whose points are in the box `x`."""
    return [lb for lb in labs if x.x0 <= lb.at[0] <= x.x1 + 1 and x.z0 <= lb.at[2] <= x.z1 + 1]


def ground_top(o):
    """The highest row of a building's ground storey room: under the floor
    above, or its walls' top row."""
    x = o.box
    return x.storey_base(1) - x.thick - 1 if x.storeys > 1 else x.top


def room_views(b, s, title, only):
    """The rooms of a furnished site, in the standard set: each furnished
    building's ground storey cut out on its own, its front and left walls
    and what is over its ceiling cut away, seen from the front left (rooms
    for the first, rooms_<name> for each other building), the same for each storey above that has furniture
    (rooms_upstairs, rooms_storey3, ...), each storey above cut out on its
    own, and a plan of the ground storey cut at floor +2 (rooms_plan), as
    ROOMS.md draws a room. None for a site with no furniture."""
    have = furnished(b)
    if not have:
        return []
    out = []
    on = lambda o, k: any(t.storey == k for _, t in o.furniture)   # noqa: E731
    ground = [o for o in have if on(o, 0)]
    for o in ground:                                  # each building's rooms cut out on their own
        x = o.box
        name = 'rooms' if o is ground[0] else 'rooms_' + o.title.replace(' ', '_')
        clip = {'y': (None, ground_top(o)), 'z': (x.z0 + 1, x.z1), 'x': (x.x0 + 1, x.x1)}
        out.append(View(name, ('iso', 'front-left'),
                        f"{title}: inside the {o.title or 'house'}, its front and left walls and the ceiling cut away",
                        only(inside_box(furniture_labels(b, {0}), x), name, own=True), {'clip': clip}))
    if ground:
        x0 = min(o.box.x0 for o in ground)
        x1 = max(o.box.x1 for o in ground)
        z0 = min(o.box.z0 for o in ground)
        b0 = min(o.box.base for o in ground)
        out.append(View('rooms_plan', ('ortho', 'top'), f'{title}: plan of the rooms, cut at floor +2',
                        only(furniture_labels(b, {0}), 'rooms_plan', own=True),
                        {'clip': {'y': (None, b0 + 1), 'x': (x0 - 1, x1 + 1),
                                  'z': (z0 - 1, max(o.box.z1 for o in ground) + 1)}}))
    for k in sorted({t.storey for o in have for _, t in o.furniture} - {0}):
        for o in [o for o in have if on(o, k)]:
            x = o.box
            name = 'rooms_upstairs' if k == 1 else f'rooms_storey{k + 1}'
            if len([q for q in have if on(q, k)]) > 1:
                name += '_' + (o.title or 'house').replace(' ', '_')
            clip = {'y': (x.storey_base(k) - x.thick, x.storey_base(k) + x.height_of(k) - 1),
                    'z': (x.z0 + 1, x.z1), 'x': (x.x0 + 1, x.x1)}
            what = 'upstairs' if k == 1 else f'storey {k + 1}'
            out.append(View(name, ('iso', 'front-left'),
                            f"{title}: the {o.title or 'house'} {what}, cut out on its own, its front wall cut away",
                            only(inside_box(furniture_labels(b, {k}), x), name, own=True), {'clip': clip}))
    return out


def walls_cut(b):
    """(y, what it passes through) of the cut across the ground storey's
    walls: the lowest row of its windows (in any wall, the ground storey
    only: a tier above has walls of its own), else the row over the floor;
    what: 'door and windows', 'windows', 'door' or ''."""
    x, w = b.box, b.windows
    top = x.storey_base(1) if x.storeys > 1 else x.top + 1
    spans = []                                        # (lowest row, rows tall) of each window and slit
    if w:
        spans = [(c[1], w.heights.get(tuple(c), w.of(0, 'tall'))) for c in w.cells]
        for sl in w.wall_slits:                       # a wall's slits of their own: every row of them
            spans += [(x.base + r, sl.tall or w.of(0, 'tall')) for r in sl.rows]
    spans = [sp for sp in spans if x.base <= sp[0] < top]
    cy = min(spans)[0] if spans else x.base + 1
    door = any(dy <= cy <= dy + 1 for _, dy, _ in (b.door.cells if b.door else ()))
    win = any(y0 <= cy < y0 + tall for y0, tall in spans)
    return cy, ' and '.join(word for word, ok in (('door', door), ('windows', win)) if ok)


def close_ups(b, s, title, only):
    """The views of one feature each (not in the standard set)."""
    x, out = b.box, []

    def add(name, camera, what, labs, **options):
        out.append(View(name, camera, f'{title}: {what}', labs, options, standard=False))

    if b.stairs and b.stairs.winding:                 # cut in half from top to bottom: the way round
        zmid = (x.z0 + x.z1) // 2
        add('inside', ('iso', 'front-right'), 'the back left quarter, the rest and the roof cut away',
            only(T.inside_labels(b), 'inside', own=True),
            clip={'z': (zmid + 1, None), 'x': (None, (x.x0 + x.x1) // 2), 'y': (None, x.top)})
        add('upper', ('ortho', 'top'), 'plan of the floor between storeys, cut out on its own',
            only(T.upper_labels(b), 'upper', own=True),
            clip={'y': (x.storey_base(1) - 1, x.storey_base(1) - 1)})
    elif b.stairs and b.stairs.outside:               # cut along the left flight, seen from the right
        sx = min(c[0] for c in b.stairs.cells)
        cut = only(T.outside_stairs_labels(b, 'stairs'), 'stairs', own=True)
        add('stairs', ('ortho', 'right'), 'cut along the left outside stairs, seen from the right', cut,
            clip={'x': (None, sx)})
    elif b.stairs:                                    # the front wall and upper storey cut away
        add('inside', ('iso', 'front-left'), 'inside the ground storey, front and left walls and floor above cut away',
            only(T.inside_labels(b), 'inside', own=True),
            clip={'y': (None, x.storey_base(1) - 2), 'z': (x.z0 + 1, None), 'x': (x.x0 + 1, None)})
        add('upper', ('ortho', 'top'), 'plan of the floor between storeys, cut out on its own',
            only(T.upper_labels(b), 'upper', own=True),
            clip={'y': (x.storey_base(1) - 1, x.storey_base(1) - 1)})
    c = b.chimney
    if c and c.fire and not c.inside:                 # the hearth, from inside: the walls in front cut away
        clip = {'y': (x.base - 1, x.storey_base(1) - 2), 'z': (x.z0 + 1, x.z1 + 1), 'x': (x.x0 - 1, x.x1 + 1)}
        if c.wall in ('left', 'right'):
            clip['x'] = (x.x0 - 1, x.x0 + 2) if c.wall == 'left' else (x.x1 - 2, x.x1 + 1)   # a slice by the wall
        add('hearth', ('iso', 'front-right' if c.wall == 'left' else 'front-left'),
            'the hearth from inside, a slice by its wall', only(T.hearth_labels(b), 'hearth', own=True), clip=clip)
    if c and c.inside:                                # cut through the stack, seen from the front
        add('chimney', ('ortho', 'front'), 'cut through the chimney, seen from the front',
            only(T.chimney_labels(b), 'chimney', own=True), clip={'z': (c.z, None)})
    if (b.windows and b.windows.arched) or (b.door and b.door.arched):   # the front wall, close up (its
        add('arch', ('ortho', 'front'), 'the front wall on its own',     # recessed panels' face too)
            T.on_edges(only(T.arch_labels(b), 'arch', own=True)),
            clip={'z': (x.z0, x.z0 + (x.panels or 0)), 'y': (x.base, x.top + 1), 'x': (x.x0, x.x1)})
    if b.patio and b.patio.side != 'front':           # cut across the side patio, from the front
        zcut = (x.z0 + x.z1) // 2
        add('side', ('ortho', 'front'), 'cut across the patio, seen from the front',
            only(T.side_patio_section_labels(b, zcut), 'side', own=True), clip={'z': (zcut, None)})
    elif b.patio or b.balcony or x.jetty:             # cut through the door, from the left
        add('side', ('ortho', 'left'), 'cut through the door, seen from the left',
            only(T.side_labels(b), 'side', own=True), clip={'x': ((x.x0 + x.x1) // 2, None)})
    for place in ('left', 'right'):                   # a side door: the elevation from its side
        if b.door and place in b.door.at:
            add(place, ('ortho', place), f'{place} elevation', only(T.door_side_labels(b, place), place, own=True),
                clip={'z': (x.z0 - 3, x.z1 + 3)})
    for place in b.door.up if b.door else ():        # a door upstairs: the elevation of its wall
        if place != 'front' and place not in b.door.at:
            add(place, ('ortho', place), f'{place} elevation',
                T.on_edges(only(T.upper_door_labels(b, place), place, own=True)))
    if b.tower and b.tower.outside:                   # the ground storey cut, from above: the doorway
        add('plan', ('ortho', 'top'), "plan of the ground storey's walls, cut through the doors",
            only(T.tower_plan_labels(b), 'plan', own=True), clip={'y': (x.base, x.base + 1)})
    if b.openings and not (b.tower and b.tower.outside):   # the ground storey cut, from above: the opening
        add('plan', ('ortho', 'top'), "plan of the ground storey's walls, cut through the opening",
            only(T.opening_plan_labels(b), 'plan', own=True), clip={'y': (None, x.base + 1)})
        add('opening', ('iso', 'front-left'), 'the opening, the house in front of it cut away',
            only(T.opening_cut_labels(b), 'opening', own=True),
            clip={'z': (min(z for _, _, wall, _ in b.openings for _, z in wall), None)})
    f = b.frontispiece
    if f and f.cells:                                 # the frontispiece close up, and cut through its passage
        (x0, x1), (zf, zb), y0 = f.cells['x'], f.cells['z'], x.base
        top = y0 + max(f.tall, f.tower_tall) + 2
        add('frontispiece', ('ortho', 'front'), 'the frontispiece on its own, from the front',
            T.on_edges(only(T.frontispiece_labels(b, 'front'), 'frontispiece', own=True)),
            clip={'x': (x0 - 2, x1 + 2), 'y': (y0 - 1, top), 'z': (zf, zb)})
        if f.passage:
            xs = sorted({px for px, _ in f.cells['passage']})
            xm, zs = xs[len(xs) // 2], [pz for _, pz in f.cells['passage']]
            cut = [L(f'Passage: z = {zf} to {max(zs)}, through the frontispiece and the front wall',
                     (xm + 0.5, y0 + f.passage[1] - 0.5, (zf + max(zs) + 1) / 2), side='right')]
            if f.portcullis:
                cut.append(L(f'Portcullis {f.portcullis}, a block in (z = {zf + 1})',
                             (xm + 0.5, y0 + 0.5, zf + 1.5), side='left'))
            if f.doors_in:
                cut.append(L(f'Doors {f.doors_in} in (z = {zf + f.doors_in})',
                             (xm + 0.5, y0 + 1, zf + f.doors_in + 0.5), side='right'))
            add('passage', ('ortho', 'left'), 'cut through the passage, seen from the left',
                unique(cut + extra_labels(s, 'passage')),
                clip={'x': (xm, None), 'y': (y0 - 1, top), 'z': (zf - 2, max(zs) + 3)})
    return out


def top_block(world, dx=0, last=False):
    """The highest block of a world (the first in x, z order among the
    highest; with `last`, the last in x), as a label's point: a leader to it
    always meets a block."""
    cells = world.items() if hasattr(world, 'items') else world   # a World, or (point, block) pairs
    x, y, z = min((p for p, _ in cells), key=lambda p: (-p[1], -p[0] if last else p[0], p[2]))
    return (x + dx + 0.5, y + 1, z + 0.5)


def python_world(spec):
    """Call the comparison's 'file.py:function' (relative to its sidecar's
    folder) -> the World it returns."""
    file, _, func = spec['python'].partition(':')
    path = os.path.normpath(os.path.join(spec['folder'], file))
    mod = _HOOKS.get(path)
    if mod is None:
        sp = importlib.util.spec_from_file_location('mason_compare_' + re.sub(r'\W', '_', path), path)
        mod = _HOOKS[path] = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(mod)
    world = getattr(mod, func or 'world')()
    return world[0] if isinstance(world, tuple) else world


def compare_view(b, s, title):
    """The building (right) beside the World a Python function builds (left), same
    camera; on a site more than twice as wide as deep, behind it instead."""
    spec = s.compare
    other = os.path.normpath(os.path.join(spec['folder'], spec['mason'])) if spec.get('mason') else None

    def make():
        py = load(other).world if other else python_world(spec)
        gap = spec.get('gap', PAIR_GAP)
        long_ = b.site.width > 2 * b.site.depth       # a long site (a bridge, a strip): Mason behind, not beside
        dx, dz = (0, b.site.depth + gap) if long_ else (b.site.width + gap, 0)
        w = World()
        for (x, y, z), blk in py.items():
            w.put(x, y, z, blk.name, **blk.props)
        low = None if spec.get('underground') else -1  # the plots side by side, above ground
        mine = World()
        for (x, y, z), blk in b.world.items():
            if low is None or y >= low:
                mine.put(x, y, z, blk.name, **blk.props)
                w.put(x + dx, y, z + dz, blk.name, **blk.props)
        tx, ty, tz = top_block(mine, last=long_)      # behind: its right end, the leader clear of the front one
        left = [(p, blk) for p, blk in py.items() if p[0] < b.site.width / 4] if long_ else None
        name = spec.get('label', f'Mason: {os.path.basename(other)}' if other else 'Python')
        labs = [L(name, top_block(left or py), side='left'),   # in front: its left end
                L(spec.get('mine', f'Mason: {os.path.basename(s.path)}'), (tx + dx, ty, tz + dz), side='right')]
        return w, [p for lb in labs for p in T.split_long(lb)]

    what = s.title.split(' in Mason')[0]
    head = spec.get('title', f'{what}: beside {os.path.basename(other)}' if other else
                    f'{what}: the Python {what[:1].lower() + what[1:]} and the same form in Mason')
    return View('compare', ('iso', spec.get('camera', 'front-' + T.iso_side(b))), head, make=make)


def pair_view(b, s, parent_path, parent, title):
    """A theme example built on another ('the theme 2 house') in another
    theme, turning the theme's marks off ('not weathered') or swapping its
    blocks ('swap:'): both houses on their sites side by side, the other on
    the left (-x: seen from the front, drawn on the right). None otherwise."""
    nots = [word for word, said in b.said.items() if re.search(r'\bnot\b', said)]
    a = parent
    swapped = 'swap' in b.said
    if not a or a.theme == b.theme and not nots and not swapped:
        return None

    def make():
        w, dx = World(), b.site.width + PAIR_GAP
        for (x, y, z), blk in a.world.items():
            w.put(x, y, z, blk.name, **blk.props)
        for (x, y, z), blk in b.world.items():
            w.put(x + dx, y, z, blk.name, **blk.props)
        if a.theme == b.theme and swapped:            # the theme's blocks on the left, swapped on the right
            x = b.box
            labs = [L(f'theme: {a.theme}  ({os.path.basename(parent_path)})',
                      (x.x0 + 0.5, a.roof.ridge_y + 1, x.z0 + 2.5), side='left'),
                    L(f"{b.words['swap']}: {b.said['swap']}", (x.x1 + dx + 1, x.base + 2.5, (x.z0 + x.z1 + 1) / 2),
                      side='right')]
        elif a.theme != b.theme:
            labs = [L(f'theme: {h.theme}  ({os.path.basename(p)})', (h.box.x0 + off + 0.5, h.roof.ridge_y + 1,
                                                                     h.box.z0 + 2.5), side=side)
                    for h, p, off, side in ((a, parent_path, 0, 'left'), (b, s.path, dx, 'right'))]
        else:                                         # the marks: the theme's on the left, turned off on the right
            x = b.box
            at = {'walls': (x.x0 + 0.5, x.base + 2.5, x.z0), 'roof': (x.x0 + 1.5, b.roof.ridge_y - 1.5, x.z0)}
            labs = [L(f'{word} (theme): {a.themed[word]}', at[word], side='left')
                    for word in nots if word in a.themed and word in at]
            labs += [L(f'{word}: {b.said[word]}', (at[word][0] + dx, *at[word][1:]), side='right')
                     for word in nots if word in at]
        return w, labs

    say = (f"{os.path.basename(parent_path)} (left) and the same house with its blocks swapped (right)"
           if a.theme == b.theme and swapped else 'the same lines in two themes' if a.theme != b.theme else
           f"{os.path.basename(parent_path)} (left) and the theme's marks turned off (right)")
    return View('pair', ('iso', 'front-left'), f'{title}: {say}', make=make)


def select(views, wanted):
    """The views asked for: 'standard', 'all', or a list of names (and
    'standard', 'all' or 'plans', every plan_ view, in it)."""
    names = [wanted] if isinstance(wanted, str) else list(wanted)
    every = 'all' in names
    std = 'standard' in names
    plans, cutaways = 'plans' in names, 'cutaways' in names
    return [v for v in views if every and not v.by_name or (std and v.standard) or v.name in names or
            (plans and v.name.startswith('plan_')) or (cutaways and v.name.startswith('cutaway_'))]


def slug(name):
    """An other building's name as a view's: 'the barn' -> 'the_barn'."""
    return re.sub(r'[^a-z0-9]+', '_', name.lower()).strip('_')


def draw(b, v, path, layout=None):
    """Render the view `v` of the Build `b` to the PNG at `path` (`layout`:
    an optional list the drawn labels are appended to, see render.render)."""
    if v.camera[0] == 'sheet':
        return draw_sheet(b, v, path)
    world, labs = v.make() if v.make else (b.world, v.labels)
    tidied = any(lb.free for lb in labs)              # a standard view tidy.py arranged
    as_written = v.options.get('as_written')          # a cut's labels kept on the sides written
    if not tidied and not as_written:                 # the others start on the sides written, and move
        labs = [replace(lb, free=True) for lb in labs]   # where that leaves fewer crossings and shorter leaders over the build
    kind, corner = v.camera
    opts = dict(v.options)
    if opts.get('drop'):                              # blocks a cut would leave floating (cut_strays)
        world = without(world, opts.pop('drop'))
    opts.pop('drop', None)
    opts.pop('as_written', None)
    yaw, pitch = opts.pop('yaw', None), opts.pop('pitch', None)
    if kind == 'iso':
        turn = dict(({'yaw': yaw} if yaw else {}), **({'pitch': pitch} if pitch else {}))
        cam = iso(corner, **turn)
        opts.setdefault('style', Style(ao=0.3))   # a cut's own style, if it gives one
    else:
        cam, opts['ruler'], opts['grid'] = ortho(corner), True, True
    if getattr(b, 'mirror_view', False):              # placed mirrored: drawn as the 3D files place it
        cam = mirrored(cam)
    if kind != 'iso':
        off = opts.pop('in_game', None)
        if off:                                       # each ruler's axis, its number the in-game one
            from ..render import _axis
            ha, va = _axis(cam.right)[0], _axis(-cam.down)[0]
            opts['ruler_hmap'], opts['ruler_vmap'] = (lambda n: n + off[ha]), (lambda n: n + off[va])
    opts.pop('in_game', None)
    render(world, cam, path, title=v.title or None, labels=labs, min_long_side=long_side(world, v, labs), layout=layout,
           refine=False if as_written else True, **opts)


WIDE = 48                        # blocks across past which a picture grows with the build
PX_WIDE = 12                     # px a block a wide build keeps between the label columns
LONGEST = 3200                   # px: the longest side a wide build grows to


def long_side(world, v, labs):
    """The picture's long side: T.canvas's, or for a build more than WIDE
    blocks across the view (a long site, a cliff dock, a path showcase),
    wide enough to keep it about PX_WIDE px a block beside the label columns."""
    base = T.canvas(labs)
    clip = v.options.get('clip') or {}
    pts = [k for k, _ in (world.clipped(**clip) if clip else world).items()]
    if not pts:
        return base
    span = lambda i: max(p[i] for p in pts) - min(p[i] for p in pts) + 1   # noqa: E731
    kind, corner = v.camera
    across = ((span(0) + span(2)) * 0.87 if kind == 'iso' else
              span(2) if corner in ('left', 'right') else span(0))
    if across <= WIDE:
        return base
    from ..render import COL_GAP, LABEL_MAX_W                 # a column: one wrapped label box at most
    cols = sum(min(18 * max([len(lb.text) for lb in labs if lb.side == side] or [0]), LABEL_MAX_W + 24 + COL_GAP)
               for side in ('left', 'right'))
    return int(min(LONGEST, max(base, cols + PX_WIDE * across)))
