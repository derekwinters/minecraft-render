# Lothras site: the mountain

The mountain under the sky city of Lothras, terrain only (the user asked for the
mountain first, before any building). Built by `mountain.py` on the city's
`terrain.py`, in plain Python because Mason has no terrain words of that detail yet; every size is a named constant at the top of the scene.

## As built

| Constant | Value | Source |
|---|---|---|
| `CLOUD_Y` | 192 | stated by the user ("cloud height"; Minecraft's cloud layer) |
| `CITY_BOTTOM_Y`, `CITY_TOP_Y` | 230, 314 | the city band of Lothras: its lowest ring well above the summit (user: "way higher than the mountain"; 230 is an estimate) to its keep spire |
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
| `SUBPEAKS` | west shoulder y 127, east subpeak y 116, south shoulder y 101 | estimate |
| `LAKE` | x 46, z 44, radius 9; water at y 42 | estimate |
| `CITY_SPAN` | 96 | estimate: the side of the glass frame in the headroom view |

## Views

The front-left, back-right and plan views are terrain only (the plan adds
contour lines and leaves out the trees so the ground reads). The front
elevation has a sparse row of glass at y 192 so its ruler reaches the cloud
layer, and the headroom view has a sparse glass box over the summit: a ring at the
clouds (y 192), a ring at Lothras's lowest ring (y 230) and a sparse
ring at its keep spire (y 314) (`../README.md`).

## Open

- Every size but the cloud height is an estimate; change the constants.
- `mountain.py` only runs `main()` when run as a scene, so `lothras.py` can
  import its `spec()` and stand on exactly this mountain.
