"""Block and shape demo: every shape type and a selection of blocks.

    python -m blockrender scenes/examples/blocks_demo.py

Writes out/blocks_demo_*.png. A good starting point for a new scene.
"""
from blockrender import World, render, iso, ortho, L, Style

# ---------------------------------------------------------------- layout
GROUND = (0, 7, 0, 5)        # x0, x1, z0, z1 of the grass pad
FULL_BLOCKS = ['gold_block', 'raw_gold_block', 'gilded_blackstone', 'glass', 'stone_bricks',
               'copper_block', 'spruce_planks', 'dirt', 'chiseled_deepslate',
               'cobbled_deepslate', 'polished_tuff', 'chiseled_tuff']


def build():
    w = World()
    gx0, gx1, gz0, gz1 = GROUND
    w.fill(gx0, -1, gz0, gx1, -1, gz1, 'grass_block')
    # row of full blocks (two rows of six)
    for i, name in enumerate(FULL_BLOCKS):
        w.put(i % 6, 0, i // 6, name)
    # stairs in all four facings, and both slab halves
    for i, f in enumerate(['+x', '-x', '+z', '-z']):
        w.put(i, 0, 3, 'deepslate_brick_stairs', facing=f)
    w.put(4, 0, 3, 'tuff_brick_slab')
    w.put(5, 0, 3, 'tuff_brick_slab', half='top')
    # light sources on top of the first row
    w.put(0, 1, 0, 'torch')
    w.put(1, 1, 0, 'lantern')
    w.put(2, 1, 0, 'campfire')
    w.put(3, 1, 0, 'candle')
    # panes and walls (they connect to neighbours)
    w.fill(0, 0, 4, 2, 0, 4, 'iron_bars')
    w.fill(3, 0, 4, 4, 0, 4, 'glass_pane')
    w.put(5, 0, 4, 'cobbled_deepslate_wall')
    w.put(6, 0, 4, 'cobbled_deepslate_wall')
    # a door and some lava
    w.door(6, 0, 2, 'dark_oak_door', facing='-z')
    w.put(6, 0, 0, 'lava')
    return w


world = build()

if __name__ == '__main__':
    render(world, iso('front-left'), 'out/blocks_demo_iso.png', style=Style(ao=0.3),
           title='Block and shape demo',
           labels=[L('Stairs, 4 facings', (1.5, 0.8, 3.5), side='left'),
                   L('Bottom and top slabs', (5, 0.8, 3.5), side='right'),
                   L('Torch, lantern, campfire, candle', (1.5, 1.5, 0.5), side='left'),
                   L('Iron bars, glass panes, walls', (1, 0.8, 4.5), side='left'),
                   L('Door (2 tall)', (6.5, 1.5, 2), side='right'),
                   L('Lava (emissive)', (6.5, 1, 0.5), side='right')])
    render(world, ortho('front'), 'out/blocks_demo_front.png', ruler=True, grid=True,
           title='Block and shape demo: front elevation')
    render(world, ortho('top'), 'out/blocks_demo_top.png', ruler=True, grid=True,
           title='Block and shape demo: top view')
