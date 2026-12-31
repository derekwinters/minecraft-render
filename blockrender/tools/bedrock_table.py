"""Regenerate blockrender/bedrock_blocks.json, the Java -> Bedrock block table.

    python -m blockrender.tools.bedrock_table DIR [--commit SHA]

DIR holds four files downloaded from PrismarineJS minecraft-data (data/...):

    bedrock/<version>/blocksJ2B.json     every Java block state -> Bedrock state
    bedrock/<version>/blockStates.json   Bedrock states with their NBT types
    pc/<version>/blocks.json             Java blocks with their default states
    (saved as blocksJ2B.json, blockStates.json, pc_blocks.json)

and --j2b / --bedrock / --java name the versions they came from (recorded in
the table, with --commit). Nothing here touches the network: download the
files yourself, then run this.

blocksJ2B is made for an older Bedrock release than the newest blockStates;
states Bedrock added since (stair corners, fence and pane connections) are
filled from the Java property with the same meaning (see upgrade()), and every
Bedrock state written is checked against blockStates.

Wood sets newer than blocksJ2B (poplar: Bedrock 26.50, Java 26.3) are made
from the newest set it has (pale oak), with the names swapped, when the newest
blockStates lists the new Bedrock block (see derive()). Their Java ids are the
Bedrock names, as for every wood set since 1.20: minecraft-data has no Java
release with them yet (pc stops at 26.1).

For every Java block the table stores the Bedrock state of its default Java
state plus, per Java property value, the Bedrock states (or name) it changes.
Applying the changes of each given property to the default reproduces
blocksJ2B for every Java state; the script checks that and lists the blocks
for which it does not (buttons, levers, vines: two Java properties make one
Bedrock state); for those it stores every Java state instead.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   'bedrock_blocks.json')


def parse(key):
    """'minecraft:oak_stairs[facing=north,half=top]' -> (id, {prop: value})."""
    name, _, rest = key.partition('[')
    rest = rest.rstrip(']')
    props = dict(kv.split('=', 1) for kv in rest.split(',')) if rest else {}
    return name, props


def java_defaults(pc_blocks):
    """{'minecraft:id': {prop: default value}} from minecraft-data pc blocks.json
    (state ids count with the last property fastest; bools list true first)."""
    out = {}
    for b in pc_blocks:
        states = b.get('states') or []
        i = b['defaultState'] - b['minStateId']
        d = {}
        for st in reversed(states):
            vals = st.get('values') or (['true', 'false'] if st['type'] == 'bool'
                                        else [str(v) for v in range(st['num_values'])])
            i, r = divmod(i, len(vals))
            d[st['name']] = str(vals[r])
        out['minecraft:' + b['name']] = d
    return out


def bedrock_types(block_states):
    """{(bedrock name, state): 'int' | 'byte' | 'string'}."""
    t = {}
    for s in block_states:
        for k, v in s['states'].items():
            t[('minecraft:' + s['name'], k)] = v['type']
    return t


def typed(types, name, k, v):
    ty = types.get((name, k))
    if ty == 'int':
        return int(v)
    if ty == 'byte':
        return v in ('true', '1')
    if ty is None and v in ('true', 'false'):
        return v == 'true'
    if ty is None and v.lstrip('-').isdigit():
        return int(v)
    return v


def bedrock_domains(block_states):
    """{bedrock name: {state: set of values (as strings)}}."""
    d = {}
    for s in block_states:
        dd = d.setdefault('minecraft:' + s['name'], {})
        for k, v in s['states'].items():
            val = v['value']
            if v['type'] == 'byte':
                val = 'true' if val else 'false'
            dd.setdefault(k, set()).add(str(val))
    return d


# wood sets blocksJ2B lacks: (new, template); a template row is copied when
# blockStates lists the copy's Bedrock block
DERIVED_WOODS = (('poplar', 'pale_oak'),)


def derive(j2b, defaults, domains, woods=DERIVED_WOODS):
    """Copy the template wood's blocksJ2B rows and Java defaults to each new wood
    set (j2b and defaults are changed in place) -> sorted new Java ids. Leaves
    come in the colours blockStates lists (<colour>_poplar_leaves), each copied
    from the template's leaves; a Java id blocksJ2B already has is left as it is."""
    have = {parse(k)[0] for k in j2b}
    added = set()
    for new, old in woods:
        leaves = sorted(n[len('minecraft:'):-len(f'_{new}_leaves')] for n in domains
                        if n.endswith(f'_{new}_leaves'))
        for jk, bk in list(j2b.items()):
            if old not in jk:
                continue
            if f'{old}_leaves' in jk:
                swaps = [(f'{old}_leaves', f'{c}_{new}_leaves') for c in leaves]
            else:
                swaps = [(old, new)]
            tid = parse(jk)[0]
            for a, b in swaps:
                jk2, bk2 = jk.replace(a, b), bk.replace(a, b)
                jid, bname = parse(jk2)[0], parse(bk2)[0]
                if jid in have or bname not in domains:
                    continue
                j2b[jk2] = bk2
                added.add(jid)
                if jid not in defaults and tid in defaults:
                    defaults[jid] = dict(defaults[tid])
    return sorted(added)


