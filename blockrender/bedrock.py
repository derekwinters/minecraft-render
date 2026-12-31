"""Java Edition block states -> Bedrock Edition block states (for the
.mcstructure exporter in export.py).

The library's Mapper (states.py) gives every block a Java id and state; this
module turns that into the Bedrock name and states a structure file needs,
with the table in bedrock_blocks.json. The table comes from PrismarineJS
minecraft-data (blocksJ2B, every Java state -> its Bedrock state, plus the
Bedrock blockStates of the newest release for the states Bedrock added since);
`python -m blockrender.tools.bedrock_table` regenerates it (docs/tools/exports.md,
"Bedrock").

Most of Bedrock differs from Java only in names and state names, for example

    Java                                     Bedrock
    oak_stairs facing=north half=top         oak_stairs weirdo_direction=3 upside_down_bit=1
    stone_brick_slab type=double             stone_brick_double_slab
    stone_brick_wall east=low up=true        wall_connection_type_east=short wall_post_bit=1
    oak_door facing=east                     wooden_door minecraft:cardinal_direction=south
    wall_torch facing=east                   torch torch_facing_direction=west
    red_bed facing=east part=head            bed direction=3 head_piece_bit=1 (+ colour)
    oak_log axis=x                           oak_log pillar_axis=x

and the table holds all of it. What the table cannot hold is kept in block
entities (`block_entity`): a bed's or banner's colour and a flower pot's plant.
A waterlogged Java block is a Bedrock block with water in the structure's
second layer (`Converted.waterlogged`).

A Java id the table lacks never stops an export: a few library blocks have a
named substitute (SUBSTITUTES), anything else becomes a block of the same kind
(FAMILY_FALLBACKS, e.g. any unknown *_stairs -> stone brick stairs) or stone,
and each one is reported (`Converted.issue`).
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass

from .nbt import Byte, Int, List, COMPOUND

TABLE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bedrock_blocks.json')

# Java ids the table knows under another name (no change in the game)
RENAMED = {
    'minecraft:chain': 'minecraft:iron_chain',     # Java 1.21.9 renamed chain to iron_chain
}
# library blocks with no Bedrock block: placed as the nearest real block
SUBSTITUTES = {
    'minecraft:poplar_log': 'minecraft:birch_log',              # proposal block, not in the game
    'minecraft:poplar_leaves_yellow': 'minecraft:birch_leaves',
    'minecraft:poplar_leaves_orange': 'minecraft:birch_leaves',
    'minecraft:poplar_leaves_red': 'minecraft:birch_leaves',
    'minecraft:poplar_sapling': 'minecraft:birch_sapling',
    'minecraft:red_terracotta_stairs': 'minecraft:granite_stairs',   # no terracotta stairs
}
# any other unknown id: a block of the same kind, keeping its state
FAMILY_FALLBACKS = (
    ('_stairs', 'minecraft:stone_brick_stairs'), ('_slab', 'minecraft:stone_brick_slab'),
    ('_wall', 'minecraft:stone_brick_wall'), ('_fence_gate', 'minecraft:oak_fence_gate'),
    ('_fence', 'minecraft:oak_fence'), ('_trapdoor', 'minecraft:oak_trapdoor'),
    ('_door', 'minecraft:oak_door'), ('_pane', 'minecraft:glass_pane'),
    ('_carpet', 'minecraft:white_carpet'), ('_leaves', 'minecraft:oak_leaves'),
    ('_log', 'minecraft:oak_log'), ('_planks', 'minecraft:oak_planks'),
)
FALLBACK = 'minecraft:stone'

# colour order of Bedrock's bed "color" (white = 0); banners count the other way
COLOURS = ('white', 'orange', 'magenta', 'light_blue', 'yellow', 'lime', 'pink', 'gray',
           'light_gray', 'cyan', 'purple', 'blue', 'brown', 'green', 'red', 'black')

_TABLE = None


def table():
    """The parsed bedrock_blocks.json (loaded once)."""
    global _TABLE
    if _TABLE is None:
        with open(TABLE_FILE) as f:
            _TABLE = json.load(f)
    return _TABLE


def block_version():
    """The `version` written with every palette entry (18168865 = 1.21.60.33,
    unchanged up to the newest release in the table)."""
    return table()['block_version']


@dataclass
class Converted:
    name: str                 # Bedrock id, e.g. 'minecraft:oak_stairs'
    states: dict              # state -> bool (byte) / int / str
    waterlogged: bool = False
    issue: str | None = None  # why the block was substituted, if it was

    def key(self):
        return self.name, tuple(sorted(self.states.items()))


def apply_table(entry, jprops):
    """Bedrock (name, states) of one table entry for Java properties `jprops`
    ({prop: str}); properties left out take the Java default. Returns also the
    properties (or values) the entry does not know."""
    unknown = []
    if 'table' in entry:                                 # buttons, levers, vines
        want = dict(entry['java_default'])
        for k, v in jprops.items():
            if k in want:
                want[k] = v
        key = ','.join(f'{k}={v}' for k, v in sorted(want.items()))
        hit = entry['table'].get(key)
        if hit is None:
            unknown.append(key)
            return entry['name'], dict(entry['states']), unknown
        return hit[0], dict(hit[1]), unknown
    name, states = entry['name'], dict(entry['states'])
    props = entry.get('props', {})
    deltas = []
    for k, v in sorted(jprops.items()):
        if k not in props:
            continue                       # no effect on Bedrock (waterlogged, powered, ...)
        d = props[k].get(v)
        if d is None:
            unknown.append(f'{k}={v}')
        elif d:
            deltas.append(d)
    for d in deltas:
        if '@name' in d:
            name = d['@name']
            states = {k: v for k, v in d.items() if k != '@name'}
    for d in deltas:
        if '@name' not in d:
            states.update({k: v for k, v in d.items() if k in states})
    return name, states, unknown


def _strip(props):
    return {k: str(v) for k, v in (props.items() if isinstance(props, dict) else props)}


def convert(mid, props=()):
    """Bedrock block for a Java id and state (dict or (key, value) pairs)."""
    jp = _strip(props)
    wet = jp.get('waterlogged') == 'true'
    blocks = table()['blocks']
    issue = None
    jid = RENAMED.get(mid, mid)
    if jid not in blocks:
        sub = SUBSTITUTES.get(jid)
        if sub is None:
            n = jid.split(':', 1)[-1]
            sub = next((f for suf, f in FAMILY_FALLBACKS if n.endswith(suf)), FALLBACK)
            issue = f'{mid}: no Bedrock block, placed as {sub}'
        else:
            issue = f'{mid}: not in Bedrock, placed as {sub}'
        jid = sub
    name, states, unknown = apply_table(blocks[jid], jp)
    if 'persistent_bit' in states:
        # leaves never decay once pasted (states.py sets Java persistent=true;
        # this also covers substitutes and blocks given without a state)
        states['persistent_bit'] = True
    if unknown and issue is None:
        issue = f'{mid}: state {", ".join(unknown)} has no Bedrock equivalent (left at default)'
    return Converted(name, states, wet, issue)


def palette_entry(c: Converted):
    """A block_palette compound."""
    return {'name': c.name, 'states': dict(sorted(c.states.items())),
            'version': Int(block_version())}


def _colour(n, suffixes):
    for suf in suffixes:
        if n.endswith(suf):
            c = n[:-len(suf)]
            return c if c in COLOURS else None
    return None


def block_entity(mid, props, world_pos):
    """block_entity_data for blocks whose look Bedrock keeps in a block entity
    (bed and banner colours, the plant in a flower pot), else None."""
    n = mid.split(':', 1)[-1]
    x, y, z = world_pos
    base = {'isMovable': Byte(1), 'x': Int(x), 'y': Int(y), 'z': Int(z)}
    c = _colour(n, ('_bed',))
    if c:
        return {'id': 'Bed', 'color': Byte(COLOURS.index(c)), **base}
    c = _colour(n, ('_wall_banner', '_banner'))
    if c:
        return {'id': 'Banner', 'Base': Int(15 - COLOURS.index(c)), 'Type': Int(0),
                'Patterns': List(COMPOUND), **base}
    if n.startswith('potted_'):
        plant = convert('minecraft:' + n[len('potted_'):])
        return {'id': 'FlowerPot', 'PlantBlock': palette_entry(plant), **base}
    return None
