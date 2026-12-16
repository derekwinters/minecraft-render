# Dwarven

The *dwarven* style is the dwarven castle's deepslate look: its palette B
(deepslate bricks weathered with cracked bricks, a cobbled deepslate base,
deepslate tiles), tuff frames and arch rings with chiseled tuff keystones,
and weathered copper from the castle's accent study.

The dwarven castle itself is on the `build/dwarven-castle` branch and not on
`main` yet. On `main` the style holds one structure:

- **Dwarven bridge** (`bridge/`, concept): a heavy deepslate arch bridge with
  gate towers, as a short and a long span from one parametric builder; deck,
  parapet and terrain options are its variants. Its README is the module
  page's notes.

When the castle or another dwarven build comes to `main`, it goes in its own
subfolder here and gets a `[[module]]` in `style.toml`; a layout of several
dwarven modules together would be a `[[render]]` (a whole-style render).