def upgrade(jp, bname, bst, domains):
    """Add the Bedrock states that blockStates has and blocksJ2B (made for an
    older Bedrock) lacks, from the Java property with the same meaning:
    minecraft:corner (stairs) <- shape, minecraft:connection_<side> (fences,
    panes, chorus, fire) <- <side>, redstone_<side> <- <side>, others <- the Java
    property of the same name; else the domain's none / false / 0 / first value."""
    dom = domains.get(bname)
    if dom is None:
        return bst
    bst = dict(bst)
    for k, vals in sorted(dom.items()):
        if k in bst:
            continue
        if k == 'minecraft:corner':
            v = jp.get('shape', 'straight')
            v = 'none' if v == 'straight' else v
        elif k.startswith('minecraft:connection_'):
            v = jp.get(k.split('_', 1)[1], 'false')
            v = 'true' if v in ('true', 'low', 'tall', 'side', 'up') else 'false'
        elif k.startswith('redstone_'):
            v = jp.get(k.split('_', 1)[1])
        else:
            v = jp.get(k)
        if v not in vals:
            v = next((d for d in ('none', 'false', '0') if d in vals), sorted(vals)[0])
        bst[k] = v
    return bst


def build(j2b, defaults, types, domains=None):
    """({java id: table entry}, [ids stored state by state]) from blocksJ2B."""
    by_id = {}
    for jk, bk in j2b.items():
        jid, jp = parse(jk)
        bname, bst = parse(bk)
        if domains:
            bst = upgrade(jp, bname, bst, domains)
        by_id.setdefault(jid, []).append((jp, (bname, bst)))
    blocks, irregular = {}, []
    for jid, rows in sorted(by_id.items()):
        dflt = defaults.get(jid)
        lookup = {tuple(sorted(jp.items())): b for jp, b in rows}
        if dflt is None or tuple(sorted(dflt.items())) not in lookup:
            dflt = rows[0][0]
        base_name, base = lookup[tuple(sorted(dflt.items()))]
        entry = {'name': base_name,
                 'states': {k: typed(types, base_name, k, v) for k, v in sorted(base.items())}}
        props = {}
        for prop in sorted(dflt):
            vals = sorted({jp[prop] for jp, _ in rows if prop in jp})
            table = {}
            for v in vals:
                want = dict(dflt, **{prop: v})
                hit = lookup.get(tuple(sorted(want.items())))
                if hit is None:
                    continue
                name, st = hit
                if name != base_name:      # a rename carries the whole state
                    table[v] = {'@name': name, **{k: typed(types, name, k, x)
                                                  for k, x in sorted(st.items())}}
                else:
                    table[v] = {k: typed(types, name, k, x) for k, x in sorted(st.items())
                                if base.get(k) != x}
            if any(table.values()):        # values that change nothing stay as {}
                props[prop] = table
        if props:
            entry['props'] = props
        blocks[jid] = entry
        ok = all(_apply(entry, jp) == (bname, {k: typed(types, bname, k, v) for k, v in bst.items()})
                 for jp, (bname, bst) in rows)
        if not ok:
            # property changes interact (button face + facing -> one
            # facing_direction): store every Java state of the block instead
            irregular.append(jid)
            used = _relevant(rows)
            entry['java_default'] = {k: v for k, v in sorted(dflt.items()) if k in used}
            entry['table'] = {
                _key({k: v for k, v in jp.items() if k in used}):
                    [bname, {k: typed(types, bname, k, v) for k, v in sorted(bst.items())}]
                for jp, (bname, bst) in sorted(rows, key=lambda r: _key(r[0]))}
            entry.pop('props', None)
    return blocks, irregular


def _relevant(rows):
    """Java properties that change the Bedrock state of some state of a block
    (the others, such as waterlogged on a button, are left out of its table)."""
    out = set()
    for jp, b in rows:
        for k in jp:
            if k in out:
                continue
            for jp2, b2 in rows:
                if b2 != b and all(jp2[q] == jp[q] for q in jp if q != k):
                    out.add(k)
                    break
    return out


