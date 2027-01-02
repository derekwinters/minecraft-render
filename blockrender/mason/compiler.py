"""Mason: compile a small plain-text build file into a blockrender World.

A Mason file is a list of lines, one fact per line: a word, a colon, then
what it says:

    box: 7 wide, 5 deep, 4 tall
    doors: front and left, oak
    roof: gable, oak

The language reference is docs/tools/mason.md. Each word has a file of
its own in this folder (box.py, roof.py, chimney.py, ...) holding how its
line is read and how it is built. This file is the order they run in:

1. read every line (words.py), and the theme's file (theme.py): each
   part the file names no block for takes the theme's;
2. lay out: the box, its wing and every part, where they stand on the
   site, and every check that needs only the plan;
3. place the blocks, from the ground up;
4. the file's swaps (swap.py) and the command line's, on every block
   (weathered blocks weathered again from the new block).

Coordinates follow the repo: x left to right, y up, z into the build. The
site's ground is the block layer y = -1, so a box's floor is level with the
ground and its walls start at y = 0, unless its foundation is raised or sunk.
"""
import os
import re
from dataclasses import dataclass, field

from ..world import World, site_ground
from .balcony import Balcony, build_balcony
from . import bridge as BR
from .batter import batter_box, batter_run, batter_towers, openings
from .box import Box, build_shell, build_terraces, check_half_storey, check_set_back
from .cellar import build_cellar, lay_out_cellar
from .chimney import Chimney, build_chimney, check_cap, clearance, place_chimney
from .dock import build_dock
from .doors import Door, build_doors, build_upper_doors, check_wing_door, dress_doors, lay_out_doors, lay_out_upper_doors
from .dormers import Dormers, build_dormers
from .jetty import build_corbels, check_jetty_fits, lay_out_jetty
from .frontispiece import build_frontispiece, check_frontispiece, wall_up
from .furniture import build_furniture, build_signs, build_things, check_above_ladder
from .partition import build_partitions, doorway_clear
from .blocks import set_blocks
from .norse import MAIN as NORSE_MAIN
from .stalls import build_stalls
from . import vault as VA
from .passage import build_passage, check_passage, columns
from .patio import (Patio, build_deck, build_patio_roof, build_railing, check_patio_storeys, check_side_patio,
                    lay_out_front_patio, side_gap)
from .foundation import Foundation, build_front_steps, check_front_steps, front_xs, plinth_and_sunk, set_floor_level
from .reading import MasonError, _err
from .roof import Roof, build_deck_roof, build_roof, check_deck_spire, check_spire, cope, coping_slab, crenellate, pinnacle
from .site import CHUNK, Against, OnLot, Site, against, beside, check_box_fits, check_box_on_site, lay_ground, on_lot, place_house
from .stairs import Stairs, build_outside, build_stair_railing, build_stringers, build_way_up, check_stairs, deck_hole
from .swap import merge, read_cli, swap_world
from .theme import EXAMPLE, LACKING, find_theme, load_theme
from .tower import Tower, build_tower, check_standing_out, lay_out_outside_tower
from .trim import build_trim, lay_out_arches
from .walls import (build_buttresses, build_band, build_quoins, check_panels, check_thick, recess_panels, thicken, build_setback_bands, build_crown, build_pilasters, build_posts, check_corners_out, check_open, dress_box, open_gables, open_walls,
                    mix_walls, weather_walls)
from .windows import Windows, build_windows, open_holes
from .wing import Wing, build_wing_roof, check_wing_size, join_wing, open_into_wing
from .plan import check_plan, check_plan_door
from .over import Over, joined, lay_out as lay_out_over
from .others import check_on_roof, check_other, footprint, in_order, open_between, stand_beside
from .words import LINE_OF, add as add_fact, read_any
from . import plots as PL
from ..palette import PALETTE
from .geometry import _fence
from .ground import RIVER, check_level, level, on_ground, place_river, reshape
from . import wallrun as RUN
from . import rampart as RAMPART
from .skirt import build_buttresses_at, build_plinth
from .tiers import build_tier_walls, check_tiers, dress_tiers
from .flights import build_flight, build_outside_ladder
from .walls import UPPER_FLOOR_BLOCK, build_ceiling, build_footing, build_slats
from .yard import Yard, build_fence, build_path, build_yard_ground, far_edges, fence_to, lay_out_walks, lay_out_yard, wear


@dataclass
class Build:
    """What a Mason file compiled to: the parts, and their blocks."""
    name: str
    site: Site
    box: Box
    world: World
    roof: Roof | None = None
    plinth: Foundation | None = None   # a raised foundation
    sunk: int = 0         # blocks the floor is below the ground
    door: Door | None = None
    windows: Windows | None = None
    chimney: Chimney | None = None
    ladder: list = field(default_factory=list)  # (x, y, z) of each ladder block
    patio: Patio | None = None
    steps: list = field(default_factory=list)   # (x, y, z) of each step outside a door
    stairs: Stairs | None = None
    wing: Wing | None = None
    said: dict = field(default_factory=dict)   # {word: what its line says, as written}
    words: dict = field(default_factory=dict)  # {word: the word as written ('doors')}
    captions: dict = field(default_factory=dict)   # {word: the label its line gives (`label "..."`)}
    balcony: Balcony | None = None
    cellar_ladder: list = field(default_factory=list)   # (x, y, z) of each block of the ladder down
    trim: list = field(default_factory=list)   # (x, y, z) of each lintel and sill
    tower: Tower | None = None
    dormers: Dormers | None = None
    theme: str = 'plain'  # the theme's name
    themed: dict = field(default_factory=dict)   # {word: what the theme's line says}, for each part it gave
    yard: Yard | None = None
    title: str = ''       # a second building's name ('shed'); '' for the house
    others: dict = field(default_factory=dict)   # {name: Build} of each other building on the site
    on_roof: bool = False # a second building standing on the house's flat roof ('lookout at: on the roof')
    furniture: list = field(default_factory=list)   # (key, Thing) of each 'furniture:' line (furniture.py)
    partitions: list = field(default_factory=list)  # (key, Partition) of each 'partition:' line (partition.py)
    signs: list = field(default_factory=list)       # (key, Sign) of each 'sign:' line
    openings: list = field(default_factory=list)   # (name, the other's name, (x, z) of the wall, [(low, high) rows]) of each wall taken out ('room open to: house')
    at: object = None     # its `at:` line as read: (x, z), OnLot('back right'), Against(...), 'right', ...
    run: object = None    # a wall run (`wall run:`, wallrun.Run) in place of a box; `box` is then its bounds
    walk: object = None   # the walk on a wall run's top (wallrun.Walk)
    towers: list = field(default_factory=list)   # a wall run's towers: (their Box, their Tower) each
    passage: object = None   # a gate passage through the wall run or the box (passage.Passage)
    frontispiece: object = None   # a block standing out of the middle of the front (frontispiece.Frontispiece)
    bridge: object = None    # a bridge (`bridge:`, bridge.Bridge) in place of a box; `box` is then its deck's bounds
    arches: object = None    # the arches under a bridge (bridge.Arches)
    piers: object = None     # the piers under a bridge (bridge.Piers)
    ends: object = None      # a bridge's solid ends on piers (bridge.Ends)
    stringers: str = ''      # the logs along under a bridge's deck
    plots: object = None     # crop plots in the yard (plots.Plots)
    pens: object = None      # fenced pens in the yard (plots.Pens)
    paths: object = None     # straight paths across the yard (plots.Paths)
    yard_things: list = field(default_factory=list)   # fountains, stores, lantern posts and trees in the yard (plots.py)
    things: list = field(default_factory=list)   # (key, Thing) of each 'things:' line, in the yard (furniture.py)
    flowers: list = field(default_factory=list)  # (key, Flowers) of each 'flowers:' line (plots.py)
    dock: object = None      # a walkway and slips on the water at a cliff's foot (dock.Dock)
    swaps: tuple = ()        # the file's `swap:` line, read: ((line, old block, new block), ...) (swap.py)
    lacking: dict = field(default_factory=dict)   # {block: message}: what the theme's swaps couldn't make
    warnings: list = field(default_factory=list)  # 'file:line: ...' of each thing asked for that can't be built


def captions_of(facts):
    """{word: the caption its line gives} of each line with a `label "..."`."""
    return {word: fact[4] for word, fact in facts.items() if len(fact) > 4 and fact[4]}


def compile_text(text, src='<text>', folder=None, swaps=(), within=(), change=()):
    """Compile Mason text into a Build (the parts and a World of blocks).
    `folder` is where the file is, the first place a theme is looked for.
    `swaps` are more swaps, after the file's own, each 'white
    concrete=quartz' (the command line's `--swap`, swap.py).
    A `src` ending '.mason.yaml' (or '.mason.yml') is read as the YAML
    form, a list of buildings (yaml_form.py). `within` is [(box, swaps)]:
    in each box ({x: [lo, hi], y: ..., z: ...}, inclusive, in the site's
    frame) those swaps in place of `swaps` (a variant's `[[within]]`).
    `change` is [(word, value)]: the house's lines a variant says
    again, each in place of the file's (or added, when it has none).
    Lines starting with a building's name ('shed box: ...') are a second
    building on the same site (others.py): each is built as a house is,
    then stood on the site beside the house."""
    more = read_cli(swaps)
    b = _compile(text, src, folder, more, change)
    VA.build(b, b.__dict__.get('vault_words', {}))      # the vault under the site, before the 'blocks:' lines
    if b.__dict__.get('set_blocks'):                    # 'blocks:' lines, after the rest, before the swaps
        box = None if b.__dict__.get('site_only') else getattr(b, 'box', None)   # the house's corner, else the site's
        b.blocks_at = (box.x0, 0, box.z0) if box else (0, 0, 0)
        set_blocks(b.world, b.set_blocks, b.blocks_at)
    worlds = {id(w): w for w in [b.world] + [o.world for o in b.others.values()]}
    aged = {k: v for w in worlds.values() for k, v in w.__dict__.get('aged', {}).items()}
    regions = [(bx, read_cli(sw)) for bx, sw in within]
    for w in worlds.values():                           # the house's swaps and the command line's, on every block
        held = {}
        for bx, own in regions:                         # a box with swaps of its own: those, not the command line's
            for pos in [p for p in w.blocks if all(bx[a][0] <= v <= bx[a][1] for a, v in zip('xyz', p) if a in bx)]:
                held.setdefault(pos, (w.blocks[pos], own))
        swap_world(w, merge(b.swaps, more), b.lacking, aged)
        for pos, (blk, own) in held.items():
            one = World()
            one.blocks[pos] = blk
            swap_world(one, merge(b.swaps, own), b.lacking, aged)
            w.blocks[pos] = one.blocks[pos]
    for o in (b, *b.others.values()):                   # for labels: a line's blocks as these swaps left them
        o.more_swaps = more
    return b


_FOLDER = [None]                                        # the file's folder while it compiles: a path network's bridge file


def _compile(text, src, folder, more=(), change=()):
    """compile_text, but for the swaps: `more` are the command line's, for
    the theme to know which of its swaps a later one wins over."""
    _FOLDER[0] = folder
    groups = read_any(text, src)
    for word, value in change:                          # a variant's lines, in place of the house's
        groups[''].pop(LINE_OF.get(word, word), None)
        base = re.sub(r' \d+$', '', word)               # 'tower 8': one more of a word said again and again
        add_fact(groups, src, 0, base, value, base, '')
    facts = groups.pop('')
    line = {word: fact[0] for word, fact in facts.items()}
    name = facts['theme'][1] if 'theme' in facts else 'plain'
    later = frozenset(sw[2] for sw in (facts['swap'][1] if 'swap' in facts else ()) + tuple(more))
    looks = load_theme(find_theme(src, line.get('theme', 0), name, folder), later=later)
    if not {'box', 'wall run', 'bridge', 'gatehouse', 'windmill', 'portal hall', 'lighthouse', 'lava house', 'enchanting tower', 'keep', 'vault workshop', 'animal pens', 'hut', 'tower house', 'arch bridge', 'cliff dock', 'path network', 'ship', 'vault house', 'vault plot', 'workshop hall', 'gothic tower', 'twin towers', *NORSE_MAIN} & set(facts) and set(YARD_WORDS) & {_one(k) for k in facts} \
            and not groups:
        return _swaps(_grounds(src, facts, looks, name), facts, looks)
    if 'box' not in facts and 'wall run' not in facts and 'bridge' not in facts and 'gatehouse' not in facts \
            and 'windmill' not in facts and 'portal hall' not in facts and 'lighthouse' not in facts and 'lava house' not in facts \
            and 'enchanting tower' not in facts and 'keep' not in facts and 'vault workshop' not in facts \
            and 'animal pens' not in facts and 'hut' not in facts and 'tower house' not in facts \
            and 'arch bridge' not in facts and 'cliff dock' not in facts and 'path network' not in facts and 'ship' not in facts and 'vault house' not in facts and 'vault plot' not in facts \
            and 'gothic tower' not in facts and 'twin towers' not in facts \
            and 'workshop hall' not in facts and not set(NORSE_MAIN) & set(facts):
        raise MasonError(f"{src}: needs a 'box:' line, like 'box: 7 wide, 5 deep, 4 tall', a "
                         f"'wall run:' line, like 'wall run: 24 long, 4 thick, 6 tall', or a "
                         f"'bridge:' line, like 'bridge: 45 long, 5 wide, 4 high'")
    site = facts['site'][1] if 'site' in facts else Site(CHUNK, CHUNK)
    site.ground = facts['ground'][1] if 'ground' in facts else None
    site.headland = facts['headland'][1] if 'headland' in facts else None
    site.folder = folder                                # for a file another names (twin towers: a tower file)
    house, ground = _house(src, facts, looks, name, site)
    if any(getattr(house, k, None) is not None for k in ('cliff_dock', 'path_network', 'ship', 'vault_house', 'vault_plot', 'norse')):   # its own ground and yard
        return _swaps(house, facts, looks)
    first = next(w_ for w_ in ('at', 'box', 'wall run', 'bridge', 'gatehouse', 'windmill', 'portal hall', 'lighthouse', 'lava house', 'enchanting tower', 'keep', 'vault workshop', 'animal pens', 'hut', 'tower house', 'arch bridge', 'cliff dock', 'path network', 'ship', 'vault house', 'vault plot', 'workshop hall', 'gothic tower', 'twin towers') if w_ in line)
    if site.ground and site.ground.river:               # under a bridge's middle, or the site's
        place_river(src, line['ground'], site, house.box if house.bridge else None)
    if site.ground and not (house.bridge and site.ground.river):   # y = 0 is the house's ground (ground.py)
        site.ground.datum = check_level(src, line[first], site, footprint(house), 'house')
    others = {}
    for title in in_order(src, groups):                 # a building against another after it
        mine = groups[title]
        check_other(src, title, mine, groups)
        if isinstance(mine['at'][1], Over):             # over the plan of the buildings joined to the one it names
            mine['at'][1].under = joined(mine['at'][1].who, facts, groups)
        others[title] = _house(src, mine, looks, name, site, title, house, others)[0]
        if site.ground and not others[title].on_roof and not isinstance(others[title].at, Over) and check_level(src, mine[next(w_ for w_ in ('at', 'box') if w_ in mine)][0], site,
                                       footprint(others[title]), title) != site.ground.datum:
            _err(src, mine['at'][0] if 'at' in mine else mine['box'][0],
                 f"the {title} stands on another level than the house: every building stands on the house's "
                 f"level so far")
        stand_beside(src, house, others, title, mine, ground)
    house.others = others
    open_between(src, house, facts, others, groups)     # 'room open to: house': the wall between taken out
    yard, w, box = house.yard, house.world, house.box
    before = dict(w.blocks) if site.ground else None    # the buildings, before the yard's fence
    if yard:                                            # round every building
        boxes = footprint(house) + [k for o in others.values() for k in footprint(o)]
        yard.behind = boxes                             # no trodden patch behind a building
        if yard.to:                                     # the fence's back edge along that building's front
            lay_out_walks(site, yard, fence_to(src, line['yard'], yard, house, others))
        walled = build_fence(src, line['yard'], w, site, box, yard, boxes)
        if walled and box.weathered:                    # the yard's wall, weathered with the house
            weather_walls(w, box, house.wing, walled)
    if site.ground:                                     # the ground set on its levels, under the buildings
        reshape(w, site, ground, before)
    _yard_parts(src, facts, house, looks)
    return _swaps(house, facts, looks)


