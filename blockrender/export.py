"""3D exporters: a World -> files you can load in Minecraft or open in a browser.

The counterpart of render(): where render() draws a picture, export() writes
the same blocks as

    litematic  Litematica schematic (.litematic), one region
    nbt        vanilla structure-block file (.nbt); split into 48x48x48 tiles
               when the build is bigger than one structure block can load
    mcstructure  Bedrock Edition structure file (.mcstructure, little-endian
               uncompressed NBT); Java block states turned into Bedrock ones
               by bedrock.py; split into 64x384x64 tiles like the .nbt
    mcpack     Bedrock behaviour pack (<name>_bedrock.mcpack) holding the
               .mcstructure file(s), for /structure load in a world or Realm
               (implies mcstructure)
    html       self-contained interactive 3D viewer (one file, no network):
               orbit / zoom / pan, layer slider, block info on hover,
               material lists per layer and for the whole build; also
               draws entities and library-only decor (listed apart as
               "place by hand"), which the other formats leave out; with
               site=False the site's ground (world.site_ground) is left
               out of the build and its materials (a checkbox shows it)
    obj        Wavefront OBJ + MTL with flat block colours (for Blender etc.)
    json       block snapshot (<name>_blocks.json): every block as
               [X, Y, Z, "minecraft:id", {state}], one per line, sorted;
               for diffs and tests (not loadable in game)

plus a short placement note (<name>_placement.txt) with the world corner to
paste at. An export that writes a .litematic or .nbt writes the Bedrock
.mcstructure and .mcpack too, unless bedrock=False (--no-bedrock).

Coordinates: a Placement maps library coordinates to Minecraft world
coordinates (east = +X, up = +Y, south = +Z). By default library x -> X,
y -> Y, z -> Z unchanged; give an offset (and optionally quarter turns or a
mirror) to land the build at its real world position. Every file is written
in world coordinates, so the schematic's origin IS the world corner to paste
it at.

From a scene, mirroring render():

    from blockrender.export import export, Placement
    export(w, 'out/gatehouse', placement=Placement(offset=(2616, 84, -248)),
           name='Gatehouse', formats=('litematic', 'nbt', 'html'))

From the command line (runs a scene file without its __main__ block and
exports a World it defines):

    python -m blockrender.export scenes/x/house.py --world build \\
        --offset 2616,84,-248 --formats litematic,nbt,html --out out/house

    python -m blockrender.export --info out/house.litematic   # decode a file
    python -m blockrender.export --info out/house.mcstructure

--world names a World variable, or a function returning a World (or a tuple
whose first item is one); by default the first `build()` or World found.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import runpy
import sys
from collections import Counter
from dataclasses import dataclass

from . import nbt
from .nbt import Int, Long, LongArray, List, COMPOUND, INT, LIST
from .palette import PALETTE
from .states import Mapper, item_count, CARTS, CW, ENTITIES, MC_DIR
from .world import World, Block

# Java Edition data version written into the files. 3953 = 1.21 (newer
# 1.21.x releases upgrade older files on load; a file newer than the game
# may not load), so the default is the oldest 1.21 release.
DATA_VERSION = 3953
LITEMATIC_VERSION = 6              # Litematica schematic format version
STRUCTURE_MAX = 48                 # structure block load limit per axis
BEDROCK_MAX = (64, 384, 64)        # Bedrock structure block limit (x, y, z)
BEDROCK_NAMESPACE = 'blockrender'  # structure ids in the behaviour pack: blockrender:<name>
AIR = ('minecraft:air', ())
VOID = ('minecraft:structure_void', ())


# ====================================================================== placement
_MIRROR = {'+x': '-x', '-x': '+x'}


@dataclass
class Placement:
    """Library -> world coordinates: optional mirror of x, then `rotate`
    quarter turns clockwise seen from above (north -> east -> south -> west),
    then `offset` (dx, dy, dz) added. Direction properties (facing, wall,
    axis, hinge, stair corners) are turned with the blocks."""
    offset: tuple = (0, 0, 0)
    rotate: int = 0
    mirror_x: bool = False

    def pos(self, x, y, z):
        if self.mirror_x:
            x = -1 - x
        for _ in range(self.rotate % 4):
            x, z = -1 - z, x
        dx, dy, dz = self.offset
        return x + dx, y + dy, z + dz

    def dir(self, d):
        if d not in _MIRROR and d not in CW:
            return d
        if self.mirror_x:
            d = _MIRROR.get(d, d)
        for _ in range(self.rotate % 4):
            d = CW.get(d, d)
        return d

    def apply(self, world: World) -> World:
        if self.offset == (0, 0, 0) and not self.rotate % 4 and not self.mirror_x:
            return world
        out = World()
        for (x, y, z), b in world.items():
            p = dict(b.props)
            for k in ('facing', 'wall'):
                if k in p:
                    p[k] = self.dir(p[k])
            if 'axis' in p and self.rotate % 2 and p['axis'] in ('x', 'z'):
                p['axis'] = 'z' if p['axis'] == 'x' else 'x'
            if 'corner' in p and p['corner']:
                kind, side = p['corner']
                p['corner'] = (kind, self.dir(side))
            if self.mirror_x and 'hinge' in p:
                p['hinge'] = 'right' if p['hinge'] == 'left' else 'left'
            out.blocks[self.pos(x, y, z)] = Block(b.name, p, b.site)
        return out


# ====================================================================== model
class Model:
    """Block states of a World in world coordinates, ready to write."""

    def __init__(self, world: World, placement: Placement | None = None, fallback=None,
                 name='build', void=(), site=True):
        self.name = name
        self.placement = placement or Placement()
        self.world = self.placement.apply(world)
        # world positions the build does not own (another build stands there):
        # empty ones are written as structure_void in the .nbt, so a structure
        # block paste keeps what is there instead of clearing it to air
        self.void = {self.placement.pos(*p) for p in void}
        self.mapper = Mapper(self.world, fallback=fallback)
        self.states = {}                     # pos -> (id, props tuple)
        self.libname = {}                    # pos -> library block name
        # pos -> library name of blocks left out of the files (entities such as
        # an armour stand, library-only decor) that the palette can draw: the
        # viewer shows them, marked "place by hand"; the files never hold them
        self.extras = {}
        for pos in sorted(self.world.blocks, key=lambda p: (p[1], p[2], p[0])):
            st = self.mapper.state(pos)
            if st is None:
                name = self.world.blocks[pos].name
                if name in PALETTE:
                    self.extras[pos] = name
                continue
            mid, props = st
            self.states[pos] = (mid, tuple(sorted(props.items())))
            name = self.world.blocks[pos].name
            if name in CARTS:                # a minecart: its rail in the files, the cart by hand
                self.extras[pos] = name
                name = 'rail'
            self.libname[pos] = name
        if not self.states:
            raise ValueError('nothing to export: the world has no exportable blocks')
        xs, ys, zs = zip(*self.states)
        self.min = (min(xs), min(ys), min(zs))
        self.max = (max(xs), max(ys), max(zs))
        self.size = tuple(b - a + 1 for a, b in zip(self.min, self.max))
        self.unmapped = self.mapper.unmapped
        self.notes = self.mapper.notes
        lo, hi = self.min, self.max
        self.void = {p for p in self.void - set(self.states)
                     if all(lo[a] <= p[a] <= hi[a] for a in range(3))}
        # the site's ground (blocks marked site, world.site_ground): with
        # site=False the viewer, its materials and the .obj leave these out;
        # the schematics and the snapshot always hold every block
        self.site = set() if site else {p for p in self.states if self.world.blocks[p].site}

    def palette(self, include_air=True):
        """Ordered state list (air first) and state -> index."""
        pal = [AIR] if include_air else []
        seen = {AIR: 0} if include_air else {}
        for st in self.states.values():
            if st not in seen:
                seen[st] = len(pal)
                pal.append(st)
        return pal, seen

    def materials(self, ys=None):
        """{item: count} to build it, the site's ground (self.site) left out."""
        c = Counter()
        for pos, (mid, props) in self.states.items():
            if ys is not None and pos[1] not in ys or pos in self.site:
                continue
            item, n = item_count(mid, dict(props))
            if n:
                c[item] += n
        return c


def _state_nbt(st):
    mid, props = st
    d = {'Name': mid}
    if props:
        d['Properties'] = {k: str(v) for k, v in props}
    return d


