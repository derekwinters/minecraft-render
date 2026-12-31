"""Stable form 'stable_paddock': a compact stable range along the back edge
of a (two-plot) module and one open fenced paddock in front of it
(vision_modules.stable_paddock, moved to roles block for block).

Frame: the module's own: x 0.. across the plots from the module's -x edge,
z 0.. from its -z edge (the lane side), y 0 = the walking level.

Range (x0..x1 by z0..z1): wall-role end walls and back wall on a base course,
wall_h rows; an open timber front (z0) where each stall opens onto the
paddock through two timber gates; a low gable along x with the front eave
eave_front out over the gates and the back eave flush; a hay loft over the
stalls (floor at loft_y) with a hay door in the -x gable. Inside, from x0:
a tack bay (tack_width wide: door, ladder to the loft, armour stand, chest),
a plank partition, then `stalls` stalls stall_width wide with timber-fence
dividers, hay and a water trough at the back, a window each.
Paddock: fence on the front (z = paddock.z0) and the -x side with a 2-wide
gate onto the lane (the curtain closes the +x side): in the -x fence at
paddock.gate_z, or with paddock.gate_side "-z" in the front fence at
paddock.gate_x; grazed ground, a trough of cauldrons, a covered hay rack
inside the front fence, shade trees and horses.
"""
from .. import parts as P

KIND = 'stable'
NAME = 'stable_paddock'



def _cauldron(c, x, y, z):
    c.put_block(x, y, z, 'cauldron', level=3, fill='water')


def _dims(m, p):
    x0, x1 = m['range_x']
    z0, z1 = m['range_z']
    tack = x0 + 1                                   # the tack bay's (ladder) column
    part = x0 + m['tack_width'] + 1                 # plank partition
    sw, n = m['stall_width'], m['stalls']
    stalls = [(part + 1 + k * (sw + 1), part + k * (sw + 1) + sw) for k in range(n)]
    dividers = tuple(s1 + 1 for _, s1 in stalls[:-1])
    if stalls[-1][1] != x1 - 1:
        raise ValueError(f'{n} stalls of {sw} + tack bay {m["tack_width"]} do not fill '
                         f'the range x {x0}..{x1}')
    return x0, x1, z0, z1, tack, part, stalls, dividers


def footprint(m, p):
    x0, x1, z0, z1 = _dims(m, p)[:4]
    return (x0, x1, m['paddock']['z0'], z1)


