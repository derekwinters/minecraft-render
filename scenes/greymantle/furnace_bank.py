"""Furnace bank: a row of blast furnaces and furnaces with hopper lines, for
any scene of the modular castle (storage vault, storage quarter, and later the
workshops over material vaults).

Standard Minecraft hopper rules (Java and Bedrock alike):
  - a hopper ON TOP of a furnace feeds its input slot;
  - a hopper at the SIDE (or back) of a furnace feeds its fuel slot;
  - a hopper UNDER a furnace pulls the finished items out;
  - a hopper also pulls from any container (chest, barrel, hopper) directly
    above it, and pushes into the block its spout points at.

Layout of one bank (u = along the row, front = where you stand):

    y+3   input chest (one per group, over the group's first furnace)
    y+2   input line: hoppers pointing +u, the last one points down
    y+1   down hoppers: pull from the line above, feed the furnace input
    y     FURNACES (front row)          | back row: side hoppers -> fuel slot
    y+1                                 | back row: fuel line, +u, last points down
    y+2                                 | back row: fuel chest over unit 0
    y-1   output line under the furnaces: hoppers pointing to the group's
          outlet end; the last one points one cell past the end, into the
          group's OUTLET cell (the caller puts a chest, a barrel or a hopper
          drop there).

Each group (e.g. 4 blast furnaces, 4 furnaces) has its own input chest and
line, so ores and other items never mix; the fuel line is shared. A group's
output can run into the next group's output line (one shared collection) or
to its own outlet.

This module only builds; the storage scenes render it (close-ups:
storage_vault.py -> out/storage_vault_furnace_bank.png,
storage_quarter.py -> out/storage_quarter_furnace_bank.png).
"""
# ---------------------------------------------------------------- defaults (ESTIMATE)
GROUPS = (('blast_furnace', 4, '+'), ('furnace', 4, '+'))   # ESTIMATE (brief): 4 + 4, both
#                                                            outputs to the + end
FUEL = True              # ESTIMATE: automatic fuel line from one fuel chest (coal / charcoal
#                          blocks); False = fuel by hand

OPP = {'+x': '-x', '-x': '+x', '+z': '-z', '-z': '+z'}
VEC = {'+x': (1, 0), '-x': (-1, 0), '+z': (0, 1), '-z': (0, -1)}


def furnace_bank(w, origin, along='+x', back='+z', groups=GROUPS, fuel=FUEL,
                 input_block='chest', fuel_block='chest'):
    """Build a furnace bank into world w.

    origin  (x, y, z) of unit 0's furnace; y is the furnace row.
    along   direction of the row (unit u sits at origin + u * along).
    back    side of the fuel row; the furnaces face the other way.
    groups  [(kind, n, out)] in row order; out '+' or '-' = which end of the
            group its output line runs to.
    input_block  container over each group's first line hopper, or None (a
            low room: the player fills the first line hopper directly).
    Returns a dict with the cells of every part (for labels) and counts.
    """
    x0, y, z0 = origin
    ax, az = VEC[along]
    bx, bz = VEC[back]
    front = OPP[back]

    def at(u, row=0, dy=0):
        """Cell of unit u; row 0 = furnace row, 1 = fuel row behind it."""
        return (x0 + u * ax + row * bx, y + dy, z0 + u * az + row * bz)

    info = dict(units=[], groups=[], fuel=None, hoppers=0, containers=0,
                kinds={}, outlets=[], cells=set())

    def put(p, name, **kw):
        w.put(*p, name, **kw)
        info['cells'].add(p)

    def hopper(p, facing):
        put(p, 'hopper', facing=facing)
        info['hoppers'] += 1

    u = 0
    for kind, n, out in groups:
        a, b = u, u + n - 1
        g = dict(kind=kind, a=a, b=b, out=out)
        for k in range(a, b + 1):
            put(at(k), kind, facing=front)
            info['units'].append((k, kind))
            info['kinds'][kind] = info['kinds'].get(kind, 0) + 1
            hopper(at(k, dy=1), '-y')                                  # down hopper -> input
            hopper(at(k, dy=2), along if k < b else '-y')              # input line
            # output line under the furnace, towards the outlet end
            hopper(at(k, dy=-1), along if out == '+' else OPP[along])
        if input_block:                                               # input chest
            put(at(a, dy=3), input_block, facing=front)
            info['containers'] += 1
        g['input'] = at(a, dy=3) if input_block else at(a, dy=2)      # None: fill the first
        #                                                               line hopper by hand
        g['line'] = (at(a, dy=2), at(b, dy=2))
        g['down'] = (at(a, dy=1), at(b, dy=1))
        g['output'] = (at(a, dy=-1), at(b, dy=-1))
        g['outlet'] = at(b + 1, dy=-1) if out == '+' else at(a - 1, dy=-1)
        info['outlets'].append(g['outlet'])
        info['groups'].append(g)
        u = b + 1
    N = u
    if fuel:
        for k in range(N):
            hopper(at(k, 1), front)                                    # side hopper -> fuel slot
            hopper(at(k, 1, 1), along if k < N - 1 else '-y')          # fuel line
        put(at(0, 1, 2), fuel_block, facing=front)                  # fuel chest
        info['containers'] += 1
        info['fuel'] = dict(chest=at(0, 1, 2), line=(at(0, 1, 1), at(N - 1, 1, 1)),
                            side=(at(0, 1), at(N - 1, 1)))
    info['n'] = N
    info['at'] = at
    return info


def drop(w, top, bottom_y, first_facing='-y'):
    """A hopper column from `top` (x, y, z) down to bottom_y + 1, every hopper
    pointing down, so items fall into whatever sits at bottom_y. The top hopper
    can point sideways (first_facing) to hand over to a column next to it."""
    x, y0, z = top
    cells = []
    for y in range(y0, bottom_y, -1):
        w.put(x, y, z, 'hopper', facing=first_facing if y == y0 else '-y')
        cells.append((x, y, z))
    return cells


def counts(info, extra_hoppers=0):
    k = info['kinds']
    return (f"{k.get('blast_furnace', 0)} blast furnaces + {k.get('furnace', 0)} furnaces, "
            f"{info['hoppers'] + extra_hoppers} hoppers")
