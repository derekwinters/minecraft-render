#!/usr/bin/env python3
"""Plain-text top-down map of a modular-castle ward, from its project file(s).

    python scenes/jarngard/ward_map.py                  # base v10 ward + the default branches' buildings
    python scenes/jarngard/ward_map.py a.json b.json    # just these files, later overlays earlier
    python scenes/jarngard/ward_map.py --branches       # base file + default branches (explicit)
    python scenes/jarngard/ward_map.py scenes/greymantle/wards/v10_ward.json --branches origin/foo origin/bar

Stdlib only. Layers: buildings merge by id; a later building claiming a plot
replaces whatever earlier building held that plot (armory replaces open_fcl).
Branch files are read with `git show <branch>:scenes/greymantle/wards/v10_ward.json`
and only their entries that differ from the base file are overlaid (so a
branch cut before another branch's work cannot put the old plot buildings back).

The design -> world transform is a copy of castlekit.ward.Ward.xz(). Tower and
gatehouse footprints come from the building forms, so they need the castlekit
package importable (and its Pillow/numpy deps); without it only the curtain
ring and plots are mapped and the towers are listed by position only.

Addresses. Every building (plot buildings, free plots, gatehouse, towers, the four curtain walls)
gets a chunk address derived from its world footprint: the chunk of its min-X/min-Z corner
("167,-14"), plus a sub-position when it spans chunks ("168,-14 (+1 chunk S)"), and a separate
"chunks covered" list. Each entry of `buildings` in the ward JSON may carry an optional "address"
key that is shown beside the derived chunk address (it never replaces it in the output):
    "address": "12 Mason Row"
    "address": {"street": "Mason Row", "number": 12, "chunk": "168,-14"}   # any keys; "chunk" is
                                                      # shown as a note if it differs from derived
It rides along through overlays (an overlay entry without its own address keeps the earlier one).
Paste corner = min X / lowest Y / min Z of the module (whole plot) or footprint, which is the
origin blockrender.export writes into the litematic/.nbt (the min corner of the exported blocks).
"""
import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
GREY = os.path.join(os.path.dirname(HERE), 'greymantle')   # the greymantle style: kits and data
BASE = os.path.join(GREY, 'wards', 'v10_ward.json')     # ward 1's file stays with the style's data
REL = 'scenes/greymantle/wards/v10_ward.json'
DEFAULT_BRANCHES = []      # the kitchen, stonemason, armory and enchant tower branches are merged into main and
                           # claimed in the base file; name branches with --branches to overlay new work
CHUNK = 16
QUARTERS = {'N': 0, 'E': 1, 'S': 2, 'W': 3}
SPEC_NOTE = {'gate_court': 'gate court', 'fountain': 'courtyard fountain',
             'open_plot': 'open plot', 'stable': 'stable (2 plots)',
             'food_farm': 'food farm (placeholder)', 'animal_farm': 'animal farm (placeholder)',
             'lava_house': 'smelting hall', 'farmhouse_cottage': 'farmhouse cottage'}
VARIANT_NOTE = {('gate_court', 'fountain'): 'court + fountain'}


# ----------------------------------------------------------------- loading
def clean(v):
    """Drop "_" comment keys, unwrap {"value": ...} measurements (as castlekit.specs.clean)."""
    if isinstance(v, dict) and 'value' in v and set(v) <= {'value', 'source', 'note'}:
        return clean(v['value'])
    if isinstance(v, dict):
        return {k: clean(x) for k, x in v.items() if not k.startswith('_')}
    if isinstance(v, list):
        return [clean(x) for x in v]
    return v


def read_file(path):
    with open(path) as f:
        return clean(json.load(f))


def read_branch(branch):
    out = subprocess.run(['git', '-C', REPO, 'show', f'{branch}:{REL}'],
                         capture_output=True, text=True)
    if out.returncode:
        sys.exit(f'git show {branch}:{REL} failed: {out.stderr.strip()}')
    return clean(json.loads(out.stdout))


def deep_merge(a, b):
    if isinstance(a, dict) and isinstance(b, dict):
        return {**a, **{k: deep_merge(a[k], v) if k in a else v for k, v in b.items()}}
    return b


