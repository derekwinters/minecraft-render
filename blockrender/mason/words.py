"""The words Mason knows, and reading a file into them.

Each line of a file is a word, a colon, then what it says. This file
lists every word (in the order a house is built: ground up), the other
names a word may go by ('stories:' is 'storeys:'), and words that belong
on another word's line ('hearth:' goes on the chimney line). `parse`
reads a file line by line, hands each line to its word's reader, and
stops with a message on anything it doesn't know.
"""
import itertools
import re

from .balcony import read_balcony
from .box import read_box, read_storeys
from .bridge import read_arches, read_bridge, read_ends, read_piers, read_stringers
from .cellar import read_cellar
from .chimney import read_chimney
from .dock import read_dock
from .doors import read_door
from .ground import read_ground
from .dormers import read_dormers
from .jetty import read_jetty
from .frontispiece import read_frontispiece
from .furniture import read_furniture, read_sign
from .partition import read_partition
from .blocks import read_blocks
from .passage import read_passage
from .patio import read_patio
from .plan import read_plan
from .plots import read_flowers, read_fountain, read_garden, read_lanterns, read_paths, read_pens, read_plots, read_stakes, read_stores, read_trees
from .foundation import OLD as OLD_FOUNDATION, read_foundation
from .reading import _err, _hint
from .roof import read_roof
from .others import read_open_to
from .site import read_at, read_site
from .skirt import read_buttresses, read_plinth
from .tiers import read_tiers
from .flights import read_flight
from .hearth import read_hearth
from .animal_pens import read_animal_pen, read_animal_pens, read_service_spot
from .cliff_dock import (read_boathouse, read_cliff_dock, read_cliff_stair, read_dock_slips,
                         read_dock_walk, read_hoist, read_lettering)
from .arch_bridge import (read_arch_bridge, read_bridge_posts, read_cutwaters, read_drawn_arches,
                          read_river_banks, read_wall_buttresses)
from .path_network import (read_bridge_stamp, read_gate_stub, read_junction, read_landing, read_mound,
                           read_path_network, read_path_posts, read_river, read_route, read_walk_mix)
from .ship import (read_berth, read_bowsprit, read_gangway, read_hold_ports, read_mast, read_pattern_sail,
                   read_pennant, read_rudder, read_ship, read_ship_castle, read_ship_doors, read_ship_things,
                   read_stern_lanterns)
from .vault_house import (read_chunk_vault, read_deposit_feed, read_gable_windows, read_house_doors,
                          read_house_things, read_house_windows, read_stamp, read_storage_stacks,
                          read_vault_ground, read_vault_house, read_vault_plot)
from .tower_house import read_chimney_stack, read_switchback, read_tower_house, read_turrets
from .hut import read_hand_cart, read_hut, read_log_yard, read_log_stacks, read_sawbuck
from .storage_cellar import read_cellar as read_storage_cellar, read_chest_run as read_cellar_run
from .copper_column import read_copper_column
from .vault_workshop import read_bank, read_copper, read_vault as read_golem_vault, read_workshop
from .workshop_hall import WORD_READERS as WORKSHOP_HALL_WORDS
from .norse import REPEATED as NORSE_REPEATED, WORD_READERS as NORSE_WORDS
from .stairs import read_ladder, read_stairs
from .swap import read_swap
from .theme import LOOKS, read_theme
from .tower import read_tower
from .trim import read_trim
from .walls import read_corners, read_floor, read_walls
from .wallrun import read_walk, read_wall_run
from .rampart import read_field_face, read_gap
from .gatehouse import read_gatehouse
from .mill import read_machinery, read_sails, read_windmill
from .headland import read_headland
from .lighthouse import read_cottage, read_lighthouse
from .gothic_tower import read_curtain_wall, read_gothic_tower, read_growth, read_twin_towers, read_weathering
from .enchanting_tower import read_enchanting_room, read_enchanting_tower, read_spire, read_winding_stair
from .keep import read_beacon_spire, read_keep, read_keep_gate
from .lava_house import read_dripstone, read_heat_vent, read_lava_house, read_lava_strips, read_smelting_hall
from .portal_hall import read_apron, read_display, read_portal, read_portal_bay, read_portal_hall, read_storage_vault
from .windows import read_windows
from .wing import read_wing
from .yard import read_yard
from .stalls import read_stalls
from .vault import (read_chest_run, read_sorting, read_spine, read_vault, read_vault_lanterns,
                    read_vault_stair)

