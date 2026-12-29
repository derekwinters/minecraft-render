"""Layer 3 in code: a ward / project file (wards/<ward>.json) assembled into a
World, plus its design -> Minecraft world transform.

The ward is laid out in its own DESIGN frame (x across the front, y up,
z into the ward; for the v10 ward this is vision.py's frame). Buildings are
placed in it on plots, against a curtain wall, and the whole ward is then
mapped to the Minecraft world by one transform: the anchor plot's centre
goes to the centre of a given chunk, the design walking level to a given Y,
and the front (field side, design -z) is turned to face a compass direction.
The style's weathering is hashed on design positions, so moving or turning
the ward in the world never reshuffles it.
"""
import copy
import os

from blockrender import World
from blockrender.export import Placement

from . import forms as F
from . import parts as P
from . import specs
from .canvas import Canvas
from .style import Style

CHUNK = 16                                  # Minecraft chunk size (fixed)
QUARTERS = {'N': 0, 'E': 1, 'S': 2, 'W': 3}  # clockwise quarter turns seen from above
# local-frame rotation for a building against each wall (local +z = into the ward)
WALL_ROT = {'front': 0, 'right': 1, 'back': 2, 'left': 3}


def changed(w, before):
    """Positions whose block was placed since `before` (a copy of w.blocks),
    as vision.Owner attributes them: the last builder to place a block owns it."""
    return {p for p, b in w.blocks.items() if before.get(p) is not b}


FROM_WARD = object()   # variant argument: take the ward file's "variant" (the default)
STYLE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # scenes/greymantle: "mason" paths are from here
STUB_FILE = os.path.join(STYLE_DIR, 'gatehouse_curtain_stub.mason.yaml')   # Ward.build(stubs=6): the view-only curtain stub
STUB_TALL = {7: os.path.join(STYLE_DIR, 'gatehouse_curtain_stub_walk7.variant.toml')}   # the stub beside a gate wall that tall


def _pick(variant, placed):
    """The variant to build: the ward file's (`placed`) when `variant` is
    FROM_WARD, else `variant` itself (None: the spec as written)."""
    return placed if variant is FROM_WARD else variant


class Building:
    """One building spec (buildings/<name>.json) resolved against a style."""

    def __init__(self, name, style, form=None, colourway=None, variant=None):
        self.data, self.raw, self.path = specs.load(specs.BUILDING_DIR, name)
        self.name = name
        self.style = style
        self.kind = self.data['type']
        self.variant = variant
        v = self.variant_data(variant)
        self.form_name = style.form_name(self.kind, form or v.get('form') or self.data.get('form'))
        self.form = F.get(self.kind, self.form_name)
        m = style.form_defaults(self.kind, self.form_name)
        m = specs.merge(m, self.data.get('measurements', {}))
        m = specs.merge(m, self.data.get('form_measurements', {}).get(self.form_name, {}))
        m = specs.merge(m, v.get('measurements', {}))
        self.m = m
        roles = specs.merge(self.data.get('roles') or {}, v.get('roles') or {})
        self.roles = style.roles(colourway or self.data.get('colourway'), roles)

    def variants(self):
        """Names of the named variants in the spec ("variants")."""
        return sorted(self.data.get('variants', {}))

    def variant_data(self, variant):
        """A named variant of the spec (its "variants" entry, with any
        "extends" chain merged in, parent first): {"measurements", "roles",
        "form"}, merged over the spec. None -> the spec as written."""
        if not variant:
            return {}
        have = self.data.get('variants', {})
        if variant not in have:
            raise KeyError(f'building {self.name!r} has no variant {variant!r}; '
                           f'have: {", ".join(sorted(have)) or "none"}')
        v = have[variant]
        parent = self.variant_data(v['extends']) if v.get('extends') else {}
        return specs.merge(parent, {k: x for k, x in v.items() if k != 'extends'})

    def footprint(self):
        return self.form.footprint(self.m, self.style.p)

    def sources(self):
        return specs.sources(self.raw)


class MasonModule:
    """A plot building built from a Mason file (placement key "mason": the
    file, from the style folder; "swap": {old: new} more swaps), stamped
    onto its plots by blockrender.mason.stamp. As a Building to the ward:
    kind 'mason', no form, roles or measurements of the kit's."""

    kind = 'mason'
    roles = None
    form = None
    variant = None

    def __init__(self, placement):
        self.path = os.path.normpath(os.path.join(STYLE_DIR, placement['mason']))
        if not os.path.isfile(self.path):
            raise FileNotFoundError(f'{placement["id"]}: "mason": no such file {placement["mason"]!r}')
        self.name = os.path.basename(self.path)
        self.swaps = tuple(f'{a}={b}' for a, b in placement.get('swap', {}).items())
        self.m = {}
        from blockrender.mason.load import settings
        self.data = {'title': settings(self.path).title or self.name}   # its sidecar's title
        self._size = None

    def size(self):
        """(wide, deep) of the Mason file's site, in its own frame."""
        if self._size is None:
            from blockrender.mason.stamp import stamped
            _, b = stamped(self.path, self.swaps)
            self._size = (b.site.width, b.site.depth)
        return self._size

    def footprint(self):
        w, d = self.size()
        return 0, w - 1, 0, d - 1

    def variants(self):
        return []

    def sources(self):
        return {}