def _swaps(b, facts, looks):
    """Keep the file's `swap:` line on its Build, and the blocks its theme's
    swaps couldn't make, for compile_text to swap with."""
    b.swaps = facts['swap'][1] if 'swap' in facts else ()
    b.set_blocks = [facts[k][1] for k in facts if k == 'blocks' or k.startswith('blocks ')]
    b.vault_words = {}
    for k in facts:                                     # the vault's words: one each, or a list of the repeated
        if _one(k) in VA.WORDS:
            if _one(k) in VA.REPEATED:
                b.vault_words.setdefault(_one(k), []).append(facts[k][1])
            else:
                b.vault_words[_one(k)] = facts[k][1]
    b.lacking = looks.get(LACKING, ({},))[0]
    return b


OVER_NOT = ('foundation', 'cellar', 'wing', 'door', 'passage', 'frontispiece', 'jetty', 'patio', 'balcony', 'tower', 'chimney',
            'open to')   # what a building over others can't have so far (over.py)


YARD_WORDS = ('yard', 'plots', 'pens', 'paths', 'fountain', 'stores', 'lantern posts', 'stakes', 'trees', 'things', 'flowers', 'garden',
              'dock')   # what stands in a yard (a dock: on its water)


def _one(key):
    """'stores 2' -> 'stores': a repeated word's key, the word itself."""
    return next((w_ for w_ in sorted(YARD_WORDS + VA.WORDS + ('tower',), key=len, reverse=True)
                 if key == w_ or (key.startswith(w_ + ' ') and key[len(w_) + 1:].isdigit())), key)


def _standing(w, site, x, z, path=()):
    """What stands on the ground at (x, z), for a message: 'the path', 'oak leaves', ..."""
    got = sorted((y, w.blocks[(x, y, z)]) for y in range(level(site, x, z), level(site, x, z) + 3)
                 if (x, y, z) in w.blocks)
    if not got:
        return 'the path' if (x, z) in set(path) else 'what stands'
    return str(getattr(got[0][1], 'name', got[0][1])).replace('_', ' ')


def _yard_parts(src, facts, b, looks):
    """The plots, pens and paths in the yard (plots.py), on ground no
    building or fence stands on."""
    got = {word: facts[word][1] for word in ('plots', 'pens', 'paths') if word in facts}
    things = [(k, facts[k][1]) for k in facts if _one(k) in ('fountain', 'stores', 'lantern posts', 'stakes', 'trees',
                                                             'garden')]
    if getattr(b, 'yard', None) and b.yard.worn:                        # its trodden patches, round what stands
        wear(b.world, b.site, b.yard, level)
    if not got and not things and 'dock' not in facts:
        return _things(src, facts, b)
    w, site, yard = b.world, b.site, b.yard
    taken = {(x, z) for (x, y, z) in w.blocks if 0 <= y - level(site, x, z) <= 2}   # on the ground there

    def keep_out(word, more=()):
        ring = set(yard.ring) if word == 'pens' and yard else set()   # a pen's fence may be the yard's
        if word == 'paths' and yard and yard.gate:      # a path may go in through the yard's gate
            ring |= set(yard.gap)
        if _one(word) == 'lantern posts' and yard and yard.fence == 'fence' and yard.ring and \
                facts[word][1].block == fence_block(w, site, yard):
            ring = set(yard.ring)                       # a lantern post of the fence's own block: a fence post raised
        what = _one(word)

        def check(x, z):
            if not (0 <= x < site.width and 0 <= z < site.depth):
                _err(src, facts[word][0], f"the {what} run off the site at x = {x}, z = {z}: move them, or make "
                                          f"the site bigger")
            if (x, z) in (taken | set(more)) - ring:
                _err(src, facts[word][0], f"the {what} run into {_standing(w, site, x, z, more)} at x = {x}, "
                                          f"z = {z}: move them")
        return check
    path_block = yard.path_block if yard else 'dirt_path'
    if 'paths' in got:
        lo = yard.lane if yard else 0
        xe, ze = far_edges(site, yard) if yard else (site.width - 1, site.depth - 1)
        if yard and yard.paved and "left" in yard.lane_sides:   # a path starts inside the lane, not on it
            lo = max(lo, yard.paved[1])
        on_ground(w, site, lambda w: PL.build_paths(w, site, got['paths'], got['paths'].block or path_block,
                                                    (lo, xe, ze)))
        if got['paths'].routes:                         # paths that bend and climb, from the ground at their start
            PL.build_routes(w, got['paths'], got['paths'].block or path_block, keep_out('paths'),
                            lambda x, z: level(site, x, z))
    if 'plots' in got:
        on_ground(w, site, lambda w: PL.build_plots(w, got['plots'], path_block, keep_out('plots')))
    if 'pens' in got:
        pens = got['pens']
        fence = pens.fence or (yard.fence_block if yard and yard.fence == 'fence' and yard.fence_block else
                               _fence(looks['patio'][0] if 'patio' in looks else 'oak_planks'))
        wood = fence.removesuffix('_fence')
        on_ground(w, site, lambda w: PL.build_pens(w, pens, fence, wood + '_fence_gate' if wood + '_fence_gate' in
                                                   PALETTE else 'oak_fence_gate', keep_out('pens')))
    b.plots, b.pens, b.paths = got.get('plots'), got.get('pens'), got.get('paths')
    walked = set(b.paths.cells) if b.paths else set()   # nothing stands on a path
    for key, thing in things:                           # what stands in the yard, on ground left free
        word = _one(key)
        if word == 'fountain':
            on_ground(w, site, lambda w: PL.build_fountain(w, thing, thing.rim or b.box.walls or 'stone_bricks',
                                                           keep_out(key, walked)))
        elif word == 'stores':
            on_ground(w, site, lambda w: PL.build_stores(w, thing, keep_out(key, walked)))
        elif word == 'trees':
            on_ground(w, site, lambda w: PL.build_tree(w, thing, keep_out(key, walked)))
        elif word == 'garden':
            on_ground(w, site, lambda w: PL.build_garden(w, thing, keep_out(key, walked)))
        elif word == 'stakes':
            on_ground(w, site, lambda w: PL.build_stakes(w, thing, keep_out(key, walked)))
        else:                                           # a lantern post may stand on a path's paving
            on_ground(w, site, lambda w: PL.build_lanterns(w, thing, keep_out(key, walked - set(b.paths.cells)
                                                                              if b.paths else walked)))
        walked |= {(x, z) for (x, y, z) in w.blocks if 0 <= y - level(site, x, z) <= 2}
    b.yard_things = [thing for _, thing in things]
    _things(src, facts, b)
    if 'dock' in facts:                                 # on the water at the cliff's foot (dock.py)
        b.dock = facts['dock'][1]
        build_dock(src, facts['dock'][0], w, site, b.dock, b.dock.block or (looks['patio'][0] if 'patio' in looks else '') or 'oak_planks', level)


def fence_block(w, site, yard):
    """The block the yard's fence is built of, as it stands."""
    x, z = yard.ring[0]
    got = w.get(x, level(site, x, z), z)
    return got.name if got else ''


def _things(src, facts, b):
    """Each 'things:' line's thing, in the yard on the ground, last: a
    lantern hangs from what is over it (furniture.py)."""
    def fail(key, msg):
        _err(src, facts[key][0], msg)
    keys = [k for k in facts if _one(k) == 'things']
    if keys:
        b.things = build_things(b.world, b.site, [(k, facts[k][1]) for k in keys], level, fail)
    beds = [(k, facts[k][1]) for k in facts if _one(k) == 'flowers']
    if beds:                                            # last: on the grass nothing else took
        PL.plant_flowers(b.world, b.site, beds, b.yard.ground if b.yard else 'grass_block', level, fail)
        b.flowers = beds


def _grounds(src, facts, looks, name):
    """A site with a yard and no building: its ground, lane and fence, then
    its plots, pens and paths -> a Build whose box is the yard's inside."""
    got = {word: fact[1] for word, fact in facts.items()}
    line = {word: fact[0] for word, fact in facts.items()}
    for word in got:
        if _one(word) not in ('theme', 'site', 'ground', 'blocks') and not word.startswith('blocks ') \
                and _one(word) not in YARD_WORDS and _one(word) not in VA.WORDS:
            _err(src, line[word], f"a {word} belongs to a building: add a 'box:' line, or leave the {word} out")
    theme = {word: look for word, (look, _) in looks.items()}
    site = got.get('site') or Site(CHUNK, CHUNK)
    site.ground = got.get('ground')                     # with no house, y = 0 is the low ground in front
    if site.ground and site.ground.river:
        place_river(src, line['ground'], site)
    yard = got.get('yard') or Yard()
    if yard.path:
        _err(src, line['yard'], "a yard's path goes to a front door: with no building, lay paths with 'paths:', "
                                "like 'paths: 3 wide, across 4 from front'")
    if yard.to:
        _err(src, line['yard'], f"there is no {yard.to} for the fence to run to: the site has no building")
    lo = yard.lane
    box = Box(site.width - 2 * lo, site.depth - 2 * lo, 1)
    box.x0, box.z0 = lo, lo
    box.walls, box.foot = theme['walls'][0] or 'stone_bricks', theme['walls'][1] or ''
    mid = site.width // 2
    if 'yard' in line:
        lay_out_yard(src, line['yard'], site, yard, [mid - 1, mid], lo - 1, theme['patio'])
    w = World()
    lay_ground(w, site, box, 0)
    build_yard_ground(w, site, yard)
    flat = dict(w.blocks) if site.ground else None      # the flat ground, its lane and paths
    if yard.fence:
        build_fence(src, line['yard'], w, site, box, yard)
    if site.ground:
        reshape(w, site, flat, flat)
    b = Build(src, site, box, w, said={word: fact[2] for word, fact in facts.items()},
              words={word: fact[3] for word, fact in facts.items()}, captions=captions_of(facts), theme=name,
              themed=given_by_theme({}, theme, looks, name, None), yard=yard if 'yard' in line else None)
    _yard_parts(src, facts, b, looks)
    b.site_only = True                                  # no house: 'blocks:' count from the site's corner
    return b