def overlay(ward, layer, label, only_new=None, unplaced=()):
    """Merge `layer` (a cleaned ward dict) into `ward`. only_new: the base's
    buildings by id; layer entries whose id exists in the base are skipped, and so are
    entries that claim a plot held by a base building (base ids and plots win)."""
    rest = {k: v for k, v in layer.items() if k != 'buildings'}
    if only_new is None:
        ward.update(deep_merge({k: v for k, v in ward.items() if k != 'buildings'}, rest))
    bl = ward['buildings']
    for b in layer.get('buildings', []):
        if (only_new is not None and b['id'] in only_new) or b['id'] in unplaced:
            continue
        if only_new is not None and b.get('spec') == 'open_plot':
            continue                  # a branch's free plots are stale: the base file owns the free plots
        if only_new is not None and 'plots' in b:
            held = {tuple(q) for o in only_new.values() if o['spec'] != 'open_plot'
                    for q in o.get('plots', [])}
            if held & {tuple(q) for q in b['plots']}:
                continue                  # plot belongs to a base building
        b = dict(b, _from=label)
        if 'plots' in b:                       # replaces any other building on its plots
            claimed = {tuple(q) for q in b['plots']}
            for old in [o for o in bl if o['id'] != b['id'] and 'plots' in o
                        and claimed & {tuple(q) for q in o['plots']}]:
                ward.setdefault('_replaced', []).append((b['id'], old['id'], old['_from']))
                bl.remove(old)
        for k, old in enumerate(bl):
            if old['id'] == b['id']:
                if 'address' in old and 'address' not in b:
                    b['address'] = old['address']
                bl[k] = b
                break
        else:
            bl.append(b)


def load(files, branches):
    ward = None
    base_ids = None
    for f in files:
        layer = read_file(f)
        label = os.path.basename(f)
        if ward is None:
            ward = dict(layer, buildings=[dict(b, _from=label) for b in layer['buildings']])
            base_ids = {b['id']: b for b in layer['buildings']}
        else:
            overlay(ward, layer, label, unplaced=set(ward.get('unplaced', [])))
    for br in branches:
        overlay(ward, read_branch(br), br.replace('origin/claude/', '').replace('origin/', ''),
                only_new=base_ids if base_ids is not None else {},
                unplaced=set(ward.get('unplaced', [])))
    return ward


# ----------------------------------------------------------------- geometry
class Geo:
    """Ward geometry and the design -> world transform (copy of Ward.xz)."""

    def __init__(self, d, first_file):
        self.d = d
        g = d['grid']
        self.plot, self.origin, self.n = g['plot'], tuple(g['origin']), tuple(g['plots'])
        self.border = g.get('border', 2)
        self.g = g['walk_level']
        out = d['curtain']['offset_out']
        x0, z0 = self.origin
        self.grid_box = (x0, x0 + self.plot * self.n[0] - 1, z0, z0 + self.plot * self.n[1] - 1)
        gb = self.grid_box
        self.ring = (gb[0] - out, gb[1] + out, gb[2] - out, gb[3] + out)
        self.w = d['world']
        self.quarter = QUARTERS[self.w['facing'].upper()]
        self.dy = self.w['walk_y'] - self.g
        self.boxes = self.ring_boxes(first_file)

    def plot_box(self, i, j):
        x0 = self.origin[0] + self.plot * i
        z0 = self.origin[1] + self.plot * j
        return x0, x0 + self.plot - 1, z0, z0 + self.plot - 1

    def xz(self, x, z):
        a = self.plot_box(*self.w['anchor_plot'])
        cx, cz = self.w['chunk']
        dx, dz = 2 * x - (a[0] + a[1]), 2 * z - (a[2] + a[3])
        for _ in range(self.quarter):
            dx, dz = -dz, dx
        return (dx + 2 * cx * CHUNK + CHUNK - 1) // 2, (dz + 2 * cz * CHUNK + CHUNK - 1) // 2

    def wbox(self, b):
        """Design box (x0, x1, z0, z1) -> world box (X0, X1, Z0, Z1), inclusive."""
        pa, pb = self.xz(b[0], b[2]), self.xz(b[1], b[3])
        return (min(pa[0], pb[0]), max(pa[0], pb[0]), min(pa[1], pb[1]), max(pa[1], pb[1]))

    def compass(self, dx, dz):
        v = (dx, dz)
        for _ in range(self.quarter):
            v = (-v[1], v[0])
        return {(0, -1): 'N', (1, 0): 'E', (0, 1): 'S', (-1, 0): 'W'}[v]

    def ring_boxes(self, first_file):
        """{id: design footprint box} of the gatehouse and ring towers, from the
        building forms via castlekit (best effort; {} if it cannot be imported)."""
        stem = os.path.splitext(os.path.basename(first_file))[0]
        sys.path[:0] = [GREY, REPO]
        try:
            from blockrender import World
            from castlekit.ward import Ward
            ward = Ward(stem)
            return {p['id']: ward.canvas(World(), p['id'], b).box(*b.footprint())
                    for p in ward.data['buildings'] if ward.kind_of(p['id']) != 'plot'
                    for b in [ward.building(p['id'])]}
        except Exception as e:                   # noqa: BLE001 - optional dependency
            print(f'(castlekit not importable, tower footprints unavailable: {e})', file=sys.stderr)
            return {}