WORDS = {                 # in the order a file is read: the look, then ground up
    'theme': read_theme,
    'swap': read_swap,
    'site': read_site,
    'headland': read_headland,
    'ground': read_ground,
    'box': read_box,
    'wall run': read_wall_run,
    'bridge': read_bridge,
    'plan': read_plan,
    'storeys': read_storeys,
    'stairs': read_stairs,
    'at': read_at,
    'against': lambda src, n, value: read_at(src, n, 'against ' + value),   # 'against: house, back right'
    'foundation': read_foundation,
    'cellar': read_cellar,
    'walls': read_walls,
    'corners': read_corners,
    'floor': read_floor,
    'wing': read_wing,
    'door': read_door,
    'passage': read_passage,
    'frontispiece': read_frontispiece,
    'jetty': read_jetty,
    'patio': read_patio,
    'balcony': read_balcony,
    'tiers': read_tiers,
    'windows': read_windows,
    'trim': read_trim,
    'plinth': read_plinth,
    'buttresses': read_buttresses,
    'roof': read_roof,
    'dormers': read_dormers,
    'tower': read_tower,
    'chimney': read_chimney,
    'ladder': read_ladder,
    'flight': read_flight,
    'hearth': read_hearth,
    'furniture': read_furniture,
    'stalls': read_stalls,
    'partition': read_partition,
    'blocks': read_blocks,
    'sign': read_sign,
    'yard': read_yard,
    'plots': read_plots,
    'pens': read_pens,
    'paths': read_paths,
    'fountain': read_fountain,
    'stores': read_stores,
    'lantern posts': read_lanterns,
    'stakes': read_stakes,
    'trees': read_trees,
    'things': read_furniture,
    'flowers': read_flowers,
    'garden': read_garden,
    'vault': read_vault,
    'chest wall': read_chest_run,
    'chest spine': read_spine,
    'vault stair': read_vault_stair,
    'sorting': read_sorting,
    'vault lanterns': read_vault_lanterns,
    'dock': read_dock,
    'open to': read_open_to,
    'walk': read_walk,
    'field face': read_field_face,
    'gap': read_gap,
    'gatehouse': read_gatehouse,
    'windmill': read_windmill,
    'sails': read_sails,
    'machinery': read_machinery,
    'lighthouse': read_lighthouse,
    'gothic tower': read_gothic_tower,
    'twin towers': read_twin_towers,
    'curtain wall': read_curtain_wall,
    'low weathering': read_weathering,
    'growth': read_growth,
    'lava house': read_lava_house,
    'enchanting tower': read_enchanting_tower,
    'keep': read_keep,
    'vault workshop': read_workshop,
    'animal pens': read_animal_pens,
    'animal pen': read_animal_pen,
    'service spot': read_service_spot,
    'furnace bank': read_bank,
    'golem vault': read_golem_vault,
    'copper chest': read_copper,
    'copper column': read_copper_column,
    'tower house': read_tower_house,
    'arch bridge': read_arch_bridge,
    'cliff dock': read_cliff_dock,
    'cliff stair': read_cliff_stair,
    'dock walk': read_dock_walk,
    'dock slips': read_dock_slips,
    'boathouse': read_boathouse,
    'hoist': read_hoist,
    'lettering': read_lettering,
    'drawn arches': read_drawn_arches,
    'cutwaters': read_cutwaters,
    'wall buttresses': read_wall_buttresses,
    'bridge posts': read_bridge_posts,
    'river banks': read_river_banks,
    'path network': read_path_network,
    'walk mix': read_walk_mix,
    'path posts': read_path_posts,
    'route': read_route,
    'junction': read_junction,
    'landing': read_landing,
    'mound': read_mound,
    'river': read_river,
    'gate stub': read_gate_stub,
    'path bridge': read_bridge_stamp,
    'ship': read_ship,
    'ship castle': read_ship_castle,
    'ship doors': read_ship_doors,
    'hold ports': read_hold_ports,
    'bowsprit': read_bowsprit,
    'stern lanterns': read_stern_lanterns,
    'rudder': read_rudder,
    'gangway': read_gangway,
    'mast': read_mast,
    'pattern sail': read_pattern_sail,
    'pennant': read_pennant,
    'ship things': read_ship_things,
    'berth': read_berth,
    'vault house': read_vault_house,
    'chunk vault': read_chunk_vault,
    'vault ground': read_vault_ground,
    'house doors': read_house_doors,
    'house windows': read_house_windows,
    'gable windows': read_gable_windows,
    'storage stacks': read_storage_stacks,
    'house things': read_house_things,
    'deposit feed': read_deposit_feed,
    'vault plot': read_vault_plot,
    'stamp': read_stamp,
    'corner turrets': read_turrets,
    'chimney stack': read_chimney_stack,
    'switchback stair': read_switchback,
    'hut': read_hut,
    'log yard': read_log_yard,
    'log stacks': read_log_stacks,
    'hand cart': read_hand_cart,
    'sawbuck': read_sawbuck,
    'storage cellar': read_storage_cellar,
    'chest run': read_cellar_run,
    **WORKSHOP_HALL_WORDS,
    **NORSE_WORDS,
    'keep gate': read_keep_gate,
    'beacon spire': read_beacon_spire,
    'bell spire': read_spire,
    'enchanting room': read_enchanting_room,
    'winding stair': read_winding_stair,
    'lava strips': read_lava_strips,
    'smelting hall': read_smelting_hall,
    'heat vent': read_heat_vent,
    'dripstone': read_dripstone,
    "keeper's cottage": read_cottage,
    'portal hall': read_portal_hall,
    'portal bay': read_portal_bay,
    'portal': read_portal,
    'storage vault': read_storage_vault,
    'apron': read_apron,
    'display': read_display,
    'arches': read_arches,
    'piers': read_piers,
    'ends': read_ends,
    'stringers': read_stringers,
}
SAME_AS = {'shape': 'plan', 'floor plan': 'plan', 'story': 'storeys', 'stories': 'storeys', 'staircase': 'stairs', 'deck': 'patio', 'porch': 'patio', 'veranda': 'patio',
           'overhang': 'jetty', 'basement': 'cellar', 'undercroft': 'cellar', 'turret': 'tower',
           'joined to': 'open to', 'opening into': 'open to', 'open into': 'open to', 'opens into': 'open to',
           'opens to': 'open to', 'run of wall': 'wall run', 'wall walk': 'walk', 'walkway': 'walk',
           'allure': 'walk', 'lanterns': 'lantern posts', 'lamp posts': 'lantern posts', 'basin': 'fountain',
           'yard stores': 'stores', 'terrain': 'ground', 'land': 'ground', 'quay': 'dock', 'wharf': 'dock', 'gate passage': 'passage', 'gateway': 'passage', 'archway': 'passage',
           'gate front': 'frontispiece', 'forebuilding': 'frontispiece', 'frontis': 'frontispiece',
           'furnishings': 'furniture', 'fittings': 'furniture', 'fit-out': 'furniture', 'fit out': 'furniture',
           'fitout': 'furniture', 'yard things': 'things', 'kitchen garden': 'garden', 'vegetable patch': 'garden', 'abutments': 'ends', 'stringer': 'stringers', 'sills': 'stringers', 'flower bed': 'flowers', 'flower beds': 'flowers', 'bed of flowers': 'flowers', 'props': 'things', 'shop sign': 'sign', 'hanging sign': 'sign', 'banner': 'sign', 'wall banner': 'sign', 'tier': 'tiers', 'flights': 'flight'}