def _key(jprops):
    """'face=wall,facing=north' (sorted), the key of an irregular block's table."""
    return ','.join(f'{k}={v}' for k, v in sorted(jprops.items()))


def _apply(entry, jprops):
    """Same rule as blockrender.bedrock.apply_table (kept here so the check runs
    without importing the library): start from the default state; a property
    value that renames the block replaces the name and states; the others update
    the states (only ones the renamed block has)."""
    deltas = [entry.get('props', {}).get(k, {}).get(v) for k, v in sorted(jprops.items())]
    deltas = [d for d in deltas if d]
    name, states = entry['name'], dict(entry['states'])
    for d in deltas:
        if '@name' in d:
            name = d['@name']
            states = {k: v for k, v in d.items() if k != '@name'}
    for d in deltas:
        if '@name' not in d:
            states.update({k: v for k, v in d.items() if k in states})
    return name, states


def check(blocks, domains):
    """Bedrock states in the table that blockStates does not list."""
    bad = []

    def one(jid, name, st):
        dom = domains.get(name)
        if dom is None:
            bad.append(f'{jid}: no Bedrock block {name}')
            return
        if set(st) != set(dom):
            bad.append(f'{jid}: {name} states {sorted(st)} != {sorted(dom)}')
            return
        for k, v in st.items():
            sv = ('true' if v else 'false') if isinstance(v, bool) else str(v)
            if sv not in dom[k]:
                bad.append(f'{jid}: {name} {k}={v}')

    for jid, e in blocks.items():
        one(jid, e['name'], e['states'])
        for table in e.get('props', {}).values():
            for d in table.values():
                if '@name' in d:
                    one(jid, d['@name'], {k: v for k, v in d.items() if k != '@name'})
        for name, st in e.get('table', {}).values():
            one(jid, name, st)
    return bad


def main(argv=None):
    ap = argparse.ArgumentParser(prog='python -m blockrender.tools.bedrock_table',
                                 description=__doc__.split('\n')[0])
    ap.add_argument('dir')
    ap.add_argument('--j2b', default='1.26.30', help='bedrock version of blocksJ2B.json')
    ap.add_argument('--bedrock', default='1.26.70', help='bedrock version of blockStates.json')
    ap.add_argument('--java', default='1.21.11', help='pc version of pc_blocks.json')
    ap.add_argument('--commit', default='', help='minecraft-data commit the files came from')
    ap.add_argument('--out', default=OUT)
    a = ap.parse_args(argv)
    load = lambda n: json.load(open(os.path.join(a.dir, n)))
    j2b, bstates, pc = load('blocksJ2B.json'), load('blockStates.json'), load('pc_blocks.json')
    versions = {s['version'] for s in bstates}
    domains = bedrock_domains(bstates)
    defaults = java_defaults(pc)
    derived = derive(j2b, defaults, domains)
    blocks, irregular = build(j2b, defaults, bedrock_types(bstates), domains)
    bad = check(blocks, domains)
    if bad:
        print(f'{len(bad)} Bedrock states not in blockStates.json:', *bad[:20], sep='\n  ')
        return 1
    doc = {
        'source': 'PrismarineJS minecraft-data',
        'commit': a.commit,
        'files': {'blocksJ2B': f'data/bedrock/{a.j2b}/blocksJ2B.json',
                  'blockStates': f'data/bedrock/{a.bedrock}/blockStates.json',
                  'java_blocks': f'data/pc/{a.java}/blocks.json'},
        'block_version': max(versions),
        'derived': {'from': {new: old for new, old in DERIVED_WOODS}, 'blocks': derived},
        'irregular': irregular,
        'blocks': blocks,
    }
    with open(a.out, 'w') as f:
        f.write('{\n')
        head = [k for k in doc if k != 'blocks']
        for k in head:
            f.write(f'{json.dumps(k)}: {json.dumps(doc[k])},\n')
        f.write('"blocks": {\n')
        f.write(',\n'.join(f'{json.dumps(k)}: {json.dumps(v, separators=(",", ":"))}'
                           for k, v in blocks.items()))
        f.write('\n}}\n')
    print(f'{len(blocks)} Java blocks -> {a.out} ({os.path.getsize(a.out)} bytes); '
          f'{len(irregular)} stored state by state: {", ".join(irregular)}; '
          f'{len(derived)} derived: {", ".join(derived)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
