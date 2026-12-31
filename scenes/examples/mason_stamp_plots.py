"""Mason buildings stamped onto plots: blockrender.mason.stamp.

    python -m blockrender scenes/examples/mason_stamp_plots.py

Four plots of 16 x 16 in a 2 x 2 grid with lanes between them, as a
city's ward lays them out, and a Mason building file stamped onto each:
its site without its own grass, its corner on the plot's, turned or
mirrored as a ward places it. A cellar is dug out of the ground it lands
on. Writes out/mason_stamp_plots_iso.png and _top.png.
"""
import os

from blockrender import L, World, iso, ortho, render
from blockrender.mason.stamp import stamp

HERE = os.path.dirname(os.path.abspath(__file__))
PLOT = 16                    # a plot's side, blocks: one chunk, as a Mason site of 1x1 chunks (estimate: the ward's plots)
LANE = 3                     # the lane between plots, blocks (estimate)
EARTH = 6                    # rows of dirt under the grass, deep enough for a cellar (estimate)
SCALE = 40                   # px per block in the isometric view (the labels' column takes the rest)
# each plot: (column, row, its label, the building file, quarter turns clockwise seen from above, mirrored)
PLOTS = [
    (0, 0, 'Step 136 cottage', 'mason/step136_cottage.mason.yaml', 0, False),
    (1, 0, 'Step 136b dark cottage (variant)', 'mason/step136b_cottage_dark.variant.toml', 0, True),
    (0, 1, 'Step 135 house', 'mason/step135_rooms_and_cellar_stairs.mason.yaml', 1, False),
    (1, 1, 'Step 136c two storeys', 'mason/step136c_cottage_two_storeys.mason.yaml', 2, False),
]


def corner(i, j):
    """The front-left corner (x, z) of plot (i, j)."""
    return LANE + i * (PLOT + LANE), LANE + j * (PLOT + LANE)


def build():
    w = World()
    size = 2 * PLOT + 3 * LANE
    w.fill(0, -1, 0, size - 1, -1, size - 1, 'gravel')                 # the lanes
    w.fill(0, -1 - EARTH, 0, size - 1, -2, size - 1, 'dirt')
    labels = []
    for i, j, name, path, turn, mirror in PLOTS:
        x, z = corner(i, j)
        w.fill(x, -1, z, x + PLOT - 1, -1, z + PLOT - 1, 'grass_block')  # the plot's pad
        st = stamp(w, os.path.join(HERE, path), (x, 0, z), turn=turn, mirror=mirror)
        x0, x1, z0, z1 = st.box
        top = max(y for _, y, _ in st.world.blocks)
        how = f'turned {turn * 90} degrees' if turn else 'mirrored' if mirror else 'as drawn'
        labels.append(L(f'{name}, {how}', ((x0 + x1 + 1) / 2, top + 1, (z0 + z1 + 1) / 2),
                        side='right' if i == 0 else 'left'))
    return w, labels


if __name__ == '__main__':
    w, labels = build()
    render(w, iso('front-left'), 'out/mason_stamp_plots_iso.png', labels=labels, scale=SCALE,
           title='Mason buildings stamped onto four plots, turned or mirrored')
    render(w, ortho('top'), 'out/mason_stamp_plots_top.png', labels=labels, ruler=True, scale=SCALE,
           title='Mason buildings stamped onto four plots: plan from above')