PART_OF = {word: say for words, say in {   # words that are a part of another word's line
    ('upstairs',): "the walls upstairs go on the walls line, like 'walls: stone bricks, spruce upstairs'",
    ('beam',): "the beam is the corners' block: set it with 'corners: oak logs', "
               "or for the posts upstairs only, 'corners: stone bricks, oak logs upstairs'",
    ('corner post', 'corner posts'):
        "the posts at the corners go on the corners line, like 'corners: stone bricks, oak logs upstairs'",
    ('quoin', 'quoins'): "quoins go on the corners line, like 'corners: polished diorite, quoins 3 high'",
    ('foot', 'base', 'base course', 'footing'):
        "the foot of the walls goes on the walls line, like 'walls: stone bricks, cobblestone at the foot'",
    ('cap', 'chimney cap', 'chimney pot', 'pot'): "the cap goes on the chimney line, like "
        "'chimney: left, stone bricks, capped', or of another block, 'capped with deepslate bricks'",
    ('fireplace',): "a fireplace in a wall goes on the chimney line, like 'chimney: left, stone bricks, with a hearth', or an open hearth inside on the hearth line, like 'hearth: right, 4 from front, deepslate bricks'",
    ('chimney breast', 'breast', 'hood', 'forge hood', 'forge', 'stack', 'flue'):
        "the chimney's stack goes on the chimney line, as wide as it is, like "
        "'chimney: left, stone bricks, 3 wide, with a hearth', or for a breast in the room, "
        "'chimney: inside, left, 2 wide'",
    ('wing roof', 'shed'): "the wing's roof goes on the roof line, like 'roof: gable, oak, shed on the wing'; "
        "a shed of its own is a second building, its lines named, like 'shed box: 3 wide, 2 deep, 3 tall'",
    ('ridge',): "the ridge goes on the roof line, like 'roof: gable, oak, ridge front to back'",
    ('battlements', 'battlement', 'crenellations', 'crenellation', 'crenels', 'merlons', 'merlon', 'parapet'):
        "the parapet and its merlons go on the roof line, like 'roof: flat, stone bricks, parapet, crenellated'",
    ('coping', 'copings', 'capping', 'merlon caps'):
        "the coping goes on the line with its parapet or merlons, like 'roof: flat, stone bricks, parapet, "
        "crenellated, polished diorite coping', 'walk: crenellated, polished diorite coping' or "
        "'tower: every corner, 3 wide, 3 storeys, crenellated, stone brick coping'",
    ('corbels', 'corbel', 'corbelling', 'corbel course', 'machicolations', 'platform'):
        "the corbels go on the roof line, under the parapet, like 'roof: flat, stone bricks, parapet, corbelled 1 out'",
    ('eaves', 'eave', 'verge', 'verges'): "the eaves go on the roof line: a roof overhangs by a block, "
        "or for none, 'roof: gable, oak, flush', or on some sides, 'roof: gable, oak, flush at the sides'",
    ('posts upstairs', 'battens', 'batten', 'studs', 'timber frame', 'timber framing', 'half timbering', 'frame'):
        "posts along the walls go on the walls line, like 'walls: calcite, dark oak posts every 3 upstairs'",
    ('band', 'girt', 'string course', 'belt course', 'stripe'):
        "the band goes on the walls line, like 'walls: stone bricks, polished diorite band at the upper floor'",
    ('weathering',): "weathering goes on the walls line, like 'walls: stone bricks, weathered'",
    ('setback', 'setbacks', 'set back', 'terrace', 'terraces', 'step back'):
        "a set-back goes on the storeys line, like 'storeys: 6, set back 2 every 2 storeys'",
    ('knee wall', 'half storey', 'half story'):
        "a half storey's height goes on the box line, like 'box: 8 wide, 6 deep, 4 tall, 2 tall upstairs'",
    ('post', 'railing', 'rail', 'porch roof', 'patio roof'):
        "the patio's roof, posts and railing go on the patio line, like "
        "'patio: front, 2 deep, birch, roofed with dark oak, 4 posts, railed'",
    ('pilaster', 'pilasters', 'panel', 'panels'):
        "panels set back between pilasters go on the walls line, like 'walls: stone bricks, 3 thick, panels recessed "
        "1 between pilasters 3 wide'; otherwise pilasters are the corner posts standing out: write "
        "'corners: stone bricks, standing out'",
    ('loading door', 'goods door', 'upper door', 'door upstairs'):
        "a door upstairs goes on the door line, like 'doors: front and back upstairs'",
    ('open', 'open side', 'open sides', 'open wall', 'open front', 'open walls'):
        "open walls go on the walls line, like 'walls: open' or 'walls: stone bricks, open at the front'",
    ('lintel', 'sill'): "lintels and sills are the trim: write it like 'trim: deepslate bricks'",
    ('lookout', 'belfry'): "a lookout on the deck is a building of its own on the roof: name its lines, like "
        "'lookout box: 7 wide, 7 deep, 5 tall', 'lookout at: on the roof', 'lookout walls: open'",
    ('spire', 'spires', 'cone', 'steeple', 'drum', 'top'): "a spire goes on the roof line, like 'roof: spire, deepslate tiles' "
        "or on a flat roof's deck, 'roof: flat, stone bricks, parapet, spire, drum 14 tall', "
        "or on the tower line, like 'tower: front left, 3 wide, 3 storeys, spire'",
    ('paddock', 'enclosure'): "a paddock is the yard, fenced: write it on the yard line, like "
        "'yard: grass, oak fence along the front and left, gate', or pens inside it, 'pens: 9 wide, 7 deep, "
        "3 from left, 5 from front'",
    ('path', 'lane', 'fence', 'gate', 'lawn', 'paving', 'grounds', 'courtyard'):
        "the ground round the house goes on the yard line, like "
        "'yard: grass, dirt path to the door, gravel lane 2 wide, spruce fence, gate'",
    ('arch',): "an arch goes on its opening's line: 'windows: 2 per wall, 3 tall, 2 wide, arched' "
        "or 'door: front, 2 wide, arched'",
}.items() for word in words}
PART_OF.update(OLD_FOUNDATION)   # the old words 'raised:' and 'sunk:', now 'foundation:'


