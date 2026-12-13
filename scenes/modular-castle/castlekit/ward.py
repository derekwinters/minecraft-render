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


class Building:
    """One building spec (buildings/<name>.json) resolved against a style."""

    def __init__(self, name, style, form=None):
        self.data, self.raw, self.path = specs.load(specs.BUILDING_DIR, name)
        self.name = name
        self.style = style
        self.kind = self.data['type']
        self.form_name = style.form_name(self.kind, form or self.data.get('form'))
        self.form = F.get(self.kind, self.form_name)
        m = style.form_defaults(self.kind, self.form_name)
        m = specs.merge(m, self.data.get('measurements', {}))
        m = specs.merge(m, self.data.get('form_measurements', {}).get(self.form_name, {}))
        self.m = m
        self.roles = style.roles(self.data.get('colourway'), self.data.get('roles'))

    def footprint(self):
        return self.form.footprint(self.m, self.style.p)

    def sources(self):
        return specs.sources(self.raw)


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
        self.placements = {p['id']: p for p in self.data['buildings']}

    # ------------------------------------------------------------ layout
    def plot_box(self, i, j):
        x0 = self.origin[0] + self.plot * i
        z0 = self.origin[1] + self.plot * j
        return x0, x0 + self.plot - 1, z0, z0 + self.plot - 1

    def building(self, bid, form=None):
        pl = self.placements[bid]
        return Building(pl['spec'], self.style, form or pl.get('form'))

    def canvas(self, world, bid, b):
        """Canvas placing building `bid` (Building b) on its plot and wall."""
        pl = self.placements[bid]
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
    def build(self, ids=None, forms=None, stubs=0):
        """Fresh World with buildings `ids` (default all), in file order.
        stubs > 0: view-only curtain runs that many columns past each side of
        every wall building on the front wall, built first (as the kit does).
        Returns (world, {id: positions}, {id: info}, {id: Building})."""
        forms = forms or {}
        ids = [p['id'] for p in self.data['buildings'] if ids is None or p['id'] in ids]
        w = World()
        blds = {i: self.building(i, forms.get(i)) for i in ids}
        cans = {i: self.canvas(w, i, blds[i]) for i in ids}
        boxes = {i: cans[i].box(*blds[i].footprint()) for i in ids}
        own, infos = {}, {}
        if stubs:
            own['curtain'] = self._stubs(w, ids, boxes, stubs)
        for i in ids:
            b, c = blds[i], cans[i]
            before = set(w.blocks)
            fp = b.footprint()
            P.foundation(c, P.cells(*fp), batter_every=self.style.p.batter_every)
            m = dict(b.m, merlon_phase=c.origin[0])
            info = F.check_contract(b.kind, b.form.build(c, m, self.style.p))
            infos[i] = self._to_ward(c, info)
            own[i] = set(w.blocks) - before
        if 'curtain' in own:
            for i in ids:
                own['curtain'] -= own[i]
        self.style.weather(w)
        return w, own, infos, blds

    def _stubs(self, w, ids, boxes, n):
        p = self.style.p
        rx0, rx1, rz0, rz1 = self.ring
        c = Canvas(w, (0, self.g, rz0), 0, self.style.roles(self.data['curtain'].get('colourway')))
        made = set()
        for i in ids:
            if self.placements[i]['wall'] != 'front':
                continue
            x0, x1 = boxes[i][0], boxes[i][1]
            for a, b in ((x0 - n, x0 - 1), (x1 + 1, x1 + n)):
                xs = [x for x in range(a, b + 1) if not any(
                    bx[0] <= x <= bx[1] and bx[2] <= rz0 + p.walk_rows[0] <= bx[3]
                    for bx in boxes.values())]
                before = set(w.blocks)
                P.foundation(c, [(x, z) for x in xs for z in range(p.wall_thick)],
                             batter=(0, -1), batter_every=p.batter_every)
                P.wall_run(c, xs, p, phase=0)
                made |= set(w.blocks) - before
        return made

    @staticmethod
    def _to_ward(c, info):
        out = dict(info)
        out['local'] = info
        out['origin'], out['rotate'] = c.origin, c.rotate
        out['footprint'] = c.box(*info['footprint'])
        out['passage'] = c.box(*info['passage'])
        out['walk_y'] = c.origin[1] + info['walk']        # wall-walk level, ward frame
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