# ====================================================================== litematic
def pack_bits(values, bits):
    """Litematica's LitematicaBitArray packing: value i occupies bits
    [i*bits, (i+1)*bits) of a little-endian bit stream cut into 64-bit
    longs; values may span two longs. Returns signed 64-bit ints."""
    n = len(values)
    longs = [0] * ((n * bits + 63) // 64)
    mask = (1 << bits) - 1
    for i, v in enumerate(values):
        if v & ~mask:
            raise ValueError(f'value {v} does not fit in {bits} bits')
        start = i * bits
        si, off = start >> 6, start & 63
        longs[si] |= (v << off) & 0xFFFFFFFFFFFFFFFF
        ei = ((i + 1) * bits - 1) >> 6
        if ei != si:
            longs[ei] |= v >> (64 - off)
    return [x - (1 << 64) if x >= (1 << 63) else x for x in longs]


def unpack_bits(longs, bits, n):
    """Inverse of pack_bits."""
    u = [x & 0xFFFFFFFFFFFFFFFF for x in longs]
    mask = (1 << bits) - 1
    out = []
    for i in range(n):
        start = i * bits
        si, off = start >> 6, start & 63
        ei = ((i + 1) * bits - 1) >> 6
        v = u[si] >> off
        if ei != si:
            v |= u[ei] << (64 - off)
        out.append(v & mask)
    return out


def litematic_bits(palette_len):
    return max(2, (palette_len - 1).bit_length())


def source_date_ms():
    """Timestamp for exported files, in milliseconds: SOURCE_DATE_EPOCH (seconds,
    the reproducible-builds convention) when set to an integer, else 0. Never the
    clock, so the same world always gives the same bytes."""
    try:
        return max(0, int(os.environ.get('SOURCE_DATE_EPOCH', ''))) * 1000
    except ValueError:
        return 0


def write_litematic(model: Model, path, author='blockrender', description='',
                    data_version=DATA_VERSION, version=LITEMATIC_VERSION, time_ms=None):
    """Write a Litematica schematic. TimeCreated/TimeModified are `time_ms`, else
    source_date_ms() (SOURCE_DATE_EPOCH or 0), so the output is reproducible."""
    pal, idx = model.palette(include_air=True)
    sx, sy, sz = model.size
    x0, y0, z0 = model.min
    vals = [0] * (sx * sy * sz)
    for (x, y, z), st in model.states.items():
        vals[((y - y0) * sz + (z - z0)) * sx + (x - x0)] = idx[st]
    bits = litematic_bits(len(pal))
    now = source_date_ms() if time_ms is None else int(time_ms)
    size = {'x': Int(sx), 'y': Int(sy), 'z': Int(sz)}
    region = {
        'Position': {'x': Int(0), 'y': Int(0), 'z': Int(0)},
        'Size': dict(size),
        'BlockStatePalette': List(COMPOUND, [_state_nbt(s) for s in pal]),
        'BlockStates': LongArray(pack_bits(vals, bits)),
        'TileEntities': List(COMPOUND),
        'Entities': List(COMPOUND),
        'PendingBlockTicks': List(COMPOUND),
        'PendingFluidTicks': List(COMPOUND),
    }
    root = {
        'Version': Int(version),
        'MinecraftDataVersion': Int(data_version),
        'Metadata': {
            'Name': model.name,
            'Author': author,
            'Description': description,
            'RegionCount': Int(1),
            'TotalVolume': Int(sx * sy * sz),
            'TotalBlocks': Int(len(model.states)),
            'TimeCreated': Long(now),
            'TimeModified': Long(now),
            'EnclosingSize': size,
        },
        'Regions': {model.name: region},
    }
    nbt.write(path, root)
    return path


def read_litematic(path):
    """{(x, y, z) relative to the schematic origin: (id, props tuple)} (air left
    out), plus the root compound."""
    root = nbt.read(path)
    out = {}
    for reg in root['Regions'].values():
        P, S = reg['Position'], reg['Size']
        sx, sy, sz = abs(S['x']), abs(S['y']), abs(S['z'])
        pal = [(e['Name'], tuple(sorted(e.get('Properties', {}).items())))
               for e in reg['BlockStatePalette']]
        vals = unpack_bits(reg['BlockStates'], litematic_bits(len(pal)), sx * sy * sz)
        for i, v in enumerate(vals):
            if pal[v][0] == 'minecraft:air':
                continue
            x = i % sx
            z = (i // sx) % sz
            y = i // (sx * sz)
            out[(P['x'] + x, P['y'] + y, P['z'] + z)] = pal[v]
    return out, root


# ====================================================================== structure nbt
def structure_tiles(model: Model, limit=STRUCTURE_MAX):
    """[(tile index (i, j, k), world min corner, size)] covering the build;
    `limit` is one size for every axis or (x, y, z)."""
    out = []
    lim = tuple(limit) if isinstance(limit, (tuple, list)) else (limit,) * 3
    n = [math.ceil(s / m) for s, m in zip(model.size, lim)]
    for i in range(n[0]):
        for j in range(n[1]):
            for k in range(n[2]):
                lo = (model.min[0] + i * lim[0], model.min[1] + j * lim[1], model.min[2] + k * lim[2])
                sz = tuple(min(lim[a], model.max[a] - lo[a] + 1) for a in range(3))
                out.append(((i, j, k), lo, sz))
    return out


def write_structure(model: Model, path_prefix, data_version=DATA_VERSION, include_air=True,
                    limit=STRUCTURE_MAX):
    """Write one .nbt (or one per 48-block tile). Returns [(path, corner, size)]."""
    tiles = structure_tiles(model, limit)
    written = []
    for (i, j, k), lo, size in tiles:
        pal, idx = [], {}
        blocks = []
        for y in range(size[1]):
            for z in range(size[2]):
                for x in range(size[0]):
                    wp = (lo[0] + x, lo[1] + y, lo[2] + z)
                    st = model.states.get(wp)
                    if st is None:
                        if wp in model.void:
                            st = VOID
                        elif not include_air:
                            continue
                        else:
                            st = AIR
                    if st not in idx:
                        idx[st] = len(pal)
                        pal.append(st)
                    blocks.append({'pos': List(3, [Int(x), Int(y), Int(z)]),
                                   'state': Int(idx[st])})
        root = {
            'DataVersion': Int(data_version),
            'size': List(3, [Int(s) for s in size]),
            'palette': List(COMPOUND, [_state_nbt(s) for s in pal]),
            'blocks': List(COMPOUND, blocks),
            'entities': List(COMPOUND),
        }
        p = f'{path_prefix}.nbt' if len(tiles) == 1 else f'{path_prefix}_tile_{i}_{j}_{k}.nbt'
        nbt.write(p, root)
        written.append((p, lo, size))
    return written


def read_structure(path):
    """{(x, y, z) relative to the structure corner: (id, props tuple)} (air
    left out), plus the root compound."""
    root = nbt.read(path)
    pal = [(e['Name'], tuple(sorted(e.get('Properties', {}).items()))) for e in root['palette']]
    out = {}
    for b in root['blocks']:
        st = pal[b['state']]
        if st[0] != 'minecraft:air':
            out[tuple(b['pos'])] = st
    return out, root


# ====================================================================== bedrock .mcstructure
def mcstructure_id(path):
    """Structure id of a .mcstructure in the behaviour pack (blockrender:<file stem>)."""
    return f'{BEDROCK_NAMESPACE}:{os.path.splitext(os.path.basename(path))[0]}'


def mcstructure_prefix(path_prefix):
    """The path prefix of the Bedrock files: the file name part in lower case
    letters, digits and _ only (Bedrock structure names)."""
    d, b = os.path.split(path_prefix)
    b = ''.join(c if c.isalnum() or c == '_' else '_' for c in b.lower())
    return os.path.join(d, b)


def write_mcstructure(model: Model, path_prefix, include_air=True, limit=BEDROCK_MAX):
    """Write one Bedrock .mcstructure (or one per 64 x 384 x 64 tile).

    Little-endian, uncompressed NBT, format_version 1 (the version every
    Bedrock release and Structura read). Blocks go through bedrock.convert;
    cells with no block are air, as in the .nbt (include_air=False: void, -1,
    so pasting keeps what is there); model.void cells are always void (-1).
    Waterlogged blocks get water in the second
    layer. Returns ([(path, corner, size)], {issue: count})."""
    from . import bedrock as BR
    prefix = mcstructure_prefix(path_prefix)
    tiles = structure_tiles(model, limit)
    conv, issues, written = {}, Counter(), []
    air = BR.Converted('minecraft:air', {})
    water = BR.Converted('minecraft:water', {'liquid_depth': 0})
    for (i, j, k), lo, size in tiles:
        sx, sy, sz = size
        # air is always palette entry 0: Structura takes entry 0 as air when a
        # structure has none
        pal, idx = [air], {air.key(): 0}

        def index(c):
            if c.key() not in idx:
                idx[c.key()] = len(pal)
                pal.append(c)
            return idx[c.key()]

        layer0 = [0 if include_air else -1] * (sx * sy * sz)
        layer1 = [-1] * (sx * sy * sz)
        if include_air:
            for (x, y, z) in model.void:
                rx, ry, rz = x - lo[0], y - lo[1], z - lo[2]
                if 0 <= rx < sx and 0 <= ry < sy and 0 <= rz < sz:
                    layer0[(rx * sy + ry) * sz + rz] = -1
        position_data = {}
        for (x, y, z), st in model.states.items():
            rx, ry, rz = x - lo[0], y - lo[1], z - lo[2]
            if not (0 <= rx < sx and 0 <= ry < sy and 0 <= rz < sz):
                continue
            if st not in conv:
                conv[st] = BR.convert(*st)
            c = conv[st]
            if c.issue:
                issues[c.issue] += 1
            n = (rx * sy + ry) * sz + rz          # x slowest, z fastest
            layer0[n] = index(c)
            if c.waterlogged:
                layer1[n] = index(water)
            be = BR.block_entity(st[0], st[1], (x, y, z))
            if be is not None:
                position_data[str(n)] = {'block_entity_data': be}
        root = {
            'format_version': Int(1),
            'size': List(INT, [Int(v) for v in size]),
            'structure': {
                'block_indices': List(LIST, [List(INT, layer0), List(INT, layer1)]),
                'entities': List(COMPOUND),
                'palette': {'default': {
                    'block_palette': List(COMPOUND, [BR.palette_entry(c) for c in pal]),
                    'block_position_data': position_data,
                }},
            },
            'structure_world_origin': List(INT, [Int(v) for v in lo]),
        }
        p = f'{prefix}.mcstructure' if len(tiles) == 1 else f'{prefix}_tile_{i}_{j}_{k}.mcstructure'
        nbt.write(p, root, little=True)
        written.append((p, lo, size))
    return written, dict(issues)


def read_mcstructure(path):
    """{(x, y, z) relative to the structure corner: (name, states tuple)} of the
    first layer (air and void left out), plus the root compound."""
    root = nbt.read(path, little=True)
    sx, sy, sz = root['size']
    st = root['structure']
    pal = [(e['name'], tuple(sorted(e['states'].items())))
           for e in st['palette']['default']['block_palette']]
    out = {}
    for n, v in enumerate(st['block_indices'][0]):
        if v < 0 or pal[v][0] == 'minecraft:air':
            continue
        out[(n // (sy * sz), (n // sz) % sy, n % sz)] = pal[v]
    return out, root


def _pack_uuid(key):
    """A UUID in the standard random (version 4) form, but derived from `key`
    so a re-export keeps the same pack identity."""
    import hashlib
    import uuid
    h = bytearray(hashlib.sha256(('blockrender/mcpack/' + key).encode()).digest()[:16])
    h[6] = (h[6] & 0x0F) | 0x40               # version 4
    h[8] = (h[8] & 0x3F) | 0x80               # RFC 4122 variant (8, 9, a or b)
    return str(uuid.UUID(bytes=bytes(h)))


def pack_icon_png():
    """A 64 x 64 pack_icon.png: one block drawn in the renders' three-tone
    shading (stone grey on the light background); procedural, no game assets."""
    import io
    from PIL import Image, ImageDraw
    im = Image.new('RGB', (64, 64), (236, 233, 226))
    d = ImageDraw.Draw(im)
    c, t = (32, 32), 18                        # centre, half-width of the cube
    top = [(c[0], c[1] - 2 * t + 4), (c[0] + t + 6, c[1] - t + 6),
           (c[0], c[1] + 2), (c[0] - t - 6, c[1] - t + 6)]
    left = [top[3], top[2], (c[0], c[1] + 2 * t - 2), (c[0] - t - 6, c[1] + t - 2)]
    right = [top[2], top[1], (c[0] + t + 6, c[1] + t - 2), (c[0], c[1] + 2 * t - 2)]
    for poly, col in ((top, (176, 176, 172)), (left, (138, 138, 134)), (right, (112, 112, 108))):
        d.polygon(poly, fill=col, outline=(60, 60, 58))
    out = io.BytesIO()
    im.save(out, 'PNG', optimize=False)
    return out.getvalue()


def write_mcpack(model: Model, path, structures):
    """A Bedrock behaviour pack (.mcpack, a zip) holding the .mcstructure
    files under structures/blockrender/, so `/structure load blockrender:<name>`
    finds them once the pack is applied to a world or Realm.

    Laid out as the game imports it: manifest.json (format 2, header named
    "<Name> structure", min_engine_version 1.20.0), pack_icon.png, and the
    folders as their own zip entries. The header and module UUIDs are in the
    random (version 4) form but derived from the build's name, so a re-export
    is the same pack; the version is [1, 0, N] with N = 1 + (a hash of the
    structure files mod 999), small, and different when the build changes.
    The same build always gives the same bytes."""
    import hashlib
    import zipfile
    files = []
    for p, _, _ in structures:
        with open(p, 'rb') as f:
            files.append((f'structures/{BEDROCK_NAMESPACE}/{os.path.basename(p)}', f.read()))
    digest = hashlib.sha256(b''.join(data for _, data in files)).hexdigest()
    ver = [1, 0, 1 + int(digest[:8], 16) % 999]
    title = model.name.replace('_', ' ').replace('-', ' ').strip().title() or 'Build'
    manifest = {
        'format_version': 2,
        'header': {
            'name': f'{title} structure',
            'description': 'Load with /structure load ' + ', '.join(
                mcstructure_id(p) for p, _, _ in structures),
            'uuid': _pack_uuid(model.name + '/header'),
            'version': ver,
            'min_engine_version': [1, 20, 0],
        },
        'modules': [{'type': 'data', 'uuid': _pack_uuid(model.name + '/data'),
                     'version': ver}],
    }
    entries = [('manifest.json', (json.dumps(manifest, indent=2) + '\n').encode()),
               ('pack_icon.png', pack_icon_png()),
               ('structures/', None), (f'structures/{BEDROCK_NAMESPACE}/', None)] + files
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, data in entries:
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            if data is None:                   # a folder entry
                info.external_attr = (0o40755 << 16) | 0x10
                z.writestr(info, b'')
                continue
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, data)
    return path


# ====================================================================== geometry (viewer / obj)
P16 = 1 / 16
_HALF = {'+x': ((.5, 1), (0, 1)), '-x': ((0, .5), (0, 1)),
         '+z': ((0, 1), (.5, 1)), '-z': ((0, 1), (0, .5))}
_LIB = {'east': '+x', 'west': '-x', 'south': '+z', 'north': '-z'}
_CCW = {v: k for k, v in CW.items()}


def _isect(a, b):
    return ((max(a[0][0], b[0][0]), min(a[0][1], b[0][1])),
            (max(a[1][0], b[1][0]), min(a[1][1], b[1][1])))


def _edge_box(side, t, y0=0.0, y1=1.0, a0=0.0, a1=1.0):
    """Thin box of thickness t against cell side `side`, spanning a0..a1 along it."""
    if side == '-z':
        return (a0, y0, 0), (a1, y1, t)
    if side == '+z':
        return (a0, y0, 1 - t), (a1, y1, 1)
    if side == '-x':
        return (0, y0, a0), (t, y1, a1)
    return (1 - t, y0, a0), (1, y1, a1)


def state_boxes(mid, props):
    """Axis-aligned boxes [(lo, hi)] in block units approximating a block state
    (for the viewer and OBJ; Minecraft's own models are not used)."""
    n = mid.split(':', 1)[-1]
    p = dict(props)
    f = _LIB.get(p.get('facing', ''), None)
    if n.endswith('_slab'):
        t = p.get('type', 'bottom')
        return [((0, 0, 0), (1, 1, 1))] if t == 'double' else \
            [((0, .5, 0), (1, 1, 1))] if t == 'top' else [((0, 0, 0), (1, .5, 1))]
    if n.endswith('_stairs'):
        top = p.get('half') == 'top'
        shape = p.get('shape', 'straight')
        fx = _HALF[f]
        parts = []
        if shape == 'straight':
            parts = [fx]
        else:
            kind, lr = shape.split('_')
            side = _CCW[f] if lr == 'left' else CW[f]
            if kind == 'outer':
                parts = [_isect(fx, _HALF[side])]
            else:
                parts = [fx, _isect(_HALF[{'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}[f]],
                                    _HALF[side])]
        base = ((0, .5, 0), (1, 1, 1)) if top else ((0, 0, 0), (1, .5, 1))
        y0, y1 = (0, .5) if top else (.5, 1)
        return [base] + [((xr[0], y0, zr[0]), (xr[1], y1, zr[1])) for xr, zr in parts]
    if n.endswith('_door'):
        # Minecraft: the panel sits on the side opposite `facing`; open doors
        # swing onto the hinge side
        side = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}[f]
        if p.get('open') == 'true':
            side = CW[f] if p.get('hinge') == 'right' else _CCW[f]
        return [_edge_box(side, 3 / 16)]
    if n.endswith('_trapdoor'):
        if p.get('open') == 'true':
            return [_edge_box({'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}[f], 3 / 16)]
        return [((0, 13 / 16, 0), (1, 1, 1))] if p.get('half') == 'top' else \
            [((0, 0, 0), (1, 3 / 16, 1))]
    if n.endswith('_wall') and not n.endswith(('_wall_torch', '_wall_banner')):
        out = []
        if p.get('up') == 'true':
            out.append(((.25, 0, .25), (.75, 1, .75)))
        arms = {'north': ((5 / 16, 0, 0), (11 / 16, 1, .5)), 'south': ((5 / 16, 0, .5), (11 / 16, 1, 1)),
                'west': ((0, 0, 5 / 16), (.5, 1, 11 / 16)), 'east': ((.5, 0, 5 / 16), (1, 1, 11 / 16))}
        for k, (lo, hi) in arms.items():
            v = p.get(k, 'none')
            if v != 'none':
                h = 1 if v == 'tall' else 14 / 16
                out.append((lo, (hi[0], h, hi[2])))
        return out or [((.25, 0, .25), (.75, 1, .75))]
    if n.endswith('_pane') or n == 'iron_bars':
        out = [((7 / 16, 0, 7 / 16), (9 / 16, 1, 9 / 16))]
        arms = {'north': ((7 / 16, 0, 0), (9 / 16, 1, 7 / 16)), 'south': ((7 / 16, 0, 9 / 16), (9 / 16, 1, 1)),
                'west': ((0, 0, 7 / 16), (7 / 16, 1, 9 / 16)), 'east': ((9 / 16, 0, 7 / 16), (1, 1, 9 / 16))}
        out += [arms[k] for k in arms if p.get(k) == 'true']
        return out
    if n.endswith('_fence'):
        out = [((6 / 16, 0, 6 / 16), (10 / 16, 1, 10 / 16))]
        for k, (lo, hi) in {'north': ((7 / 16, 0, 0), (9 / 16, 1, 6 / 16)),
                            'south': ((7 / 16, 0, 10 / 16), (9 / 16, 1, 1)),
                            'west': ((0, 0, 7 / 16), (6 / 16, 1, 9 / 16)),
                            'east': ((10 / 16, 0, 7 / 16), (1, 1, 9 / 16))}.items():
            if p.get(k) == 'true':
                out += [((lo[0], 6 / 16, lo[2]), (hi[0], 9 / 16, hi[2])),
                        ((lo[0], 12 / 16, lo[2]), (hi[0], 15 / 16, hi[2]))]
        return out
    if n.endswith('_fence_gate'):
        if f in ('+z', '-z'):
            return [((0, 5 / 16, 7 / 16), (1, 1, 9 / 16))]
        return [((7 / 16, 5 / 16, 0), (9 / 16, 1, 1))]
    if n in ('wall_torch', 'soul_wall_torch', 'redstone_wall_torch'):
        w = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}[f]
        dx, dz = {'+x': (.3, 0), '-x': (-.3, 0), '+z': (0, .3), '-z': (0, -.3)}[w]
        return [((.42 + dx, .2, .42 + dz), (.58 + dx, .85, .58 + dz))]
    if n in ('torch', 'soul_torch', 'redstone_torch'):
        return [((.42, 0, .42), (.58, .65, .58))]
    if n.endswith('_wall_banner'):
        w = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}[f]
        return [_edge_box(w, 2 / 16, -1 + 1 / 16, 1, 1 / 16, 15 / 16)]
    if n.endswith('_banner'):
        return [((7 / 16, 0, 7 / 16), (9 / 16, 1.9, 9 / 16)), ((1 / 16, .9, 7 / 16), (15 / 16, 1.9, 9 / 16))]
    if n in ('lantern', 'soul_lantern'):
        y0 = 1 / 16 if p.get('hanging') == 'true' else 0
        return [((5 / 16, y0, 5 / 16), (11 / 16, y0 + 9 / 16, 11 / 16))]
    if n == 'ladder':
        w = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}[f]
        return [_edge_box(w, 2 / 16)]
    if n.endswith('_carpet') or n == 'rail':
        return [((0, 0, 0), (1, 1 / 16, 1))]
    if n.endswith('_bed'):
        return [((0, 0, 0), (1, 9 / 16, 1))]
    if n.endswith('chest'):
        return [((1 / 16, 0, 1 / 16), (15 / 16, 14 / 16, 15 / 16))]
    if n.endswith('candle'):
        return [((7 / 16, 0, 7 / 16), (9 / 16, 6 / 16, 9 / 16))]
    if n.endswith('_hanging_sign') and not n.endswith('_wall_hanging_sign'):
        if p.get('rotation', '0') in ('4', '12'):
            return [((7 / 16, 0, 1 / 16), (9 / 16, 10 / 16, 15 / 16))]
        return [((1 / 16, 0, 7 / 16), (15 / 16, 10 / 16, 9 / 16))]
    if n in ('chain', 'iron_chain'):
        return [((7 / 16, 0, 7 / 16), (9 / 16, 1, 9 / 16))]
    if n.endswith('_button'):
        w = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}[f]
        return [_edge_box(w, 2 / 16, 6 / 16, 10 / 16, 5 / 16, 11 / 16)]
    if n == 'lever':
        return [((5 / 16, 4 / 16, 5 / 16), (11 / 16, 12 / 16, 11 / 16))]
    if n in ('campfire', 'soul_campfire'):            # the logs and the ember log, as drawn
        from .shapes import campfire_parts
        return [(lo, hi) for lo, hi, _, _ in campfire_parts(f or '-z')]
    if n in ('enchanting_table',):
        return [((0, 0, 0), (1, 12 / 16, 1))]
    if n in ('stonecutter',):
        return [((0, 0, 0), (1, 9 / 16, 1))]
    if n == 'flower_pot' or n.startswith('potted_'):
        return [((5 / 16, 0, 5 / 16), (11 / 16, 6 / 16, 11 / 16))]
    if n in ('cake',):
        return [((1 / 16, 0, 1 / 16), (15 / 16, .5, 15 / 16))]
    if n in ('bell', 'lectern', 'brewing_stand', 'grindstone', 'anvil', 'hopper',
             'pointed_dripstone', 'nether_portal'):
        return [((2 / 16, 0, 2 / 16), (14 / 16, 14 / 16, 14 / 16))]
    if n == 'cactus':
        return [((1 / 16, 0, 1 / 16), (15 / 16, 1, 15 / 16))]
    if n == 'cocoa':
        lo, hi = {'-z': ((5 / 16, 5 / 16, 0), (11 / 16, 12 / 16, 6 / 16)),
                  '+z': ((5 / 16, 5 / 16, 10 / 16), (11 / 16, 12 / 16, 1)),
                  '-x': ((0, 5 / 16, 5 / 16), (6 / 16, 12 / 16, 11 / 16)),
                  '+x': ((10 / 16, 5 / 16, 5 / 16), (1, 12 / 16, 11 / 16))}[f]
        return [(lo, hi)]
    if n in ('wheat', 'carrots', 'potatoes', 'beetroots', 'pumpkin_stem', 'melon_stem', 'nether_wart',
             'sugar_cane', 'bamboo', 'torchflower', 'pitcher_plant', 'sweet_berry_bush',
             'red_mushroom', 'brown_mushroom') or n.endswith(('_sapling', '_tulip')) or n in (
            'poppy', 'dandelion', 'cornflower', 'allium', 'oxeye_daisy', 'lily_of_the_valley',
            'azure_bluet', 'blue_orchid', 'sunflower', 'amethyst_cluster', 'lilac', 'peony',
            'rose_bush'):
        return [((3 / 16, 0, 7.5 / 16), (13 / 16, .8, 8.5 / 16)),
                ((7.5 / 16, 0, 3 / 16), (8.5 / 16, .8, 13 / 16))]
    if n in ('water', 'lava'):
        return [((0, 0, 0), (1, 14 / 16, 1))]
    return [((0, 0, 0), (1, 1, 1))]


# The viewer's Flip toggle draws the build mirrored east <-> west (world x),
# in place: each block's state is mirrored as Minecraft's own mirror does it.
_MX_KEY = {'east': 'west', 'west': 'east'}
_MX_TOKEN = {'east': 'west', 'west': 'east', 'left': 'right', 'right': 'left',
             '+x': '-x', '-x': '+x', 'east_west': 'east_west'}   # a straight rail stays put


def mirror_x_props(props):
    """A block's properties mirrored east <-> west (world x), for the viewer's
    Flip toggle: facings and rail shapes east <-> west, stair corners
    (inner_/outer_) left <-> right, door hinge and chest type left <-> right,
    east / west connections (walls, panes, fences, vines) swapped, rotation
    (signs, banners, heads: 0-15) r -> (16 - r) % 16; axes and everything
    else unchanged. Library props of place-by-hand items mirror too (facing
    or wall '+x' <-> '-x'). Takes and returns [(key, value)] in its order."""
    p = dict(props)
    out = []
    for k, v in props:
        if k in _MX_KEY:
            if _MX_KEY[k] in p:
                v = p[_MX_KEY[k]]
            else:                       # a lone east / west key: the side moves
                k = _MX_KEY[k]
        if k == 'rotation' and str(v).isdigit():
            v = str((16 - int(v)) % 16)
        elif isinstance(v, str):
            v = _MX_TOKEN.get(v) or '_'.join(_MX_TOKEN.get(t, t) for t in v.split('_'))
        out.append((k, v))
    return out


def state_planes(mid, props):
    """Upright double-sided sprite planes [(lo, hi, texture key)] of a block
    state, for the viewer: each runs from its bottom corner `lo` to its top
    corner `hi` across one cell, its texture alpha-tested. A campfire's fire:
    two planes crossed in an X, as wide as the logs (blockrender/shapes.py)."""
    n = mid.split(':', 1)[-1]
    if n in ('campfire', 'soul_campfire'):
        from .shapes import CAMPFIRE_FIRE_CENTRE, CAMPFIRE_FIRE_WIDTH
        (cx, cz), d = CAMPFIRE_FIRE_CENTRE, CAMPFIRE_FIRE_WIDTH / 2 / 2 ** .5
        return [((cx - d, 0, cz - d), (cx + d, 1, cz + d), 'fire'),
                ((cx + d, 0, cz - d), (cx - d, 1, cz + d), 'fire')]
    return []


def state_box_keys(mid, props):
    """Texture key per box of state_boxes (None = the block's own tile)."""
    n = mid.split(':', 1)[-1]
    if n in ('campfire', 'soul_campfire'):
        return [None] * 4 + ['ember']
    return None


def hand_boxes(b, mapper=None, pos=None):
    """[(lo, hi, texture key or None)] in block units approximating the library
    shape of a block that has no vanilla block state (an entity such as an
    armour stand or a cow, or library-only decor such as a log pile), for the
    viewer only. Follows blockrender/shapes.py; key None = the block's own
    top / side textures. Figures may reach outside their cell, as drawn."""
    from .shapes import (ARMOR_STAND_PARTS, COPPER_GOLEM_PARTS, CHOPPING_BLOCK_PARTS,
                         MINECART_CHEST, MINECART_PARTS, ANIMALS, _turn)
    m = PALETTE.get(b.name)
    shape = b.get('shape') or (m.shape if m else 'full')
    facing = b.get('facing')
    back = {'-z': '+z', '+z': '-z', '-x': '+x', '+x': '-x'}
    if shape == 'armor_stand':
        f = back[facing or '-z']
        return [(*_turn(lo, hi, f), k) for lo, hi, k in ARMOR_STAND_PARTS]
    if shape == 'copper_golem':
        f = back[facing or '-z']
        return [(*_turn(lo, hi, f), 'all') for lo, hi in COPPER_GOLEM_PARTS]
    if shape == 'animal':
        kind = b.get('kind') or b.name
        tex = m.tex if m else {}
        return [(*_turn(lo, hi, facing or '+z'), k if k in tex else 'body')
                for k, lo, hi in ANIMALS.get(kind, ANIMALS['cow'])]
    if shape == 'chopping_block':
        return list(CHOPPING_BLOCK_PARTS)
    if shape == 'minecart':
        f = '+x' if b.get('axis', 'z') == 'x' else '+z'
        parts = list(MINECART_PARTS)
        if m is not None and 'chest' in m.tex:
            parts.append((*MINECART_CHEST, 'chest'))
        return [(*_turn(lo, hi, f), k) for lo, hi, k in parts]
    if shape == 'item_frame':
        w, th = b.get('wall', '+z'), 1 / 16
        a0, a1 = (0, 1) if b.get('item') == 'map' else (2 / 16, 14 / 16)
        key = 'map' if b.get('item') == 'map' else 'frame'
        if w == '-y':
            return [((a0, 0, a0), (a1, th, a1), key)]
        if w in ('+z', '-z'):
            z0, z1 = (1 - th, 1) if w == '+z' else (0, th)
            return [((a0, a0, z0), (a1, a1, z1), key)]
        x0, x1 = (1 - th, 1) if w == '+x' else (0, th)
        return [((x0, a0, a0), (x1, a1, a1), key)]
    if shape == 'bottles':
        n = int(b.get('count', 3))
        sw = (lambda lo, hi: ((lo[2], lo[1], lo[0]), (hi[2], hi[1], hi[0]))) \
            if b.get('axis', 'x') == 'z' else (lambda lo, hi: (lo, hi))
        out = []
        for i, k in enumerate(('a', 'b', 'c')[:n]):
            c = (i + 1) / (n + 1)
            out.append((*sw((c - .09, 0, .41), (c + .09, .32, .59)), k))
            out.append((*sw((c - .04, .32, .46), (c + .04, .42, .54)), 'neck'))
        return out
    if shape == 'stairs':
        st = {'facing': MC_DIR[facing or '+z'], 'half': b.get('half', 'bottom'),
              'shape': mapper.stairs_shape(pos, b) if mapper and pos else 'straight'}
        return [(lo, hi, None) for lo, hi in state_boxes('minecraft:x_stairs', st)]
    if shape == 'slab':
        t = b.get('type') or b.get('half', 'bottom')
        return [(lo, hi, None) for lo, hi in state_boxes('minecraft:x_slab', {'type': t})]
    if shape in ('full', 'log_pile'):
        return [((0, 0, 0), (1, 1, 1), None)]
    return [((.2, 0, .2), (.8, .6, .8), None)]     # unknown shape: a small stand-in box


def _avg(arr):
    import numpy as np
    a = np.asarray(arr, float)
    m = a[..., 3] > 16 if a.shape[-1] == 4 else np.ones(a.shape[:2], bool)
    if not m.any():
        return (150, 150, 150)
    return tuple(int(round(v)) for v in a[..., :3][m].mean(0))


def block_colours(libname):
    """(top rgb, side rgb, alpha) averaged from the library's procedural
    textures for a palette block."""
    m = PALETTE.get(libname)
    if m is None:
        return (200, 60, 200), (200, 60, 200), 1.0
    def tex(keys):
        for k in keys:
            try:
                return m.texture(k)
            except KeyError:
                continue
        return m.tex[next(iter(m.tex))]()
    top = _avg(tex(['+y', 'upper', 'lower', 'all']))
    side = _avg(tex(['+x', 'lower', 'upper', 'all']))
    alpha = 0.45 if m.translucent else 1.0
    return top, side, alpha


# ====================================================================== html viewer
class _Atlas:
    """The library's procedural textures for the viewer: one 16x16 tile for the
    top and one for the side of every palette block, packed into a PNG (base64).
    A pair of tiles two blocks share is stored once."""
    T = 16

    def __init__(self):
        self.tiles, self.index, self.pairs = [], {}, {}

    def colours(self, libname):
        return block_colours(libname)

    def _tile(self, m, keys):
        import numpy as np
        for k in keys:
            try:
                a = np.asarray(m.texture(k))
                break
            except KeyError:
                continue
        else:
            return None
        if a.ndim != 3 or a.shape[0] < 1:
            return None
        if a.shape[2] == 3:
            a = np.dstack([a, np.full(a.shape[:2] + (1,), 255, a.dtype)])
        h, w = a.shape[:2]
        ys, xs = np.arange(self.T) * h // self.T, np.arange(self.T) * w // self.T
        return a[ys][:, xs].astype('uint8')

    def _pair(self, top, side):
        """The index of the top tile of a (top, side) pair, added when new."""
        key = top.tobytes() + side.tobytes()
        if key not in self.pairs:
            self.pairs[key] = len(self.tiles)
            self.tiles += [top, side]
        return self.pairs[key]

    def add(self, libname):
        if libname in self.index:
            return self.index[libname]
        m = PALETTE.get(libname)
        top = self._tile(m, ['+y', 'upper', 'lower', 'all']) if m else None
        side = self._tile(m, ['+x', 'lower', 'upper', 'all']) if m else None
        self.index[libname] = None if top is None or side is None else self._pair(top, side)
        return self.index[libname]

    def add_part(self, libname, key):
        """One texture of a palette block (e.g. an armour stand's wooden
        'stand') as a top + side tile pair, for a single box."""
        k = (libname, key)
        if k not in self.index:
            m = PALETTE.get(libname)
            t = self._tile(m, [key]) if m else None
            self.index[k] = None if t is None else self._pair(t, t)
        return self.index[k]

    def pack(self):
        if not self.tiles:
            return None
        import base64, io
        import numpy as np
        from PIL import Image
        cols = 32
        rows = -(-len(self.tiles) // cols)
        img = np.zeros((rows * self.T, cols * self.T, 4), 'uint8')
        for i, t in enumerate(self.tiles):
            r, c = divmod(i, cols)
            img[r * self.T:(r + 1) * self.T, c * self.T:(c + 1) * self.T] = t
        buf = io.BytesIO()
        Image.fromarray(img, 'RGBA').save(buf, 'PNG', optimize=True)
        return {'png': base64.b64encode(buf.getvalue()).decode(), 'cols': cols, 'rows': rows}


# The shapes hand_boxes draws in parts, and every texture key a part may ask for.
HAND_SHAPES = ('armor_stand', 'copper_golem', 'animal', 'chopping_block', 'item_frame', 'bottles', 'minecart')
HAND_KEYS = ('all', 'stand', 'body', 'head', 'handle', 'map', 'frame', 'a', 'b', 'c', 'neck', 'wheel', 'chest')


def viewer_looks():
    """Every palette block's viewer colours and texture tiles, worked out once
    (this needs numpy and Pillow) so `_viewer_data(..., looks=...)` can make a
    viewer's data without them: {'blocks': {name: {'top', 'side', 'alpha',
    'tile'}}, 'parts': {'name|key': tile}, 'atlas': {'png', 'cols', 'rows'}}.
    The docs site's live Mason editor builds this at site-build time and runs
    the rest in the browser (docs/tools/site-pages.md)."""
    from .shapes import ANIMALS
    atlas, blocks, parts = _Atlas(), {}, {}
    keys = set(HAND_KEYS) | {k for kind in ANIMALS.values() for k, _, _ in kind}
    for name in sorted(PALETTE):
        top, side, alpha = block_colours(name)
        e = {'top': list(top), 'side': list(side), 'alpha': alpha}
        tile = atlas.add(name)
        if tile is not None:
            e['tile'] = tile
        blocks[name] = e
        m = PALETTE[name]
        if m.shape in HAND_SHAPES:
            for key in sorted(keys | set(m.tex)):
                t = atlas.add_part(name, key)
                if t is not None:
                    parts[f'{name}|{key}'] = t
    return {'blocks': blocks, 'parts': parts, 'atlas': atlas.pack()}


class _Looks:
    """viewer_looks()'s table in place of an _Atlas: the same answers, with no
    numpy or Pillow. Its atlas is the table's, less the PNG when the caller
    left it out (the live editor loads the PNG once, apart)."""

    def __init__(self, table):
        self.table = table

    def colours(self, libname):
        e = self.table['blocks'].get(libname)
        if e is None:
            return (200, 60, 200), (200, 60, 200), 1.0
        return tuple(e['top']), tuple(e['side']), e['alpha']

    def add(self, libname):
        e = self.table['blocks'].get(libname)
        return e.get('tile') if e else None

    def add_part(self, libname, key):
        return self.table['parts'].get(f'{libname}|{key}')

    def pack(self):
        return self.table.get('atlas')


def _viewer_data(model: Model, title, note, looks=None):
    """The viewer's data for a model. `looks` is a viewer_looks() table to
    take colours and tiles from in place of the textures (no numpy or
    Pillow needed then)."""
    pal, idx = model.palette(include_air=False)
    first_lib = {}
    for pos, st in model.states.items():
        first_lib.setdefault(st, model.libname[pos])
    entries = []
    atlas = _Looks(looks) if looks is not None else _Atlas()
    for st in pal:
        mid, props = st
        top, side, alpha = atlas.colours(first_lib[st])
        boxes = state_boxes(mid, props)
        full = boxes == [((0, 0, 0), (1, 1, 1))] and alpha == 1.0
        item, cnt = item_count(mid, dict(props))
        entries.append({
            'id': mid, 'props': ','.join(f'{k}={v}' for k, v in props),
            'mprops': ','.join(f'{k}={v}' for k, v in mirror_x_props(props)),
            'item': item, 'count': cnt, 'top': top, 'side': side, 'alpha': alpha,
            'full': full, 'boxes': [[*lo, *hi] for lo, hi in boxes],
        })
        tile = atlas.add(first_lib[st])
        if tile is not None:
            entries[-1]['tile'] = tile
        keys = state_box_keys(mid, props)
        if keys:                                        # a box with a texture of its own
            for bx, key in zip(entries[-1]['boxes'], keys):
                t = atlas.add_part(first_lib[st], key) if key else None
                if t is not None:
                    bx.append(t)
        planes = []
        for lo, hi, key in state_planes(mid, props):
            pl = [round(v, 4) for v in (*lo, *hi)]
            t = atlas.add_part(first_lib[st], key)
            if t is not None:
                pl.append(t)
            planes.append(pl)
        if planes:
            entries[-1]['planes'] = planes
    blocks, site = [], []
    for (x, y, z), st in model.states.items():
        (site if (x, y, z) in model.site else blocks).extend(
            (x - model.min[0], y - model.min[1], z - model.min[2], idx[st]))
    # entities and library-only decor: drawn and listed apart as "place by
    # hand", never counted as blocks. One may lie outside the files' box (an
    # armour stand on an otherwise empty top layer): the box and paste corner
    # stay the files', and only the layer slider's range ('ylo'..'yhi') grows
    hand = {}
    for pos, lib in model.extras.items():
        b = model.world.blocks[pos]
        parts = tuple(hand_boxes(b, model.mapper, pos))
        k = (lib, parts)
        if k not in hand:
            hand[k] = len(entries)
            top, side, alpha = atlas.colours(lib)
            boxes = []
            for lo, hi, key in parts:
                bx = [round(v, 4) for v in (*lo, *hi)]
                t = atlas.add_part(lib, key) if key else None
                if t is not None:
                    bx.append(t)
                boxes.append(bx)
            hp = [(pk, pv) for pk, pv in sorted(b.props.items())
                  if isinstance(pv, (str, int, float, bool))]
            e = {'id': lib, 'props': ','.join(f'{pk}={pv}' for pk, pv in hp),
                 'mprops': ','.join(f'{pk}={pv}' for pk, pv in mirror_x_props(hp)),
                 'item': lib, 'count': 0, 'hand': 'entity' if lib in ENTITIES else 'decor',
                 'top': top, 'side': side, 'alpha': alpha, 'full': False, 'boxes': boxes}
            tile = atlas.add(lib)
            if tile is not None:
                e['tile'] = tile
            entries.append(e)
        x, y, z = pos
        blocks += [x - model.min[0], y - model.min[1], z - model.min[2], hand[k]]
    return {
        'title': title, 'note': note, 'origin': list(model.min), 'size': list(model.size),
        'max': list(model.max), 'palette': entries, 'blocks': blocks,
        'total': len(model.states) - len(model.site), 'hand_total': len(model.extras),
        # the site's ground, drawn only when the viewer's "Show the site's ground" is on and
        # never in its materials; 'frame' is the build's own box, for the camera
        'site': site, 'site_total': len(model.site), 'frame': _frame(model),
        'ylo': min([model.min[1]] + [p[1] for p in model.extras]),
        'yhi': max([model.max[1]] + [p[1] for p in model.extras]),
        'atlas': atlas.pack(),
        'unmapped': [f'{k}: {v}' for k, v in model.unmapped.items()],
    }


def _frame(model: Model):
    """The build's box without the site's ground, relative to the files'
    corner ([lo, hi], inclusive), for the viewer's camera to frame."""
    own = [p for p in list(model.states) + list(model.extras) if p not in model.site] or list(model.states)
    return [[min(p[a] for p in own) - model.min[a] for a in range(3)],
            [max(p[a] for p in own) - model.min[a] for a in range(3)]]


def write_html(model: Model, path, title=None, note=''):
    tpl_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'viewer.html')
    with open(tpl_path, encoding='utf-8') as f:
        tpl = f.read()
    data = _viewer_data(model, title or model.name, note)
    js = json.dumps(data, separators=(',', ':')).replace('</', '<\\/')
    html = tpl.replace('/*__DATA__*/null', js).replace('__TITLE__', _html_escape(title or model.name))
    with open(path, 'w', encoding='utf-8') as f:
        f.write(html)
    return path


def _html_escape(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


# ====================================================================== obj
def write_obj(model: Model, path):
    """Wavefront OBJ (+ .mtl next to it), one material per block id, in world
    coordinates relative to the placement corner (vertex = world - corner)."""
    base = os.path.splitext(path)[0]
    mtl = base + '.mtl'
    pal = list(dict.fromkeys(st for p, st in model.states.items() if p not in model.site))
    first_lib = {}
    for pos, st in model.states.items():
        first_lib.setdefault(st, model.libname[pos])
    mats = {}
    for st in pal:
        mats.setdefault(st[0], block_colours(first_lib[st]))
    with open(mtl, 'w') as f:
        for mid, (top, side, alpha) in mats.items():
            r, g, b = (c / 255 for c in side)
            f.write(f'newmtl {mid.replace(":", "_")}\nKd {r:.3f} {g:.3f} {b:.3f}\nd {alpha:.2f}\n\n')
    full = {st for st in pal if state_boxes(*st) == [((0, 0, 0), (1, 1, 1))]}
    lines = [f'# {model.name}: world corner {model.min} = vertex (0, 0, 0)',
             f'mtllib {os.path.basename(mtl)}']
    nv = 0
    faces = {'+x': [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)],
             '-x': [(0, 0, 1), (0, 1, 1), (0, 1, 0), (0, 0, 0)],
             '+y': [(0, 1, 0), (0, 1, 1), (1, 1, 1), (1, 1, 0)],
             '-y': [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)],
             '+z': [(1, 0, 1), (1, 1, 1), (0, 1, 1), (0, 0, 1)],
             '-z': [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0)]}
    step = {'+x': (1, 0, 0), '-x': (-1, 0, 0), '+y': (0, 1, 0), '-y': (0, -1, 0),
            '+z': (0, 0, 1), '-z': (0, 0, -1)}
    cur = None
    for pos, st in sorted(model.states.items(), key=lambda kv: kv[1][0]):
        if pos in model.site:                          # the site's ground: not the build's
            continue
        if st[0] != cur:
            cur = st[0]
            lines.append(f'usemtl {cur.replace(":", "_")}')
        ox, oy, oz = (pos[a] - model.min[a] for a in range(3))
        for lo, hi in state_boxes(*st):
            for d, quad in faces.items():
                if st in full:
                    q = tuple(pos[a] + step[d][a] for a in range(3))
                    if model.states.get(q) in full and q not in model.site:
                        continue
                for c in quad:
                    v = [lo[a] + c[a] * (hi[a] - lo[a]) for a in range(3)]
                    lines.append(f'v {ox + v[0]:.4g} {oy + v[1]:.4g} {oz + v[2]:.4g}')
                lines.append(f'f {nv + 1} {nv + 2} {nv + 3} {nv + 4}')
                nv += 4
    with open(path, 'w') as f:
        f.write('\n'.join(lines) + '\n')
    return path


# ====================================================================== json snapshot
SNAPSHOT_FORMAT = 'blockrender-snapshot'


def write_snapshot(model: Model, path, data_version=DATA_VERSION):
    """Every exported block state in world coordinates, one block per line
    (sorted by Y, Z, X), so two snapshots diff line by line."""
    head = {'format': SNAPSHOT_FORMAT, 'version': 1, 'name': model.name,
            'data_version': data_version, 'count': len(model.states),
            'min': list(model.min), 'max': list(model.max), 'size': list(model.size)}
    rows = [json.dumps([*pos, mid, dict(props)], separators=(', ', ': '))
            for pos, (mid, props) in sorted(model.states.items(),
                                            key=lambda kv: (kv[0][1], kv[0][2], kv[0][0]))]
    body = json.dumps(head)[:-1] + ', "blocks": [\n' + ',\n'.join(rows) + '\n]}\n'
    with open(path, 'w') as f:
        f.write(body)
    return path


def read_snapshot(path):
    """{(X, Y, Z): (id, props tuple)} and the header, like read_litematic."""
    with open(path) as f:
        root = json.load(f)
    if root.get('format') != SNAPSHOT_FORMAT:
        raise ValueError(f'{path}: not a {SNAPSHOT_FORMAT} file')
    blocks = {(x, y, z): (mid, tuple(sorted(props.items())))
              for x, y, z, mid, props in root.pop('blocks')}
    return blocks, root


# ====================================================================== notes
def placement_text(model: Model, files, structures=(), data_version=DATA_VERSION,
                   bedrock=(), bedrock_issues=None, mcpack=None):
    x, y, z = model.min
    X, Y, Z = model.max
    sx, sy, sz = model.size
    lines = [
        f'{model.name}: placement',
        '',
        f'World box: X {x}..{X}, Y {y}..{Y}, Z {z}..{Z}  (size {sx} x {sy} x {sz}: '
        f'east-west x height x north-south)',
        f'Placement corner (minimum X, Y, Z = north-west bottom corner): X {x}  Y {y}  Z {z}',
        f'Blocks: {len(model.states)} (air not counted)',
        *([f'  of them {len(model.site)} the site\'s ground (the ground, lanes and paths, the earth under',
           '  them): in the schematics, left out of the 3D viewer\'s build and its materials'] if model.site else []),
        f'Minecraft Java data version {data_version}; east = +X, south = +Z, up = +Y.',
        '',
        'Litematica: load the .litematic, then in the placement settings set the',
        f'origin to X {x}, Y {y}, Z {z} (rotation none, mirror none).',
    ]
    if structures:
        lines += ['', 'Structure block (vanilla): put the .nbt file(s) in',
                  '  <world>/generated/minecraft/structures/  (name = file name without .nbt),',
                  'place a structure block in Load mode, and set its relative position so the',
                  'structure starts at the corner given below (the structure block itself must',
                  'not be inside the box).']
        for p, lo, size in structures:
            lines.append(f'  {os.path.basename(p)}: corner X {lo[0]} Y {lo[1]} Z {lo[2]}, '
                         f'size {size[0]} x {size[1]} x {size[2]}')
    if model.void:
        lines += ['', f'Kept cells: {len(model.void)} empty cells in the box belong to another build.',
                  'The .nbt holds them as structure_void and the .mcstructure as structure void',
                  '(-1), so a structure load keeps what stands there. The .litematic can only',
                  'hold them as air: paste it',
                  'with Litematica\'s replace behaviour set to "None" (only into air), or those',
                  'blocks are cleared.']
    if bedrock:
        lines += bedrock_text(model, bedrock, bedrock_issues or {}, mcpack)
    if model.unmapped:
        lines += ['', 'Not exported (no Minecraft block, or an entity; the HTML viewer shows the',
                  'ones the library can draw, marked "place by hand"):']
        lines += [f'  {k}: {v}' for k, v in sorted(model.unmapped.items())]
    if model.notes:
        lines += ['', 'Notes:'] + [f'  {k} (x{v})' for k, v in sorted(model.notes.items())]
    lines += ['', 'Files:'] + [f'  {os.path.basename(f)}' for f in files]
    return '\n'.join(lines) + '\n'


def bedrock_text(model: Model, structures, issues, mcpack=None):
    """The Bedrock part of the placement note."""
    x, y, z = model.min
    ids = [mcstructure_id(p) for p, _, _ in structures]
    lines = ['', 'Bedrock Edition (.mcstructure; also for Realms). Same axes as Java:',
             'east = +X, south = +Z, up = +Y; the corner below is the north-west bottom corner.',
             'Step 3 needs cheats on (world or Realm settings) and operator rights.']
    if mcpack:
        lines += [f'  1. Import {os.path.basename(mcpack)} (open it with Minecraft; on Windows',
                  '     double-click it). It is a behaviour pack holding the structure file(s).']
    else:
        lines += ['  1. Make a behaviour pack with the .mcstructure file(s) in',
                  f'     <pack>/structures/{BEDROCK_NAMESPACE}/ and import it.']
    lines += ['  2. Single-player world: Edit world > Behavior Packs > activate the pack.',
              '     Realm: Edit Realm > Behavior Packs > activate the pack (it is uploaded',
              '     with the Realm); if the pack is not offered there, download the Realm',
              '     world, activate the pack on it and upload it again (Replace World).',
              '  3. Stand near the spot and run (the structure\'s corner lands on X Y Z):']
    for sid, (p, lo, size) in zip(ids, structures):
        lines.append(f'       /structure load {sid} {lo[0]} {lo[1]} {lo[2]}'
                     f'      (size {size[0]} x {size[1]} x {size[2]})')
    lines += ['     or place a structure block in Load mode, type the name above, and set',
              '     its relative position so the structure starts at that corner.',
              '  Structura (free tool by RavinMaddHatter, GitHub RavinMaddHatter/Structura):',
              '     open the .mcstructure in it to get a resource pack that shows the build',
              '     as see-through ghost blocks around an armour stand, layer by layer.',
              '     It needs no behaviour pack and no cheats.']
    if issues:
        lines += ['  Placed differently in Bedrock:'] + [
            f'    {k} (x{v})' for k, v in sorted(issues.items())]
    lines += ['  Not in the file: chest contents, sign text and other block entity data',
              '  except bed and banner colours and potted plants.']
    return lines


# ====================================================================== entry point
FORMATS = ('litematic', 'nbt', 'mcstructure', 'mcpack', 'html', 'obj', 'json')
BEDROCK_FORMATS = ('mcstructure', 'mcpack')
JAVA_SCHEMATICS = ('litematic', 'nbt')
DEFAULT_FORMATS = ('litematic', 'nbt', 'mcstructure', 'mcpack', 'html')


def export_formats(formats, bedrock=None):
    """The formats export() writes for `formats`: every export that writes a
    Java schematic (.litematic or .nbt) also writes the Bedrock pair
    (.mcstructure and .mcpack) unless `bedrock` is False; bedrock=True adds the
    pair to any export. Listed formats are always written."""
    f = tuple(formats)
    if bedrock is None:
        bedrock = any(x in f for x in JAVA_SCHEMATICS)
    if bedrock:
        f += tuple(x for x in BEDROCK_FORMATS if x not in f)
    return f


def export(world: World, path_prefix, formats=DEFAULT_FORMATS, placement=None,
           name=None, author='blockrender', title=None, note='', data_version=DATA_VERSION,
           fallback=None, include_air=True, quiet=False, void=(), bedrock=None, site=True):
    """Write `world` as <path_prefix>.litematic / .nbt / .mcstructure /
    _bedrock.mcpack / _viewer.html / .obj and <path_prefix>_placement.txt.
    Returns a dict with the Model, the written files, the structure tiles
    (.nbt and Bedrock) and the Bedrock substitutions ({issue: count}).
    `void`: library-frame positions the build does not own; those left empty
    are structure void in the .nbt and .mcstructure (see Model).
    Writing a .litematic or .nbt writes the Bedrock pair too (export_formats);
    bedrock=False leaves it out.
    `site`: False for a module (one building): the blocks marked as the
    site's ground (world.site_ground) are left out of the viewer's build,
    its materials list and the .obj (the viewer can show them); the
    schematics and the snapshot still hold them, to paste as laid."""
    formats = export_formats(formats, bedrock)
    for f in formats:
        if f not in FORMATS:
            raise ValueError(f'unknown format {f!r}; choose from {FORMATS}')
    name = name or os.path.basename(path_prefix)
    d = os.path.dirname(path_prefix)
    if d:
        os.makedirs(d, exist_ok=True)
    model = Model(world, placement, fallback=fallback, name=name, void=void, site=site)
    files, tiles, btiles, bissues, mcpack = [], [], [], {}, None
    if 'litematic' in formats:
        files.append(write_litematic(model, path_prefix + '.litematic', author=author,
                                     description=note, data_version=data_version))
    if 'nbt' in formats:
        tiles = write_structure(model, path_prefix, data_version, include_air=include_air)
        files += [t[0] for t in tiles]
    if 'mcstructure' in formats or 'mcpack' in formats:
        btiles, bissues = write_mcstructure(model, path_prefix, include_air=include_air)
        files += [t[0] for t in btiles]
    if 'mcpack' in formats:
        mcpack = write_mcpack(model, mcstructure_prefix(path_prefix) + '_bedrock.mcpack', btiles)
        files.append(mcpack)
    if 'html' in formats:
        files.append(write_html(model, path_prefix + '_viewer.html', title=title or name,
                                note=note))
    if 'obj' in formats:
        files.append(write_obj(model, path_prefix + '.obj'))
        files.append(path_prefix + '.mtl')
    if 'json' in formats:
        files.append(write_snapshot(model, path_prefix + '_blocks.json', data_version))
    txt = path_prefix + '_placement.txt'
    with open(txt, 'w') as f:
        f.write(placement_text(model, files, tiles, data_version, btiles, bissues, mcpack))
    files.append(txt)
    if not quiet:
        print(f'{name}: {len(model.states)} blocks, world X {model.min[0]}..{model.max[0]} '
              f'Y {model.min[1]}..{model.max[1]} Z {model.min[2]}..{model.max[2]}, '
              f'corner {model.min}')
        if len(tiles) > 1:
            print(f'  larger than {STRUCTURE_MAX}^3: structure split into {len(tiles)} tiles')
        for k, v in sorted(model.unmapped.items()):
            print(f'  WARNING not exported: {k} x{v}')
        for k, v in sorted(model.notes.items()):
            print(f'  note: {k} (x{v})')
        if len(btiles) > 1:
            print(f'  larger than 64 x 384 x 64: .mcstructure split into {len(btiles)} tiles')
        for k, v in sorted(bissues.items()):
            print(f'  Bedrock: {k} (x{v})')
        for f_ in files:
            print(f'  -> {f_}')
    return {'model': model, 'files': files, 'tiles': tiles, 'bedrock_tiles': btiles,
            'bedrock_issues': bissues}


# ====================================================================== cli
def _find_world(ns, wanted):
    def unwrap(v):
        if callable(v) and not isinstance(v, type):
            v = v()
        if isinstance(v, tuple) and v and isinstance(v[0], World):
            v = v[0]
        return v if isinstance(v, World) else None
    if wanted:
        if wanted not in ns:
            raise SystemExit(f'{wanted!r} not found in the scene')
        w = unwrap(ns[wanted])
        if w is None:
            raise SystemExit(f'{wanted!r} is not a World or a function returning one')
        return w
    if callable(ns.get('build')):
        w = unwrap(ns['build'])
        if w is not None:
            return w
    for v in ns.values():
        if isinstance(v, World):
            return v
    raise SystemExit('no World found; pass --world NAME')


def _triple(s):
    v = tuple(int(t) for t in s.replace(' ', '').split(','))
    if len(v) != 3:
        raise argparse.ArgumentTypeError('expected X,Y,Z')
    return v


def info(path):
    """Short text summary of a .litematic, .nbt, .mcstructure or _blocks.json file."""
    if path.endswith('.mcstructure'):
        blocks, root = read_mcstructure(path)
        st = root['structure']
        pal = st['palette']['default']['block_palette']
        wet = sum(1 for v in st['block_indices'][1] if v >= 0)
        head = (f'{path}: Bedrock structure v{root["format_version"]}, size {list(root["size"])}, '
                f'origin {list(root["structure_world_origin"])}, {len(blocks)} blocks, '
                f'{len(pal)} palette entries, {wet} waterlogged, '
                f'{len(st["palette"]["default"]["block_position_data"])} block entities')
        c = Counter(b[0] for b in blocks.values())
        return head + '\n' + '\n'.join(f'  {n:5d}  {k}' for k, n in c.most_common())
    if path.endswith('.json'):
        blocks, root = read_snapshot(path)
        head = (f'{path}: block snapshot, data version {root["data_version"]}, '
                f'{root["name"]!r}, size {root["size"]}, corner {root["min"]}, {len(blocks)} blocks')
    elif path.endswith('.litematic'):
        blocks, root = read_litematic(path)
        meta = root['Metadata']
        head = (f'{path}: litematic v{root["Version"]}, data version {root["MinecraftDataVersion"]}, '
                f'{meta["Name"]!r}, size {meta["EnclosingSize"]}, {len(blocks)} blocks')
    else:
        blocks, root = read_structure(path)
        head = (f'{path}: structure, data version {root["DataVersion"]}, size {list(root["size"])}, '
                f'{len(blocks)} blocks')
    c = Counter(st[0] for st in blocks.values())
    return head + '\n' + '\n'.join(f'  {n:5d}  {k}' for k, n in c.most_common())


def main(argv=None):
    ap = argparse.ArgumentParser(prog='python -m blockrender.export', description=__doc__.split('\n')[0])
    ap.add_argument('scene', nargs='?', help='scene .py file defining a World')
    ap.add_argument('--world', help='World variable or function in the scene (default: build())')
    ap.add_argument('--out', help='output path prefix (default out/<scene name>)')
    ap.add_argument('--formats', default=','.join(DEFAULT_FORMATS),
                    help=f'comma list from {",".join(FORMATS)}; a .litematic or .nbt brings the '
                         'Bedrock .mcstructure and .mcpack with it (see --no-bedrock)')
    ap.add_argument('--no-bedrock', action='store_true',
                    help='do not add the Bedrock .mcstructure and .mcpack to Java exports')
    ap.add_argument('--offset', type=_triple, default=(0, 0, 0),
                    help='dx,dy,dz added to library coordinates to get world coordinates')
    ap.add_argument('--rotate', type=int, default=0, help='quarter turns clockwise seen from above')
    ap.add_argument('--mirror-x', action='store_true', help='mirror library x before rotating')
    ap.add_argument('--name', help='schematic / region name')
    ap.add_argument('--author', default='blockrender')
    ap.add_argument('--data-version', type=int, default=DATA_VERSION)
    ap.add_argument('--fallback', help='Minecraft id for unmapped blocks (default: leave out)')
    ap.add_argument('--no-air', action='store_true',
                    help='leave air out of the .nbt and .mcstructure (pasting keeps what is there)')
    ap.add_argument('--info', metavar='FILE',
                    help="decode a .litematic / .nbt / .mcstructure / _blocks.json and print a summary")
    a = ap.parse_args(argv)
    if a.info:
        print(info(a.info))
        return 0
    if not a.scene:
        ap.print_help()
        return 2
    scene = os.path.abspath(a.scene)
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out = os.path.abspath(a.out) if a.out else None
    os.chdir(root)
    sys.path.insert(0, os.path.dirname(scene))
    ns = runpy.run_path(scene, run_name='__export__')
    w = _find_world(ns, a.world)
    out = out or os.path.join('out', os.path.splitext(os.path.basename(scene))[0])
    export(w, out, formats=tuple(f.strip() for f in a.formats.split(',') if f.strip()),
           placement=Placement(a.offset, a.rotate, a.mirror_x), name=a.name,
           author=a.author, data_version=a.data_version, fallback=a.fallback,
           include_air=not a.no_air, bedrock=False if a.no_bedrock else None)
    return 0


if __name__ == '__main__':
    sys.exit(main())
