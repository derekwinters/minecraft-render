"""Tidy the labels of a building's standard pictures, so each stays readable.

The iso view and the front elevation label nearly the same parts (labels.py
gives both the file's lines). On a busy building that is thirty labels a
picture, and their leaders cross the building and each other. `arrange`
runs after pictures.py has planned the views, and in each pair of views
that share a part (by the file line it quotes, `labels.label_word`):

1. hidden: a part whose point is hidden in one view (a block stands
   between it and the viewer, `render.point_hidden`) is left out of that
   view when the other view shows it in sight;
2. cap: while a view has more than CAP_SIDE rows a side (2 x CAP_SIDE in
   all), it hands a part the other view shows better to that view: the
   iso hands on the parts seen face on (FACE_ON: windows, corners, walls,
   ...), the front the parts seen in depth (DEPTH: the yard, the cellar,
   the chimney, the roof, ...), in that order; a part is never left out of
   both, and the site, the box and the door stay in the iso;
3. sides: every standard view's labels go to the column on the side their
   point falls (`render.choose_sides`), the columns kept about as long, so
   a leader rarely crosses the building to reach a label on the far side;
   each label is marked free, and once the picture is drawn the renderer
   moves a free label to the other column when that leaves fewer crossing
   leaders and less leader over the building (`render.refine_sides`).

Nothing here depends on the order of a set or dict: the same views give
the same labels.
"""
import numpy as np

from ..render import L, Label, choose_sides, point_hidden
from . import labels as T
from .captions import captioned, near

CAP_SIDE = 10                    # rows a label column holds before parts move to the other view
CROWD = 2.5                      # blocks on screen round a label's point it counts others in
CROWD_MOST = 3                   # labels whose points may stand that close; the later ones are left out
HIDDEN_SKIP = 1.5                # blocks from a label's point a block must be to hide it
FACE_ON = ('windows', 'corners', 'walls', 'storeys', 'jetty', 'trim', 'plan', 'foundation', 'base')
DEPTH = ('yard', 'cellar', 'chimney', 'theme', 'roof', 'dormers', 'wing', 'tower', 'at')
STAY = ('site', 'box', 'door')   # never handed on from the iso
PAIRS = (('iso', 'front', FACE_ON), ('front', 'iso', DEPTH))


def camera(v, b=None):
    from .pictures import view_camera
    return view_camera(v.camera, getattr(b, 'mirror_view', False))


def part(b, lb):
    """The file line a label belongs to ('windows', 'smokehouse roof'), or its text."""
    word = T.label_word(b, lb)
    if not word and lb.text.startswith('Band'):     # 'Band at y = 4': the walls' band
        word = 'walls'
    return word or lb.text


def base(word):
    """'smokehouse windows' -> 'windows'."""
    return word.rsplit(' ', 1)[-1]


def groups(b, labs, given=()):
    """[(part, [label])]: each run of pieces of one label as its caption
    (captions.py), with its part."""
    return [(w, [lb]) for w, lb, _ in captioned(b, labs, part, given)]


def ranks(b, labs, given=()):
    """{caption: 0 for the site, the box, the door and a sidecar's own label
    (`given`, their texts), 1 for a file line, 2 for a label worked out}."""
    return {lb.text: 0 if w in STAY or lb.text in given else 1 if line else 2
            for w, lb, line in captioned(b, labs, part, given)}


def rows(gs):
    return sum(len(g) for _, g in gs)


def seen(b, cam, gs, word):
    """Whether the view (camera `cam`, groups `gs`) shows `word` with its point in sight."""
    return any(w == word and not point_hidden(b.world, cam, g[0].at, HIDDEN_SKIP) for w, g in gs)


def drop_hidden(b, views, cams):
    """Step 1: leave out a part hidden in one view and in sight in its pair
    (`views`: {name: groups}, `cams`: {name: Camera})."""
    out = dict(views)
    for here, there, _ in PAIRS:
        if here not in out or there not in out:
            continue
        cam, other = cams[here], cams[there]
        mine, theirs = out[here], out[there]
        keep = [(w, g) for w, g in mine
                if w in STAY and here == 'iso' or not point_hidden(b.world, cam, g[0].at, HIDDEN_SKIP)
                or not seen(b, other, theirs, w)]
        out[here] = keep
    return out