REPEATS = ('tiers', 'flight', 'tower', 'stores', 'fountain', 'lantern posts', 'trees', 'things', 'flowers', 'furniture', 'sign', 'partition', 'blocks', 'chest wall', 'chest spine', 'sorting', 'garden', 'copper chest', 'animal pen', 'chest run', 'route', 'junction', 'mound', 'ship castle', 'ship things', 'chunk vault', 'storage stacks', 'house things', 'deposit feed', 'stamp', 'hall opening', 'hall blocks', *NORSE_REPEATED)   # words said more than once, each line a set of its own ('tower 2'): a wall run's towers, a yard's stores, fountains and posts, a room's things, a wall's signs


LINE_OF = {'against': 'at'}   # words read onto another word's line: 'against: house' is 'at: against the house'


SHARED = {'theme': "the theme is the whole file's look", 'swap': 'a swap is for every block of the file',
          'site': 'the site is shared by every building',
          'ground': 'the ground is under every building',
          'headland': 'the headland is the ground under every building',
          'yard': 'the yard is the ground round every building', 'plots': 'the plots are in the yard',
          'pens': 'the pens are in the yard', 'paths': 'the paths are in the yard',
          'fountain': 'a fountain is in the yard', 'stores': 'the stores are in the yard',
          'lantern posts': 'the lantern posts are in the yard', 'stakes': 'the stakes are in the yard', 'trees': 'the trees are in the yard', 'things': 'the things are in the yard', 'flowers': 'a flower bed is in the yard', 'dock': 'the dock is on the water at the cliff',
          'blocks': "blocks are set from the house's corner",
          'garden': 'a garden is in the yard', 'vault': 'the vault is under the whole site', 'chest wall': 'the chest walls are in the vault',
          'chest spine': 'the chest spines are in the vault', 'vault stair': 'the vault stair is in the vault',
          'sorting': 'the copper chests are in the vault', 'vault lanterns': 'the lanterns are in the vault'}   # words said once, for the whole site


