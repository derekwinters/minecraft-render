# Mountain

The mountain under the cloud city, terrain only (the user asked for the
mountain first, before any building). Built by `mountain.py` on the style's
`terrain.py`; every size is a named constant at the top of the scene.

## As built

| Constant | Value | Source |
|---|---|---|
| `CLOUD_Y` | 192 | stated by the user ("cloud height"; Minecraft's cloud layer) |
| `CITY_BOTTOM_Y`, `CITY_TOP_Y` | 190, 260 | the city band, around cloud height (user) to an estimated top |
| `BASE_Y` | 40 | estimate: the foot, below sea level so the relief fits under the clouds |
| `RELIEF` | 124 | estimate: summit at y 164, 28 blocks below the clouds |
| `FLOOR_Y` | 34 | estimate: bottom of the skirt at the map edge |
| `FOREST_TOP_Y` | 88 | estimate |
| `SNOW_Y`, `SNOW_ASPECT` | 126, 10 | estimate: snow from about y 116 on slopes facing -z |
| `SUMMIT_SNOW_Y` | 154 | estimate: snow on steep ground too above this |
| `SIZE` | 208 | estimate: the tile is 208 x 208 blocks |
| `SUMMIT_X`, `SUMMIT_Z` | 108, 112 | estimate |
| `RADIUS` | 100 | estimate: foot of the main cone before the ridges stretch it |
| `PROFILE`, `CRAG`, `FOOTHILLS` | 1.6, 0.14, 6 | estimate: flank shape, crag detail, rolling foot |
| `TREE_SPACING` | 5 | estimate |
| `SEED` | 7 | the noise seed |
| `RIDGES` | five, at -100, -20, 60, 150 and 215 degrees | estimate |
| `SUBPEAKS` | west shoulder y 127, east subpeak y 116, north shoulder y 101 | estimate |
| `LAKE` | x 46, z 44, radius 9; water at y 42 | estimate |
| `CITY_SPAN` | 96 | estimate: the side of the glass frame in the headroom view |

## Views

The front-left, back-right and plan views are terrain only (the plan adds
contour lines and leaves out the trees so the ground reads). The front
elevation has a sparse row of glass at y 192 so its ruler reaches the cloud
layer, and the headroom view has a sparse glass box over the summit, from the
clouds to y 260, for where the city will sit.

## Open

- Every size but the cloud height is an estimate; change the constants.
- The city's footprint, height band and how it relates to the mountain
  (floating, on pillars, tethered) are still to decide.