def plot_of(d):
    """{(i, j): building} for plot buildings."""
    out = {}
    for b in d['buildings']:
        for q in b.get('plots', []):
            out[tuple(q)] = b
    return out


# ----------------------------------------------------------------- addresses
# Lowest design y of a module where it is below the pad (source: vision.workshop_module on the
# stonemason branch: the golem vault's lowest block is design y 0, i.e. 8 below the pad at y 8).
# enchant_tower: the octagon's footing course sits 1 below the pad (module y 0 vs walking level y 2,
# vision.enchant_module / put_module) -> design y 7 = Y 91.
# farmhouse_cottage: the storage cellar's floor slab under the sunken strip is 9 below the pad top
# (cottage_kit LOW - 2 = y -9 from the walking level) -> design y 0 = Y 84, as its own export.
LOW_DESIGN_Y = {'stonemason': 0, 'enchant_tower': 7, 'farmhouse_cottage': 0}


def chunk_addr(wb):
    """World box (X0, X1, Z0, Z1) -> (primary, covered, ncx, ncz). Primary = chunk of the min corner."""
    cx0, cx1, cz0, cz1 = wb[0] // CHUNK, wb[1] // CHUNK, wb[2] // CHUNK, wb[3] // CHUNK
    nx, nz = cx1 - cx0 + 1, cz1 - cz0 + 1
    sub = [('+%d chunk%s %s' % (n, '' if n == 1 else 's', c)) for n, c in ((nx - 1, 'E'), (nz - 1, 'S')) if n]
    primary = '%d,%d' % (cx0, cz0) + (' (%s)' % ', '.join(sub).replace(' chunks', '').replace(' chunk', '')
                                      if sub else '')
    rng = lambda a, b: str(a) if a == b else '%d..%d' % (a, b)    # noqa: E731
    covered = ('chunk ' if nx * nz == 1 else 'chunks ') + '%s,%s' % (rng(cx0, cx1), rng(cz0, cz1))
    return primary, covered


def override_text(b, derived_chunk):
    """The optional "address" field of a ward entry as text ('' if absent)."""
    a = (b or {}).get('address')
    if a is None or a == '':
        return ''
    if isinstance(a, dict):
        parts = [str(a[k]) for k in ('number', 'street') if k in a]
        parts += ['%s=%s' % (k, v) for k, v in a.items() if k not in ('number', 'street', 'chunk')]
        if 'chunk' in a and str(a['chunk']) != derived_chunk:
            parts.append('[chunk %s]' % a['chunk'])
        return ' '.join(parts)
    return str(a)


def pad_y(geo, b):
    """(lowest placed world Y, note) for a building's paste corner."""
    y = geo.w['walk_y'] - 1
    low = LOW_DESIGN_Y.get(b.get('spec') if b else None)
    if low is not None:
        return low + geo.dy, '*'
    return y, ''


def address_rows(d, geo):
    """[(id, kind, world box, building entry)] for every building, in listing order."""
    pm = plot_of(d)
    rows, seen = [], set()
    for j in range(geo.n[1]):
        for i in range(geo.n[0]):
            b = pm.get((i, j))
            if b is None or b['id'] in seen:
                continue
            seen.add(b['id'])
            qs = [tuple(q) for q in b['plots']]
            bx = [geo.plot_box(*q) for q in qs]
            box = (min(x[0] for x in bx), max(x[1] for x in bx), min(x[2] for x in bx), max(x[3] for x in bx))
            rows.append((b['id'], 'free plot' if b['spec'] == 'open_plot' else b['spec'], geo.wbox(box), b))
    for b in d['buildings']:
        box = geo.boxes.get(b['id'])
        if 'plots' not in b and box:
            kind = 'gatehouse' if 'wall' in b else 'corner tower' if 'walls' in b else 'seam tower'
            rows.append((b['id'], kind, geo.wbox(box), b))
    rb, t = geo.ring, 4                       # curtain: 4 thick, centred on the plot seam (ASSUMPTION)
    for name, box in (('wall_front', (rb[0], rb[1], rb[2], rb[2] + t - 1)),
                      ('wall_back', (rb[0], rb[1], rb[3] - t + 1, rb[3])),
                      ('wall_left', (rb[0], rb[0] + t - 1, rb[2], rb[3])),
                      ('wall_right', (rb[1] - t + 1, rb[1], rb[2], rb[3]))):
        rows.append((name, 'curtain wall', geo.wbox(box), None))
    return rows


