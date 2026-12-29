"""A small, strict reader for the part of YAML a Mason file uses.

Mason may be written as a YAML list of buildings (yaml_form.py). The
repo allows no YAML library, so this reads just enough of YAML, and
stops with the line number on anything else:

- block mappings (`key: value`, or `key:` and an indented block under it),
- block sequences (`- value`, or `- key: value` starting a mapping),
- flow mappings and sequences of scalars on one line (`{wide: 7, deep: 5}`,
  `[front, back]`), and a sequence of scalars as a value in a flow
  mapping (`{front: [3, 8], tall: 2}`),
- `#` comments, plain scalars, and 'single' or "double" quoted ones,
- a folded value (`key: >`, its text on the lines indented under it,
  joined with spaces), so a long value needn't be one long line.

Every scalar is kept as its text (`7` is '7'), with the line it is on, so
a reader can say which line a mistake is on. Anchors, aliases, tags,
literal block scalars (`|`), other multi-line values, tabs and more than
one document are refused. A `#` after a space starts a note even on a
folded value's lines (a Mason value never holds one).
"""
from dataclasses import dataclass, field


class YamlError(ValueError):
    """A line this reader can't read: `line` is its number, from 1."""
    def __init__(self, line, msg):
        super().__init__(msg)
        self.line = line
        self.msg = msg


@dataclass
class Scalar:
    text: str
    line: int
    quoted: bool = False


@dataclass
class Mapping:
    line: int
    items: list = field(default_factory=list)   # (key Scalar, value node) in order


@dataclass
class Sequence:
    line: int
    items: list = field(default_factory=list)


_NOT_PLAIN = '&*!|>%@`'


def _uncomment(text, n):
    """The line without its comment: `#` at its start or after a space,
    outside quotes."""
    quote = None
    for i, c in enumerate(text):
        if quote:
            if c == quote:
                quote = None
        elif c in '\'"' and (i == 0 or text[i - 1] in ' \t:[{,-'):
            quote = c
        elif c == '#' and (i == 0 or text[i - 1] in ' \t'):
            return text[:i].rstrip()
    if quote:
        raise YamlError(n, f'a {quote} quote is never closed: a value is kept on one line')
    return text.rstrip()


def _lines(text):
    out = []
    for n, raw in enumerate(text.splitlines(), 1):
        body = raw.lstrip(' ')
        if body.startswith('\t'):
            raise YamlError(n, 'indent with spaces, not tabs')
        content = _uncomment(body, n)
        if not content:
            continue
        if content in ('---', '...'):
            if out or content == '...':
                raise YamlError(n, "one document only: take out the '---' or '...'")
            continue
        out.append((n, len(raw) - len(body), content))
    return out


def _quoted(text, n):
    """'...' or "..." -> its text, or None when `text` isn't one quoted value."""
    q = text[:1]
    if q not in ('"', "'") or len(text) < 2:
        return None
    out, i = [], 1
    while i < len(text):
        c = text[i]
        if q == "'" and c == "'" and text[i + 1:i + 2] == "'":   # '' is a quote inside single quotes
            out.append("'")
            i += 2
            continue
        if q == '"' and c == '\\':
            nxt = text[i + 1:i + 2]
            if nxt not in ('"', '\\'):
                raise YamlError(n, f"only \\\" and \\\\ are read inside double quotes, not '\\{nxt}'")
            out.append(nxt)
            i += 2
            continue
        if c == q:
            if text[i + 1:].strip():
                raise YamlError(n, f'something after the closing quote: {text[i + 1:].strip()!r}')
            return ''.join(out)
        out.append(c)
        i += 1
    raise YamlError(n, f'a {q} quote is never closed: a value is kept on one line')


def scalar(text, n, flow=False):
    """One value: quoted or plain."""
    text = text.strip()
    got = _quoted(text, n)
    if got is not None:
        return Scalar(got, n, True)
    if text[:1] in _NOT_PLAIN:
        raise YamlError(n, f"'{text[0]}' starts YAML this reader doesn't take (anchors, aliases, tags, "
                           f"block text): write the value plainly, or in quotes")
    if text.startswith(('- ', '? ')) or text in ('-', '?'):
        raise YamlError(n, f"'{text}' can't start a value: put a list on the lines under its key")
    if ': ' in text or text.endswith(':'):
        raise YamlError(n, f"'{text}' has a colon in it: one 'key: value' a line, or put the value in quotes")
    if flow and any(c in text for c in '[]{},'):
        raise YamlError(n, f"'{text}' inside {{ }} or [ ]: put it in quotes")
    return Scalar(text, n)


def _split_flow(body, n, lists=False):
    """'a: 1, b: "x, y"' -> ['a: 1', 'b: "x, y"']: split at commas outside
    quotes (and, with `lists`, outside a [ ] of scalars in a { })."""
    parts, cur, quote, inside = [], [], None, False
    for c in body:
        if quote:
            quote = None if c == quote else quote
        elif c in '\'"':
            quote = c
        elif lists and c == '[' and not inside:
            inside = True
        elif lists and c == ']' and inside:
            inside = False
        elif c in '[]{}':
            raise YamlError(n, 'a { } or [ ] inside another is more YAML than Mason reads: keep them one deep '
                               '(a [ ] of values in a { } is the one exception)')
        elif c == ',' and inside:
            pass
        elif c == ',':
            parts.append(''.join(cur))
            cur = []
            continue
        cur.append(c)
    parts.append(''.join(cur))
    if parts and not parts[-1].strip():
        parts.pop()                                    # a trailing comma
    if any(not p.strip() for p in parts):
        raise YamlError(n, 'two commas with nothing between them')
    return parts