def _known(word):
    """'window' -> 'windows', 'stories' -> 'storeys': the word Mason knows by
    this name (or one that belongs on another line), else the word as it is."""
    word = SAME_AS.get(word, SAME_AS.get(word.removesuffix('s'), word))   # 'stories:' is 'storeys:', 'basements:' 'cellar:'
    for other in (word + 's', word.removesuffix('s')):  # 'window:' is 'windows:', 'sills:' 'sill:'
        if word not in WORDS and word not in PART_OF and (other in WORDS or other in PART_OF):
            word = other
    return word


def _named(written):
    """'shed roof' -> ('shed', 'roof'): a line of a second building starts
    with the building's name; any other line -> ('', its word)."""
    word = _known(written)
    if word in WORDS or word in PART_OF or ' ' not in written:
        return '', word
    parts = written.split(' ')
    if len(parts) > 2 and _known(' '.join(parts[-2:])) in WORDS:   # a word of two words: 'room open to'
        name, last = ' '.join(parts[:-2]), ' '.join(parts[-2:])
    else:
        name, _, last = written.rpartition(' ')
    name = name.removeprefix('the ')
    if _known(last) not in WORDS or _known(name) in WORDS:
        return '', word                                 # 'porch roofs', 'colour scheme': not a building's line
    return name, _known(last)