def cap(views):
    """Step 2: hand parts on from a view over 2 x CAP_SIDE rows to its pair."""
    out = dict(views)
    for here, there, order in PAIRS:
        if here not in out or there not in out:
            continue
        while rows(out[here]) > 2 * CAP_SIDE:
            theirs = {w for w, _ in out[there]}
            can = [w for w, _ in out[here] if base(w) in order and w in theirs
                   and not (here == 'iso' and w in STAY)]
            if not can:
                break
            word = min(can, key=lambda w: (order.index(base(w)), ' ' in w))   # own lines before the others'
            out[here] = [(w, g) for w, g in out[here] if w != word]
    return out


def limit(gs, most=2 * CAP_SIDE):
    """At most `most` labels: the last ones said left out first, never the site, the box or the door."""
    gs = list(gs)
    while rows(gs) > most:
        i = next((i for i in range(len(gs) - 1, -1, -1) if gs[i][0] not in STAY), None)
        if i is None:
            break
        del gs[i]
    return gs


def uncrowd(pairs, cam, rank):
    """[(part, Label)] with at most CROWD_MOST points in any CROWD blocks on
    screen, so leaders don't fan into one spot: in a crowd, a label Mason
    worked out goes before a file line, a later line before an earlier,
    and the site, the box and the door stay (`rank`: tidy.ranks)."""
    def rank_of(lb):
        return rank.get(lb.text, rank.get(lb.text.split('; ')[0], 2))
    order = sorted(range(len(pairs)), key=lambda i: (rank_of(pairs[i][1]), i))
    kept, spots = set(), []
    for i in order:
        word, lb = pairs[i]
        x, y, _ = cam.project(lb.at)
        close = sum(abs(sx - x) <= CROWD and abs(sy - y) <= CROWD for sx, sy in spots)
        if close >= CROWD_MOST and rank_of(lb):
            continue
        kept.add(i)
        spots.append((x, y))
    return [p for i, p in enumerate(pairs) if i in kept]


def built_bounds(world):
    """The bounds of the blocks from the ground up (y >= 0), not the site's
    grass: the columns part about the building, not the middle of its plot."""
    pts = np.array([p for p in world.blocks if p[1] >= 0] or list(world.blocks), int)
    return tuple(pts.min(0)), tuple(pts.max(0))


def sided(v, world, b=None):
    """Step 3: the view's labels, each in the column on its point's side."""
    labs = v.labels
    if not labs:
        return labs
    cam = camera(v, b)
    lo, hi = built_bounds(world)
    corners = np.array([(x, y, z) for x in (lo[0], hi[0] + 1) for y in (lo[1], hi[1] + 1)
                        for z in (lo[2], hi[2] + 1)], float)
    xs = corners @ cam.right
    free = [L(lb.text, lb.at) for lb in labs]
    sides = choose_sides(free, cam, (xs.min() + xs.max()) / 2, xs.max() - xs.min())
    out = [Label(lb.text, lb.at, s, True) for lb, s in zip(labs, sides)]   # free: render may move them
    return T.on_edges(out) if v.name == 'front' else out


def arrange(b, views, given=()):
    """Caption every view's labels and tidy the standard views' (pictures.View), in place
    (`given`: the texts of the sidecar's own labels, which rank with the file's lines)."""
    std = {v.name: v for v in views if v.standard and not v.make}
    rank = {}
    for v in views:
        if not v.make:
            rank.update(ranks(b, v.labels, given))
    every = {v.name: groups(b, v.labels, given) for v in views if not v.make}
    shared = {n: every[n] for n in ('iso', 'front') if n in std}
    every.update(cap(drop_hidden(b, shared, {n: camera(std[n], b) for n in shared})))
    for v in views:
        if v.make or v.options.get('as_written'):     # a sidecar's cut with its labels as written: every one kept
            continue
        kept = uncrowd(near([(w, lb) for w, g in every[v.name] for lb in g], camera(v, b)), camera(v, b), rank)
        v.labels = [lb for _, g in limit([(w, [lb]) for w, lb in kept]) for lb in g]
    for v in std.values():
        v.labels = sided(v, b.world, b)
    return views