def _key(text, n):
    """'key: rest' -> (key Scalar, rest), or None when the line isn't a key."""
    got = None
    if text[:1] in '"\'':                              # a quoted key
        q, i = text[0], 1
        while i < len(text) and text[i] != q:
            i += 1
        if text[i + 1:i + 2] == ':' and text[i + 2:i + 3] in ('', ' '):
            got = (Scalar(text[1:i], n, True), text[i + 2:])
    else:
        for i, c in enumerate(text):
            if c == ':' and text[i + 1:i + 2] in ('', ' '):
                got = (Scalar(text[:i].strip(), n), text[i + 1:])
                break
            if c in '{["\'' and i == 0:
                break
    if got and not got[0].text:
        raise YamlError(n, "a line starts with ':' and no key in front of it")
    return got


def inline(text, n):
    """A value on the key's line: a scalar, {a: b, ...} or [a, b, ...]."""
    text = text.strip()
    if text.startswith('{'):
        if not text.endswith('}'):
            raise YamlError(n, "a '{' needs its '}' on the same line")
        m = Mapping(n)
        for part in _split_flow(text[1:-1], n, lists=True):
            kv = _key(part.strip(), n)
            if not kv:
                raise YamlError(n, f"'{part.strip()}' inside {{ }} needs a key and a colon, like 'wide: 7'")
            if not kv[1].strip():
                raise YamlError(n, f"'{kv[0].text}:' inside {{ }} needs a value")
            v = kv[1].strip()
            _put(m, kv[0], inline(v, n) if v.startswith('[') else scalar(kv[1], n, flow=True))
        return m
    if text.startswith('['):
        if not text.endswith(']'):
            raise YamlError(n, "a '[' needs its ']' on the same line")
        return Sequence(n, [scalar(p, n, flow=True) for p in _split_flow(text[1:-1], n)])
    return scalar(text, n)


def _put(m, key, value):
    for k, _ in m.items:
        if k.text == key.text:
            raise YamlError(key.line, f"'{key.text}' is already set on line {k.line}")
    m.items.append((key, value))


class _Reader:
    def __init__(self, text):
        self.ls = _lines(text)
        self.i = 0

    def peek(self):
        return self.ls[self.i] if self.i < len(self.ls) else None

    def block(self, indent):
        n, ind, content = self.peek()
        if ind != indent:
            raise YamlError(n, 'this line is indented more than the lines round it')
        return self.seq(indent) if content == '-' or content.startswith('- ') else self.mapping(indent)

    def under(self, n, indent, seq_ok):
        """The block under 'key:' (or '-'), indented more; a list may sit
        at the key's own indent."""
        nxt = self.peek()
        if nxt and (nxt[1] > indent or seq_ok and nxt[1] == indent and (nxt[2] == '-' or nxt[2].startswith('- '))):
            return self.block(nxt[1])
        return Scalar('', n)                           # nothing: the reader says what it needed

    def seq(self, indent):
        s = Sequence(self.peek()[0])
        while (got := self.peek()) and got[1] == indent and (got[2] == '-' or got[2].startswith('- ')):
            n, _, content = got
            rest = content[1:].lstrip(' ')
            if not rest:
                self.i += 1
                s.items.append(self.under(n, indent, False))
                self.stray(indent)
                continue
            if _key(rest, n) and not rest.startswith(('{', '[')):   # '- name: shed' starts a mapping
                self.ls[self.i] = (n, indent + len(content) - len(rest), rest)
                s.items.append(self.mapping(self.ls[self.i][1]))
                self.stray(indent)
                continue
            self.i += 1
            s.items.append(inline(rest, n))
            self.after(n, indent)
        return s

    def mapping(self, indent):
        m = Mapping(self.peek()[0])
        while (got := self.peek()) and got[1] == indent:
            n, _, content = got
            if content == '-' or content.startswith('- '):
                raise YamlError(n, "a '- ' item where a 'key: value' line belongs")
            kv = _key(content, n)
            if not kv:
                raise YamlError(n, f"'{content}' needs a key and a colon, like 'box: 7 wide, 5 deep, 4 tall'")
            key, rest = kv
            self.i += 1
            if rest.strip() in ('>', '>-'):
                value = self.folded(n, indent)
            elif rest.strip():
                value = inline(rest, n)
                self.after(n, indent)
            else:
                value = self.under(n, indent, True)
                self.stray(indent)
            _put(m, key, value)
        return m

    def folded(self, n, indent):
        """A `>` value: the lines indented under its key, joined with spaces."""
        words = []
        while (nxt := self.peek()) and nxt[1] > indent:
            words.append(nxt[2].strip())
            self.i += 1
        if not words:
            raise YamlError(n, "a '>' needs its text on the lines indented under it")
        return Scalar(' '.join(words), n)

    def stray(self, indent):
        nxt = self.peek()
        if nxt and nxt[1] > indent:
            raise YamlError(nxt[0], 'this line is indented differently from the lines before it in its block')

    def after(self, n, indent):
        nxt = self.peek()
        if nxt and nxt[1] > indent:
            raise YamlError(nxt[0], f'this line is indented under line {n}, which already has its value: '
                                    f'a value is kept on one line')


def load(text):
    """Read YAML text into Mapping, Sequence and Scalar nodes (None when
    the text is empty or all comments)."""
    r = _Reader(text)
    if not r.ls:
        return None
    if r.ls[0][1] != 0:
        raise YamlError(r.ls[0][0], 'the first line is indented: start it at the left edge')
    node = r.block(0)
    if r.peek():
        raise YamlError(r.peek()[0], 'this line is indented less than the block it is in, or the file '
                                     'goes on after its end')
    return node