def lines(text, src):
    """Each line of Mason text that says something -> (line number, word,
    what it says, the word as written, the building's name: '' for the
    house, 'shed' for 'shed roof:'); stops on a word Mason doesn't know."""
    for n, line in enumerate(text.splitlines(), 1):
        line = lower_outside_quotes(line.split('#', 1)[0].strip())
        if not line:
            continue
        written, colon, value = line.partition(':')
        written, value = written.strip(), value.strip()
        if not colon:
            _err(src, n, f"'{line}' needs a colon, like 'box: ...'")
        name, word = _named(written)
        if written.rpartition(' ')[2] in OLD_FOUNDATION:     # 'shed raised:': 'shed foundation:'
            word = written.rpartition(' ')[2]
        if word in PART_OF:
            _err(src, n, PART_OF[word])
        if word not in WORDS:
            _err(src, n, f"unknown word '{word}'.{_hint(word, WORDS)} "
                         f"Words Mason knows: {', '.join(WORDS)}")
        if name and word in SHARED:
            _err(src, n, f"{SHARED[word]}: write '{word}:' once, with no building's name in front")
        if not value:
            _err(src, n, f"'{written if name else word}:' needs something after the colon"
                         + (", or 'yes' for the theme's block" if word in LOOKS else ''))
        yield n, word, value, written, name


QUOTED = re.compile(r'("[^"]*")')
LABEL = re.compile(r'(?:^|,\s*)label\s+"([^"]*)"\s*(?=,|$)')


def lower_outside_quotes(text):
    """A line in lower case but for its quoted text (a `label "..."` keeps its capitals)."""
    return ''.join(p if i % 2 else p.lower() for i, p in enumerate(QUOTED.split(text)))


def take_label(value):
    """'front, label "Guard room door"' -> ('front', 'Guard room door'): the
    picture's caption for the line, which any line may give, taken out of
    what the line says ('' when it gives none)."""
    m = LABEL.search(value)
    if not m:
        return value, ''
    rest = (value[:m.start()] + value[m.end():]).strip().strip(',').strip()
    return re.sub(r',\s*,', ',', rest), m[1].strip()


def read_any(text, src='<text>'):
    """`parse` for Mason lines, or for a file named '*.mason.yaml' (or
    '.mason.yml'), its YAML list of buildings (yaml_form.py): both give the
    same facts."""
    if src.lower().endswith(YAML_ENDINGS):
        from .yaml_form import parse_yaml
        return parse_yaml(text, src)
    return parse(text, src)


YAML_ENDINGS = ('.mason.yaml', '.mason.yml')


def parse(text, src='<text>'):
    """Read Mason text into {building's name: {word: (line number, value,
    value as written, word as written, its label or '')}}: '' is the house, and each other
    name a second building on the same site ('shed box: ...')."""
    facts = {'': {}}
    for n, word, value, written, name in lines(text, src):
        add(facts, src, n, word, value, written, name)
    return facts


def add(facts, src, n, word, value, written, name):
    """One line into `facts` (see `parse`), read by its word's reader. The
    YAML form (yaml_form.py) adds its keys through this too."""
    mine = facts.setdefault(name, {})
    value, label = take_label(value)
    key = LINE_OF.get(word, word)
    if key in mine and key in REPEATS:                  # a second set of towers: 'tower 2'
        key = next(f'{key} {k}' for k in itertools.count(2) if f'{key} {k}' not in mine)
    if key in mine:
        _err(src, n, f"'{written if name else word}' is already set on line {mine[key][0]}")
    said = '' if value == 'yes' and word in LOOKS else value   # 'trim: yes': every part left out
    mine[key] = (n, WORDS[word](src, n, said), value, written, label)