def address_table(d, geo):
    rows = address_rows(d, geo)
    ov = {r[0]: override_text(r[3], chunk_addr(r[2])[0].split(' ')[0]) for r in rows}
    out = ['%-11s %-21s %-25s %-17s%s' % ('building', 'address (chunk)', 'chunks covered',
          'paste corner X,Y,Z', '  street/override' if any(ov.values()) else '')]
    for id_, kind, wb, b in rows:
        prim, cov = chunk_addr(wb)
        y, star = pad_y(geo, b)
        line = '%-11s %-21s %-25s %-17s' % (id_, prim, cov, '%d,%d,%d%s' % (wb[0], y, wb[2], star))
        out.append((line + '  ' + ov[id_]).rstrip() if any(ov.values()) else line.rstrip())
    out += ['paste corner = min X / lowest Y / min Z of the module or footprint (whole 16x16 plot for plot',
            'buildings), = the origin blockrender.export writes (min corner of the exported blocks), pad Y %d.'
            % (geo.w['walk_y'] - 1),
            'ASSUMPTIONS: every Y is the pad Y except * (see below); tower/gatehouse corners are footprint',
            'corners at pad Y; curtain walls assumed 4 thick (centred on the plot seam), full ring length.']
    if any(r[3] and r[3].get('spec') == 'stonemason' for r in rows):
        out.append('* stonemason: golem vault dug under the plot; lowest block = design y 0 = Y %d.' % geo.dy)
    if any(r[3] and r[3].get('spec') == 'farmhouse_cottage' for r in rows):
        out.append('* farmhouse: storage cellar dug under the whole plot; lowest block = design y 0 = Y %d.'
                   % geo.dy)
    if any(r[3] and r[3].get('spec') == 'enchant_tower' for r in rows):
        out.append('* enchant: octagon footing course one block below the pad; lowest block = design y 7 = Y %d.'
                   % (7 + geo.dy))
    return out