def build(c, m, p):
    x0, x1, z0, z1, tx, part, stalls, dividers = _dims(m, p)
    g = 0
    H = m['wall_h']
    loft = g + m['loft_y']
    posts = (part,) + dividers
    # ---- shell: end walls + back wall (wall role on a base course) up to g + H
    for x in range(x0, x1 + 1):
        c.put(x, g, z1, 'base')
        c.fill(x, g + 1, z1, x, g + H, z1, 'wall')
    for x in (x0, x1):
        for z in range(z0, z1):
            c.put(x, g, z, 'base')
            c.fill(x, g + 1, z, x, g + H, z, 'wall')
    c.fill(x0 + 1, g - 1, z0, x1 - 1, g - 1, z1 - 1, 'paving')
    for sx0, sx1 in stalls:                               # stall floors: bedding
        c.fill(sx0, g - 1, z0 + 1, sx1, g - 1, z1 - 1, 'bedding')
    # ---- open timber front (z0): posts, gates, lintel, plank loft front
    for x in posts:
        c.fill(x, g, z0, x, g + 2, z0, 'timber')
    for sx0, sx1 in stalls:
        for x in (sx0, sx1):
            c.put(x, g, z0, 'timber_gate', facing='-z')
    c.door(tx, g, z0, 'door', facing='-z', hinge='left')
    c.fill(x0 + 1, g + 2, z0, x1 - 1, g + 2, z0, 'timber', axis='x')
    for x in posts:
        c.put(x, g + 2, z0, 'timber')
    c.fill(x0 + 1, g + 3, z0, x1 - 1, g + H, z0, 'timber_planks')
    for x in posts:
        c.fill(x, g + 3, z0, x, g + H, z0, 'timber')
    # ---- inside
    c.fill(part, g, z0 + 1, part, g + 2, z1 - 1, 'timber_planks')
    for x in dividers:
        for z in range(z0 + 1, z1):
            c.put(x, g, z, 'timber_fence')
    for sx0, sx1 in stalls:
        c.put(sx0, g, z1 - 1, 'hay')
        _cauldron(c, sx1, g, z1 - 1)
        c.put(sx0, g + 1, z1, 'glass', axis='x')         # small window per stall
        c.put(sx1, g + 2, z0 + 1, 'lantern', hanging=True)
    pd = m['paddock']
    for k in pd['stall_horses']:
        c.put_block(stalls[k][0], g, z0 + 1, 'horse', facing='-z')
    for y in range(g, loft + 1):                          # tack bay
        c.put(tx, y, z0 + 1, 'ladder', wall='-x')
    c.put_block(tx, g, z0 + 2, 'armor_stand', facing='-z')
    c.put_block(tx, g, z1 - 1, 'chest', facing='-z')
    c.put_block(tx, g + 1, z1 - 1, 'barrel')
    c.put(tx, g + 2, z0 + 2, 'lantern', hanging=True)
    # ---- loft (ladder hole at the tack bay), hay stacked at the back
    for x in range(x0 + 1, x1):
        for z in range(z0 + 1, z1):
            if (x, z) != (tx, z0 + 1):
                c.put(x, loft, z, 'timber_planks')
    for x in range(x0 + 2, x1):
        c.put(x, loft + 1, z1 - 1, 'hay')
        if x % 3 == 0:
            c.put(x, loft + 2, z1 - 1, 'hay')
        if x % 4 == 1:
            c.put(x, loft + 1, z1 - 2, 'hay')
    # ---- roof: low gable along x, ridge on the range's centre row; front eave
    #      eave_front out over the gates, back eave flush with the back wall
    zr = (z0 + z1) // 2
    yr = g + H + 1 + (zr - z0)
    rows = P.gable_profile(c, x0, x1, z0 - m['eave_front'], z1, zr, yr, 'roof_stairs', 'roof')
    P.gable_ends(c, (x0, x1), rows, z0, z1, g + H + 1, 'wall')
    ridge = yr + 1
    hz = zr                                               # hay door in the -x gable
    c.clear(x0, loft + 1, hz, x0, loft + 2, hz)
    c.put(x0, loft + 1, hz, 'timber_gate', facing='-x')
    c.put(x0, loft + 3, hz, 'feature')
    # ---- the paddock
    pz0, pz1 = pd['z0'], z0 - 1
    front = pd.get('gate_side', '-x') == '-z'             # gate in the front fence, else the -x one
    gates = set(pd['gate_x'] if front else pd['gate_z'])
    P.fence(c, [(x0, z) for z in range(pz0, pz1 + 1)], g, 'fence',
            gates={} if front else {(x0, z): '+x' for z in gates}, gate_role='fence_gate')
    P.fence(c, [(x, pz0) for x in range(x0 + 1, x1 + 1)], g, 'fence',
            gates={(x, pz0): '+z' for x in gates} if front else {}, gate_role='fence_gate')
    for k in (min(gates) - 1, max(gates) + 1):            # lanterns on the gate posts
        c.put(*((k, g + 1, pz0) if front else (x0, g + 1, k)), 'lantern')
    c.put(x0, g + 1, pz0, 'lantern')
    gate_at = ((min(gates) + 1.0, g + 0.5, pz0) if front     # outer face, between the two gates
               else (x0 + 0.5, g + 0.5, min(gates) + 1.0))
    for x in range(x0 + 1, x1 + 1):                       # grazed ground, worn by the gates
        for z in range(pz0 + 1, pz1 + 1):
            if z >= pz1 - 1 or (x * 7 + z * 3) % pd['worn'] == 0:
                c.put(x, g - 1, z, 'worn_ground')
    for x, z in pd['trough']:
        _cauldron(c, x, g, z)
        c.put(x - 1, g - 1, z, 'worn_ground')
    rx0, rx1, rz = pd['rack']                             # covered hay rack
    for x in (rx0 - 1, rx1 + 1):
        c.fill(x, g, rz, x, g + 1, rz, 'timber_fence')
    c.fill(rx0, g, rz, rx1, g, rz, 'hay')
    c.fill(rx0 - 1, g + 2, rz, rx1 + 1, g + 2, rz, 'timber_slab')
    for tx_, tz_, seed in pd['trees']:
        P.tree(c, tx_, g, tz_, seed=seed)
    for x, z, f in pd['horses']:
        c.put_block(x, g, z, 'horse', facing=f)
    return dict(
        footprint=(x0, x1, pz0, z1), g=g, ridge=ridge, loft=loft, box=(x0, x1, z0, z1),
        stalls=stalls, n_stalls=len(stalls), ladder=(tx, z0 + 1),
        fence=(x0, x1, pz0, pz1), paddock=(x0 + 1, x1, pz0 + 1, pz1),
        at=(x0 + 6.0, g + 2.5, z1 + 1),
        accents=[('Open timber front, a gate pair per stall', (stalls[1][0] + 1.0, g + 0.8, z0),
                  'right'),
                 ('Hay loft over the stalls', (x0 + 6.0, loft + 1.0, z0), 'right'),
                 ('Hay door in the gable', (x0, loft + 1.5, hz + 0.5), 'right'),
                 ('Low slate gable', (x0 + 8.0, g + 6.5, z0 + 1.0), 'left'),
                 ('Paddock gate onto the lane', gate_at, 'right')])
