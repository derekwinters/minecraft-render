"""Mason views -> blockrender renders.

    iso front-left        isometric, from the front on the viewer's left (also
                          front-right, back-left, back-right); "yaw N", "pitch N"
    plan level N          top view cut just above level N, front at the bottom
                          (the same orientation as a plan grid)
    cutaway level N       iso front-left, looking down steeply, everything above
                          level N + 2 off
    cutaway room NAME     the same camera, cut to show one room's floor: everything
                          above the room's walking level + 1 off, and its walls and
                          partitions cut down to one row, so what stands on its
                          floor (beds, chests, candles) shows over them
    front / back / left / right / east / ...   an elevation seen from that side
    section x N           an elevation from the low-x side, x below N cut away
                          (also section z N)
"""
import os

import numpy as np

from ..render import Camera, L, ISO_VIEWS, iso, ortho, render, Style
from ..world import World
from .space import VEC

CUTAWAY_PITCH = 58          # a cutaway looks down steeply, over the cut walls
LIB_SIDE = {'-z': 'front', '+z': 'back', '-x': 'left', '+x': 'right'}


def slug(words):
    """'plan level -6' -> 'plan_m6'; 'iso front-left yaw 30' -> 'iso_front_left'."""
    _, words = _opts(words, ('yaw', 'pitch'))
    out = []
    for w in words:
        if w == 'level':
            continue
        w = w.replace('-', 'm', 1) if w.lstrip('-').isdigit() and w.startswith('-') else w
        out.append(w.replace('-', '_'))
    return '_'.join(out)


def _opts(words, keys):
    o, rest, i = {}, [], 0
    while i < len(words):
        if words[i] in keys and i + 1 < len(words):
            o[words[i]] = float(words[i + 1])
            i += 2
        else:
            rest.append(words[i])
            i += 1
    return o, rest


def camera(words, res, node):
    """(camera, clip) for one view phrase."""
    fr = res.frame
    o, w = _opts(words, ('yaw', 'pitch'))
    kind = w[0]
    if kind in ('iso', 'cutaway'):
        if kind == 'cutaway':
            corner, level = 'front-left', None
            if len(w) >= 3 and w[1] == 'level':
                level = int(w[2])
            elif len(w) >= 3 and w[1] == 'room':
                level = None                      # cutaway_world() cuts the world instead
            else:
                raise node.error('write "cutaway level N" or "cutaway room <name>"')
        else:
            if len(w) != 2:
                raise node.error(f'"{" ".join(words)}": write "iso front-left" (or front-right, '
                                 f'back-left, back-right)')
            corner = w[1]
        try:
            a, b = corner.split('-')
            da, db = fr.dir(a, node, flat=True), fr.dir(b, node, flat=True)
        except ValueError:
            raise node.error(f'iso: "{corner}" is not a corner like front-left') from None
        vx = VEC[da][0] + VEC[db][0]
        vz = VEC[da][1] + VEC[db][1]
        lib = [k for k, v in ISO_VIEWS.items() if v == (vx, vz)]
        if not lib:
            raise node.error(f'iso: "{corner}" is not a corner')
        pitch = o.get('pitch', CUTAWAY_PITCH if kind == 'cutaway' else None)
        cam = iso(lib[0], yaw=o.get('yaw', 45.0), **({'pitch': pitch} if pitch else {}))
        clip = {'y': (None, level + 2)} if kind == 'cutaway' and level is not None else None
        return cam, clip
    if kind == 'plan':
        if len(w) != 3 or w[1] != 'level':
            raise node.error('write "plan level N"')
        level = int(w[2])
        right = np.array([VEC[fr.right][0], 0, VEC[fr.right][1]], float)
        down = np.array([VEC[fr.front][0], 0, VEC[fr.front][1]], float)
        cam = Camera(f'ortho-top-{fr.front}', right, down, np.array([0.0, -1.0, 0.0]),
                     side_shade=1.0)
        return cam, {'y': (None, level + 1)}
    if kind == 'section':
        if len(w) != 3 or w[1] not in ('x', 'z'):
            raise node.error('write "section x N" or "section z N"')
        n = int(w[2])
        if w[1] == 'x':
            return ortho('left'), {'x': (n, None)}
        return ortho('front'), {'z': (n, None)}
    d = fr.dir(kind, node, flat=True)
    return ortho(LIB_SIDE[d]), None


def cutaway_room(res, words, node=None):
    """The room a "cutaway room NAME" view names, or None for any other view;
    raises the node's error when there is no such room."""
    _, w = _opts(words, ('yaw', 'pitch'))
    if len(w) < 3 or w[:2] != ['cutaway', 'room']:
        return None
    name = ' '.join(w[2:])
    sp = res.spaces.get(name)
    if sp is None or sp.kind != 'room':
        rooms = [k for k, v in res.spaces.items() if v.kind == 'room']
        msg = f'cutaway room {name}: no room "{name}"; the rooms are: {", ".join(rooms) or "none"}'
        if node is not None:
            raise node.error(msg)
        raise ValueError(msg)
    return sp


def cutaway_world(world, sp):
    """The world cut for a room cutaway: nothing above the room's walking level
    + 1, and the room's walls and partitions only one row high."""
    y0 = sp.box.y0
    rim = set(sp.box.perimeter())
    out = World()
    out.blocks = {(x, y, z): b for (x, y, z), b in world.blocks.items()
                  if y <= y0 + 1 and not (y == y0 + 1 and ((x, z) in rim
                                                           or (x, y, z) in sp.partitions))}
    return out


def render_views(res, out='out', only=None, label_size=26):
    """Render every view of a compiled Result; returns the paths written."""
    paths = []
    name = res.name + (f'_{res.variant.replace("-", "_")}' if res.variant else '')
    note = (f'compiled from {os.path.basename(res.path or "")}: {len(res.world.blocks)} blocks, '
            f'sha256 {res.hash()[:12]}')
    st = Style(label_size=label_size, label_gap=14)
    os.makedirs(out, exist_ok=True)
    for words, node in res.views:
        key = ' '.join(words)
        if only and key not in only:
            continue
        cam, clip = camera(words, res, node)
        room = cutaway_room(res, words, node)
        world = cutaway_world(res.world, room) if room is not None else res.world
        auto = words[0] in ('plan', 'cutaway')   # sides go by position on the picture
        labels = [L(t, pt, 'auto' if auto else side) for t, pt, side, views, _ in res.labels
                  if views is None or key in views]
        path = os.path.join(out, f'{name}_{slug(words)}.png')
        title = f'{res.title or res.name}: {key}'
        render(world, cam, path, labels=labels, title=title, note=note, clip=clip,
               compass=res.frame.rose(), front=res.frame.front, style=st)
        paths.append(path)
    return paths
