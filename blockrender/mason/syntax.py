"""Mason syntax: the indentation tree, comments, phrases and error messages.

A Mason file is a tree of lines. Each line is

    head: value          a statement with a value
    head:                a statement whose children are the more-indented lines below

and a line may have both a value and children. `#` starts a comment anywhere
on a line, except in two places where it is a character: the key of a legend
entry (a line `#: ...` under `legend:`, or under a legend heading) and grid rows. A label's
plan symbol (`at plan cellar: |`) may be any character but `#` and `,`. A `grid:`
line is followed by more-indented raw lines that are taken verbatim (no
comments, no phrases).

A value is a comma-separated list of PHRASES. A phrase is words separated by
spaces: the first phrase usually names WHAT (a block, a role, a kind of roof,
a wall face), the others are `key value...` pairs: `roof: gable, ridge along x`.
Text in double quotes is one word in which commas and `#` are plain
characters; only label text may be quoted.
"""
import difflib
import re


class MasonError(Exception):
    """An error at a file and line. `problems` holds every (file, line, message)
    when several errors are reported at once."""

    def __init__(self, msg, file=None, line=None, problems=None):
        self.msg, self.file, self.line = msg, file, line
        self.problems = problems or [(file, line, msg)]
        super().__init__(self.text())

    def text(self):
        out = []
        for f, ln, m in self.problems:
            where = f'{f or "<mason>"}:{ln}' if ln else (f or '<mason>')
            out.append(f'{where}: {m}')
        return '\n'.join(out)


def suggest(word, choices, n=3):
    """' (did you mean "x"?)' for the closest choices, or ''."""
    close = difflib.get_close_matches(str(word), [str(c) for c in choices], n=n, cutoff=0.6)
    if not close:
        return ''
    return ' (did you mean ' + ' or '.join(f'"{c}"' for c in close) + '?)'


class Node:
    """One line of the tree."""

    def __init__(self, head, value, line, file, indent):
        self.head, self.value, self.line, self.file, self.indent = head, value, line, file, indent
        self.children = []
        self.grid = None              # [(line, text)] for a grid: line

    def error(self, msg):
        return MasonError(msg, self.file, self.line)

    def phrases(self):
        return split_phrases(self.value, self)

    def __repr__(self):
        return f'Node({self.head!r}, {self.value!r}, line {self.line})'


_ALLOWED = re.compile(r"^[A-Za-z0-9_ .,:;+\-*/='?!\"]*$")
_QUOTED = re.compile(r'"[^"]*"')
_PLAN_SYMBOL = re.compile(r'(\bat\s+plan\s+[^:,]+:\s*)\S')
_LEGEND_HASH = re.compile(r'^(\s*)#(\s*:.*)$')
QUOTE_HEADS = ('label',)            # the only lines whose text may be quoted


class Quoted(str):
    """Text written in double quotes: one word, commas and # included."""


def strip_comment(text):
    """The text before the first # that is not inside double quotes."""
    inside = False
    for i, ch in enumerate(text):
        if ch == '"':
            inside = not inside
        elif ch == '#' and not inside:
            return text[:i].rstrip()
    return text.rstrip()