# ----------------------------------------------------------------- canvas
class Grid:
    def __init__(self, w, h):
        self.rows = [[' '] * w for _ in range(h)]

    def put(self, r, c, s):
        for k, ch in enumerate(s):
            if 0 <= r < len(self.rows) and 0 <= c + k < len(self.rows[0]):
                self.rows[r][c + k] = ch

    def hline(self, r, c0, c1, ch):
        for c in range(c0, c1 + 1):
            self.put(r, c, ch)

    def vline(self, c, r0, r1, ch):
        for r in range(r0, r1 + 1):
            self.put(r, c, ch)

    def box(self, r0, c0, r1, c1, text=()):
        self.hline(r0, c0 + 1, c1 - 1, '-')
        self.hline(r1, c0 + 1, c1 - 1, '-')
        self.vline(c0, r0 + 1, r1 - 1, '|')
        self.vline(c1, r0 + 1, r1 - 1, '|')
        for r, c in ((r0, c0), (r0, c1), (r1, c0), (r1, c1)):
            self.put(r, c, '+')
        for r in range(r0 + 1, r1):
            self.hline(r, c0 + 1, c1 - 1, ' ')
        for k, t in enumerate(text):
            self.put(r0 + 1 + k, c0 + 1 + (c1 - c0 - 1 - len(t)) // 2, t)

    def __str__(self):
        return '\n'.join(''.join(r).rstrip() for r in self.rows)


def short(b, spec_note=True):
    s = b['spec']
    return SPEC_NOTE.get(s, s) if spec_note else s


# ----------------------------------------------------------------- sections
def header(d, geo, files_desc):
    w = geo.w
    f = geo.w['facing'].upper()
    cx, cz = w['chunk']
    a = geo.plot_box(*w['anchor_plot'])
    A, B = geo.xz(a[0], a[2]), geo.xz(a[1], a[3])
    gb = geo.grid_box
    L = ['WARD MAP  style=%s' % d.get('style'), 'sources (later overlays earlier):'] + \
        ['  ' + f for f in files_desc]
    if d.get('unplaced'):
        L.append('UNPLACED (dropped from the map): ' + ', '.join(d['unplaced']))
    for o in d.get('_replaced', []):
        L.append('  overlay: %s replaced %s (from %s)' % o)
    L += ['',
          'grid: origin %s, plot %d, border %d (usable %d), %dx%d plots, design box x %d..%d z %d..%d'
          % (geo.origin, geo.plot, geo.border, geo.plot - 2 * geo.border, geo.n[0], geo.n[1], *gb),
          'curtain ring: offset_out %d -> design x %d..%d z %d..%d'
          % (d['curtain']['offset_out'], *geo.ring),
          'transform: anchor plot %s (design x %d..%d z %d..%d) centre -> centre of chunk (%d, %d)'
          % (tuple(w['anchor_plot']), *a, cx, cz),
          '           anchor plot lands on world X %d..%d, Z %d..%d (chunk X %d..%d, Z %d..%d)'
          % (A[0], B[0], A[1], B[1], A[0] // CHUNK, B[0] // CHUNK, A[1] // CHUNK, B[1] // CHUNK),
          '           facing %s (%d quarter turns CW from above); design +x=%s, +z (into ward)=%s, '
          'front (-z)=%s'
          % (f, geo.quarter, geo.compass(1, 0), geo.compass(0, 1), geo.compass(0, -1)),
          '           walking level: design y %d -> world Y %d (DY %+d); foundation pad Y %d'
          % (geo.g, w['walk_y'], geo.dy, w['walk_y'] - 1),
          '           world X = design x %+d' % (geo.xz(0, 0)[0]) if geo.quarter == 0 else '']
    if geo.quarter == 0:
        L[-1] = '           N-facing: world X = x %+d, world Z = z %+d' % (geo.xz(0, 0)[0], geo.xz(0, 0)[1])
    return L


CW, RH = 19, 8          # plot cell width / height in characters (borders shared)


def plot_map(d, geo):
    pm = plot_of(d)
    ni, nj = geo.n
    ML, TP = 18, 8                       # grid's left border column, top border row
    GR, GB = ML + CW * ni, TP + RH * nj  # right / bottom border
    LR, RR, TR, BR = ML - 5, GR + 5, TP - 3, GB + 3
    g = Grid(RR + 12, BR + 8)
    cx0, cz0 = geo.w['chunk']
    # rulers: world X at each plot boundary, chunk X per plot column
    for i in range(ni + 1):
        X = geo.xz(geo.origin[0] + geo.plot * i, 0)[0]
        g.put(0, ML + CW * i - 2, 'X%d' % X)
    for i in range(ni):
        X = geo.xz(geo.origin[0] + geo.plot * i, 0)[0]
        g.put(1, ML + CW * i + 2, 'chunk X %d' % (X // CHUNK))
    for j in range(nj + 1):
        Z = geo.xz(0, geo.origin[1] + geo.plot * j)[1]
        g.put(TP + RH * j, 0, ('Z%d' % Z).rjust(7))
    for j in range(nj):
        Z = geo.xz(0, geo.origin[1] + geo.plot * j)[1]
        g.put(TP + RH * j + 3, 0, ('cZ %d' % (Z // CHUNK)).rjust(8))
    # curtain ring
    g.hline(TR, LR, RR, '#')
    g.hline(BR, LR, RR, '#')
    g.vline(LR, TR, BR, '#')
    g.vline(RR, TR, BR, '#')
    # plots
    for j in range(nj):
        for i in range(ni):
            r0, c0 = TP + RH * j, ML + CW * i
            b = pm.get((i, j))
            wb = geo.wbox(geo.plot_box(i, j))
            at = '@%d,%d' % (wb[0] // CHUNK, wb[2] // CHUNK)
            if b is None:
                lines = ['(%d,%d)' % (i, j), 'not in file', '', at]
            elif b['spec'] == 'open_plot':
                lines = ['(%d,%d)' % (i, j), 'FREE', 'open_plot', b['id'], at]
            else:
                lines = ['(%d,%d)' % (i, j), b['id'], short(b, False)]
                if len(b['plots']) > 1:
                    first = tuple(b['plots'][0]) == (i, j)
                    lines.append('plots ' + '+'.join('%d,%d' % tuple(q) for q in b['plots']))
                    ab = [geo.wbox(geo.plot_box(*q)) for q in b['plots']]
                    whole = (min(x[0] for x in ab), max(x[1] for x in ab),
                             min(x[2] for x in ab), max(x[3] for x in ab))
                    lines.append('@' + chunk_addr(whole)[0].replace(' chunks', '').replace(' chunk', '')
                                 if first else '@(cont.)')
                else:
                    lines += [VARIANT_NOTE.get((b['spec'], b.get('variant')), SPEC_NOTE.get(b['spec'], '')), at]
            lines = lines[:5] + [''] * (5 - len(lines)) if len(lines) < 5 else lines
            lines += ['X%d..%d' % (wb[0], wb[1]), 'Z%d..%d' % (wb[2], wb[3])]
            g.box(r0, c0, r0 + RH, c0 + CW, [])
            for k, t in enumerate(lines[:RH - 1]):
                g.put(r0 + 1 + k, c0 + 1 + (CW - 1 - len(t)) // 2, t[:CW - 1])
    # gate on the front wall at the gate plot (plot (2,0) by default: whatever has the gatehouse)
    gh = [b for b in d['buildings'] if 'plot' in b and b.get('wall') == 'front']
    for b in gh:
        i, j = b['plot']
        mid = ML + CW * i + CW // 2
        wb = geo.wbox(geo.boxes[b['id']]) if b['id'] in geo.boxes else None
        ad = ' @%d,%d' % (wb[0] // CHUNK, wb[2] // CHUNK) if wb else ''
        g.box(TR - 1, mid - 9, TR + 1, mid + 9, [b['id'].upper() + ad])
        g.put(TR - 3, mid - 8, '^ gate faces %s ^' % geo.compass(0, -1))
        g.put(TR + 2, mid - 3, '\\ | /')
    # ring towers
    for b in d['buildings']:
        if 'walls' in b:
            ends = {'front': TR, 'back': BR, 'left': LR, 'right': RR}
            sides = [w[0] for w in b['walls']]
            r = TR if 'front' in sides else BR
            c = LR if 'left' in sides else RR
            tag = 'C:' + b['id'].split('_')[-1]
        elif 'side' in b:
            s = b['side']
            tag = 'S:' + b['id'].split('_')[-1]
            if s in ('left', 'right'):
                r, c = TP + RH * b['seam'], LR if s == 'left' else RR
            else:
                r, c = TR if s == 'front' else BR, ML + CW * b['seam']
        else:
            continue
        wb = geo.wbox(geo.boxes[b['id']]) if b['id'] in geo.boxes else None
        g.box(r - 1, c - 4, r + 2, c + 4, [tag] + (['%d,%d' % (wb[0] // CHUNK, wb[2] // CHUNK)] if wb else []))
    g.put(TR - 3, 1, 'FRONT wall = %s' % geo.compass(0, -1))
    g.put(BR + 4, 1, 'BACK wall = %s' % geo.compass(0, 1))
    g.put(BR + 4, RR - 22, 'LEFT=%s  RIGHT=%s' % (geo.compass(-1, 0), geo.compass(1, 0)))
    g.put(BR + 5, 1, '#=curtain ring  C:=corner tower  S:=seam tower  gate court (with the fountain) = courtyard')
    g.put(BR + 6, 1, 'plot edges are chunk lines; each plot has a 2-block lane border, usable 12x12 inside')
    return str(g)


def table(d, geo):
    pm = plot_of(d)
    rows, free = [], []
    seen = set()
    hdr = '%-12s %-11s %-17s %-15s %-14s %-13s %s' % ('plot', 'id', 'spec', 'design x/z', 'WORLD X', 'WORLD Z', 'from')
    for j in range(geo.n[1]):
        for i in range(geo.n[0]):
            b = pm.get((i, j))
            if b is None:
                rows.append('%-12s %-11s' % ('%d,%d' % (i, j), '--- not in file ---'))
                continue
            if b['spec'] == 'open_plot':
                free.append((i, j, b))
                continue
            if b['id'] in seen:
                continue
            seen.add(b['id'])
            qs = [tuple(q) for q in b['plots']]
            bx = [geo.plot_box(*q) for q in qs]
            box = (min(x[0] for x in bx), max(x[1] for x in bx), min(x[2] for x in bx), max(x[3] for x in bx))
            wb = geo.wbox(box)
            rows.append('%-12s %-11s %-17s %-15s %-14s %-13s %s' % (
                '+'.join('%d,%d' % q for q in qs), b['id'], b['spec'],
                'x%d..%d z%d..%d' % box, 'X %d..%d' % wb[:2], 'Z %d..%d' % wb[2:], b.get('_from', '')))
    out = ['PLOT BUILDINGS (module = whole plot incl. 2-block lane border; usable 12x12 inside)', hdr] + sorted(
        rows, key=lambda r: r)
    out += ['', 'FREE PLOTS (open_plot)' if free else 'FREE PLOTS: none']
    if free:
        out.append(hdr)
    for i, j, b in free:
        box = geo.plot_box(i, j)
        wb = geo.wbox(box)
        out.append('%-12s %-11s %-17s %-15s %-14s %-13s %s' % (
            '%d,%d' % (i, j), b['id'], 'FREE', 'x%d..%d z%d..%d' % box,
            'X %d..%d' % wb[:2], 'Z %d..%d' % wb[2:], b.get('_from', '')))
    return out


def ring_section(d, geo):
    out = []
    rb = geo.ring
    wr = geo.wbox(rb)
    out.append('curtain ring (outer faces): design x %d..%d z %d..%d -> WORLD X %d..%d, Z %d..%d  (%d x %d blocks)'
               % (*rb, *wr, wr[1] - wr[0] + 1, wr[3] - wr[2] + 1))
    out.append('plot grid:                  design x %d..%d z %d..%d -> WORLD X %d..%d, Z %d..%d'
               % (*geo.grid_box, *geo.wbox(geo.grid_box)))
    out.append('')
    out.append('%-11s %-8s %-30s %-14s %-14s %s' % ('id', 'kind', 'placement', 'design x/z', 'WORLD X', 'WORLD Z'))
    extent = [wr]
    for b in d['buildings']:
        if 'plots' in b:
            continue
        if 'walls' in b:
            kind, pl = 'corner', 'walls ' + ' + '.join('%s/%s' % tuple(w) for w in b['walls'])
        elif 'side' in b:
            kind, pl = 'seam', 'side %s, seam before plot %d' % (b['side'], b['seam'])
        else:
            kind, pl = 'wall', 'wall %s, plot %s' % (b['wall'], tuple(b['plot']))
        box = geo.boxes.get(b['id'])
        if box:
            wb = geo.wbox(box)
            extent.append(wb)
            out.append('%-11s %-8s %-30s %-14s %-14s %s' % (
                b['id'], kind, pl, 'x%d..%d z%d..%d' % box, 'X %d..%d' % wb[:2], 'Z %d..%d' % wb[2:]))
        else:
            out.append('%-11s %-8s %-30s (footprint unavailable)' % (b['id'], kind, pl))
    xs = (min(e[0] for e in extent), max(e[1] for e in extent))
    zs = (min(e[2] for e in extent), max(e[3] for e in extent))
    out += ['', 'OVERALL WARD EXTENT (ring + tower footprints): X %d..%d (%d blocks), Z %d..%d (%d blocks)'
            % (*xs, xs[1] - xs[0] + 1, *zs, zs[1] - zs[0] + 1),
            'ground: walking level Y %d, foundation pad Y %d' % (geo.w['walk_y'], geo.w['walk_y'] - 1)]
    return out, (xs, zs)


def chunk_section(geo, extent):
    (x0, x1), (z0, z1) = extent
    bx = [X for X in range(x0, x1 + 1) if X % CHUNK == 0]
    bz = [Z for Z in range(z0, z1 + 1) if Z % CHUNK == 0]
    out = ['chunk = floor(coord / 16); a boundary line at N lies between block N-1 and block N',
           'chunks crossed: X chunks %d..%d, Z chunks %d..%d  (%d x %d chunks)'
           % (x0 // CHUNK, x1 // CHUNK, z0 // CHUNK, z1 // CHUNK,
              x1 // CHUNK - x0 // CHUNK + 1, z1 // CHUNK - z0 // CHUNK + 1),
           'X boundaries: ' + ', '.join(map(str, bx)),
           'Z boundaries: ' + ', '.join(map(str, bz))]
    on = [i for i in range(geo.n[0] + 1)
          if geo.xz(geo.origin[0] + geo.plot * i, 0)[0] % CHUNK == 0]
    if len(on) == geo.n[0] + 1:
        out.append('every plot edge lies on a chunk boundary: each plot is exactly one chunk')
    return out


def fine_map(d, geo, extent):
    """World-aligned map, 1 column per block of X, 1 row per 2 blocks of Z."""
    (x0, x1), (z0, z1) = extent
    X0, Z0 = x0 - 2, (z0 - 2) // 2 * 2
    W, H = x1 + 3 - X0, (z1 + 3 - Z0) // 2 + 1
    LM = 7
    g = Grid(130, H + 6)

    def cells(wb, ch, only=None):
        for Z in range(wb[2], wb[3] + 1):
            for X in range(wb[0], wb[1] + 1):
                r, c = 2 + (Z - Z0) // 2, LM + X - X0
                if only is None or g.rows[r][c] in only:
                    g.put(r, c, ch)
    pm = plot_of(d)
    letters, used = {}, set('.#%&@:-|+ ')
    for b in d['buildings']:
        if 'plots' in b and b['spec'] != 'open_plot':
            ch = next((c for c in b['id'].upper() + 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if c not in used))
            used.add(ch)
            letters[b['id']] = ch
    n = geo.border
    for (i, j), b in pm.items():
        x0_, x1_, z0_, z1_ = geo.plot_box(i, j)
        usable = (x0_ + n, x1_ - n, z0_ + n, z1_ - n)
        cells(geo.wbox(usable), '.' if b['spec'] == 'open_plot' else letters[b['id']])
    rb = geo.ring
    for wb in (geo.wbox((rb[0], rb[1], rb[2], rb[2])), geo.wbox((rb[0], rb[1], rb[3], rb[3])),
               geo.wbox((rb[0], rb[0], rb[2], rb[3])), geo.wbox((rb[1], rb[1], rb[2], rb[3]))):
        cells(wb, '#')
    for b in d['buildings']:
        box = geo.boxes.get(b['id'])
        if box and 'plots' not in b:
            cells(geo.wbox(box), '@' if 'wall' in b else '%' if 'walls' in b else '&')
    # chunk lines last, only over empty space and open plots
    for X in range(X0, X0 + W):
        for Z in range(Z0, Z0 + 2 * H):
            r, c = 2 + (Z - Z0) // 2, LM + X - X0
            if not (0 <= r < len(g.rows)):
                continue
            vx, hz = X % CHUNK == 0, Z % CHUNK == 0
            if (vx or hz) and g.rows[r][c] in ' .':
                g.put(r, c, '+' if vx and hz else '|' if vx else '-')
    for X in range(X0, X0 + W):
        if X % CHUNK == 0:
            g.put(0, LM + X - X0 - 2, str(X))
            g.put(1, LM + X - X0, '|')
    for Z in range(Z0, Z0 + 2 * H, 2):
        if Z % CHUNK == 0:
            g.put(2 + (Z - Z0) // 2, 0, ('Z%d' % Z).rjust(LM - 1))
    g.put(H + 2, 0, '#=ring  %=corner tower  &=seam tower  @=gatehouse  .=free plot')
    key, row, line = [], H + 3, ''
    for v, k in letters.items():                      # wrap the key to <= 100 columns
        item = '%s=%s' % (k, v)
        if line and len(line) + len(item) + 2 > 100:
            g.put(row, 0, line)
            row, line = row + 1, ''
        line += ('  ' if line else '') + item
    g.put(row, 0, line)
    top = geo.compass(0, -1)
    return ['north is up only if facing N (here the front faces %s); 1 col = 1 block X, 1 row = 2 blocks Z'
            % top, str(g)]


# ----------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('files', nargs='*', help='ward JSON files; later overlay earlier')
    ap.add_argument('--branches', nargs='*', metavar='BRANCH',
                    help='overlay the ward file of these git branches (default list if none given)')
    a = ap.parse_args()
    files = a.files
    branches = a.branches
    if not files:
        files = [BASE]
        if branches is None:
            branches = DEFAULT_BRANCHES
    if branches == []:
        branches = DEFAULT_BRANCHES
    branches = branches or []
    d = load(files, branches)
    geo = Geo(d, files[0])
    desc = [os.path.relpath(f, REPO) if f.startswith(REPO) else f for f in files] + branches
    out = []

    def sec(t, lines):
        out.append('')
        out.append('=' * 100)
        out.append(t)
        out.append('=' * 100)
        out.extend(lines)
    sec('1. HEADER', header(d, geo, desc))
    sec('2. PLOT GRID (design frame, front/gate row at top, plot (0,0) top-left)', [plot_map(d, geo)])
    sec('3. PLOTS: BOX AND WORLD CORNERS (inclusive)', table(d, geo))
    rs, extent = ring_section(d, geo)
    sec('3b. ADDRESSES (chunk addresses; "address" in the ward file adds a street/override)',
        address_table(d, geo))
    sec('4. CURTAIN RING, TOWERS, EXTENT', rs)
    sec('5. CHUNK BOUNDARIES', chunk_section(geo, extent) + [''] + fine_map(d, geo, extent))
    print('\n'.join(out).lstrip('\n'))


if __name__ == '__main__':
    main()