def _house(src, facts, looks, name, site, title='', house=None, others=None):
    """Build one building: the house (with the site's ground and yard), or
    the building called `title` (beside `house`) -> (its Build, the site's ground blocks
    {(x, y, z): Block} laid before the house, for the house)."""
    got = {word: fact[1] for word, fact in facts.items()}   # what each line says, read
    line = {word: fact[0] for word, fact in facts.items()}  # its line number

    def where(word):                                    # 'in the shed, 'roof:': ', as the check's mistakes say
        written = facts[word][3] if word in facts and len(facts[word]) > 3 else word
        written = written[len(title) + 1:] if title and written.startswith(title + ' ') else written
        return f"in the {title or 'house'}, '{written}:': "

    def fail(word, msg):
        _err(src, line[word], where(word) + msg)

    warnings = []

    def warn(word, msg):
        warnings.append(f'{src}:{line[word]}: {where(word)}{msg}')

    # ---- The look: the theme's block for each part the file names none for.
    theme = {word: look for word, (look, _) in looks.items()}
    themed = given_by_theme(got, theme, looks, name, fail)
    if 'wall run' in got:                               # a wall, not a box (wallrun.py)
        return _wall_run(src, facts, got, line, theme, themed, name, site, title, house, others, fail)
    if 'windmill' in got:                               # a tower mill (mill.py)
        return _windmill(src, facts, got, line, theme, themed, name, site, title, fail)
    if 'lava house' in got:                             # a hall over an infinite lava supply (lava_house.py)
        return _lava_house(src, facts, got, line, theme, themed, name, site, title, fail)
    if 'animal pens' in got:                               # animal pens behind a gated fence (animal_pens.py)
        return _pen_yard(src, facts, got, line, theme, themed, name, site, title, fail)
    if 'cliff dock' in got:                             # a dock at a cliff's foot, its stair and boathouse (cliff_dock.py)
        return _cliff_dock(src, facts, got, line, theme, themed, name, site, title, fail)
    if 'vault house' in got:                            # a stone house over standard chunk vaults (vault_house.py)
        return _vault_house(src, facts, got, line, theme, themed, name, site, title, fail)
    if 'vault plot' in got:                             # standard chunk vaults with no house (vault_house.py)
        return _vault_plot(src, facts, got, line, theme, themed, name, site, title, fail)
    if 'ship' in got:                                   # a block ship afloat, at its berth (ship.py)
        return _ship(src, facts, got, line, theme, themed, name, site, title, fail)
    if 'path network' in got:                           # paths laid from centrelines over shaped ground (path_network.py)
        return _path_network(src, facts, got, line, theme, themed, name, site, title, fail)
    if 'arch bridge' in got:                            # a stone bridge on drawn arches over its river (arch_bridge.py)
        return _arch_bridge(src, facts, got, line, theme, themed, name, site, title, fail)
    if 'tower house' in got:                            # a tower house under a crow-stepped roof (tower_house.py)
        return _tower_house(src, facts, got, line, theme, themed, name, site, title, fail)
    if 'hut' in got:                                    # a timber hut over a storage cellar (hut.py)
        return _hut(src, facts, got, line, theme, themed, name, site, title, fail)
    if 'vault workshop' in got:                         # a workshop over a golem vault (vault_workshop.py)
        return _vault_workshop(src, facts, got, line, theme, themed, name, site, title, fail)
    if set(NORSE_MAIN) & set(got):                      # a Norse timber hall and its village (norse.py)
        from .norse import compile_norse
        return compile_norse(src, facts, got, line, theme, themed, name, site, title, fail)
    if 'workshop hall' in got:                          # a hall and its trade: kilns, a round tower, a stone yard (workshop_hall.py)
        from .workshop_hall import compile_hall
        return compile_hall(src, facts, got, line, theme, themed, name, site, title, fail)
    if 'keep' in got:                                   # a keep in set-back tiers (keep.py)
        return _keep(src, facts, got, line, theme, themed, name, site, title, fail)
    if 'gothic tower' in got or 'twin towers' in got:   # a palespire tower, or two and a curtain wall (gothic_tower.py)
        return _gothic_tower(src, facts, got, line, theme, themed, name, site, title, fail)
    if 'enchanting tower' in got:                       # an octagonal tower under a spire (enchanting_tower.py)
        return _enchanting_tower(src, facts, got, line, theme, themed, name, site, title, fail)
    if 'lighthouse' in got:                             # a round lighthouse and its cottage (lighthouse.py)
        return _lighthouse(src, facts, got, line, theme, themed, name, site, title, fail)
    if 'portal hall' in got:                            # a hall with a portal bay over an undercroft (portal_hall.py)
        return _portal_hall(src, facts, got, line, theme, themed, name, site, title, fail)
    if 'gatehouse' in got:                              # a twin-tower gatehouse (gatehouse.py)
        return _gatehouse(src, facts, got, line, theme, themed, name, site, title, fail)
    if 'bridge' in got:                                 # a deck on arches or piers (bridge.py)
        return _bridge(src, facts, got, line, theme, themed, name, site, title, house, others, fail)
    for word in ('arches', 'piers'):
        if word in got:
            fail(word, f"{word} carry a bridge's deck: write a 'bridge:' line, like '{BR.EXAMPLE}', in place of "
                       f"the box")
    _box_towers(got, fail)

    # ---- Lay out: the box and its wing, and where they stand.
    box, wing = got['box'], got.get('wing')
    on_roof = got.get('at') == 'roof'                   # on the house's deck (others.py)
    at = got.get('at')
    over = at if isinstance(at, Over) else None         # over part of the plan (over.py)
    if over:
        if not house:
            fail('at', "the house stands on the ground: 'over the house' is for a second building")
        for word in OVER_NOT:
            if word in got:
                fail(word, f"a building over others has no {word.replace('_', ' ')} so far: it is a storey "
                           f"(or more) on the buildings under it, reached by its ladder")
        x0, z0, over_base = lay_out_over(house, others, got['box'], over, fail)
        got['at'] = (x0, z0)
    if isinstance(at, (str, Against)):                  # 'right of the house', 'against the house, back right'
        if not house:
            fail('at', "the house stands on its own: say where, like 'at: 4 from left, 5 from front' or "
                       "'at: back right'; 'right of the house', 'against the house' and 'on the roof' are for a "
                       "second building")
        if on_roof and house.bridge:                    # on the bridge's deck, in its middle
            hb = house.box
            if box.width > hb.width or box.depth > hb.depth:
                fail('box', f"it stands on the bridge's deck, {hb.width} x {hb.depth}: make it no bigger")
        elif on_roof:
            check_on_roof(house, box, fail)
        if on_roof and house.bridge:
            got['at'] = (house.box.x0 + (house.box.width - box.width) // 2,
                         house.box.z0 + (house.box.depth - box.depth) // 2)
        elif isinstance(at, Against):
            got['at'] = against((house if at.who == 'house' else others[at.who]).box, box, at)
        else:
            got['at'] = beside(house.box, box, at)
    box.storeys, box.setback, box.setback_every, box.setback_sides = got.get('storeys', (1, 0, 1, {}))
    for k in [k for k in got if k == 'tiers' or k.startswith('tiers ')]:   # a storey's walls of their own
        box.tiers.update(got[k])
    box.shape = got['plan'].shape if 'plan' in got else ''
    check_half_storey(box, fail)
    dress_box(box, got, theme, fail)                    # walls, floor, corners
    check_plan(box, got, fail)                          # round or an octagon: what follows it so far
    if box.shape:                                       # no corners for a theme's posts
        box.corners, box.upper_corners = box.walls, ''
    check_set_back(box, got, fail)
    lay_out_jetty(box, got, fail)
    check_thick(box, got, wing, fail)
    check_panels(box, got, wing, fail)
    check_box_fits(site, box, fail)
    check_wing_size(site, box, wing, fail)
    if isinstance(at, OnLot):                           # 'at: back right': that corner of the plot
        got['at'] = on_lot(site, house.yard if house else got.get('yard'), box, got, at.spot)
    place_house(site, box, wing, got.get('at'), got.get('tower'))
    check_jetty_fits(site, box, fail)
    check_corners_out(site, box, wing, fail)
    check_box_on_site(src, line.get('at', line['box']), site, box)
    if wing:
        join_wing(site, box, wing, fail)
    plinth, sunk = plinth_and_sunk(got.get('foundation'))
    set_floor_level(box, wing, plinth, sunk)
    if on_roof:                                         # its floor the deck's slabs, or the bridge's deck
        box.base = house.box.height if house.bridge else house.roof.ridge_y + 1
    if over:                                            # its floor where the next floor would be below it
        box.base = over_base
    lay_out_cellar(box, got.get('cellar'), sunk, line, fail)

    # ---- Lay out: room on the site for the patio, every step and the chimney.
    patio, door, ch = got.get('patio'), got.get('door'), got.get('chimney')
    if patio:
        check_side_patio(site, box, patio, got, fail)
    fp = patio if patio and patio.side == 'front' else None   # a patio across the front
    places = door.places if door else []
    rise = plinth.height if plinth else sunk            # steps at a door: one per block raised or sunk
    front = box.z0 - (fp.depth if fp and not fp.ground else 0)   # where the front steps start: on a patio on the ground, at the wall
    check_wing_door(places, wing, fail)
    check_open(box, door, got, fail)
    n_front = rise if plinth or 'front' in places or fp else 0
    check_front_steps(front, n_front, fp, plinth, fail)
    spots = lay_out_doors(site, box, wing, door, places, rise, fail)   # {place: (its box, x, z, the way out)}
    check_plan_door(box, door, spots, fail)
    pbox = box                                          # the box a patio spans: narrower with 'N wide'
    if fp:
        pbox = lay_out_front_patio(box, fp, front_xs(box, spots, door), fail)
    if patio:
        check_patio_storeys(box, patio, fail)
    if fp and fp.ground and sunk:
        fail('patio', "a patio on the ground goes with a box on the ground or raised: leave out 'on the ground'")
    if fp and fp.wide and got.get('balcony'):
        fail('balcony', "a balcony runs over a patio across the whole front so far: leave out the patio's width")
    up_spots = lay_out_upper_doors(site, box, wing, door, got.get('balcony'), fp, fail) if door else {}
    if ch:
        place_chimney(site, box, wing, ch, places + (door.up if door else []), fail)
        cap = check_cap(src, line['chimney'], ch) if ch.capped else None

    tower = got.get('tower')
    if tower and tower.outside:
        lay_out_outside_tower(site, box, tower, wing, ch, door, fail)
    if tower and tower.out:
        check_standing_out(site, box, tower, fail)
    lay_out_arches(box, door, got.get('windows'), got.get('trim'), fail)
    if got.get('roof') and got['roof'].style == 'spire':
        check_spire(box.storey_box(box.storeys - 1), wing, fail, stages=got['roof'].stages)
    if got.get('roof') and got['roof'].corbel and (wing or tower):
        fail('roof', f"a corbelled deck steps out round the box alone so far: leave out the {'wing' if wing else 'tower'} "
                     f"or the corbels")
    if got.get('roof') and got['roof'].pinnacles and (wing or box.shape):
        fail('roof', f"pinnacles stand on a square box's parapet corners so far: leave out the "
                     f"{'wing' if wing else 'plan'} or the pinnacles")
    if got.get('roof') and got['roof'].parapet_corbels and (wing or box.shape):
        fail('roof', f"a parapet on corbels stands round a square box alone so far: leave out the "
                     f"{'wing' if wing else 'plan'} or the corbels")
    if got.get('roof'):
        check_deck_spire(box.storey_box(box.storeys - 1), got['roof'], fail)
    yard = got.get('yard')
    if yard:                                            # the path ends in front of the lowest front step
        lay_out_yard(src, line['yard'], site, yard, front_xs(box, spots, door), front - n_front - 1,
                     theme['patio'])

    # ---- Place the blocks, from the ground up.
    w = World()
    if not title:                                       # the site's ground, under the house
        lay_ground(w, site, box, sunk)
        if yard:
            build_yard_ground(w, site, yard)
    ground = dict(w.items())                            # the site's ground, before any building
    if patio:
        build_deck(w, pbox, patio, plinth, sunk, front)
    steps = build_front_steps(w, box, spots, door, front, n_front, plinth)
    gap = front_xs(box, spots, door) if not patio or fp else side_gap(box, spots, door, patio)   # open in a railing
    if yard:
        build_path(w, yard)
        ground.update({(x, -1, z): w.get(x, -1, z) for x, z in yard.paths})
    if patio and patio.railed:
        build_railing(w, pbox, patio, gap)
    for b in (box, wing.box) if wing else (box,):
        build_shell(w, b, plinth)
    if box.tiers:                                       # a tier's foot and thicker walls
        check_tiers(box, box.tiers, fail)
        build_tier_walls(w, box)
    if box.setback:                                     # the floor carried out round each tier set back
        r = got.get('roof')
        build_terraces(w, box, r and r.parapet and (box.walls, r.crenellated and (
            lambda w, lo, y, walls: crenellate(w, lo, y, walls, parity=r.merlons)), r.coping and (
            lambda w, ring, y, walls: cope(w, ring, y, coping_slab(r.coping, walls), r.parapet_rows + 1)),
            r.parapet_rows, r.pinnacles and (lambda w, lo, y, walls: pinnacle(w, lo, y, r, walls))))
    if wing:
        open_into_wing(w, box, wing)
    if box.corners_out:                                 # under the roof's eaves, which run over them
        build_pilasters(w, box, tower.place if tower and tower.outside else '')
    cellar_ladder = build_cellar(w, box, site, fail) if box.cellar else []
    stairs = got.get('stairs')
    flights = [(k, got[k]) for k in got if k == 'flight' or k.startswith('flight ')]
    outside_ladder = got['ladder'].outside if 'ladder' in got else None
    if outside_ladder:                                  # up the top storey's face: no ladder inside
        if box.storeys < 2 or not box.setback or not (got.get('roof') and got['roof'].style == 'flat' and box.lid):
            fail('ladder', "a ladder outside climbs the top tier of storeys set back to a flat roof's deck: it "
                           "needs 'storeys:' set back, 'roof: flat' and a floor under the roof")
    elif 'ladder' in got:                               # 'ladder: back right': the inside back-right corner
        if flights:
            fail('ladder', "the flights are the way up in place of the ladder: keep one")
        if stairs and not stairs.outside:
            fail('ladder', "stairs are the way up in place of the ladder: keep one line")
        if box.storeys < 2 and not box.lid:
            fail('ladder', "the ladder climbs to a storey above: it needs 'storeys:' of 2 or more")
        if got['ladder'].to_roof and not (got.get('roof') and got['roof'].style == 'flat' and box.lid):
            fail('ladder', "a ladder to the roof comes out on a flat roof's deck, through the floor under it: give "
                           "the house 'roof: flat' and 'floor: <block>, <block> under the roof'")
        box.ladder_right, box.ladder_up = got['ladder'].right, got['ladder'].to_roof
        box.ladder_front, box.ladder_side = got['ladder'].front, got['ladder'].side
    check_stairs(box, stairs, fail, got.get('roof'))
    inside = build_doors(w, box, door, spots, steps, rise, plinth)   # the block just inside each door
    inside += build_upper_doors(w, box, door, up_spots) if door else []
    if ch:                                              # nothing in front of the fire, nor on an inside stack
        inside += clearance(ch)
    if tower and tower.outside:                         # nor in the doorway into the tower
        bx, _, z = tower.doorway
        inside.append(('tower doorway', (bx + (1 if bx == box.x0 else -1), z)))
    if box.cellar and box.cellar_stairs:                # nor over the stairs down, nor where they step off
        inside += [('stairs down', (x, z)) for x, _, z in cellar_ladder] + [('stairs down', (box.x1 - 1, box.z1 - 1))]
    elif box.cellar:                                    # nor over the cellar's ladder
        inside.append(('cellar ladder', (box.x1 - 1, box.z1 - 1)))
    standing = [(x0, x0 + tower.wide - 1, z0, z0 + tower.wide - 1)   # towers from the ground take the corners
                for x0, z0 in (tower.corner(box, p) for p in (tower.places or [tower.place]))] \
        if tower and tower.out and not tower.corbelled else []
    if flights and stairs and not stairs.outside:
        fail('flight', "the flights are the way up in place of the stairs: keep one, or the stairs outside")
    ladder = [] if flights else build_way_up(src, line.get('stairs', 0), w, box, None if stairs and stairs.outside
                                             else stairs, inside, bool(got.get('roof')) and got['roof'].style != 'flat',
                                             standing)   # room under the roof
    balcony = got.get('balcony')
    if balcony:
        build_balcony(src, line['balcony'], w, box, balcony, patio, door.block if door else theme['door'],
                      door.shift[0] if door else 0)
    windows, roof = got.get('windows'), got.get('roof')
    doors = (door.cells if door else []) + ([balcony.door] if balcony else [])   # (x, y, z) of each lower half
    fire = [ch.fire] if ch and ch.hearth and not ch.inside else []   # a fire in a wall
    dormers = got.get('dormers')
    if roof and roof.eaves_up and (dormers or box.upper or box.jetty):
        fail('roof', f"eaves above the walls go on a plain roof so far: leave out the "
                     f"{'dormers' if dormers else 'half storey' if box.upper else 'jetty'} or 'eaves above the walls'")
    if windows:                                         # no windows beside a door or a hearth
        build_windows(src, line.get('roof'), w, box, windows, doors, fire, ch, wing, stairs, roof, fail,
                      dormers.count if dormers else (), tower.beside(box) if tower else (), (patio, gap), warn)
    trim = got.get('trim')
    arched = door.cells if door and door.arched else []   # their lintel: over the arch
    headed = bool(trim and trim.over_head and door and (door.head or door.heads))   # its lintel over the head
    if trim and trim.over_head and not headed:
        fail('trim', "'over the door head' needs a door with a head, like 'door: front, chiseled stone brick head'")
    lintels = [(x, y + ((x, y, z) in arched) + headed, z) for x, y, z in doors]
    trimmed = build_trim(w, box, trim, lintels, fire, windows, fail) if trim else []
    if box.posts:                                       # up the walls, after the openings in them
        build_posts(w, box, wing)
    if box.jetty and box.jetty_corbels:                 # under the jetty, at its posts
        build_corbels(w, box)
    if box.band and box.band_at == 'setback':           # at every set-back: after the thickening, below
        for word, why in (('wing', wing), ('patio', patio), ('tower', tower)):
            if why:
                fail('walls', f"bands at every set-back go round a box's tiers alone so far: leave out the {word}")
    elif box.band:                                      # round the walls, after the openings in them
        build_band(w, box, wing)
    if box.crown:                                       # round the walls' top, after the openings in them
        build_crown(w, box, wing)
    if box.buttresses:                                  # against the walls, between the openings in them
        if box.shape or wing or box.open:
            fail('walls', f"buttresses stand along a square box's walls so far: leave out the "
                          f"{'plan' if box.shape else 'wing' if wing else 'open walls'}")
        build_buttresses(w, box)
    if 'plinth' in got:                                 # against the walls' foot, outside
        build_plinth(w, box, got['plinth'])
    if 'buttresses' in got:                             # at their places, on the plinth
        from .walls import weather
        try:
            build_buttresses_at(w, box, got['buttresses'], got.get('plinth'),
                                weather if box.weathered else lambda w, x, y, z, b: w.put(x, y, z, b))
        except ValueError as e:
            fail('buttresses', str(e))
    passage = got.get('passage')
    if passage:                                         # through the front and back walls, after what is in them
        check_passage(box, passage, fail)
        if door and 'front' in door.places:
            fail('passage', "the passage is the way in at the front: leave out the front door")
        if box.shape or wing or box.open:
            fail('passage', f"a passage goes through a square box's front and back walls so far: leave out the "
                            f"{'plan' if box.shape else 'wing' if wing else 'open walls'}")
        xs = {x for x, _ in columns(box, passage, box.z0, box.z1)}
        for c in list(windows.cells) if windows else ():   # no window in or beside it on the ground storey
            wx, wy, wz = c
            if wz in (box.z0, box.z1) and min(xs) - 1 <= wx <= max(xs) + 1 and wy < box.storey_base(1):
                w.fill(wx, wy, wz, wx, wy + windows.of(0, 'tall') - 1, wz, box.walls)
                windows.cells.remove(c)
        build_passage(w, box, passage, box.walls, box.z0, box.z1, lambda x, z: z in (box.z0, box.z1))
    if box.open:                                        # nothing but posts and a beam
        open_walls(w, box)
    if roof:
        towers_at = (tower.footprint(box) if tower.out else {(x, z) for x in range(tower.box.x0, tower.box.x1 + 1)
                     for z in range(tower.box.z0, tower.box.z1 + 1)} if tower.outside else set()) \
            if tower and roof.parapet_corbels else set()
        build_roof(w, box, roof, wing.keep_out(box) if wing else (lambda x, z: (x, z) in towers_at) if towers_at
                   else lambda x, z: False)   # a parapet on corbels runs on round the towers standing out
        if stairs and stairs.to_roof:                   # the deck open over the stairs coming up through it
            for c in deck_hole(box, stairs):
                w.remove(*c)
        if wing:
            build_wing_roof(src, line['roof'], w, box, wing, roof)
        elif roof.wing_shed:
            fail('roof', "there is no wing for the shed: add a 'wing:' line")
    if box.open and roof:                               # the gables over open walls open too
        open_gables(w, box, roof)
    if dormers:
        build_dormers(src, line['dormers'], w, box, dormers, roof, windows.block if windows else theme['windows'], ch)
    if tower:
        build_tower(src, line['tower'], w, box, tower, roof, windows, wing, ch, plinth)
    if roof and roof.deck_roof:                         # on the deck, clear of the towers' tops
        build_deck_roof(w, box.storey_box(box.storeys - 1), roof, fail)
    if patio and patio.roofed:
        build_patio_roof(src, line['patio'], w, pbox, patio, gap, box.floor)
    if ch:
        if ch.inside and dormers and set(ch.cells + ch.against) & dormers.footprint:
            fail('chimney', 'the chimney would come up through a dormer: put it in another corner, or '
                            'make the box deeper')
        build_chimney(w, box, ch, roof, cap)
    if stairs and stairs.outside and roof and (roof.coping or roof.parapet_rows > 1):
        fail('stairs', "outside stairs go through a parapet a row tall with no coping so far: leave out the "
                       "roof's coping or its height")
    if stairs and stairs.outside:                       # up the tiers' sides, from terrace to terrace
        build_outside(w, box, stairs, door.block if door else theme['door'])
    if box.batter or tower and tower.batter:            # round the foot, clear of what stands there
        check_batter(box, wing, tower, sunk, fail)
        if box.batter:
            batter_box(w, box, (door.cells if door else []), passage)
        if tower and tower.batter:
            batter_towers(w, [(tb, tower) for tb in tower.boxes or [tower.box]], box.foot or box.walls,
                          openings(door.cells if door else [], passage, box.base))
    if box.wall_thick > 1:                              # inward, behind the face and its openings
        thicken(w, box)
    panels = recess_panels(w, box) if box.panels else set()   # behind the pilasters' faces, after the thickening
    if box.band and box.band_at == 'setback':           # in the face alone
        build_setback_bands(w, box)
    front = got.get('frontispiece')
    if front:                                           # in front of the face, filling its recess, after all else in it
        check_frontispiece(box, front, fail, door, passage)
        if windows:
            wall_up(w, box, front, windows)
        panels |= build_frontispiece(w, box, front, door.block if door else theme['door'])
    if box.quoins:                                      # in the walls' corners and the towers', after all else in them
        if wing or box.open:
            fail('corners', f"quoins go in a box's corners so far: leave out the {'wing' if wing else 'open walls'}")
        tbs = (tower.boxes or [tower.box]) if tower else []
        build_quoins(w, box, [] if tower and tower.corbelled else tbs, tbs if tower and tower.corbelled else [])
    corners_in = []
    if tower and tower.floors_in:                       # the floors through each tower's inside corner, after the quoins
        from .tower import floors_into_corner
        for tb in tower.boxes or [tower.box]:
            corners_in += floors_into_corner(w, box, tb)
    if box.floor_lines:                                 # diagonal lines across the ground floor
        from .walls import line_floor
        line_floor(w, box, corners_in)
    if door and (door.jambs or door.head or door.torches or door.threshold or door.portal):   # round each door, after all else in the walls
        dress_doors(w, box, door)
    if windows:                                         # nothing built into an open window
        open_holes(w, windows)
    if box.tiers:                                       # a tier's bands, lid and corner straps, over all else in its walls
        r = got.get('roof')
        dress_tiers(w, box, box.top + (r.parapet_rows + bool(r.crenellated) if r and r.parapet else 0))
    if box.mixed:                                       # rubble, before the weathering
        mix_walls(w, box, wing)
    if box.weathered:                                   # the walls' blocks round the house's edge
        weather_walls(w, box, wing, panels)
    if 'hearth' in got:                                 # against a wall in a room, its flue up through the floor over it
        from .furniture import room as room_of_storey
        from .hearth import build_hearth
        h = got['hearth']
        if h.storey >= box.storeys:
            fail('hearth', f"there is no storey {h.storey + 1}")
        inside += [('hearth', c) for c in build_hearth(w, box, h, room_of_storey(box, h.storey),
                                                         lambda word, why: fail('hearth', why))]
    parts = [(k, got[k]) for k in got if k == 'partition' or k.startswith('partition ')]
    if parts:                                           # the rooms' inner walls, before what stands in them
        build_partitions(w, box, parts, door.block if door else theme['door'], inside, fail)
        inside += doorway_clear(parts, box.base)
    for k, f in flights:                                # the flights, through the partitions they climb beside
        from .furniture import room as room_of_storey
        above = room_of_storey(box, min(f.storey + 1, box.storeys - 1))
        for x, y, z, _ in build_flight(w, box, f, room_of_storey(box, f.storey), lambda word, why: fail(k, why),
                                       above[:4]):
            inside.append(('flight', (x, z)))
    if outside_ladder:                                  # up the top tier's face, through the parapet at its head
        r = got['roof']
        build_outside_ladder(w, box, outside_ladder, r.parapet_rows + bool(r.crenellated) if r.parapet else 0)
    if box.ceiling:                                     # over the top storey's rooms, at the plate
        build_ceiling(w, box)
    if box.slatted:                                     # the floors between storeys, of slats
        build_slats(w, box)
    if box.footing:                                     # under the walls
        build_footing(w, box)
    if 'stalls' in got:                                 # the stalls along the open front, before the furniture
        build_stalls(w, box, got['stalls'], fail)
        inside += [('stall', (x, z)) for x, y, z in got['stalls'].cells if y == box.base]
    things = [(k, got[k]) for k in got if k == 'furniture' or k.startswith('furniture ')]
    if things:                                          # in the rooms, last: a lantern hangs from what is over it
        build_furniture(w, box, things, inside, fail)
        check_above_ladder(ladder, things, fail)
    if stairs and stairs.stringers:                     # under the flight, round what stands there
        build_stringers(w, box, stairs)
    if stairs and stairs.railing:                       # round the opening over it, on the floor above
        build_stair_railing(w, box, stairs)
    signs = [(k, got[k]) for k in got if k == 'sign' or k.startswith('sign ')]
    if signs:                                           # on the walls' faces, outside
        build_signs(w, box, signs, fail)
    return Build(src, site, box, w, roof, plinth, sunk, door, windows, ch, ladder, patio, steps,
                 stairs, wing, said={word: fact[2] for word, fact in facts.items()},
                 words={word: fact[3] for word, fact in facts.items()}, captions=captions_of(facts), balcony=balcony,
                 cellar_ladder=cellar_ladder, trim=trimmed, tower=tower, dormers=dormers, theme=name,
                 themed=themed, yard=yard, title=title, on_roof=on_roof, at=at, passage=passage,
                 frontispiece=front, warnings=warnings,
                 furniture=things, signs=signs, partitions=parts), ground


def check_batter(box, wing, tower, sunk, fail):
    """A batter goes round a square box on the ground, or a tower standing on it."""
    if box.batter and (box.shape or wing or box.open or sunk):
        fail('walls', "a batter goes round a square box's walls on the ground so far: leave out the "
                      f"{'plan' if box.shape else 'wing' if wing else 'open walls' if box.open else 'sunk foundation'}")
    if tower and tower.batter and not (tower.out or tower.outside):
        fail('tower', "a batter goes round a tower's foot on the ground: stand it 'outside' or 'standing out' "
                      "(a tower in the box's corner has the box's walls' batter)")


def _box_towers(got, fail):
    """What a box's towers can't have that a wall run's can: a place but
    a corner, or a second tower line."""
    more = [word for word in got if word.startswith('tower ')]
    if more:
        fail(more[0], "a box has one tower line so far, every corner on it, like 'tower: front left and back "
                      "right, 3 wide, 3 storeys'; more than one is for a wall run")
    tower = got.get('tower')
    if tower and any(p not in RUN.CORNERS for p in tower.places or (tower.place,)):
        fail('tower', "which corner? 'front left', 'front right', 'back left' or 'back right', like 'tower: front "
                      "left, 3 wide, 3 storeys'; a side's middle and an end are for a wall run")


def _wall_run(src, facts, got, line, theme, themed, name, site, title, house, others, fail):
    """Build a wall run (wallrun.py): its box is the run's bounds, placed
    as a box is -> (its Build, the site's ground blocks)."""
    run = got['wall run']
    if 'box' in got:
        fail('box', "a building is a box or a wall run, not both: keep one")
    for word in got:
        if word not in RUN.RUN_WORDS and not word.startswith('tower ') and _one(word) not in YARD_WORDS and word.split()[0] != 'blocks':  # its yard, odd blocks
            fail(word, f"a wall run has no {word} so far: it has {', '.join(RUN.RUN_WORDS[3:])}")
    for word in [w_ for w_ in got if w_ == 'tower' or w_.startswith('tower ')]:
        if got[word].out_at:
            fail(word, "a wall run's tower stands out of its field face only: say how far once, like 'standing 2 out'")
    box = Box(run.width, run.depth, run.height)
    said = got.get('walls', (None,) * 6 + ((), True, None, None, None, None))
    box.walls, box.foot, up = (t or '' if s is None else s for s, t in zip(said, theme['walls']))
    if said[2] or said[4] or said[5] or said[6] or said[9]:
        fail('walls', "a wall run's walls line says its block, its foot, its buttresses and whether it is "
                      "weathered so far")
    box.buttresses, box.buttress_every = said[10] or ('', 0)
    box.buttresses = box.buttresses or (box.walls if box.buttress_every else '')
    box.weathered = bool(theme.get('weathered')) if said[3] is None else said[3]
    floor, look = got.get('floor', (None, None, 1, None)), theme.get('floor', (None, None))
    box.floor = floor[0] or look[0] or box.walls
    box.upper_floor = floor[1] or look[1] or floor[0] or look[0] or UPPER_FLOOR_BLOCK
    box.thick, box.corners = floor[2], box.walls
    if box.thick >= run.height:
        fail('floor', f"a tower's floors are thinner than the wall is tall ({run.height})")
    at = got.get('at')
    if isinstance(at, (str, Against)):
        if not house:
            fail('at', "the house stands on its own: say where, like 'at: 4 from left, 5 from front'")
        if at == 'roof':
            fail('at', "a wall run stands on the ground")
        at = against((house if at.who == 'house' else others[at.who]).box, box, at) if isinstance(at, Against) \
            else beside(house.box, box, at)
    elif isinstance(at, OnLot):
        at = on_lot(site, house.yard if house else None, box, {}, at.spot)
    check_box_fits(site, box, lambda _, msg: fail('wall run', msg.replace('the box', 'the wall run')))
    place_house(site, box, None, at)
    check_box_on_site(src, line.get('at', line['wall run']), site, box)
    towers = [(got[w], line[w]) for w in got if w == 'tower' or w.startswith('tower ')]
    tboxes = RUN.lay_out_towers(site, box, run, towers, lambda n, msg: _err(src, n, msg))
    gap = got.get('gap')
    if gap:
        RAMPART.lay_out_gap(box, run, gap, fail)
    w = World()
    if not title:
        lay_ground(w, site, box, 0)
    ground = dict(w.items())
    built = RUN.build_run(w, box, run, got.get('walk'), tboxes, theme.get('roof'), got.get('field face'), gap,
                          theme['door'])
    passage = got.get('passage')
    if passage:                                         # through the wall, and a tower standing over it
        check_passage(box, passage, fail, run)
        near, far = RUN.passage_ends(box, run, passage, tboxes)
        RUN.clear_before(w, box, run, passage, near)    # no buttress in front of it
        build_passage(w, box, passage, box.walls, near, far, lambda x, z: True)
    box.batter = said[11] or 0
    if len(said) > 12 and said[12]:
        fail('walls', "a wall run's thickness is on its own line, like 'wall run: 24 long, 4 thick, 6 tall'")
    if box.batter:                                      # along the field face, a block clear of each tower
        batter_run(w, box, run, tboxes, passage)
    batter_towers(w, [(tb, t) for tb, t in tboxes if not (t.floors_at and not t.railed)], box.foot or box.walls,
                  openings((), passage, 0))           # a storeyed tower's batter is its own (rampart.batter_ring)
    b = Build(src, site, box, w, said={word: fact[2] for word, fact in facts.items()},
              words={word: fact[3] for word, fact in facts.items()}, captions=captions_of(facts), theme=name, themed=themed, title=title,
              at=got.get('at'), run=run, walk=got.get('walk'), towers=tboxes, passage=passage)
    b.tower_cells = built                               # [(a railed tower's Box, the blocks it placed)]
    b.gap = gap
    return b, ground


def _bridge(src, facts, got, line, theme, themed, name, site, title, house, others, fail):
    """Build a bridge (bridge.py): its box is the deck's bounds, the body
    under it from the ground, placed as a box is -> (its Build, the site's ground blocks)."""
    br = got['bridge']
    for word in got:
        if word not in BR.BRIDGE_WORDS and _one(word) not in YARD_WORDS[1:]:   # what stands round it: its own words
            fail(word, f"a bridge has no {word} so far: it has {', '.join(BR.BRIDGE_WORDS[4:])}; a covered "
                       f"bridge's sides and roof are a building on its deck ('cover at: on the bridge')")
    if title:
        fail('bridge', "a bridge is the site's first building: write its lines with no name in front")
    if site.ground and not site.ground.river:
        fail('ground', f"a bridge's ground is a river under it so far, like '{RIVER}'")
    if 'arches' not in got and 'piers' not in got:
        fail('bridge', f"what carries the deck? Add '{BR.ARCHES}' or '{BR.PIERS}'")
    box = Box(br.long, br.wide, br.high)
    said = got.get('walls', (None,) * 6 + ((), True, None, None, None, None))
    box.walls, box.foot, _ = (t or '' if s is None else s for s, t in zip(said, theme['walls']))
    if said[2] or said[4] or said[5] or said[6] or said[9] or said[10] or said[11] or len(said) > 12 and said[12]:
        fail('walls', "a bridge's walls line says its block, its foot and whether it is weathered so far")
    box.weathered = bool(theme.get('weathered')) if said[3] is None else said[3]
    floor, look = got.get('floor', (None, None, 1, None)), theme.get('floor', (None, None))
    if floor[1] or floor[2] > 1 or floor[3] is not None:
        fail('floor', "a bridge's floor line says the deck's block so far")
    deck = floor[0] or look[0] or box.walls
    at = got.get('at')
    if isinstance(at, (str, Against, OnLot)):
        fail('at', "a bridge stands on its own: say where, like 'at: 4 from left, 5 from front', or leave it in the "
                   "middle")
    check_box_fits(site, box, lambda _, msg: fail('bridge', msg.replace('the box', 'the bridge')))
    place_house(site, box, None, at)
    check_box_on_site(src, line.get('at', line['bridge']), site, box)
    arches, piers = got.get('arches'), got.get('piers')
    BR.lay_out(box, arches, piers, fail)
    w = World()
    lay_ground(w, site, box, 0)
    ground = dict(w.items())
    walk = got.get('walk')
    if walk and walk.corbel:
        fail('walk', "a bridge's walk stands on its edges: leave out the corbels")
    rail = RUN.rail_block(box.walls) if walk and walk.rail == 'wall' else walk.rail if walk else ''
    bottom = -site.ground.water if site.ground and site.ground.river else 0   # on the riverbed
    for word in ('ends', 'stringers'):
        if word in got and not piers:
            fail(word, f"the {word} go with a bridge on piers so far: add '{BR.PIERS}'")
    BR.build_bridge(w, box, br, arches, piers, walk, deck, rail, bottom, got.get('ends'), got.get('stringers', ''))
    if box.weathered:
        from .walls import weather
        for (x, y, z), blk in list(w.items()):
            if y >= bottom and blk.name in (box.walls, box.foot):
                weather(w, x, y, z, blk.name)
    b = Build(src, site, box, w, said={word: fact[2] for word, fact in facts.items()},
              words={word: fact[3] for word, fact in facts.items()}, captions=captions_of(facts), theme=name, themed=themed, title=title,
              at=got.get('at'), walk=walk, bridge=br, arches=arches, piers=piers, ends=got.get('ends'),
              stringers=got.get('stringers', ''))
    return b, ground


def _gatehouse(src, facts, got, line, theme, themed, name, site, title, fail):
    """Build a gatehouse (gatehouse.py): its box is the body, placed as a
    box is -> (its Build, the site's ground blocks)."""
    from . import gatehouse as GH
    g = got['gatehouse']
    for word in got:
        if word not in GH.GATE_WORDS:
            fail(word, f"a gatehouse has no {word} so far: it has {', '.join(GH.GATE_WORDS[4:])}")
    if 'passage' not in got:
        fail('gatehouse', "a gatehouse has its passage: add 'passage: 4 wide, 4 tall'")
    box = Box(g.wide, g.deep, g.tall)
    said = got.get('walls', (None,) * 6 + ((), True, None, None, None, None))
    box.walls, box.foot, _ = (t or '' if s is None else s for s, t in zip(said, theme['walls']))
    if said[2] or said[4] or said[5] or said[6] or said[9] or said[10] or said[11] or len(said) > 12 and said[12]:
        fail('walls', "a gatehouse's walls line says its block, its foot and whether it is weathered so far")
    box.weathered = bool(theme.get('weathered')) if said[3] is None else said[3]
    floor, look = got.get('floor', (None, None, 1, None)), theme.get('floor', (None, None))
    box.floor = floor[0] or look[0] or box.walls
    box.thick = floor[2]
    at = got.get('at')
    if isinstance(at, (str, Against, OnLot)):
        fail('at', "a gatehouse stands on its own: say where, like 'at: 4 from left, 5 from front'")
    check_box_fits(site, box, lambda _, msg: fail('gatehouse', msg.replace('the box', 'the gatehouse')))
    place_house(site, box, None, at)
    check_box_on_site(src, line.get('at', line['gatehouse']), site, box)
    if box.z0 - g.tower_out < 0:
        fail('gatehouse', f"its towers stand {g.tower_out} in front of it: move it back with at:")
    passage = got['passage']
    check_passage(box, passage, fail)
    w = World()
    if not title:
        lay_ground(w, site, box, 0)
    ground = dict(w.items())
    glass = theme.get('windows') or 'glass_pane'
    glass = glass[0] if isinstance(glass, tuple) else glass
    GH.build_gatehouse(w, box, g, passage, box.walls, box.foot, box.floor, glass)
    if box.weathered:
        from .walls import weather
        for (x, y, z), blk in list(w.items()):
            if y >= 0 and blk.name in (box.walls, box.foot):
                weather(w, x, y, z, blk.name)
    b = Build(src, site, box, w, said={word: fact[2] for word, fact in facts.items()},
              words={word: fact[3] for word, fact in facts.items()}, captions=captions_of(facts), theme=name,
              themed=themed, title=title, at=got.get('at'), passage=passage)
    b.gatehouse = g
    return b, ground


def _windmill(src, facts, got, line, theme, themed, name, site, title, fail):
    """Build a tower mill (mill.py): its box is the base's square, placed
    as a box is -> (its Build, the site's ground blocks)."""
    from . import mill as MILL
    m = got['windmill']
    for word in got:
        if word not in MILL.MILL_WORDS and not word.startswith('furniture '):
            fail(word, f"a windmill has no {word} so far: it has {', '.join(MILL.MILL_WORDS[4:])}")
    for word in ('sails', 'machinery'):
        if word not in got:
            fail('windmill', f"a windmill has its {word}: add a '{word}:' line")
    box = Box(m.base, m.base, m.base_tall)
    said = got.get('walls', (None,) * 6 + ((), True, None, None, None, None))
    box.walls, box.foot, _ = (t or '' if s is None else s for s, t in zip(said, theme['walls']))
    box.weathered = bool(theme.get('weathered')) if said[3] is None else said[3]
    floor, look = got.get('floor', (None, None, 1, None)), theme.get('floor', (None, None))
    box.floor = floor[0] or look[0] or box.walls
    box.thick = floor[2]
    at = got.get('at')
    if isinstance(at, (str, Against, OnLot)):
        fail('at', "a windmill stands on its own: say where, like 'at: 3 from left, 3 from front'")
    check_box_fits(site, box, lambda _, msg: fail('windmill', msg.replace('the box', 'the windmill')))
    place_house(site, box, None, at)
    check_box_on_site(src, line.get('at', line['windmill']), site, box)
    m.cellar = got.get('cellar')
    if m.cellar:
        c = m.cellar
        if c.whole:
            fail('cellar', "a windmill's cellar is under its base: leave out 'under the whole site'")
        if c.side and c.left:
            fail('cellar', "'along the left wall' runs the stairs down by the left wall: leave out 'climbing to the left'")
        if (c.rail or c.under or c.side or c.left) and not c.stairs:
            fail('cellar', "'railed with', 'closed with', 'along the left wall' and 'climbing to the left' go with "
                           "the stairs down: say 'stairs down' too")
        if c.courses or c.beams or c.low:
            fail('cellar', "a windmill's cellar has its block, its floor, its stairs down, a rail and 'closed with' so far")
    w = World()
    if not title:
        lay_ground(w, site, box, 0)
        if m.cellar:                                    # earth under the grass down to the cellar's floor
            from .site import EARTH
            with site_ground():
                w.fill(0, MILL.cellar_floor(m), 0, site.width - 1, -2, site.depth - 1, EARTH)
        if got.get('yard'):
            build_yard_ground(w, site, got['yard'])
    ground = dict(w.items())
    glass = theme.get('windows') or 'glass_pane'
    glass = glass[0] if isinstance(glass, tuple) else glass
    roof = theme.get('roof') or 'deepslate_tiles'
    roof = roof[0] if isinstance(roof, tuple) else roof
    roof = roof.removesuffix('_stairs') + 's' if roof.endswith('_stairs') else roof   # the theme's roof is its stairs
    door = theme.get('door') or 'dark_oak_door'
    door = door if door.endswith('_door') else door + '_door'
    MILL.build_mill(w, box, m, got['sails'], got['machinery'], box.walls, box.foot or box.walls, box.floor, roof,
                    door, glass)
    things = [(k, got[k]) for k in got if k == 'furniture' or k.startswith('furniture ')]
    MILL.build_works(w, m, got['machinery'], things, fail)
    if box.weathered:
        from .walls import weather
        for (x, y, z), blk in list(w.items()):
            if y >= 0 and blk.name in (box.walls, box.foot):
                weather(w, x, y, z, blk.name)
    b = Build(src, site, box, w, said={word: fact[2] for word, fact in facts.items()},
              words={word: fact[3] for word, fact in facts.items()}, captions=captions_of(facts), theme=name,
              themed=themed, title=title, at=got.get('at'), furniture=things)
    b.mill = m
    return b, ground


def _lava_house(src, facts, got, line, theme, themed, name, site, title, fail):
    """Build a lava house (lava_house.py): its box is the hall's, placed as
    a box is -> (its Build, the site's ground blocks)."""
    from . import lava_house as LV
    h = got['lava house']
    for word in got:
        if word not in LV.LAVA_WORDS and not word.startswith('furniture '):
            fail(word, f"a lava house has no {word} so far: it has {', '.join(LV.LAVA_WORDS[4:])}")
    if 'lava strips' not in got:
        fail('lava house', "a lava house has its lava strips: add a 'lava strips:' line")
    box = Box(h.wide, h.deep, h.rows * h.storeys)
    said = got.get('walls', (None,) * 6 + ((), True, None, None, None, None))
    box.walls, box.foot, _ = (t or '' if s is None else s for s, t in zip(said, theme['walls']))
    box.weathered = bool(theme.get('weathered')) if said[3] is None else said[3]
    floor, look = got.get('floor', (None, None, 1, None)), theme.get('floor', (None, None))
    box.floor = floor[0] or look[0] or box.walls
    at = got.get('at')
    if isinstance(at, (str, Against, OnLot)):
        fail('at', "a lava house stands on its own: say where, like 'at: 2 from left, 2 from front'")
    check_box_fits(site, box, lambda _, msg: fail('lava house', msg.replace('the box', 'the hall')))
    place_house(site, box, None, at)
    check_box_on_site(src, line.get('at', line['lava house']), site, box)
    w = World()
    if not title:
        lay_ground(w, site, box, 0)
        if got.get('yard'):
            build_yard_ground(w, site, got['yard'])
    ground = dict(w.items())
    roof = theme.get('roof') or 'deepslate_tiles'
    roof = roof[0] if isinstance(roof, tuple) else roof
    roof = roof.removesuffix('_stairs') + 's' if roof.endswith('_stairs') else roof
    cells = LV.build_lava_house(w, box, h, got['lava strips'], got.get('smelting hall'), got.get('heat vent'),
                                got.get('dripstone'), box.walls, box.foot or box.walls, box.floor, roof)
    things = [(k, got[k]) for k in got if k == 'furniture' or k.startswith('furniture ')]
    if box.weathered:
        from .walls import weather
        for (x, y, z), blk in list(w.items()):
            if y >= 0 and blk.name in (box.walls, box.foot):
                weather(w, x, y, z, blk.name)
    b = Build(src, site, box, w, said={word: fact[2] for word, fact in facts.items()},
              words={word: fact[3] for word, fact in facts.items()}, captions=captions_of(facts), theme=name,
              themed=themed, title=title, at=got.get('at'), furniture=things)
    b.lava_house = cells
    return b, ground




def _keep(src, facts, got, line, theme, themed, name, site, title, fail):
    """Build a keep (keep.py): its box is the base's square, placed as a box
    is -> (its Build, the site's ground blocks)."""
    from . import keep as KP
    k = got['keep']
    for word in got:
        if word not in KP.KEEP_WORDS:
            fail(word, f"a keep has no {word} so far: it has {', '.join(KP.KEEP_WORDS[4:])}")
    if 'beacon spire' not in got:
        fail('keep', "a keep has its spire: add a 'beacon spire:' line")
    box = Box(k.wide, k.wide, k.tiers * k.tier_rows)
    said = got.get('walls', (None,) * 6 + ((), True, None, None, None, None))
    box.walls, box.foot, _ = (t or '' if s is None else s for s, t in zip(said, theme['walls']))
    box.weathered = bool(theme.get('weathered')) if said[3] is None else said[3]
    at = got.get('at')
    if isinstance(at, (str, Against, OnLot)):
        fail('at', "a keep stands on its own: say where, like 'at: 4 from left, 4 from front'")
    check_box_fits(site, box, lambda _, msg: fail('keep', msg.replace('the box', 'the keep')))
    place_house(site, box, None, at)
    check_box_on_site(src, line.get('at', line['keep']), site, box)
    w = World()
    if not title:
        lay_ground(w, site, box, 0)
    ground = dict(w.items())
    glass = theme.get('windows') or 'glass_pane'
    glass = glass[0] if isinstance(glass, tuple) else glass
    roof = theme.get('roof') or 'deepslate_tiles'
    roof = roof[0] if isinstance(roof, tuple) else roof
    roof = roof.removesuffix('_stairs') + 's' if roof.endswith('_stairs') else roof
    door = theme.get('door') or 'dark_oak_door'
    door = door if door.endswith('_door') else door + '_door'
    cells = KP.build_keep(w, box, k, got.get('keep gate'), got['beacon spire'], box.walls, box.foot or box.walls,
                          roof, door, glass)
    if k.stairs and not cells['stairs']:
        fail('keep', "the newel stairs find no way up from floor to floor in that corner: try another corner")
    if box.weathered:
        from .walls import weather
        for (x, y, z), blk in list(w.items()):
            if y >= 0 and blk.name in (box.walls, box.foot):
                weather(w, x, y, z, blk.name)
    b = Build(src, site, box, w, said={word: fact[2] for word, fact in facts.items()},
              words={word: fact[3] for word, fact in facts.items()}, captions=captions_of(facts), theme=name,
              themed=themed, title=title, at=at, furniture=[])
    b.keep = cells
    return b, ground

def _pen_yard(src, facts, got, line, theme, themed, name, site, title, fail):
    """Lay animal pens behind a gated fence (animal_pens.py); its box is the
    yard's square inside the fence -> (its Build, the site's ground blocks)."""
    from . import animal_pens as AP
    for word in got:
        if word not in AP.WORDS and not word.startswith('animal pen '):
            fail(word, f"animal pens has no {word} so far: it has {', '.join(AP.WORDS[1:])}")
    yard = got['animal pens']
    pens = [got[kk] for kk in got if kk == 'animal pen' or kk.startswith('animal pen ')]
    ux0, ux1, uz0, uz1 = yard.inside
    if ux1 >= site.width or uz1 >= site.depth:
        fail('animal pens', f'its square runs off the site ({site.width} x {site.depth})')
    box = Box(ux1 - ux0 + 1, uz1 - uz0 + 1, 1)
    box.x0, box.z0 = ux0, uz0
    w = World()
    try:
        info = AP.build(w, yard, pens, got.get('service spot'), site.width, site.depth)
    except (ZeroDivisionError, IndexError, KeyError):
        fail('animal pens', 'a pen has no free floor left for its animals')
    b = Build(src, site, box, w, said={word: fact[2] for word, fact in facts.items()},
              words={word: fact[3] for word, fact in facts.items()}, captions=captions_of(facts), theme=name,
              themed=themed, title=title)
    b.pen_yard = info
    return b, {}


def _vault_workshop(src, facts, got, line, theme, themed, name, site, title, fail):
    """Build a workshop over a golem vault (vault_workshop.py): its box is the
    workshop's, placed as a box is -> (its Build, the site's ground blocks)."""
    from . import vault_workshop as VW
    from .enchanting_tower import furnish
    k = got['vault workshop']
    for word in got:
        if word not in VW.WORDS and not word.startswith(('furniture ', 'copper chest ')):
            fail(word, f"a vault workshop has no {word} so far: it has {', '.join(VW.WORDS[4:])}")
    column = got.get('copper column')
    for word in ('furnace bank', 'golem vault') + (() if column else ('copper chest',)):
        if word not in got:
            fail('vault workshop', f"a vault workshop has its {word}: add a '{word}:' line")
    coppers = [got[kk] for kk in got if kk == 'copper chest' or kk.startswith('copper chest ')]
    if column and coppers:
        fail('copper column', "a vault has its copper column or its copper chests, not both")
    if column:
        hx, hz = got['furnace bank'].handover
        first = column.line[0] if column.line else None
        if first is None or (first[0], first[2]) != (hx - 1, hz) or first[1] != -1:
            fail('copper column', f"its line starts at the cell the furnace bank hands over to, {hx - 1} -1 {hz}")
    elif len(coppers) != len(got['golem vault'].runs):
        fail('copper chest', f"a copper chest for each chest run: {len(got['golem vault'].runs)}")
    box = Box(k.wide, k.deep, k.tall)
    said = got.get('walls', (None,) * 6 + ((), True, None, None, None, None))
    box.walls, box.foot, _ = (t_ or '' if s_ is None else s_ for s_, t_ in zip(said, theme['walls']))
    box.weathered = bool(theme.get('weathered')) if said[3] is None else said[3]
    at = got.get('at')
    if isinstance(at, (str, Against, OnLot)):
        fail('at', "a vault workshop stands on its own: say where, like 'at: 2 from left, 2 from front'")
    check_box_fits(site, box, lambda _, msg: fail('vault workshop', msg.replace('the box', 'the workshop')))
    place_house(site, box, None, at)
    check_box_on_site(src, line.get('at', line['vault workshop']), site, box)
    w = World()
    ground = {}
    glass = theme.get('windows') or 'glass_pane'
    glass = glass[0] if isinstance(glass, tuple) else glass
    roof = theme.get('roof') or 'deepslate_tiles'
    roof = roof[0] if isinstance(roof, tuple) else roof
    roof = roof.removesuffix('_stairs') + 's' if roof.endswith('_stairs') else roof
    door = theme.get('door') or 'dark_oak_door'
    door = door if door.endswith('_door') else door + '_door'
    v = got['golem vault']
    roles = dict(wall=box.walls, base=box.foot or box.walls, lane='gravel', glass=glass, door=door,
                 roof=roof, roof_stairs=roof.removesuffix('s') + '_stairs' if roof.endswith('_tiles') else roof + '_stairs',
                 torch='torch', lantern='lantern', trim_stairs=box.walls.removesuffix('s') + '_stairs',
                 vault_wall=v.walls, vault_wall_base=v.base, vault_slab=v.slab, vault_floor=v.floor,
                 vault_floor_line=v.line, vault_frame=v.frame, vault_trim=v.trim, vault_stairs=v.stairs,
                 vault_button=v.button)
    try:
        cells = VW.build(w, box, k, got['furnace bank'], v, coppers, roles, site.width, site.depth, column)
    except ValueError as e:
        if column is None or 'copper column' not in str(e):
            raise
        fail('copper column', str(e))
    things = [(kk, got[kk]) for kk in got if kk == 'furniture' or kk.startswith('furniture ')]
    furnish(w, things, [0], (box.x0 + 1, box.z0 + 1), fail)
    if box.weathered:
        from .walls import weather
        for (x, y, z), blk in list(w.items()):
            if blk.name in (box.walls, box.foot):
                weather(w, x, y, z, blk.name)
    b = Build(src, site, box, w, said={word: fact[2] for word, fact in facts.items()},
              words={word: fact[3] for word, fact in facts.items()}, captions=captions_of(facts), theme=name,
              themed=themed, title=title, at=at, furniture=things)
    b.vault_workshop = cells
    return b, ground


def _gothic_tower(src, facts, got, line, theme, themed, name, site, title, fail):
    """Build a gothic tower, or twin towers and their curtain wall
    (gothic_tower.py): its box is the (left) tower's shaft, placed as a box
    is, on its own grass plot -> (its Build, the site's ground blocks)."""
    from . import gothic_tower as GT
    twin = 'twin towers' in got
    allowed = GT.CASTLE_WORDS if twin else GT.TOWER_WORDS
    for word in got:
        if word not in allowed:
            fail(word, f"{'twin towers have' if twin else 'a gothic tower has'} no {word} so far: "
                       f"{'they have' if twin else 'it has'} {', '.join(allowed[3:])}")
    if twin and 'curtain wall' not in got:
        fail('twin towers', "twin towers have their curtain wall: add a 'curtain wall:' line")
    depends = []
    if twin:
        path = GT.tower_file(getattr(site, 'folder', None), got['twin towers'])
        if not os.path.isfile(path):
            fail('twin towers', f"there is no tower file {got['twin towers'].towers} beside this one")
        tower = compile_file(path).gothic_tower
        depends.append(path)
    else:
        tower = got['gothic tower']
    box = Box(tower.wide, tower.deep, tower.eave_y + 1)
    if twin:
        box = Box(2 * tower.wide + got['twin towers'].apart, tower.deep, tower.eave_y + 1)
    said = got.get('walls', (None,) * 6 + ((), True, None, None, None, None))
    box.walls, box.foot, _ = (t_ or '' if s_ is None else s_ for s_, t_ in zip(said, theme['walls']))
    at = got.get('at')
    if isinstance(at, (str, Against, OnLot)) or at is None:
        fail('at' if 'at' in got else ('twin towers' if twin else 'gothic tower'),
             "a gothic tower stands on its own: say where its corner is, like 'at: 4 from left, 4 from front'")
    check_box_fits(site, box, lambda _, msg: fail('at', msg.replace('the box', 'the tower')))
    place_house(site, box, None, at)
    check_box_on_site(src, line.get('at'), site, box)
    w = World()
    roof = theme.get('roof') or 'deepslate_bricks'
    roof = roof[0] if isinstance(roof, tuple) else roof
    roof = roof.removesuffix('_stairs') + 's' if roof.endswith('_stairs') else roof
    trim = theme.get('trim') or 'stone_bricks'
    stairs = theme.get('stairs') or 'stone_brick_stairs'
    floor = theme.get('floor') or ('spruce_planks',)
    floor = floor[0] if isinstance(floor, tuple) else floor
    c = got.get('curtain wall')
    P = GT.roles(box.walls, box.foot or box.walls, trim, stairs, roof, floor, tower, c)
    if twin:
        info = GT.build_castle(w, tower, got['twin towers'], c, box.x0, box.z0, P, got.get('low weathering'),
                               got.get('growth'))
    else:
        info = GT.build_single(w, tower, box.x0, box.z0, P, got.get('low weathering'), got.get('growth'))
    b = Build(src, site, box, w, said={word: fact[2] for word, fact in facts.items()},
              words={word: fact[3] for word, fact in facts.items()}, captions=captions_of(facts), theme=name,
              themed=themed, title=title, at=at)
    b.gothic_tower, b.gothic_info, b.depends = tower, info, depends
    return b, {}


def _cliff_dock(src, facts, got, line, theme, themed, name, site, title, fail):
    """Build a dock at a cliff's foot, its stair, boathouse and hoist
    (cliff_dock.py): its box is the boathouse's, on the clifftop -> (its
    Build, no ground of the site's)."""
    from . import cliff_dock as CD
    t = got['cliff dock']
    for word in got:
        if re.sub(r' \d+$', '', word) not in CD.WORDS:
            fail(word, f"a cliff dock has no {word} so far: it has {', '.join(CD.WORDS[3:])}")
    if title:
        fail('cliff dock', 'a cliff dock is the site\'s one building so far')
    if 'at' in got:
        fail('at', "a cliff dock stands where its boathouse's 'at' puts it: leave out 'at:'")
    for word in ('cliff stair', 'boathouse'):
        if word not in got:
            fail('cliff dock', f"a cliff dock needs its '{word}:' line")
    s, h = got['cliff stair'], got['boathouse']
    k = got.get('dock walk') or CD.Walk()
    sl = got.get('dock slips') or CD.Slips()
    ho = got.get('hoist') or CD.Hoist()
    lt = got.get('lettering')
    trees = [v for word, v in got.items() if re.sub(r' \d+$', '', word) == 'trees']
    said = got.get('walls', (None,) * 6 + ((), True, None, None, None, None))
    wall_block = said[0] or theme['walls'][0] or 'stone_bricks'
    weathered = bool(theme.get('weathered')) if said[3] is None else said[3]
    if t.long != site.width or t.reach + t.deep != site.depth:
        fail('cliff dock', f'the cliff and its water are {t.long} x {t.reach + t.deep}: '
                           f'make the site that, like \'site: {t.long}x{t.reach + t.deep} blocks\'')
    stem = wall_block.removesuffix('s')
    planks = (theme.get('floor') or ('', 'spruce_planks'))[1] or 'spruce_planks'
    roof = theme.get('roof') or 'deepslate_tile_stairs'
    roles = dict(wall=wall_block, floor=wall_block, foot=theme['walls'][1] or 'cobblestone',
                 stairs=stem + '_stairs', rail=stem + '_wall', feature='chiseled_' + wall_block,
                 accent=theme.get('trim') or 'polished_diorite', paving=(theme.get('floor') or ('smooth_stone',))[0],
                 door=theme.get('door') or 'dark_oak_door', glass=theme.get('windows') or 'glass_pane',
                 roof=roof.removesuffix('_stairs') + 's', roof_stairs=roof, planks=planks,
                 timber=planks.removesuffix('_planks') + '_log', plank_stairs=theme.get('stairs') or 'spruce_stairs')
    inner = World()
    try:
        cells = CD.build(inner, t, s, k, sl, h, ho, trees, lt, roles)
    except ValueError as e:
        fail('cliff dock', str(e))
    top = cells['top']
    w = World()
    for (x, y, z), blk in inner.items():               # the dock's frame -> the site's: y 0 the clifftop
        w.put_block(x + h.x, y - top, z + t.reach, blk)
    if weathered:
        from .walls import weather
        for (x, y, z), blk in list(w.items()):
            if blk.name == wall_block:
                weather(w, x, y, z, wall_block)
    box = Box(h.wide, h.deep, h.stone + h.timber)
    box.walls, box.weathered = wall_block, weathered
    box.x0, box.z0 = h.x, h.z
    b = Build(src, site, box, w, said={word: fact[2] for word, fact in facts.items()},
              words={word: fact[3] for word, fact in facts.items()}, captions=captions_of(facts), theme=name,
              themed=themed, title=title, at=None)
    cells['frame'] = (h.x, -top, t.reach)
    b.cliff_dock = cells
    for tr in trees:                                    # for the trees' labels, as a yard's
        tr.cells = [(tr.x, tr.z)]
        tr.top = max(y for (x, y, z), blk in w.items() if (x, z) == (tr.x, tr.z) and blk.name.endswith('_log'))
    b.yard_things = trees
    return b, {}


def _arch_bridge(src, facts, got, line, theme, themed, name, site, title, fail):
    """Build a stone arch bridge and its river (arch_bridge.py): its box is
    the deck's, from end to end -> (its Build, no ground of the site's)."""
    from . import arch_bridge as AB
    t = got['arch bridge']
    for word in got:
        if word not in AB.WORDS:
            fail(word, f"an arch bridge has no {word} so far: it has {', '.join(AB.WORDS[3:])}")
    if title:
        fail('arch bridge', 'an arch bridge is the site\'s one building so far')
    if 'at' in got:
        fail('at', "an arch bridge stands where its banks put it: leave out 'at:'")
    a = got.get('drawn arches') or AB.Arches()
    c = got.get('cutwaters') or AB.Cutwaters()
    bt = got.get('wall buttresses') or AB.Buttresses()
    p = got.get('bridge posts') or AB.Posts()
    k = got.get('river banks') or AB.Banks()
    said = got.get('walls', (None,) * 6 + ((), True, None, None, None, None))
    wall_block = said[0] or (theme['walls'][0] if theme.get('walls') else 'stone_bricks')
    weathered = bool(theme.get('weathered')) if said[3] is None else said[3]
    if t.long + 2 * k.land != site.width or t.wide + 2 * k.reach != site.depth:
        fail('arch bridge', f'the bridge and its banks are {t.long + 2 * k.land} x {t.wide + 2 * k.reach}: '
                            f'make the site that, like \'site: {t.long + 2 * k.land}x{t.wide + 2 * k.reach} blocks\'')
    box = Box(t.long, t.wide, t.walk + 4)
    box.walls, box.weathered = wall_block, weathered
    box.x0, box.z0 = k.land, k.reach
    w = World()
    roles = dict(wall=wall_block, slab=wall_block.removesuffix('s') + '_slab',
                 stairs=wall_block.removesuffix('s') + '_stairs')
    try:
        cells = AB.build(w, k.land + t.abut, k.reach, t, a, c, bt, p, k, roles)
    except ValueError as e:
        fail('arch bridge', str(e))
    if weathered:
        from .walls import weather
        for (x, y, z) in cells['walls']:
            weather(w, x, y, z, wall_block)
    b = Build(src, site, box, w, said={word: fact[2] for word, fact in facts.items()},
              words={word: fact[3] for word, fact in facts.items()}, captions=captions_of(facts), theme=name,
              themed=themed, title=title, at=None)
    b.arch_bridge = cells
    return b, {}


def _path_network(src, facts, got, line, theme, themed, name, site, title, fail):
    """Build a path network over its ground (path_network.py): its box is
    the site's -> (its Build, no ground of the site's)."""
    from . import path_network as PN
    t = got['path network']
    for word in got:
        if re.sub(r' \d+$', '', word) not in PN.WORDS:
            fail(word, f"a path network has no {word} so far: it has {', '.join(PN.WORDS[3:])}")
    if title:
        fail('path network', 'a path network is the site\'s one building so far')
    if 'at' in got:
        fail('at', "a path network fills its site: leave out 'at:'")
    every = lambda word: [v for k, v in got.items() if re.sub(r' \d+$', '', k) == word]   # noqa: E731
    routes = every('route')
    if not routes:
        fail('path network', "a path network needs a 'route:' line, like 'route: through 2 24 then 2 4'")
    mix = got.get('walk mix')
    if t.stage == 'finished' and not mix:
        fail('path network', "a finished path network needs its 'walk mix:' line")
    w = World()
    try:
        cells = PN.build(w, site, t, mix, got.get('path posts'), routes, every('junction'), got.get('landing'),
                         every('mound'), got.get('river'), got.get('gate stub'), got.get('path bridge'), _FOLDER[0])
    except (ValueError, OSError) as e:
        fail('path network', str(e))
    box = Box(site.width, site.depth, 1)
    box.walls = t.edges
    b = Build(src, site, box, w, said={word: fact[2] for word, fact in facts.items()},
              words={word: fact[3] for word, fact in facts.items()}, captions=captions_of(facts), theme=name,
              themed=themed, title=title, at=None)
    b.path_network = cells
    return b, {}


def _vault_house(src, facts, got, line, theme, themed, name, site, title, fail):
    """Build a stone house over standard chunk vaults (vault_house.py,
    chunk_vault.py): its box is the house's, its vaults and their ground
    the site's -> (its Build, no ground of the site's)."""
    from . import vault_house as VH
    h = got['vault house']
    for word in got:
        if re.sub(r' \d+$', '', word) not in VH.WORDS:
            fail(word, f"a vault house has no {word} so far: it has {', '.join(VH.WORDS[3:])}")
    if title:
        fail('vault house', 'a vault house is the site\'s one building so far')
    if 'at' in got:
        fail('at', "a vault house stands where its 'vault house:' line puts its corner: leave out 'at:'")
    every = lambda word: [k for k in got if re.sub(r' \d+$', '', k) == word]   # noqa: E731
    if not every('chunk vault'):
        fail('vault house', "a vault house stands over its vaults: add a 'chunk vault:' line")
    order = [('stacks' if k.startswith('storage stacks') else 'things', got[k]) for k in got
             if re.sub(r' \d+$', '', k) in ('storage stacks', 'house things')]
    inner = None
    try:
        inner, cells = VH.build(h, [got[k] for k in every('chunk vault')], got.get('vault ground'),
                                got.get('house doors'), got.get('house windows'), got.get('gable windows'), order,
                                [got[k] for k in every('deposit feed')])
    except ValueError as e:
        fail('vault house', str(e))
    cx, cz = h.corner
    w = World()
    for (x, y, z), blk in inner.items():               # the house's frame -> the site's
        w.put_block(x + cx, y, z + cz, blk)
    box = Box(h.wide, h.deep, h.tall)
    box.x0, box.z0 = cx, cz
    box.walls = h.walls
    b = Build(src, site, box, w, said={word: fact[2] for word, fact in facts.items()},
              words={word: fact[3] for word, fact in facts.items()}, captions=captions_of(facts), theme=name,
              themed=themed, title=title, at=None)
    cells['corner'], cells['level'] = h.corner, h.level
    b.vault_house = cells
    return b, {}


def _vault_plot(src, facts, got, line, theme, themed, name, site, title, fail):
    """Build standard chunk vaults with no house over them (vault_house.py,
    chunk_vault.py): the standard's own drawings, a building stamped over
    one -> (its Build, its box the site's, no ground of the site's)."""
    from . import vault_house as VH
    for word in got:
        if re.sub(r' \d+$', '', word) not in VH.PLOT_WORDS:
            fail(word, f"a vault plot has no {word} so far: it has {', '.join(VH.PLOT_WORDS[3:])}")
    if title:
        fail('vault plot', 'a vault plot is the site\'s one building so far')
    every = lambda word: [k for k in got if re.sub(r' \d+$', '', k) == word]   # noqa: E731
    if not every('chunk vault'):
        fail('vault plot', "a vault plot holds standard vaults: add a 'chunk vault:' line")
    try:
        w, cells = VH.build_plot(got['vault plot'], [got[k] for k in every('chunk vault')], got.get('vault ground'),
                                 [got[k] for k in every('stamp')], [got[k] for k in every('house things')],
                                 _FOLDER[0])
    except ValueError as e:
        fail('vault plot', str(e))
    box = Box(site.width, site.depth, 1)
    box.x0, box.z0 = 0, 0
    b = Build(src, site, box, w, said={word: fact[2] for word, fact in facts.items()},
              words={word: fact[3] for word, fact in facts.items()}, captions=captions_of(facts), theme=name,
              themed=themed, title=title, at=None)
    b.vault_plot = cells
    return b, {}


def _ship(src, facts, got, line, theme, themed, name, site, title, fail):
    """Build a block ship and its berth (ship.py): its box is the site's
    -> (its Build, no ground of the site's)."""
    from . import ship as SH
    t = got['ship']
    for word in got:
        if re.sub(r' \d+$', '', word) not in SH.WORDS:
            fail(word, f"a ship has no {word} so far: it has {', '.join(SH.WORDS[3:])}")
    if title:
        fail('ship', 'a ship is the site\'s one building so far')
    if 'at' in got:
        fail('at', "a ship lies where its 'ship:' line puts its stern: leave out 'at:'")
    every = lambda word: [k for k in got if re.sub(r' \d+$', '', k) == word]   # noqa: E731
    things = [(facts[k][4] if len(facts[k]) > 4 else '', got[k]) for k in every('ship things')]
    inner = World()
    try:
        cells = SH.build(inner, t, [got[k] for k in every('ship castle')], got.get('ship doors'), got.get('hold ports'),
                         got.get('bowsprit'), got.get('stern lanterns'), got.get('rudder'), got.get('gangway'),
                         got.get('mast'), got.get('pattern sail'), got.get('pennant'),
                         [e for _, entries in things for e in entries], got.get('berth'), _FOLDER[0])
    except (ValueError, OSError) as e:
        fail('ship', str(e))
    cx, cy, cz = t.corner
    w = World()
    for (x, y, z), blk in inner.items():               # in game -> the site's frame
        w.put_block(x - cx, y - cy, z - cz, blk)
    box = Box(site.width, site.depth, 1)
    box.walls = t.hull
    b = Build(src, site, box, w, said={word: fact[2] for word, fact in facts.items()},
              words={word: fact[3] for word, fact in facts.items()}, captions=captions_of(facts), theme=name,
              themed=themed, title=title, at=None)
    cells['corner'] = t.corner
    b.ship = cells
    if things:                                          # what to bring for its things: a list beside its 3D files
        b.materials = [(lb or f'Things {i + 1}', e) for i, (lb, e) in enumerate(things)]
    return b, {}


def _tower_house(src, facts, got, line, theme, themed, name, site, title, fail):
    """Build a tower house (tower_house.py), its turrets, chimney stack,
    switchback stair and rooms: its box is the tower's, placed as a box is
    -> (its Build, the site's ground blocks)."""
    from . import tower_house as TH
    from .enchanting_tower import furnish
    from ..palette import STAIRS_FOR
    t = got['tower house']
    for word in got:
        if word not in TH.WORDS and not word.startswith('furniture '):
            fail(word, f"a tower house has no {word} so far: it has {', '.join(TH.WORDS[5:])}")
    box = Box(t.wide, t.deep, t.rows * t.storeys)
    said = got.get('walls', (None,) * 6 + ((), True, None, None, None, None))
    box.walls, box.foot, _ = (t_ or '' if s_ is None else s_ for s_, t_ in zip(said, theme['walls']))
    box.weathered = bool(theme.get('weathered')) if said[3] is None else said[3]
    at = got.get('at')
    if isinstance(at, (str, Against, OnLot)):
        fail('at', "a tower house stands on its own: say where, like 'at: 4 from left, 3 from front'")
    check_box_fits(site, box, lambda _, msg: fail('tower house', msg.replace('the box', 'the tower')))
    place_house(site, box, None, at)
    check_box_on_site(src, line.get('at', line['tower house']), site, box)
    w = World()
    if not title:
        lay_ground(w, site, box, 0)
    ground = dict(w.items())
    glass = theme.get('windows') or 'glass_pane'
    glass = glass[0] if isinstance(glass, tuple) else glass
    roof = theme.get('roof') or 'deepslate_tiles'
    roof = roof[0] if isinstance(roof, tuple) else roof
    roof = roof.removesuffix('_stairs') + 's' if roof.endswith('_stairs') else roof
    door = theme.get('door') or 'dark_oak_door'
    door = door if door.endswith('_door') else door + '_door'
    tu, st, sw = got.get('corner turrets'), got.get('chimney stack'), got.get('switchback stair')
    roles = dict(wall=box.walls, base=box.foot or box.walls, floor=t.floor, quoins=t.quoins, crown=t.crown,
                 corbel=t.corbels, lintel=t.lintel, glass=glass, door=door, torch='torch', roof=roof,
                 roof_stairs=STAIRS_FOR[roof], finial=tu.finial if tu else 'oak_fence',
                 cap=st.cap if st else 'stone_brick_slab',
                 tread=sw.tread if sw else '', landing=sw.landing if sw else '', rail=sw.rail if sw else '',
                 rail_up=sw.rail_up if sw else '')
    cells = TH.build(w, box, t, tu, st, sw, roles)
    things = [(k, got[k]) for k in got if k == 'furniture' or k.startswith('furniture ')]
    furnish(w, things, cells['floors'], cells['rooms'], fail)
    if box.weathered:
        from .walls import weather
        for (x, y, z), blk in list(w.items()):
            if y >= 0 and blk.name in (box.walls, box.foot):
                weather(w, x, y, z, blk.name)
    b = Build(src, site, box, w, said={word: fact[2] for word, fact in facts.items()},
              words={word: fact[3] for word, fact in facts.items()}, captions=captions_of(facts), theme=name,
              themed=themed, title=title, at=at, furniture=things)
    b.tower_house = cells
    return b, ground


def _hut(src, facts, got, line, theme, themed, name, site, title, fail):
    """Build a timber hut (hut.py), its log yard and yard things, over a
    storage cellar (storage_cellar.py): its box is the hut's, placed as a
    box is -> (its Build, the site's ground blocks)."""
    from . import hut as HT
    from . import storage_cellar as SC
    from .enchanting_tower import furnish
    k = got['hut']
    for word in got:
        if word not in HT.WORDS and not word.startswith(('furniture ', 'copper chest ', 'chest run ')) \
                and _one(word) not in YARD_WORDS:
            fail(word, f"a hut has no {word} so far: it has {', '.join(HT.WORDS[5:])}")
    coppers = [got[kk] for kk in got if kk == 'copper chest' or kk.startswith('copper chest ')]
    runs = [got[kk] for kk in got if kk == 'chest run' or kk.startswith('chest run ')]
    column = got.get('copper column')
    if (runs or coppers or column) and 'storage cellar' not in got:
        fail('chest run' if runs else 'copper column' if column else 'copper chest',
             "chest runs and copper chests are a storage cellar's: add a 'storage cellar:' line")
    if column and coppers:
        fail('copper column', "a cellar has its copper column or its copper chests, not both")
    for r in runs:
        if not column and not 1 <= r.copper <= len(coppers):
            fail('chest run', f'a chest run is sorted by one of the {len(coppers)} copper chests')
    box = Box(k.wide, k.deep, k.tall + 1)
    said = got.get('walls', (None,) * 6 + ((), True, None, None, None, None))
    box.walls, box.foot, _ = (t_ or '' if s_ is None else s_ for s_, t_ in zip(said, theme['walls']))
    box.weathered = bool(theme.get('weathered')) if said[3] is None else said[3]
    at = got.get('at')
    if isinstance(at, (str, Against, OnLot)):
        fail('at', "a hut stands on its own: say where, like 'at: 5 from left, 5 from front'")
    check_box_fits(site, box, lambda _, msg: fail('hut', msg.replace('the box', 'the hut')))
    place_house(site, box, None, at)
    check_box_on_site(src, line.get('at', line['hut']), site, box)
    w = World()
    yard = got.get('yard')
    lay_ground(w, site, box, 0)
    if yard:
        build_yard_ground(w, site, yard)
    glass = theme.get('windows') or 'glass_pane'
    glass = glass[0] if isinstance(glass, tuple) else glass
    door = theme.get('door') or 'dark_oak_door'
    door = door if door.endswith('_door') else door + '_door'
    roles = dict(wall=box.walls, base=box.foot or box.walls, floor=k.floor, roof=k.roof,
                 roof_stairs=k.roof.removesuffix('_planks') + '_stairs', beam=k.beam, lintel=k.lintel,
                 glass=glass, door=door, torch='torch', lantern='lantern',
                 ground=yard.ground if yard else 'grass_block')
    cellar = None
    if 'storage cellar' in got:                         # dug first: the hut's floor is its ceiling
        cellar = SC.build(w, got['storage cellar'], runs, coppers, site.width, site.depth, column=column)
    try:
        cells = HT.build(w, box, k, roles, site.width, site.depth, yard.lane if yard else 0, got.get('log yard'),
                         got.get('log stacks'), got.get('hand cart'), got.get('sawbuck'), cellar)
    except ValueError as e:
        if column is None or 'copper column' not in str(e):
            raise
        fail('copper column', str(e))
    things = [(kk, got[kk]) for kk in got if kk == 'furniture' or kk.startswith('furniture ')]
    furnish(w, things, [0], (box.x0 + 1, box.z0 + 1), fail)
    if box.weathered:
        from .walls import weather
        for (x, y, z), blk in list(w.items()):
            if y >= 0 and blk.name in (box.walls, box.foot):
                weather(w, x, y, z, blk.name)
    b = Build(src, site, box, w, said={word: fact[2] for word, fact in facts.items()},
              words={word: fact[3] for word, fact in facts.items()}, captions=captions_of(facts), theme=name,
              themed=themed, title=title, at=at, furniture=things)
    b.hut = cells
    return b, {}


def _enchanting_tower(src, facts, got, line, theme, themed, name, site, title, fail):
    """Build an enchanting tower (enchanting_tower.py): its box is the
    octagon's square, placed as a box is -> (its Build, the site's ground
    blocks)."""
    from . import enchanting_tower as ET
    t = got['enchanting tower']
    for word in got:
        if word not in ET.TOWER_WORDS and not word.startswith('furniture '):
            fail(word, f"an enchanting tower has no {word} so far: it has {', '.join(ET.TOWER_WORDS[4:])}")
    for word in ('bell spire', 'enchanting room'):
        if word not in got:
            fail('enchanting tower', f"an enchanting tower has its {word}: add a '{word}:' line")
    box = Box(t.wide, t.wide, t.rows * t.storeys)
    said = got.get('walls', (None,) * 6 + ((), True, None, None, None, None))
    box.walls, box.foot, _ = (t_ or '' if s_ is None else s_ for s_, t_ in zip(said, theme['walls']))
    box.weathered = bool(theme.get('weathered')) if said[3] is None else said[3]
    at = got.get('at')
    if isinstance(at, (str, Against, OnLot)):
        fail('at', "an enchanting tower stands on its own: say where, like 'at: 2 from left, 3 from front'")
    check_box_fits(site, box, lambda _, msg: fail('enchanting tower', msg.replace('the box', 'the tower')))
    place_house(site, box, None, at)
    check_box_on_site(src, line.get('at', line['enchanting tower']), site, box)
    w = World()
    if not title:
        lay_ground(w, site, box, 0)
        if got.get('yard'):
            build_yard_ground(w, site, got['yard'])
    ground = dict(w.items())
    glass = theme.get('windows') or 'glass_pane'
    glass = glass[0] if isinstance(glass, tuple) else glass
    roof = theme.get('roof') or 'deepslate_tiles'
    roof = roof[0] if isinstance(roof, tuple) else roof
    roof = roof.removesuffix('_stairs') + 's' if roof.endswith('_stairs') else roof
    door = theme.get('door') or 'dark_oak_door'
    door = door if door.endswith('_door') else door + '_door'
    things = [(k, got[k]) for k in got if k == 'furniture' or k.startswith('furniture ')]
    cells = ET.build_tower(w, box, t, got['bell spire'], got['enchanting room'], got.get('winding stair'), box.walls,
                           box.foot or box.walls, roof, door, glass,
                           lambda walk, origin: ET.furnish(w, things, walk, origin, fail), fail)
    if box.weathered:
        from .walls import weather
        for (x, y, z), blk in list(w.items()):
            if y >= 0 and blk.name in (box.walls, box.foot):
                weather(w, x, y, z, blk.name)
    b = Build(src, site, box, w, said={word: fact[2] for word, fact in facts.items()},
              words={word: fact[3] for word, fact in facts.items()}, captions=captions_of(facts), theme=name,
              themed=themed, title=title, at=at, furniture=things)
    b.enchanting_tower = cells
    b.wall_cells = cells['edge']
    return b, ground

def _lighthouse(src, facts, got, line, theme, themed, name, site, title, fail):
    """Build a round lighthouse (lighthouse.py): its box is the base's
    square, placed as a box is -> (its Build, the site's ground blocks)."""
    from . import lighthouse as LH
    t = got['lighthouse']
    for word in got:
        if word not in LH.LIGHTHOUSE_WORDS and not word.startswith('furniture '):
            fail(word, f"a lighthouse has no {word} so far: it has {', '.join(LH.LIGHTHOUSE_WORDS[4:])}")
    if "keeper's cottage" not in got:
        fail('lighthouse', "a lighthouse has its keeper's cottage: add a \"keeper's cottage:\" line")
    box = Box(len(t.base), len(t.base), t.rise * t.storeys)
    said = got.get('walls', (None,) * 6 + ((), True, None, None, None, None))
    box.walls, box.foot, _ = (t_ or '' if s_ is None else s_ for s_, t_ in zip(said, theme['walls']))
    box.weathered = bool(theme.get('weathered')) if said[3] is None else said[3]
    at = got.get('at')
    if isinstance(at, (str, Against, OnLot)):
        fail('at', "a lighthouse stands on its own: say where, like 'at: 12 from left, 10 from front'")
    check_box_fits(site, box, lambda _, msg: fail('lighthouse', msg.replace('the box', 'the lighthouse')))
    place_house(site, box, None, at)
    check_box_on_site(src, line.get('at', line['lighthouse']), site, box)
    w = World()
    if not title:
        lay_ground(w, site, box, 0)
    ground = dict(w.items())
    glass = theme.get('windows') or 'glass_pane'
    glass = glass[0] if isinstance(glass, tuple) else glass
    roof = theme.get('roof') or 'deepslate_tiles'
    roof = roof[0] if isinstance(roof, tuple) else roof
    roof = roof.removesuffix('_stairs') + 's' if roof.endswith('_stairs') else roof
    door = theme.get('door') or 'dark_oak_door'
    door = door if door.endswith('_door') else door + '_door'
    k = got["keeper's cottage"]
    LH.build_lighthouse(w, box, t, k, box.walls, box.foot or box.walls, roof, door, glass)
    things = [(key, got[key]) for key in got if key == 'furniture' or key.startswith('furniture ')]
    LH.furnish(w, t, things, fail)
    LH.lay_path(w, t, k, site.headland.deep if site.headland else site.depth)
    if box.weathered:
        from .walls import weather
        for (x, y, z), blk in list(w.items()):
            if y >= 0 and blk.name in (box.walls, box.foot):
                weather(w, x, y, z, blk.name)
    b = Build(src, site, box, w, said={word: fact[2] for word, fact in facts.items()},
              words={word: fact[3] for word, fact in facts.items()}, captions=captions_of(facts), theme=name,
              themed=themed, title=title, at=at, furniture=things)
    b.lighthouse = t.cells
    return b, ground


def _portal_hall(src, facts, got, line, theme, themed, name, site, title, fail):
    """Build a portal hall (portal_hall.py): its box is the hall's, placed
    as a box is -> (its Build, the site's ground blocks)."""
    from . import portal_hall as PH
    h = got['portal hall']
    for word in got:
        if word not in PH.PORTAL_WORDS and not word.startswith('furniture '):
            fail(word, f"a portal hall has no {word} so far: it has {', '.join(PH.PORTAL_WORDS[4:])}")
    for word in ('portal bay', 'portal', 'storage vault', 'apron'):
        if word not in got:
            fail('portal hall', f"a portal hall has its {word}: add a '{word}:' line")
    box = Box(h.wide, h.deep, h.tall)
    said = got.get('walls', (None,) * 6 + ((), True, None, None, None, None))
    box.walls, box.foot, _ = (t or '' if s is None else s for s, t in zip(said, theme['walls']))
    box.weathered = bool(theme.get('weathered')) if said[3] is None else said[3]
    floor, look = got.get('floor', (None, None, 1, None)), theme.get('floor', (None, None))
    box.floor = floor[0] or look[0] or box.walls
    at = got.get('at')
    if isinstance(at, (str, Against, OnLot)):
        fail('at', "a portal hall stands on its own: say where, like 'at: 3 from left, 3 from front'")
    check_box_fits(site, box, lambda _, msg: fail('portal hall', msg.replace('the box', 'the hall')))
    place_house(site, box, None, at)
    check_box_on_site(src, line.get('at', line['portal hall']), site, box)
    w = World()
    if not title:
        lay_ground(w, site, box, 0)
        if got.get('yard'):
            build_yard_ground(w, site, got['yard'])
    ground = dict(w.items())
    glass = theme.get('windows') or 'glass_pane'
    glass = glass[0] if isinstance(glass, tuple) else glass
    roof = theme.get('roof') or 'deepslate_tiles'
    roof = roof[0] if isinstance(roof, tuple) else roof
    roof = roof.removesuffix('_stairs') + 's' if roof.endswith('_stairs') else roof   # the theme's roof is its stairs
    door = theme.get('door') or 'dark_oak_door'
    door = door if door.endswith('_door') else door + '_door'
    cells = PH.build_portal_hall(w, site, box, h, got['portal bay'], got['portal'], got['storage vault'], got['apron'],
                                 got.get('display'), box.walls, box.foot or box.walls, box.floor, roof, door, glass)
    things = [(k, got[k]) for k in got if k == 'furniture' or k.startswith('furniture ')]
    PH.furnish(w, cells, things, fail)
    if got.get('display'):
        PH.build_display(w, cells, got['display'])
    if box.weathered:
        from .walls import weather
        for (x, y, z), blk in list(w.items()):
            if y >= 0 and blk.name in (box.walls, box.foot):
                weather(w, x, y, z, blk.name)
    b = Build(src, site, box, w, said={word: fact[2] for word, fact in facts.items()},
              words={word: fact[3] for word, fact in facts.items()}, captions=captions_of(facts), theme=name,
              themed=themed, title=title, at=got.get('at'), furniture=things)
    b.portal_hall = cells
    return b, ground


def given_by_theme(got, theme, looks, name, fail):
    """Give each part the file names no block for the theme's, and the
    theme's marks (weathered, its roof pitch) where the file doesn't say, and say
    which the theme gave -> {word: what the theme gave it, as written}."""
    themed = {word: looks[word][1] for word in ('corners',) if word in theme and not got.get(word, (None,))[0]}
    floor = [mark.format(t.replace('_', ' ')) for s, t, mark in
             zip(got.get('floor', (None, None)), theme.get('floor', (None, None)), ('{}', '{} upstairs')) if t and not s]
    if floor:
        themed['floor'] = ', '.join(floor)
    walls = [mark.format(t.replace('_', ' ')) for s, t, mark in
             zip(got.get('walls', (None,) * 3), theme['walls'], ('{}', '{} at the foot', '{} upstairs')) if t and s is None]
    if 'weathered' in theme and got.get('walls', (None,) * 4)[3] is None:   # the file says nothing of it
        walls.append(looks['weathered'][1])
    if walls:
        themed['walls'] = ', '.join(walls)
    for word, part in got.items():
        if getattr(part, 'block', '') is None:
            if word not in theme:
                fail(word, (f"the theme {name} says no block for the {word}" if 'theme' in got else
                            f"with no theme, the {word} needs a block") + f": write one, like '{word}: {EXAMPLE[word]}'")
            part.block, themed[word] = theme[word], looks[word][1]
    roof = got.get('roof')
    if roof and roof.spire and roof.spire_block is None:   # a spire on the deck: the theme's roof block
        roof.spire_block = theme['roof']
        themed['roof'] = ', '.join(filter(None, (themed.get('roof'), f"spire of {looks['roof'][1]}")))
    if roof and roof.deck_roof and roof.deck_roof_block is None:   # a roof on the deck: the theme's roof block
        roof.deck_roof_block = theme['roof']
        themed['roof'] = ', '.join(filter(None, (themed.get('roof'), f"{roof.deck_roof} of {looks['roof'][1]}")))
    if roof and roof.pitch is None:                     # the theme's pitch, on a roof that can take it
        pitch = theme.get('pitch', 'normal')
        takes = roof.style in (('hip', 'gable') if pitch == 'low' else ('hip', 'gable', 'shed'))   # a spire is steep already
        roof.pitch = pitch if takes else 'normal'
        if 'pitch' in theme and takes:
            themed['roof'] = ', '.join(filter(None, (themed.get('roof'), looks['pitch'][1])))
    return themed


def compile_file(path, swaps=(), within=(), change=()):
    """Compile a .mason file, or a .mason.yaml one (its YAML form); errors
    name the file and line. `swaps`, `within` and `change` as for
    compile_text."""
    with open(path, encoding='utf-8') as f:
        return compile_text(f.read(), os.path.basename(path), os.path.dirname(os.path.abspath(path)), swaps, within,
                            change)
