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


def labels(b, view):
    """A few labels: the site's edge, the box, and the roof when there is one."""
    s, x = b.site, b.box
    mid = (x.x0 + x.x1 + 1) / 2
    roof = b.roof
    under = ' under the roof' if roof is not None and view == 'top' else ''
    out = [L(f'Site: {s.chunks_x} x {s.chunks_z} chunks ({s.width} x {s.depth} blocks)',
             (0, 0, 0) if view != 'top' else (0, 0, s.depth / 2), side='left'),
           L(f'Box{under}: {x.width} wide, {x.depth} deep, {x.height} tall',
             (mid, x.height / 2, x.z0) if view != 'top' else (x.x1 + 1, x.height, (x.z0 + x.z1 + 1) / 2),
             side='right')]
    if x.corners != x.walls and not (view == 'top' and roof is not None):
        out.append(L(f'Corners: {nice(x.corners)} posts', (x.x0 + 0.5, x.height / 2, x.z0)
                     if view != 'top' else (x.x0 + 0.5, x.height, x.z0 + 0.5), side='left'))
    if roof is not None:
        out.append(L(f'Roof: {roof.style}, ridge at y = {roof.ridge_y}',
                     roof_point(b), side='right' if view == 'top' else 'left'))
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


if __name__ == '__main__':
    # Step names given on the command line (python -m blockrender.tools.run_scene
    # passes them after the scene path); none means every step.
    names = [a for a in sys.argv[1:] if not a.endswith('.py')] or sorted(os.path.splitext(os.path.basename(p))[0]
                                   for p in glob.glob(os.path.join(HERE, 'step*.mason')))
    for name in names:
        render_step(os.path.join(HERE, name + '.mason'))
