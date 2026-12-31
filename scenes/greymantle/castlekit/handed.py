"""World handedness for design frames that are placed into the world mirrored.

Minecraft's frame is right-handed: facing south (+Z), east (+X) is on your LEFT. The
library draws every World that way too (blockrender.render: right-handed cameras), so a
design frame that is the world's (x east, z south, as ward 1's: wards/v10_ward.json faces
north and Ward.placement() only turns and shifts) is drawn world-true straight, as the
game and the 3D viewer show its export.

A design frame that the 3D files place MIRRORED (Placement(mirror_x=True): the dye ward
west of ward 1, whose design x runs west) would be drawn as its mirror image. Draw such a
frame with `camera(cam)` (blockrender.mirrored) so the picture still shows the world as
built, and name its compass with `rose(r)`. The data, the exports and the world mapping
are not touched. (A Mason file whose placement has mirror_x is drawn mirrored by Mason
itself: blockrender.mason.pictures.view_camera.)
"""
from blockrender import mirrored

_FLIP = {'+x': '-x', '-x': '+x'}


def camera(cam):
    """The camera `cam` drawing a frame placed mirrored (x running west) world-true."""
    return mirrored(cam)


def rose(r):
    """A Ward.rose() compass dict (design direction -> N/E/S/W, for a frame that is
    the world's) for a frame placed mirrored: +x and -x swap their names."""
    return {_FLIP.get(k, k): v for k, v in r.items()}
