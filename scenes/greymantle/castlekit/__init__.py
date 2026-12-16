"""castlekit: the modular castle's layered building tooling.

    layer 1  castlekit.parts        reusable parts (wall run, tower, arch, roof, ...)
                                    taking measurements and ROLE names, never blocks
             castlekit.forms        interchangeable forms per building type behind
                                    a common contract (gate: twin_tower_gatehouse,
                                    plain_arch, ...)
    layer 2  buildings/<name>.json  one spec per building: type, form, measurements,
                                    colourway and role overrides
    layer 3  wards/<ward>.json      one ward / project: grid, plots -> buildings,
                                    world origin (chunk, Y, facing), style used
    layer 4  styles/<style>.json    roles -> blocks, accent colourways, weathering,
                                    shared proportions, forms and their defaults

See styles/README.md for how to add a style, a form, a building or a ward.
"""
from .canvas import Canvas                  # noqa: F401
from .style import Style, Roles             # noqa: F401
from .ward import Ward, Building            # noqa: F401
from . import parts, forms, specs           # noqa: F401
