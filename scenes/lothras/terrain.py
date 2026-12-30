"""Procedural mountain terrain for Lothras, the site of the Highneedle sky city.

A deterministic heightmap (numpy only) for one dominant peak with ridges
running out from the summit, a few shoulders and subpeaks, valleys between
the ridges and a rolling foot, then a `World` with only the blocks that can
be seen: each column's top block and the column side down to its lowest
neighbour (so cliffs and ridge flanks are closed), never the solid inside.

Materials follow altitude and slope: grass and spruce forest low down,
alpine meadow with scree above the forest line, layered rock on steep faces
and snow on the upper slopes and summit.

Every number a scene may want to change is an argument of `MountainSpec`;
the scene (mountain/mountain.py) sets them from its named constants.
This is style code for now; a generic heightmap-to-World helper could move
to blockrender/ later if a second style needs terrain.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from blockrender import World


# ------------------------------------------------------------------ noise
def value_noise(size: int, cell: float, rng: np.random.Generator) -> np.ndarray:
    """Smooth value noise in [0, 1] on a size x size grid with lattice spacing `cell`."""
    n = int(math.ceil(size / cell)) + 2
    lat = rng.random((n, n))
    c = np.arange(size) / cell
    i = np.floor(c).astype(int)
    f = c - i
    f = f * f * (3 - 2 * f)                       # smoothstep
    a = lat[np.ix_(i, i)]
    b = lat[np.ix_(i, i + 1)]
    cc = lat[np.ix_(i + 1, i)]
    d = lat[np.ix_(i + 1, i + 1)]
    fx = f[None, :]
    fz = f[:, None]
    return (a * (1 - fx) + b * fx) * (1 - fz) + (cc * (1 - fx) + d * fx) * fz


def fbm(size: int, cell: float, octaves: int, rng: np.random.Generator, gain=0.5) -> np.ndarray:
    """Fractal sum of value noise, normalised to [0, 1]."""
    out = np.zeros((size, size))
    amp, total = 1.0, 0.0
    for _ in range(octaves):
        out += amp * value_noise(size, max(cell, 1.5), rng)
        total += amp
        amp *= gain
        cell /= 2
    return out / total


def ridged(size: int, cell: float, octaves: int, rng: np.random.Generator) -> np.ndarray:
    """Ridged noise in [0, 1]: sharp crests where value noise crosses its middle."""
    out = np.zeros((size, size))
    amp, total = 1.0, 0.0
    for _ in range(octaves):
        n = 1 - np.abs(value_noise(size, max(cell, 1.5), rng) * 2 - 1)
        out += amp * n * n
        total += amp
        amp *= 0.5
        cell /= 2
    return out / total


# ------------------------------------------------------------------ spec
@dataclass
class Ridge:
    angle: float          # degrees, 0 = +x, 90 = +z (into the picture)
    reach: float          # how far the ridge stretches the massif, share of the radius
    width: float          # half-width of the ridge spur, share of the radius


@dataclass
class Subpeak:
    u: float              # position, share of the radius from the summit (x)
    v: float              # (z)
    height: float         # share of the main relief
    width: float          # share of the radius


@dataclass
class MountainSpec:
    size: int                     # grid is size x size columns (x, z in 0..size-1)
    base_y: int                   # world Y of the foot (valley floor around the massif)
    relief: int                   # summit height above base_y
    floor_y: int                  # the bottom of the diorama skirt at the map edge
    summit: tuple                 # (x, z) of the main summit
    radius: float                 # massif radius in blocks (foot of the main cone)
    ridges: list = field(default_factory=list)
    subpeaks: list = field(default_factory=list)
    foothill_amp: int = 6         # rolling foot, blocks
    crag_amp: float = 0.10        # rocky detail on the upper mountain, share of relief
    profile: float = 1.7          # >1: concave flanks (steep near the top, easing to the foot)
    lake: tuple | None = None     # (x, z, radius) of a tarn; its level comes from its rim
    forest_top_y: int = 90        # world Y where the spruce forest ends
    snow_y: int = 128             # world Y of the snow line (lower on -z facing slopes)
    snow_aspect: int = 10         # how much lower snow lies on slopes facing -z
    summit_snow_y: int = 150      # above this, snow sticks even to steep ground
    tree_spacing: int = 5         # one tree candidate per cell of this size
    seed: int = 7


# ------------------------------------------------------------------ heightmap
def heightmap(s: MountainSpec) -> np.ndarray:
    """Integer world-Y of the top block of every column, shape (size, size) indexed [z, x]."""
    rng = np.random.default_rng(s.seed)
    n = s.size
    zz, xx = np.mgrid[0:n, 0:n].astype(float)
    u = (xx - s.summit[0]) / s.radius
    v = (zz - s.summit[1]) / s.radius

    # warp the plane so outlines and contours are irregular: a broad warp and a finer one
    wu = (fbm(n, n / 3, 4, rng) - 0.5) * 0.35 + (fbm(n, n / 9, 3, rng) - 0.5) * 0.10
    wv = (fbm(n, n / 3, 4, rng) - 0.5) * 0.35 + (fbm(n, n / 9, 3, rng) - 0.5) * 0.10
    uw, vw = u + wu, v + wv
    r = np.hypot(uw, vw)
    theta = np.arctan2(vw, uw)

    # ridges stretch the cone outward along their spurs: star-shaped contours with
    # valleys between them. A sharp (linear) cross-section gives a crisp crest, and the
    # reach wavers along the ridge so it steps down in knolls instead of a straight ramp.
    waver = fbm(n, n / 7, 3, rng) - 0.5
    stretch = np.zeros_like(r)
    for rd in s.ridges:
        a = math.radians(rd.angle)
        d = np.angle(np.exp(1j * (theta - a)))          # wrapped angular distance
        along = r * np.cos(d)
        perp = np.abs(r * np.sin(d))
        on = np.clip(1 - perp / rd.width, 0, 1) ** 1.4 * (along > 0)
        stretch = np.maximum(stretch, rd.reach * on * (1 + 0.8 * waver))
    reff = r / (1 + stretch)
    h = np.clip(1 - reff, 0, 1) ** s.profile

    # subpeaks: rounded tops of their own, joined to the massif by a soft max
    for sp in s.subpeaks:
        d = np.hypot(uw - sp.u, vw - sp.v) / sp.width
        bump = sp.height * np.clip(1 - np.minimum(d, 1) ** 1.6, 0, 1) ** 2.2   # a rounded crown, steeper flanks
        h = np.log(np.exp(h * 14) + np.exp(bump * 14)) / 14
    h = np.clip(h - len(s.subpeaks) * math.log(2) / 14, 0, None)   # the soft max lifts flat ground by log 2 / 14 each

    # rocky detail grows with height: crags and gullies on the upper mountain
    crag = ridged(n, n / 6, 5, rng) - 0.45
    gully = fbm(n, n / 10, 3, rng) - 0.5
    h = h + s.crag_amp * crag * np.clip(h, 0, 1) ** 0.8 + 0.05 * gully * np.clip(h, 0, 1)
    h = np.clip(h, 0, None)

    top = h.max()
    y = s.base_y + h / top * s.relief

    # rolling foothills, fading out under the mountain
    foot = fbm(n, n / 4, 3, rng) * s.foothill_amp
    y = y + foot * np.clip(1 - h / top * 3, 0, 1)

    # map edge eases down to the base so the diorama sits on a level skirt
    edge = np.minimum.reduce([xx, zz, n - 1 - xx, n - 1 - zz]) / (n * 0.08)
    y = s.base_y + (y - s.base_y) * np.clip(edge, 0, 1) ** 0.6

    y = _talus(y, 2.6, 8)                     # knock down single-column spikes
    y = np.rint(y).astype(int)

    # the summit is exactly base_y + relief
    y += (s.base_y + s.relief) - y.max()
    return y


def carve_lake(s: MountainSpec, y: np.ndarray):
    """Sink a tarn into the ground at s.lake = (x, z, radius): its water level is
    one below the lowest ground on its rim, the bowl eases up to the old ground.
    Returns (heights, water_y)."""
    lx, lz, lr = s.lake
    n = s.size
    zz, xx = np.mgrid[0:n, 0:n].astype(float)
    d = np.hypot(xx - lx, zz - lz) / lr
    rim = y[(d > 1.0) & (d < 1.25)]
    wy = int(rim.min()) - 1
    bowl = wy - 1 - 2.0 * np.clip(1 - d, 0, 1) ** 0.6 + 4.0 * np.clip(d - 0.95, 0, None) ** 1.5
    y = np.where(d < 2.2, np.minimum(y, np.rint(bowl).astype(int)), y)
    return y, wy


def _talus(y: np.ndarray, talus: float, iters: int) -> np.ndarray:
    """A light thermal erosion: wherever a column stands more than `talus`
    above a neighbour, move a share of the excess down to it."""
    y = y.copy()
    for _ in range(iters):
        p = np.pad(y, 1, mode='edge')
        moved = np.zeros_like(y)
        for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            nb = p[1 + dz:1 + dz + y.shape[0], 1 + dx:1 + dx + y.shape[1]]
            ex = np.clip(y - nb - talus, 0, None) * 0.12
            moved -= ex
            moved += np.clip(nb - y - talus, 0, None) * 0.12
        y = y + moved
    return y


def slope(y: np.ndarray) -> np.ndarray:
    """Steepest drop to a 4-neighbour, in blocks per block."""
    p = np.pad(y, 1, mode='edge')
    n = y.shape[0]
    return np.max([np.abs(y - p[1 + dz:1 + dz + n, 1 + dx:1 + dx + n])
                   for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0))], axis=0)


def gradient(y: np.ndarray, blur: int = 2) -> np.ndarray:
    """Smoothed steepness in blocks per block: the heights box-blurred over
    (2 blur + 1)^2 columns, then the central-difference slope. Unlike slope()
    it does not count every terrace step as steep, so materials follow the
    lie of the land."""
    f = y.astype(float)
    p = np.pad(f, blur, mode='edge')
    n = y.shape[0]
    k = 2 * blur + 1
    sm = sum(p[i:i + n, j:j + n] for i in range(k) for j in range(k)) / (k * k)
    gz, gx = np.gradient(sm)
    return np.hypot(gx, gz)


def lowest_neighbour(y: np.ndarray, floor_y: int) -> np.ndarray:
    """The lowest 4-neighbour top; outside the map counts as floor_y (the skirt)."""
    p = np.pad(y, 1, mode='constant', constant_values=floor_y)
    n = y.shape[0]
    return np.min([p[1 + dz:1 + dz + n, 1 + dx:1 + dx + n]
                   for dz, dx in ((0, 1), (0, -1), (1, 0), (-1, 0))], axis=0)


# ------------------------------------------------------------------ materials
STRATA = ['stone', 'stone', 'andesite', 'stone', 'deepslate', 'stone', 'andesite', 'andesite',
          'stone', 'cobblestone', 'stone', 'deepslate']
STRATA_H = 4          # blocks per rock layer on exposed faces (ESTIMATE)


def rock_at(yy: int, wobble: float) -> str:
    """Layered rock: bands of stone, andesite and deepslate, gently warped."""
    return STRATA[int((yy + wobble) // STRATA_H) % len(STRATA)]


@dataclass
class Terrain:
    spec: MountainSpec
    y: np.ndarray            # top block world Y, [z, x]
    top: np.ndarray          # top block name, [z, x] (object array)
    water: np.ndarray        # bool, [z, x]: water above the top block up to water_y
    water_y: int | None      # the tarn's water level (world Y), None without a lake
    trees: list              # (x, y, z, height) of each spruce, y = ground top
    world: World


def surface(s: MountainSpec, y: np.ndarray, water_y=None):
    """The top block of every column, by altitude, slope and aspect."""
    rng = np.random.default_rng(s.seed + 101)
    n = s.size
    sl = gradient(y)
    p = np.pad(y, 1, mode='edge')
    facing_front = (p[2:n + 2, 1:n + 1] - p[0:n, 1:n + 1]) > 0      # ground rises toward +z: faces -z
    jitter = (fbm(n, 9, 3, rng) - 0.5) * 12
    patch = fbm(n, 6, 3, rng)
    snow_line = s.snow_y + jitter - s.snow_aspect * facing_front
    top = np.full((n, n), 'grass_block', dtype=object)

    meadow = (y >= s.forest_top_y + jitter * 0.5)
    top[meadow & (patch > 0.62)] = 'coarse_dirt'
    top[(y < s.forest_top_y) & (patch > 0.66)] = 'podzol'
    # steepness bands (smoothed blocks per block): ESTIMATES tuned by eye
    steep = sl + (patch - 0.5) * 0.8            # a ragged edge between bands
    top[(steep >= 1.2) & (steep < 1.9) & (y < s.forest_top_y - 8)] = 'coarse_dirt'
    scree = (steep >= 1.4) & (steep < 2.3) & (y >= s.forest_top_y - 8)
    top[scree] = np.where(patch[scree] > 0.5, 'gravel', 'andesite')
    rocky = (steep >= 2.3) | ((y > snow_line - 10) & (steep >= 1.6))
    wob = jitter * 0.4
    for (zi, xi) in zip(*np.nonzero(rocky)):
        top[zi, xi] = rock_at(int(y[zi, xi]), wob[zi, xi])
    snowy = (((y >= snow_line) & (steep <= 2.0)) | ((y >= s.summit_snow_y) & (steep <= 3.0))
             | ((y >= snow_line + 8) & (steep <= 2.6) & (patch > 0.4)))
    top[snowy] = 'snow_block'
    water = np.zeros((n, n), bool)
    if water_y is not None:
        lx, lz, lr = s.lake
        dist = np.hypot(np.arange(n)[None, :] - lx, np.arange(n)[:, None] - lz) / lr
        water = (y < water_y) & (dist < 1.3)
        top[water] = np.where(patch[water] > 0.55, 'clay', 'gravel')
        shore = (~water) & (y <= water_y + 1) & (dist < 1.6)
        top[shore & np.isin(top, ['grass_block', 'podzol', 'coarse_dirt'])] = 'gravel'
    return top, water, sl


def pick_trees(s: MountainSpec, y, top, sl, water):
    """Spruce on gentle grass and podzol below the forest line, thinning toward it."""
    rng = np.random.default_rng(s.seed + 202)
    n = s.size
    dens = fbm(n, 14, 2, rng)
    out = []
    g = s.tree_spacing
    for cz in range(2, n - 2, g):
        for cx in range(2, n - 2, g):
            x = cx + int(rng.integers(0, g))
            z = cz + int(rng.integers(0, g))
            roll = rng.random()
            hgt = int(rng.integers(6, 11))
            if not (2 <= x < n - 2 and 2 <= z < n - 2):
                continue
            yy = int(y[z, x])
            if top[z, x] not in ('grass_block', 'podzol') or sl[z, x] > 1.1 or water[z, x]:
                continue
            fade = (s.forest_top_y - yy) / 14.0            # thin out near the forest line
            if roll > min(1.0, fade) * np.clip((dens[z, x] - 0.32) * 2.6, 0, 1):
                continue
            if yy > s.forest_top_y - 6:
                hgt = max(5, hgt - 3)                      # stunted near the line
            out.append((x, yy, z, hgt))
    return out


def place_spruce(w: World, x: int, y: int, z: int, h: int):
    """A simple spruce: a log trunk and a stepped cone of leaves, tip on top."""
    for k in range(1, h):
        w.put(x, y + k, z, 'spruce_log')
    radii = []
    layers = h - 2
    for i in range(layers):                    # from the top down
        frac = i / max(layers - 1, 1)
        radii.append(0 if i == 0 else (1 if frac < 0.45 or i % 2 else 2))
    for i, rad in enumerate(radii):
        yy = y + h - i
        for dx in range(-rad, rad + 1):
            for dz in range(-rad, rad + 1):
                if abs(dx) + abs(dz) > rad + (1 if rad == 2 else 0):
                    continue
                if dx == 0 and dz == 0 and i > 0:
                    continue
                w.put(x + dx, yy, z + dz, 'spruce_leaves')
    w.put(x, y + h + 1, z, 'spruce_leaves')


def build(s: MountainSpec, trees=True) -> Terrain:
    """The mountain as a World of only its visible blocks."""
    y = heightmap(s)
    water_y = None
    if s.lake:
        y, water_y = carve_lake(s, y)
    top, water, sl = surface(s, y, water_y)
    low = lowest_neighbour(y, s.floor_y)
    rng = np.random.default_rng(s.seed + 303)
    wob = (fbm(s.size, 9, 3, rng) - 0.5) * 5
    w = World()
    n = s.size
    for z in range(n):
        for x in range(n):
            t = int(y[z, x])
            name = top[z, x]
            w.put(x, t, z, name)
            bottom = min(int(low[z, x]) + 1, t - 1)
            for yy in range(t - 1, bottom - 1, -1):
                d = t - yy
                if name in ('grass_block', 'podzol', 'coarse_dirt') and d <= 3:
                    b = 'dirt'
                elif name == 'snow_block' and d <= 1:
                    b = 'snow_block'
                elif name == 'gravel' and d <= 2:
                    b = 'gravel'
                else:
                    b = rock_at(yy, wob[z, x])
                w.put(x, yy, z, b)
            if water[z, x]:
                for yy in range(t + 1, water_y + 1):
                    w.put(x, yy, z, 'water')
    tlist = pick_trees(s, y, top, sl, water) if trees else []
    for (x, yy, z, h) in tlist:
        place_spruce(w, x, yy, z, h)
    return Terrain(s, y, top, water, water_y, tlist, w)
