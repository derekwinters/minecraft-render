"""Render the Mason language ladder: one .mason file per step.

    python -m blockrender scenes/examples/mason/mason_steps.py
    python -m blockrender.tools.run_scene scenes/examples/mason/mason_steps.py step01_box

With no arguments it renders every step*.mason file in this folder. Each
step writes out/mason_<step>_iso.png, _front.png and _top.png. Every
dimension lives in the .mason file itself (all are proposals: this is a
language example, not a building that exists).
"""
import glob
import os
import sys

from blockrender import L, Style, iso, ortho, render
from blockrender.mason import CHUNK, compile_file

HERE = os.path.dirname(os.path.abspath(__file__))
CHUNK_LINE = (70, 90, 150)       # colour of the dashed chunk-edge guides


def chunk_guides(site):
    """Dashed lines on every chunk edge, the site's outline included."""
    y = 0.02
    xs = range(0, site.width + 1, CHUNK)
    zs = range(0, site.depth + 1, CHUNK)
    return ([((x, y, 0), (x, y, site.depth), CHUNK_LINE) for x in xs]
            + [((0, y, z), (site.width, y, z), CHUNK_LINE) for z in zs])


def roof_point(b):
    """The middle of the roof's front (or left) slope, for its label."""
    x, r = b.box, b.roof
    if r.ridge_along == 'x':
        return ((x.x0 + x.x1 + 1) / 2, r.ridge_y - 0.5, x.z0 + 0.5)
    return (x.x0 + 0.5, r.ridge_y - 0.5, (x.z0 + x.z1 + 1) / 2)


def nice(block):
    """A palette name as Mason writes it: 'oak_log' -> 'oak log'."""
    return block.replace('_', ' ')


def blocks(n):
    """1 -> '1 block', 2 -> '2 blocks'."""
    return f'{n} block' + ('s' if n != 1 else '')


def labels(b, view):
    """A few labels: the site's edge, the box, and each part the file adds."""
    s, x, roof, pl = b.site, b.box, b.roof, b.plinth
    mid = (x.x0 + x.x1 + 1) / 2
    wall_mid = x.base + x.height / 2
    top = view == 'top'
    under = ' under the roof' if roof is not None and top else ''
    out = [L(f'Site: {s.chunks_x} x {s.chunks_z} chunks ({s.width} x {s.depth} blocks)',
             (0, 0, 0) if not top else (0, 0, s.depth / 2), side='left'),
           L(f'Box{under}: {x.width} wide, {x.depth} deep, {x.height} tall',
             (mid, wall_mid, x.z0) if not top else (x.x1 + 1, x.top + 1, (x.z0 + x.z1 + 1) / 2),
             side='right')]
    if x.corners != x.walls and not (top and roof is not None):
        out.append(L(f'Corners: {nice(x.corners)} posts', (x.x0 + 0.5, wall_mid, x.z0)
                     if not top else (x.x0 + 0.5, x.top + 1, x.z0 + 0.5), side='left'))
    if pl is not None:
        xm = (x.x0 + x.x1) // 2
        if not top:
            out.append(L(f'Raised {blocks(pl.height)} on {nice(pl.block)}',
                         (x.x1 + 0.5 if view == 'front' else x.x0 + 1.5, x.base / 2, x.z0),
                         side='right' if view == 'front' else 'left'))
        if not (top and roof is not None):            # under the eaves from above
            out.append(L('Front step (no door yet)',
                         (xm + 0.5, x.base - 0.5, x.z0 - 0.5 if top else x.z0 - 1),
                         side='left' if view == 'front' else 'right'))
    if b.sunk and not top:
        out.append(L(f'Sunk {blocks(b.sunk)} into the ground',
                     (x.x1 - 0.5 if view == 'front' else x.x0 + 1.5, 0.1, x.z0),
                     side='right' if view == 'front' else 'left'))
    if roof is not None:
        out.append(L(f'Roof: {roof.style}, ridge at y = {roof.ridge_y}',
                     roof_point(b), side='right' if top else 'left'))
    return out


def section_labels(b):
    """Labels for the cut through the middle of the box, seen from the front."""
    x, pl = b.box, b.plinth
    out = [L('Ground: grass at y = -1', (0.5, -0.5, 0), side='left'),
           L(f'Floor: {nice(x.floor)} at y = {x.base - 1}', ((x.x0 + x.x1 + 1) / 2, x.base - 0.5, 0),
             side='left'),
           L(f'Wall, cut: {x.height} tall from y = {x.base}', (x.x0 + 0.5, x.base + x.height / 2, 0),
             side='left')]
    if b.sunk:
        out.append(L(f'Below the ground: {blocks(b.sunk)} of wall, dirt around it',
                     (x.x1 + 0.5, -0.5, 0), side='right'))
    if pl is not None:
        out.append(L(f'Plinth: {nice(pl.block)}, {blocks(pl.height)} above the ground',
                     (x.x1 + 0.5, x.base - 0.5, 0), side='right'))
    return out


def render_step(path):
    b = compile_file(path)
    step = os.path.splitext(os.path.basename(path))[0]
    num, _, what = step.partition('_')                # 'step01_box' -> 'Mason step 1: box'
    title = f'Mason step {int(num[4:])}: {what.replace("_", " ")}'
    w = b.world
    render(w, iso('front-left'), f'out/mason_{step}_iso.png', style=Style(ao=0.3),
           title=title, labels=labels(b, 'iso'))
    render(w, ortho('front'), f'out/mason_{step}_front.png', ruler=True, grid=True,
           title=f'{title}: front elevation', labels=labels(b, 'front'))
    render(w, ortho('top'), f'out/mason_{step}_top.png', ruler=True, grid=True,
           title=f'{title}: plan from above', labels=labels(b, 'top'),
           guides=chunk_guides(b.site))
    if b.box.base != 0:                               # raised or sunk: cut through the middle
        zmid = (b.box.z0 + b.box.z1) // 2
        render(w, ortho('front'), f'out/mason_{step}_section.png', ruler=True, grid=True,
               clip={'z': (zmid, None)}, title=f'{title}: cut through the middle, seen from the front',
               labels=section_labels(b))


if __name__ == '__main__':
    # Step names given on the command line (python -m blockrender.tools.run_scene
    # passes them after the scene path); none means every step.
    names = [a for a in sys.argv[1:] if not a.endswith('.py')] or sorted(os.path.splitext(os.path.basename(p))[0]
                                   for p in glob.glob(os.path.join(HERE, 'step*.mason')))
    for name in names:
        render_step(os.path.join(HERE, name + '.mason'))