def parse(text, file=None):
    """Text -> list of top-level Nodes. Raises MasonError listing every problem."""
    lines = text.split('\n')
    problems = []
    root = Node('<root>', '', 0, file, -1)
    stack = [root]
    i = 0
    while i < len(lines):
        raw = lines[i]
        ln = i + 1
        i += 1
        if '\t' in raw[:len(raw) - len(raw.lstrip())]:
            problems.append((file, ln, 'indent with spaces, not tabs'))
            continue
        ind = len(raw) - len(raw.lstrip())
        k = next(j for j in range(len(stack) - 1, -1, -1) if stack[j].indent < ind)
        under = stack[k]
        in_legend = under.head == 'legend' or (k > 0 and stack[k - 1].head == 'legend'
                                               and len(under.head) > 1)   # under a heading
        m = _LEGEND_HASH.match(raw)
        if m and in_legend:                        # "#: wall" in a legend: # is the key
            body = m.group(1) + '#' + strip_comment(m.group(2))
        else:
            body = strip_comment(raw)
        if not body.strip():
            continue
        indent = len(body) - len(body.lstrip())
        body = body.strip()
        if body.count('"') % 2:
            problems.append((file, ln, 'a quote " is not closed (quoted text needs a " at '
                                       'each end)'))
            continue
        check = _QUOTED.sub('""', body)
        if '"' in check and check.split(':', 1)[0].strip() not in QUOTE_HEADS:
            problems.append((file, ln, 'quotes are only for label text, e.g. '
                                       'label: "Goods: hay, barrels and water", at ...'))
            continue
        if check.split(':', 1)[0].strip() == 'label':     # "at plan shop: |": any symbol
            check = _PLAN_SYMBOL.sub(r'\1x', check)
        if not _ALLOWED.match(check[2:] if check[1:2] == ':' else check):   # legend keys: any
            bad = sorted({ch for ch in check if not _ALLOWED.match(ch)})
            problems.append((file, ln, f'character(s) {" ".join(repr(b) for b in bad)} not allowed '
                                       f'here (only grid rows may use other symbols)'))
            continue
        if ':' not in body:
            problems.append((file, ln, f'"{body}": every line is "head: value" or "head:" '
                                       f'(missing the colon?)'))
            continue
        head, value = body.split(':', 1)
        head, value = ' '.join(head.split()), value.strip()
        if not head:
            problems.append((file, ln, 'a line cannot start with a colon'))
            continue
        while stack[-1].indent >= indent:
            stack.pop()
        parent = stack[-1]
        if parent.children and parent.children[0].indent != indent:
            problems.append((file, ln, f'indentation {indent} does not line up with the line '
                                       f'above it ({parent.children[0].indent})'))
            continue
        node = Node(head, value, ln, file, indent)
        parent.children.append(node)
        stack.append(node)
        if head == 'grid':
            if value:
                problems.append((file, ln, 'grid: takes no value; put the rows on the lines below'))
            rows = []
            while i < len(lines):
                r = lines[i].rstrip()
                if r.strip() and len(r) - len(r.lstrip()) <= indent:
                    break
                if r.strip():
                    rows.append((i + 1, r))
                i += 1
            if not rows:
                problems.append((file, ln, 'grid: has no rows'))
                node.grid = []
            else:
                cut = min(len(r) - len(r.lstrip()) for _, r in rows)
                node.grid = [(n, r[cut:]) for n, r in rows]
            stack.pop()
    if problems:
        raise MasonError(problems[0][2], file, problems[0][1], problems)
    return root.children


def split_phrases(value, node=None):
    """'gable, ridge along x' -> [['gable'], ['ridge', 'along', 'x']].
    '"Goods: hay, water", side left' -> [[Quoted('Goods: hay, water')], ['side', 'left']]."""
    if not value:
        return []

    def err(msg):
        return node.error(msg) if node is not None else MasonError(msg)

    out, words, cur, i = [], [], '', 0
    while i <= len(value):
        ch = value[i] if i < len(value) else ','          # a comma closes the last phrase
        if ch == '"':
            j = value.find('"', i + 1)
            if j < 0:
                raise err('a quote " is not closed')
            if cur:
                raise err(f'put a space before the quote after "{cur}"')
            words.append(Quoted(value[i + 1:j]))
            i = j + 1
            if i < len(value) and value[i] not in ' ,':
                raise err('put a space or a comma after the closing quote')
            continue
        if ch == ',' or ch.isspace():
            if cur:
                words.append(cur)
                cur = ''
            if ch == ',':
                if words:
                    out.append(words)
                elif node is not None:
                    raise err('empty phrase (two commas in a row, or a comma at the end)')
                words = []
        else:
            cur += ch
        i += 1
    return out


def walk(nodes):
    for n in nodes:
        yield n
        yield from walk(n.children)
