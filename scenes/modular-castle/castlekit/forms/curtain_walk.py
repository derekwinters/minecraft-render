"""Curtain form 'walk_parapet': the ring's curtain, one run per side
(kit.curtain). wall_thick rows from the field face, solid to the walk; the
field-side parapet with merlons on even ward columns and accent coping, the
walk on walk_rows, the inner railing on rail_row, a base foot on the field
face. The columns whose walk cell lies in a tower or wall building are left
to that piece.

Drawn on a kit side frame (Canvas.side): u along the side, d from the
field face. The ward passes m['us'] (the columns to build) and
m['merlon_phase'] (the side's ward offset along u)."""
from .. import parts as P

KIND = 'curtain'
NAME = 'walk_parapet'


def footprint(m, p):
    us = m['us']
    return (min(us), max(us), 0, p.wall_thick - 1) if us else (0, -1, 0, -1)


def build(c, m, p):
    us = m['us']
    P.foundation(c, [(u, d) for u in us for d in range(p.wall_thick)], batter=(0, -1),
                 batter_every=p.batter_every)
    P.wall_run(c, us, p, phase=m['merlon_phase'])
    walk = p.wall_walk
    if not us:
        return dict(footprint=(0, -1, 0, -1), walk=walk, us=us, at=(0, 0, 0), accents=[])
    um = us[len(us) // 2]
    return dict(
        footprint=footprint(m, p), walk=walk, us=us, at=(um + 0.5, walk + 1, 0),
        accents=[('Coping on merlons and crenels ({A})', (um + 0.5, walk + 2.3, 0), 'right'),
                 ('2-wide walk at g+6 (rows 1..2)', (um + 0.5, walk, p.walk_rows[1] + 0.5),
                  'right'),
                 ('Inner railing: stone-brick wall on row 3',
                  (um + 0.5, walk + 0.6, p.rail_row + 0.5), 'left'),
                 ('Cobble foot + plinth (field face)', (um + 0.5, 0.5, 0), 'left')])
