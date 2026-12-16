"""Storage vault: role palettes for the three stone options (proposals).

The geometry in storage_vault.py never changes; a palette only says which
block plays each role. The isle accent stairs (one per isle, from the old
layout sheet) and the chests stay the same in every option.

Roles:
    wall        outer walls and the 2-thick partitions between isles
    wall_base   bottom course of the walls (floor level), for a plinth line
    frame       isle frames: entrance jambs, bay-divider pilasters and the
                band above the chests that carries the item frames
    trim        cornice row under the ceiling, door surround
    floor       floor finish (aisles and hall)
    floor_line  hall border and the bay lines across each aisle
    inlay       pattern down the middle of the hall
    slab        the 2-block floor and roof slabs (catalog: stone bricks)
"""

OPTIONS = {
    'A': dict(
        name='A  Castle standard',
        blurb='stone-brick walls, polished-diorite isle frames, deepslate-brick trim',
        wall='stone_bricks', wall_base='deepslate_bricks', frame='polished_diorite',
        trim='deepslate_bricks', floor='polished_andesite', floor_line='deepslate_bricks',
        inlay='polished_diorite', slab='stone_bricks'),
    'B': dict(
        name='B  Deep vault',
        blurb='deepslate-brick walls on a tile base, diorite frames, polished deepslate floor',
        wall='deepslate_bricks', wall_base='deepslate_tiles', frame='polished_diorite',
        trim='deepslate_tiles', floor='polished_deepslate', floor_line='polished_diorite',
        inlay='polished_diorite', slab='stone_bricks'),
    'C': dict(
        name='C  Diorite hall',
        blurb='polished-diorite walls on a calcite base, deepslate-brick frames, stone-brick floor',
        wall='polished_diorite', wall_base='calcite', frame='deepslate_bricks',
        trim='deepslate_bricks', floor='stone_bricks', floor_line='deepslate_bricks',
        inlay='polished_diorite', slab='stone_bricks'),
}

# Isle accent stairs, isles 1..8 (SHEET: ACCENTS)
ACCENT_BLOCKS = ['waxed_cut_copper_stairs', 'deepslate_tile_stairs', 'cherry_stairs',
                 'sulfur_brick_stairs', 'prismarine_brick_stairs', 'lime_concrete_stairs',
                 'red_nether_brick_stairs', 'purple_concrete_stairs']