class Ward:
    def __init__(self, name, style=None):
        self.data, self.raw, self.path = specs.load(specs.WARD_DIR, name)
        self.name = name
        self.style = Style(style or self.data['style'])
        g = self.data['grid']
        self.g = g['walk_level']
        self.plot = g['plot']
        self.origin = tuple(g['origin'])
        self.n = tuple(g['plots'])
        x0, z0 = self.origin
        self.grid_box = (x0, x0 + self.plot * self.n[0] - 1, z0, z0 + self.plot * self.n[1] - 1)
        out = self.data['curtain']['offset_out']
        gb = self.grid_box
        self.ring = (gb[0] - out, gb[1] + out, gb[2] - out, gb[3] + out)
        self.border = g.get('border', 2)
        self.overhead = g.get('overhead', 4)
        self.placements = {p['id']: p for p in self.data['buildings']}
        # the ward as its file has it: the Mason ring and gatehouse were written for this
        # (a ward changed after loading, or another built from it, builds them in castlekit)
        self._written = copy.deepcopy({'curtain': self.data.get('curtain'), 'ring': self.ring,
                                       'placements': self.placements})

    # ------------------------------------------------------------ layout
    def plot_box(self, i, j):
        x0 = self.origin[0] + self.plot * i
        z0 = self.origin[1] + self.plot * j
        return x0, x0 + self.plot - 1, z0, z0 + self.plot - 1

    def module_box(self, bid):
        """Ward footprint (x0, x1, z0, z1) of a plot building's plots."""
        boxes = [self.plot_box(*q) for q in self.placements[bid]['plots']]
        return (min(b[0] for b in boxes), max(b[1] for b in boxes),
                min(b[2] for b in boxes), max(b[3] for b in boxes))

    def module_transform(self, bid):
        """Placement (blockrender.export.Placement) from a standalone plot
        building's own frame to its plots, for the ward placement keys
        "turn" (quarter turns clockwise seen from above, 0..3) and "mirror"
        (true: the module's x is mirrored first, before turning). The own
        frame is the module box with x and z swapped after an odd turn (a
        1 x 2 column module drawn once, set turned in a 1 x 2 row). The
        Placement maps own-frame blocks to positions from the module box's
        -x / -z corner (offset added by the caller). None when unturned."""
        pl = self.placements[bid]
        k, m = pl.get('turn', 0) % 4, bool(pl.get('mirror'))
        if not k and not m:
            return None
        wf, df = self.module_frame(bid)
        t = Placement(rotate=k, mirror_x=m)
        cs = [t.pos(x, 0, z) for x in (0, wf - 1) for z in (0, df - 1)]
        return Placement(offset=(-min(c[0] for c in cs), 0, -min(c[2] for c in cs)),
                         rotate=k, mirror_x=m)

    def module_frame(self, bid):
        """(width along x, depth along z) of a plot building's own frame: the
        module box, swapped by an odd "turn"."""
        x0, x1, z0, z1 = self.module_box(bid)
        wx, wz = x1 - x0 + 1, z1 - z0 + 1
        return (wz, wx) if self.placements[bid].get('turn', 0) % 2 else (wx, wz)

    def module_pos(self, bid, x, y, z):
        """Own-frame block (x, y, z) of plot building `bid` (y 0 = walking
        level) -> ward block, turned / mirrored as placed."""
        x0, _, z0, _ = self.module_box(bid)
        t = self.module_transform(bid)
        if t:
            x, y, z = t.pos(x, y, z)
        return x0 + x, self.g + y, z0 + z

    def module_cell(self, bid, X, Z):
        """Ward cell (X, Z) -> own-frame cell (x, z) of plot building `bid`
        (the inverse of module_pos; the turn / mirror is a signed permutation)."""
        lo = self.module_pos(bid, 0, 0, 0)
        ux = [a - b for a, b in zip(self.module_pos(bid, 1, 0, 0), lo)]
        uz = [a - b for a, b in zip(self.module_pos(bid, 0, 0, 1), lo)]
        d = (X - lo[0], Z - lo[2])
        return d[0] * ux[0] + d[1] * ux[2], d[0] * uz[0] + d[1] * uz[2]

    def module_canvas(self, world, bid, roles=None):
        """Canvas from a plot building's own frame to the ward: origin at the
        module box's -x / -z corner on the walking level, turned / mirrored
        as placed (a kit-style axes frame when turned)."""
        x0, _, z0, _ = self.module_box(bid)
        if self.module_transform(bid) is None:
            return Canvas(world, (x0, self.g, z0), 0, roles)
        lo = self.module_pos(bid, 0, 0, 0)
        ux = [a - b for a, b in zip(self.module_pos(bid, 1, 0, 0), lo)]
        uz = [a - b for a, b in zip(self.module_pos(bid, 0, 0, 1), lo)]
        return Canvas(world, lo, 0, roles, axes=(ux[0], uz[0], ux[2], uz[2]))

    def module_point(self, bid, x, y, z):
        """Own-frame continuous point (labels) -> ward point, turned / mirrored as placed."""
        return self.module_canvas(None, bid).point(x, y, z)

    def usable_box(self, bid):
        """The module box less the border on its outside (the borders between
        two plots of one module are usable)."""
        x0, x1, z0, z1 = self.module_box(bid)
        n = self.border
        return x0 + n, x1 - n, z0 + n, z1 - n

    def is_plot_building(self, bid):
        return 'plots' in self.placements[bid]

    def kind_of(self, bid):
        """'plot', 'ring' (a tower on the ring: 'walls' or 'side') or 'wall'."""
        pl = self.placements[bid]
        return 'plot' if 'plots' in pl else 'ring' if ('walls' in pl or 'side' in pl) \
            else 'wall'

    def seam_u(self, side, seam):
        """Position along a ring side (kit side frame u) of the plot seam
        before plot `seam`."""
        i = 0 if side in ('front', 'back') else 2
        return self.grid_box[i] + seam * self.plot - self.ring[i]

    def building(self, bid, form=None, variant=FROM_WARD):
        """Building `bid`; variant (default: the placement's "variant" in the
        ward file) picks a named variant of its spec, None the spec as written."""
        pl = self.placements[bid]
        if 'mason' in pl and self.kind_of(bid) == 'plot':   # a Mason file stamped on its plots
            return MasonModule(pl)
        b = Building(pl['spec'], self.style, form or pl.get('form'), pl.get('colourway'),
                     _pick(variant, pl.get('variant')))
        if self.kind_of(bid) == 'plot':                # local cells under ring towers
            x0, _, z0, _ = self.module_box(bid)
            under = {(x, z) for a, b_, cc, d in self.tower_boxes()
                     for x in range(a, b_ + 1) for z in range(cc, d + 1)}
            cells = [self.module_cell(bid, x, z) for x, z in under]
            b.m = dict(b.m, tower_cells=sorted(cells))
        if self.kind_of(bid) == 'ring':                # ring geometry for ring forms
            b.m = dict(b.m, ring=self.ring)
            if 'walls' in pl:
                b.m['walls'] = [tuple(x) for x in pl['walls']]
            else:
                b.m.update(side=pl['side'], u=self.seam_u(pl['side'], pl['seam']))
        return b

    def canvas(self, world, bid, b):
        """Canvas placing building `bid` (Building b) on its plot and wall
        (wall buildings) or on its plots (plot buildings: the module's own
        frame, x and z from its -x / -z corner, y 0 the walking level)."""
        pl = self.placements[bid]
        if 'plots' in pl:
            return self.module_canvas(world, bid, b.roles)
        if self.kind_of(bid) == 'ring':                # ring towers draw in the ward frame
            return Canvas(world, (0, self.g, 0), 0, b.roles)
        px0, px1, pz0, pz1 = self.plot_box(*pl['plot'])
        fp = b.footprint()
        width = fp[1] - fp[0] + 1
        along = pl.get('along')
        if along is None:                              # centred on the plot
            along = (self.plot - width) // 2
        rx0, rx1, rz0, rz1 = self.ring
        wall = pl['wall']
        origin = {'front': (px0 + along, self.g, rz0),
                  'right': (rx1 + 1, self.g, pz0 + along),
                  'back': (px1 - along + 1, self.g, rz1 + 1),
                  'left': (rx0, self.g, pz1 - along + 1)}[wall]
        return Canvas(world, origin, WALL_ROT[wall], b.roles)

    # ------------------------------------------------------------ assembly
    def build(self, ids=None, forms=None, stubs=0, pads=False, curtain=False, variants=None):
        """Fresh World with buildings `ids` (default all), in file order.
        pads: every plot's pad first and the lanes painted at the end
        (vision.plot_pads / paint_lanes). curtain: the ring's curtain before
        the buildings, leaving the columns of every ring tower and wall
        building in the ward file to them. stubs > 0: view-only curtain runs
        that many columns past each side of every wall building on the front
        wall, built first (as the kit does). The style's weathering last.
        Returns (world, {key: positions}, {id: info}, {id: Building}); keys
        are the building ids plus 'pads' and 'curtain'; a position belongs
        to the last piece that placed a block there (vision.Owner).
        variants: {id: variant name} picks a named variant of a building's
        spec for this build ('curtain' for the curtain), over any "variant"
        in the ward file; {id: None} builds the spec as written (no variant)
        even where the ward file names one."""
        forms = forms or {}
        variants = variants or {}
        ids = [p['id'] for p in self.data['buildings'] if ids is None or p['id'] in ids]
        w = World()
        blds = {i: self.building(i, forms.get(i), variants.get(i, FROM_WARD)) for i in ids}
        cans = {i: self.canvas(w, i, blds[i]) for i in ids}
        boxes = {i: cans[i].box(*blds[i].footprint()) for i in ids}
        of, infos = {}, {}

        def track(key, fn, *a):
            before = dict(w.blocks)
            out = fn(*a)
            for pos in changed(w, before):
                of[pos] = key
            return out
        if pads:
            track('pads', self._pads, w)
        if stubs:
            for pos in self._stubs(w, ids, boxes, stubs, forms):
                of[pos] = 'curtain'
        self._rp = self.ring_p(variants.get('curtain', FROM_WARD))
        ring = self.ring_mason(variants.get('curtain', FROM_WARD))
        if curtain:
            if ring:                                   # the Mason ring less its towers
                infos['curtain'] = track('curtain', self._mason_curtain, w)
            else:
                infos['curtain'] = track('curtain', self._curtain, w,
                                         variants.get('curtain', FROM_WARD))
        for i in ids:
            b, c = blds[i], cans[i]
            kind = self.kind_of(i)
            mason = self.wall_mason(i, forms.get(i))
            if kind == 'plot':
                info = track(i, self._plot_building, w, i, b, c)
            elif kind == 'ring' and ring:              # a tower of the Mason ring
                infos[i] = track(i, self._mason_tower, w, i)
                continue
            elif kind == 'ring':
                info = track(i, self._ring_tower, w, i, b, c)
            elif mason:                                # a wall building from a Mason file
                infos[i] = track(i, self._mason_wall_building, w, i, mason)
                continue
            else:
                info = track(i, self._wall_building, b, c)
            infos[i] = self._to_ward(c, info)
        if pads:
            track('pads', self._lanes, w)
        self.style.weather(w)
        own = {}
        for pos, key in of.items():
            if pos in w.blocks:
                own.setdefault(key, set()).add(pos)
        return w, own, infos, blds

    def assemble(self, ids=None, forms=None):
        """The ward as vision.build() lays it out on level ground: pads,
        curtain, the buildings in file order, lanes, weathering."""
        return self.build(ids, forms, pads=True, curtain=True)

    def ring_p(self, variant=FROM_WARD):
        """The Proportions the ring (curtain, ring towers, wall buildings) is
        built with: the style's, with the wall walk at the curtain spec's
        "wall_walk" when it gives one (a curtain whose walk is not one storey
        up, e.g. a counted as-built height), so the towers' walk doors and the
        gatehouse's walk entries meet the walk."""
        if 'curtain' not in self.data:
            return self.style.p
        walk = self.curtain_spec(variant).m.get('wall_walk')
        if walk is None or walk == self.style.p.wall_walk:
            return self.style.p
        p = copy.copy(self.style.p)
        p.wall_walk = walk
        return p

    # ------------------------------------------------------------ the ring in Mason
    def ring_mason(self, variant=FROM_WARD):
        """The curtain's Mason file (the ring with its towers), when the
        ward file's curtain names one ("mason") and the curtain is built as
        the ward file says (another variant is the castlekit curtain's)."""
        cd = self.data.get('curtain') or {}
        if 'mason' not in cd or variant is not FROM_WARD or not self._as_written('curtain'):
            return None
        return os.path.normpath(os.path.join(STYLE_DIR, cd['mason']))

    def wall_mason(self, bid, form=None):
        """The Mason file a wall building (the gatehouse) is stamped from:
        its placement's "mason", or for a swapped form its "mason_forms"
        entry; None for a castlekit build."""
        pl = self.placements[bid]
        if self.kind_of(bid) != 'wall' or 'mason' not in pl or not self._as_written(bid):
            return None                                # moved from where its Mason file stands: castlekit
        name = pl['mason'] if form is None else (pl.get('mason_forms') or {}).get(form)
        return name and os.path.normpath(os.path.join(STYLE_DIR, name))

    def _as_written(self, what):
        """True while `what` ('curtain': the curtain and the ring towers; else a
        building id) and the ring stand as the ward file has them."""
        wr = getattr(self, '_written', None)
        if wr is None or wr['ring'] != self.ring or 'ring_boxes' in vars(self):   # moved, or a gap cut for a new gate
            return False
        if what == 'curtain':
            return wr['curtain'] == self.data.get('curtain') and all(
                wr['placements'].get(i) == pl for i, pl in self.placements.items() if self.kind_of(i) == 'ring')
        return wr['placements'].get(what) == self.placements.get(what)

    def ring_stamp(self):
        """The Mason ring stamped on its own (its site's corner at design x, z
        `ring_at`, default 0, 0: the ward's design frame; its y 0 the walking
        level) -> (World, {tower id: its blocks}, {tower id: its Mason (Box,
        Tower)}, Build), once. A tower whose box is in `ring_extra` (a city's
        gate tower, ward 2's gate B) is not a ward tower: it stays with the
        curtain's blocks. `ring_shared` (boxes x0, x1, z0, z1) is another
        ward's: a tower standing in one and every block in one are left out (a
        ward built against another's wall, which the file draws whole)."""
        if getattr(self, '_ring_stamp', None) is None:
            import dataclasses
            from blockrender.mason.stamp import stamp
            ax, az = getattr(self, 'ring_at', (0, 0))
            shared = getattr(self, 'ring_shared', ())

            def theirs(x, z):
                return any(a <= x <= b_ and c <= z <= d for a, b_, c, d in shared)
            scratch = World()
            st = stamp(scratch, self.ring_mason(), (ax, self.g, az))
            b = st.build
            boxes = {}
            for pl in self.data['buildings']:
                if self.kind_of(pl['id']) == 'ring':
                    kb = self.building(pl['id'])
                    boxes[self.canvas(World(), pl['id'], kb).box(*kb.footprint())] = pl['id']
            pieces, towers, gone = {}, {}, set()
            for tb, cells in b.tower_cells:
                tb = dataclasses.replace(tb, x0=tb.x0 + ax, z0=tb.z0 + az)
                cells = {(x + ax, y + self.g, z + az) for x, y, z in cells if (x + ax, y + self.g, z + az) in scratch.blocks}
                tid = boxes.get((tb.x0, tb.x1, tb.z0, tb.z1))
                if tid is None and theirs(tb.x0, tb.z0) and theirs(tb.x1, tb.z1):
                    gone |= cells                      # another ward's tower: left out
                    continue
                if tid is None and getattr(self, 'ring_extra', None) and (tb.x0, tb.x1, tb.z0, tb.z1) in self.ring_extra:
                    continue                           # a tower the ward file doesn't have (a gate): the curtain's
                if tid is None:
                    raise ValueError(f'{b.path}: a tower at x {tb.x0}..{tb.x1}, z {tb.z0}..{tb.z1} is not a ring '
                                     f'tower of {self.name}')
                pieces[tid] = cells
                towers[tid] = (tb, next(tw for t, tw in b.towers if t.x0 + ax == tb.x0 and t.z0 + az == tb.z0))
            for pos in list(scratch.blocks):
                if pos in gone or theirs(pos[0], pos[2]):
                    del scratch.blocks[pos]
            self._ring_stamp = (scratch, pieces, towers, b)
        return self._ring_stamp

    def _on_pad(self, w, pos):
        """True under the walking level where a block that is not terrain
        (a plot's pad) already lies: the foundation leaves it alone, as the
        castlekit foundation does (parts.foundation)."""
        if pos[1] >= self.g:
            return False
        b = w.blocks.get(pos)
        return b is not None and b.name not in self.style.terrain

    def _mason_curtain(self, w):
        """The Mason ring's blocks but its towers' (each its own piece)."""
        scratch, pieces, _, b = self.ring_stamp()
        theirs = set().union(*pieces.values()) if pieces else set()
        for pos, blk in scratch.items():
            if pos not in theirs and not self._on_pad(w, pos):
                w.put(*pos, blk.name, **blk.props)
        from blockrender.mason import rampart
        rx0, rx1, rz0, rz1 = self.ring
        ax, az = getattr(self, 'ring_at', (0, 0))
        info = {'footprint': self.ring, 'at': ((rx0 + rx1) / 2, self.g + b.box.height, rz0), 'accents': [],
                'walk_y': self.g + b.box.height, 'mason': b.path}
        for side, seg, _ in rampart.segments(b.box, b.run, b.towers, b.gap):   # each side's free runs, as the castlekit's
            shared = getattr(self, 'ring_shared', ())
            seg = [(x + ax, z + az) for x, z in seg
                   if not any(a <= x + ax <= b_ and c <= z + az <= d for a, b_, c, d in shared)]
            if not seg:
                continue                               # another ward's side (ring_shared)
            us = info.setdefault(side, {'us': []})['us']
            us += [x - rx0 if side in ('front', 'back') else z - rz0 for x, z in seg]
            us.sort()
        return info

    def _mason_tower(self, w, bid):
        """A ring tower: its piece of the Mason ring."""
        scratch, pieces, towers, b = self.ring_stamp()
        for pos in pieces.get(bid, ()):
            blk = scratch.blocks[pos]
            if not self._on_pad(w, pos):
                w.put(*pos, blk.name, **blk.props)
        tb, tower = towers[bid]
        top = tower.tall - 1
        return {'footprint': (tb.x0, tb.x1, tb.z0, tb.z1), 'top': top, 'walk_y': self.g + b.box.height,
                'at': ((tb.x0 + tb.x1 + 1) / 2, self.g + top - 3, (tb.z0 + tb.z1 + 1) / 2), 'accents': [],
                'mason': b.path}

    def _mason_wall_building(self, w, bid, path):
        """A wall building stamped from its Mason file, its site's corner
        at the placement's "mason_at" (design x, z)."""
        from blockrender.mason.stamp import stamp
        ax, az = self.placements[bid]['mason_at']
        below = {p: b for p, b in w.blocks.items() if self._on_pad(w, p)}
        st = stamp(w, path, (ax, self.g, az))
        w.blocks.update(below)                        # the pads keep their row
        b = st.build
        info = {'footprint': (b.box.x0 + ax, b.box.x1 + ax, b.box.z0 + az, b.box.z1 + az), 'accents': [],
                'mason': b.path, 'point': st.point}
        g = getattr(b, 'gatehouse', None)
        if g is not None:                             # a gatehouse: its passage, decks and towers
            ax0, ax1 = g.cells['passage']
            x0, x1, z0, z1 = b.box.x0 + ax, b.box.x1 + ax, b.box.z0 + az, b.box.z1 + az
            info.update(footprint=(x0, x1, z0 - g.tower_out, z1), passage=(ax0 + ax, ax1 + ax, z0, z1),
                        opening=(b.passage.wide, b.passage.tall), passage_depth=z1 - z0 + 1, T=g.tall - 1,
                        TT=g.tower_tall - 1, walk=g.walk_row, walk_y=self.g + g.walk_row,
                        at=((x0 + x1 + 1) / 2, self.g + g.tall - 1, z0 - 1))
        elif b.passage is not None and b.passage.cells:   # a wall with a passage (the plain arch)
            xs = sorted({x for x, _ in b.passage.cells})
            info.update(passage=(xs[0] + ax, xs[-1] + ax, b.box.z0 + az, b.box.z1 + az),
                        opening=(b.passage.wide, b.passage.tall), passage_depth=b.box.depth, walk=b.box.height,
                        walk_y=self.g + b.box.height,
                        at=((xs[0] + xs[-1] + 1) / 2 + ax, self.g + b.passage.tall + 1, b.box.z0 + az))
        return info

    def _wall_building(self, b, c):
        p = getattr(self, '_rp', self.style.p)
        P.foundation(c, P.cells(*b.footprint()), batter_every=p.batter_every)
        m = dict(b.m, merlon_phase=c.origin[0])
        return F.check_contract(b.kind, b.form.build(c, m, p))

    def _ring_tower(self, w, bid, b, c):
        before = dict(w.blocks)
        p = getattr(self, '_rp', self.style.p)
        info = F.check_contract(b.kind, b.form.build(c, b.m, p))
        if b.kind == 'corner_tower':
            self._trim_to_usable(w, changed(w, before), c.box(*info['footprint']),
                                 head=self.g + info['top'])
        return info

    def _trim_to_usable(self, w, mine, box, head=None):
        """A corner tower's base batter stops at the usable areas: its blocks
        outside its own box, from the walking level up, on a usable area are
        removed (vision.build_ring). Blocks from `head` up (the tower's deck
        row: a corbelled head 1 out, high over the plot) stay."""
        usable = self.usable_boxes()
        x0, x1, z0, z1 = box
        for (x, y, z) in mine:
            if (x0 <= x <= x1 and z0 <= z <= z1) or y < self.g or \
                    (head is not None and y >= head):
                continue
            if any(a <= x <= b_ and cc <= z <= d for a, b_, cc, d in usable):
                w.remove(x, y, z)

    # ------------------------------------------------------------ ring, pads, lanes
    def tower_boxes(self):
        """Ward footprints of the ring towers in the file."""
        if not hasattr(self, '_tower_boxes'):
            self._tower_boxes = []
            for pl in self.data['buildings']:
                if self.kind_of(pl['id']) == 'ring':
                    b = self.building(pl['id'])
                    self._tower_boxes.append(
                        self.canvas(World(), pl['id'], b).box(*b.footprint()))
        return self._tower_boxes

    def ring_boxes(self):
        """Ward footprints of every ring tower and wall building in the file
        (the curtain leaves their columns to them)."""
        out = []
        for pl in self.data['buildings']:
            if self.kind_of(pl['id']) == 'plot':
                continue
            b = self.building(pl['id'])
            out.append(self.canvas(World(), pl['id'], b).box(*b.footprint()))
        return out

    def curtain_spec(self, variant=FROM_WARD):
        """The curtain's Building; variant (default: the ward's curtain
        "variant") picks a named variant of its spec, None the spec as written."""
        cd = self.data['curtain']
        return Building(cd.get('spec', 'curtain'), self.style, None, cd.get('colourway'),
                        _pick(variant, cd.get('variant')))

    def _curtain(self, w, variant=FROM_WARD):
        p = self.ring_p(variant)
        b = self.curtain_spec(variant)
        skip = self.ring_boxes()
        infos = {}
        for side in self.data['curtain'].get('sides', ('front', 'back', 'left', 'right')):
            c = Canvas.side(w, self.ring, side, self.g, b.roles)
            n = (self.ring[1] - self.ring[0] if side in ('front', 'back')
                 else self.ring[3] - self.ring[2]) + 1
            us = []
            for u in range(n):
                x, _, z = c.pos(u, 0, p.walk_rows[0])
                if not any(a <= x <= b_ and cc <= z <= d for a, b_, cc, d in skip):
                    us.append(u)
            phase = c.origin[0] if side in ('front', 'back') else c.origin[2]
            info = b.form.build(c, dict(b.m, us=us, merlon_phase=phase,
                                        world_u=self._along(c, us)), p)
            infos[side] = dict(info, at=c.point(*info['at']), local=info,
                               accents=[(t, c.point(*q), sd) for t, q, sd in info['accents']])
        return infos

    def _along(self, c, us):
        """{u: world coordinate along the run} for a ring side's columns: world X
        where the run lies along X, else world Z (None without a world block)."""
        if 'world' not in self.data or not us:
            return None
        at = lambda u: self.xz(*c.pos(u, 0, 0)[0::2])     # noqa: E731
        k = 0 if at(us[0])[0] != at(us[0] + 1)[0] else 1
        return {u: at(u)[k] for u in us}

    def plot_modules(self):
        """[(plots, usable box)] for every module: each plot building's plots
        as one, every other plot on its own."""
        taken, out = set(), []
        for pl in self.data['buildings']:
            if 'plots' in pl:
                qs = [tuple(q) for q in pl['plots']]
                taken |= set(qs)
                out.append((qs, self.usable_box(pl['id'])))
        n = self.border
        for j in range(self.n[1]):
            for i in range(self.n[0]):
                if (i, j) not in taken:
                    x0, x1, z0, z1 = self.plot_box(i, j)
                    out.append(([(i, j)], (x0 + n, x1 - n, z0 + n, z1 - n)))
        return out

    def usable_boxes(self):
        return [u for _, u in self.plot_modules()]

    def border_cells(self):
        """Every plot cell outside its module's usable area (lanes, or under
        the curtain)."""
        out = []
        for qs, (ux0, ux1, uz0, uz1) in self.plot_modules():
            for q in qs:
                x0, x1, z0, z1 = self.plot_box(*q)
                out += [(x, z) for x in range(x0, x1 + 1) for z in range(z0, z1 + 1)
                        if not (ux0 <= x <= ux1 and uz0 <= z <= uz1)]
        return out

    def _pad_canvas(self, w):
        return Canvas(w, (0, self.g, 0), 0, self.style.roles(self.data['pads'].get('colourway')))

    def _pads(self, w):
        c = self._pad_canvas(w)
        for j in range(self.n[1]):
            for i in range(self.n[0]):
                P.pad(c, *self.plot_box(i, j), top='pad', fill='base')
        self._lanes(w)

    def _lanes(self, w):
        c = self._pad_canvas(w)
        for x, z in self.border_cells():
            b = c.get(x, -1, z)
            if (b is None or c.is_role(x, -1, z, 'pad') or c.is_role(x, -1, z, 'path')) and \
                    c.get(x, 0, z) is None:
                c.put(x, -1, z, 'lane')

    def _plot_building(self, w, bid, b, c):
        """Draw a plot building. standalone (vision.put_module): drawn on its
        own in the module frame (and weathered there first with
        weather_alone, as vision_modules' stable and workshop do), then set on
        its plots with the blocks low in the outer borders (walking level - 1
        up to `overhead` rows above it) trimmed, as the borders are lanes.
        weather_shift [dx, dy, dz]: with weather_alone, weather the module as if
        drawn shifted by that much (the old builder's own frame).

        Placement keys for a standalone building: turn / mirror (the module
        is drawn and weathered in its own frame, then turned a number of
        quarter turns clockwise seen from above and / or mirrored in its own
        x: see module_transform), alone_g (the walking level
        of its own frame, default 0: weathering hashes y, and an old builder
        drew at another level), clear_below (the module's plots are dug out
        from the building's lowest block up to the pad, as an underground
        vault replaces the pad's plinth; under a column where something already
        stands on the pad, such as the curtain over an outer border, the pad
        level itself is kept), ground_top (pad cells the building
        leaves empty at the pad level get the pad block, as the old
        workshop module fills them). Otherwise drawn in place."""
        pl = self.placements[bid]
        if 'mason' in pl and 'plots' in pl:
            return self._mason_building(w, bid, b)
        t = self.module_transform(bid)
        if not pl.get('standalone'):
            if t is not None:
                raise ValueError(f'{bid}: "turn" / "mirror" need a standalone placement')
            return F.check_contract(b.kind, b.form.build(c, b.m, self.style.p))
        scratch = World()
        ag = pl.get('alone_g', 0)
        sc = Canvas(scratch, (0, ag, 0), 0, b.roles)
        info = F.check_contract(b.kind, b.form.build(sc, b.m, self.style.p))
        if pl.get('weather_alone'):
            shift = pl.get('weather_shift')
            if shift:                  # weathered in the frame the old builder drew in
                moved = World()
                for pos, blk in scratch.items():
                    moved.put(*(a + d for a, d in zip(pos, shift)), blk.name, **blk.props)
                self.style.weather(moved)
                scratch = World()
                for pos, blk in moved.items():
                    scratch.put(*(a - d for a, d in zip(pos, shift)), blk.name, **blk.props)
            else:
                self.style.weather(scratch)
        if t is not None:              # turned / mirrored onto the plots, after weathering
            scratch = t.apply(scratch)
        mx0, mx1, mz0, mz1 = self.module_box(bid)
        c = Canvas(c.world, (mx0, self.g, mz0), 0, b.roles)   # module box frame, unturned
        ux0, ux1, uz0, uz1 = [v - o for v, o in zip(self.usable_box(bid), (mx0, mx0, mz0, mz0))]
        if pl.get('clear_below') and scratch.blocks:
            lo = min(y for _, y, _ in scratch.blocks) - ag
            for x in range(mx1 - mx0 + 1):
                for z in range(mz1 - mz0 + 1):
                    # the pad level stays under anything already standing on it (the curtain
                    # or a ring tower over the plot's outer border): only dig below it there
                    top = -2 if c.get(x, 0, z) is not None else -1
                    c.clear(x, lo, z, x, top, z)
        trimmed = 0
        for (x, y, z), blk in scratch.items():
            y -= ag
            if not (ux0 <= x <= ux1 and uz0 <= z <= uz1) and -1 <= y < self.overhead:
                trimmed += 1
                continue
            w.put(*c.pos(x, y, z), blk.name, **blk.props)
        if pl.get('ground_top'):
            for x in range(mx1 - mx0 + 1):
                for z in range(mz1 - mz0 + 1):
                    if c.get(x, -1, z) is None:
                        c.put(x, -1, z, pl['ground_top'])
        return dict(info, trimmed=trimmed)

    def _mason_building(self, w, bid, b):
        """Stamp a Mason building (MasonModule b) onto its plots: its site
        without its own grass, centred in the module's own frame, turned /
        mirrored as placed ("turn", "mirror"), and its blocks low in the outer
        borders (the pad's row up to `overhead` rows over the walking level)
        left out, as the borders are lanes (as a standalone building's are),
        unless the placement says "trim": false (a yard fenced on the lanes'
        inner edge, as the food farm). Its walking level (Mason's y 0) is the ward's; under it each column the
        building reaches down into (a vault under the plot) is dug out first
        (stamp). The style's weathering then runs over it with
        the rest of the ward. Its info's 'point' takes a point in the file's
        `blocks:` frame to the ward's (a label on it)."""
        from blockrender.mason.stamp import stamp
        pl = self.placements[bid]
        wf, df = self.module_frame(bid)
        sw, sd = b.size()
        if sw > wf or sd > df:
            raise ValueError(f'{bid}: {b.name} is on a site {sw} x {sd}, bigger than its plots ({wf} x {df})')
        k = pl.get('turn', 0) % 4
        mx0, mx1, mz0, mz1 = self.module_box(bid)
        tw, td = (sd, sw) if k % 2 else (sw, sd)       # the site turned, centred in the module box
        dx, dz = (mx1 - mx0 + 1 - tw) // 2, (mz1 - mz0 + 1 - td) // 2
        ux0, ux1, uz0, uz1 = [v - o for v, o in zip(self.usable_box(bid), (mx0, mx0, mz0, mz0))]
        trimmed = []

        def keep(x, y, z):                             # not low in a lane (all of it with "trim": false)
            if pl.get('trim') is False:
                return True
            x, z = x + dx, z + dz
            ok = ux0 <= x <= ux1 and uz0 <= z <= uz1 or not -1 <= y < self.overhead
            if not ok:
                trimmed.append((x, y, z))
            return ok
        st = stamp(w, b.path, (mx0 + dx, self.g, mz0 + dz), turn=k, mirror=bool(pl.get('mirror')),
                   swaps=b.swaps, keep=keep)
        top = max((y for _, y, _ in st.world.blocks), default=self.g) - self.g
        return {'footprint': self.module_cell_box(bid), 'at': (wf / 2, top + 1, df / 2), 'accents': [],
                'trimmed': len(set(trimmed)), 'mason': b.path,
                'point': st.point}                     # the file's blocks: frame -> ward (labels)

    def module_cell_box(self, bid):
        """The module's own-frame footprint (x0, x1, z0, z1)."""
        wf, df = self.module_frame(bid)
        return 0, wf - 1, 0, df - 1

    def _stubs(self, w, ids, boxes, n, forms=None):
        """View-only curtain stubs either side of each building on the front
        wall: the Mason stub (STUB_FILE, `n` columns long) stamped on the
        ring's field face, a column inside another building's box left out.
        Beside a gate form that is the wall itself (a Mason wall run with a
        passage, the plain arch) the stub as tall as that wall (STUB_TALL)."""
        from blockrender.mason.load import load
        from blockrender.mason.stamp import stamp
        rz0 = self.ring[2]
        made = set()
        for i in ids:
            if self.placements[i].get('wall') != 'front':
                continue
            path, stub = self.wall_mason(i, (forms or {}).get(i)), STUB_FILE
            if path:
                mb = load(path)
                if getattr(mb, 'gatehouse', None) is None and mb.passage is not None:
                    stub = STUB_TALL.get(mb.box.height, STUB_FILE)
            x0, x1 = boxes[i][0], boxes[i][1]
            for a in (x0 - n, x1 + 1):
                def keep(x, y, z, a=a):
                    return not any(bx[0] <= a + x <= bx[1] and bx[2] <= rz0 + z <= bx[3] for bx in boxes.values())
                st = stamp(w, stub, (a, self.g, rz0), keep=keep)
                if st.size[0] != n:
                    raise ValueError(f'{stub}: a stub {st.size[0]} long, asked for {n}')
                made |= set(st.world.blocks)
        return made

    @staticmethod
    def _to_ward(c, info):
        out = dict(info)
        out['local'] = info
        out['origin'], out['rotate'] = c.origin, c.rotate
        out['footprint'] = c.box(*info['footprint'])
        if 'passage' in info:
            out['passage'] = c.box(*info['passage'])
        if 'walk' in info:
            out['walk_y'] = c.origin[1] + info['walk']    # wall-walk level, ward frame
        out['at'] = c.point(*info['at'])
        out['accents'] = [(t, c.point(*pt), side) for t, pt, side in info['accents']]
        return out

    # ------------------------------------------------------------ world transform
    def world(self):
        return self.data['world']

    def quarter(self):
        return QUARTERS[self.world()['facing'].upper()]

    def anchor_box(self):
        return self.plot_box(*self.world()['anchor_plot'])

    def dy(self):
        return self.world()['walk_y'] - self.g

    def xz(self, x, z):
        """Design block (x, z) -> world block (X, Z): anchor plot centre -> chunk centre."""
        a = self.anchor_box()
        cx, cz = self.world()['chunk']
        dx, dz = 2 * x - (a[0] + a[1]), 2 * z - (a[2] + a[3])
        for _ in range(self.quarter()):
            dx, dz = -dz, dx
        return (dx + 2 * cx * CHUNK + CHUNK - 1) // 2, (dz + 2 * cz * CHUNK + CHUNK - 1) // 2

    def placement(self):
        """blockrender Placement equal to xz() / dy() (checked on the anchor plot)."""
        q = self.quarter()
        a = self.anchor_box()
        X, Z = self.xz(a[0], a[2])
        px, _, pz = Placement(rotate=q).pos(a[0], 0, a[2])
        pl = Placement(offset=(X - px, self.dy(), Z - pz), rotate=q)
        for x, z in ((a[0], a[2]), (a[1], a[3]), (a[0], a[3])):
            X, Z = self.xz(x, z)
            assert pl.pos(x, 0, z)[0::2] == (X, Z), (x, z)
        return pl

    def compass(self, d):
        """Design direction '+x' / '-x' / '+z' / '-z' -> 'N' / 'E' / 'S' / 'W'."""
        v = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}[d]
        for _ in range(self.quarter()):
            v = (-v[1], v[0])
        return {(0, -1): 'N', (1, 0): 'E', (0, 1): 'S', (-1, 0): 'W'}[v]

    def rose(self):
        """blockrender compass dict (design direction -> N/E/S/W), north first."""
        out = {d: self.compass(d) for d in ('-z', '+x', '+z', '-x')}
        first = [k for k, v in out.items() if v == 'N'][0]
        return {first: 'N', **{k: v for k, v in out.items() if k != first}}

    def summary(self):
        wd = self.world()
        return (f'ward {self.name!r}, style {self.style.name!r}: anchor plot '
                f'{tuple(wd["anchor_plot"])} on chunk {tuple(wd["chunk"])}, facing '
                f'{wd["facing"]}, walking level Y {wd["walk_y"]} (DY {self.dy():+d})')
