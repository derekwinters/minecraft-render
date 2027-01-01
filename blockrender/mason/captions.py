"""The captions Mason's pictures give their parts.

labels.py says each part of a building in the words of its file line
('door: front, polished diorite jambs, chiseled stone bricks head  (2
high; theme: dark oak)'), split over a few boxes when it is long, and
tidy.py knows each label's part by those words. Before a picture is drawn,
`caption` turns each label (the run of pieces at one point) into one short
caption, the way a hand-drawn plate names a part: 'Door: dark oak, polished
diorite jambs'.

- A line's own caption wins: any line may end `label "Guard room door"`
  (in the YAML form, a `label:` key in its mapping).
- Else the caption is made from the line: the part's name ('Lookout roof',
  a `things:` line's thing), then what it is made of and how, the block a
  theme gave it first. Placings and sizes the picture shows anyway ('7 from
  left', 'facing front', 'z = 0 to 6', 'at y = 4') are left out, and the
  caption stops at a phrase before LONGEST letters, so it is never broken
  over two boxes.
- A label Mason worked out (not a line: 'Corbels: deepslate brick stairs,
  ...') keeps its words, cleaned the same way.

`near` then merges two captions whose points stand within MERGE blocks of
each other on screen, so their leaders don't fan into one spot.
"""
import re

from ..render import Label, label_groups

LONGEST = 52                     # letters a caption stops before (a phrase at least)
MERGE = 0.3                      # blocks apart on screen two labels' points merge within (about 10 px)
MERGED = 60                      # letters two merged captions may run to; else both stay

BOX = re.compile(r'(\d+) wide, (\d+) deep, (\d+) tall')
SIZE = re.compile(r'\((\d+) x (\d+) blocks\)')
COORD = re.compile(r',?\s*(?:(?:at|to|from|its top at|on|row) )?\b[xyz] ?= ?-?\d+(?:(?: to |\.\.|, )-?\d+)*(?:, \.\.\.)?')
PLACING = re.compile(r'^(?:\d+ from (?:left|front|right|back)|at [\d, and]+ from (?:left|front)'
                     r'|starting at .*|then \d+ to the .*|facing \w+|lying .*|going back|floor [+-]\d+'
                     r'|on storey \d+|\d+ times|\d+ apart|front|back|left|right|in the (?:front|back) \w+'
                     r'|at the (?:front|back) (?:left|right)|at y = .*)$')
STACK = re.compile(r'^\d+ (?:deep|long|high|wide)$')   # a thing's stack: the picture shows it
FLAGS = {'flush', 'pitch normal', 'solid', 'no beam', 'no foot', 'yes'}
THINGS = ('things', 'furniture', 'flowers')            # a line naming a thing first: the thing's caption
NAMES = {'box': 'Building', 'site': 'Site', 'at': '', 'walk': 'Walkway', 'ground': 'Ground'}


def written_words(b):
    """{the word as written ('shed roof'): (the Build it is a line of, its word)}."""
    out = {written: (b, word) for word, written in b.words.items()}
    for o in b.others.values():
        out.update({written: (o, word) for word, written in o.words.items()})
    return out


def given(b, word):
    """The caption a line gives (`label "..."`), for `word` as label_word says it ('shed roof')."""
    if word in b.captions:
        return b.captions[word]
    for title, o in b.others.items():
        if word.startswith(title + ' ') and word[len(title) + 1:] in o.captions:
            return o.captions[word[len(title) + 1:]]
    return ''


def phrases(text):
    return [p.strip() for p in text.split(', ') if p.strip()]


def clean(text):
    """A phrase without its coordinates ('posts to y = 2' -> 'posts')."""
    text = re.sub(r'\s*\([^)]*\)?', '', COORD.sub('', text))        # an aside in brackets: the picture shows it
    return re.sub(r'\s+', ' ', text).strip(' ,;')


def capped(name, parts):
    """'Name: part, part' with as many parts as fit in LONGEST (one at least)."""
    out = []
    for p in parts:
        if out and len(name) + 2 + len(', '.join(out + [p])) > LONGEST:
            break
        out.append(p)
    body = ', '.join(out)
    return f'{name}: {body}' if name and body else (name or body[:1].upper() + body[1:])


def keep(p, base):
    return p and p not in FLAGS and not PLACING.match(p) and not (base in THINGS and STACK.match(p))


def name_of(head, base):
    """'lookout roof' -> 'Lookout roof'; 'shed box' -> 'Shed'; 'box' -> 'Building'."""
    words = head.split(' ')
    if words[-1] in NAMES and len(words) > 1:
        words = words[:-1] if words[-1] in ('box', 'at') else words[:-1] + [NAMES[words[-1]].lower()]
    elif words[-1] in NAMES:
        words = NAMES[words[-1]].split()
    text = ' '.join(words)
    return text[:1].upper() + text[1:]


def joined(texts):
    """The pieces of one label (split_long's) -> (the label's text, what
    Mason worked out after it: '2 high; theme: dark oak')."""
    main, i = texts[0], 1
    while i < len(texts) and main.endswith(','):
        main, i = f'{main} {texts[i]}', i + 1
    main, _, extra = main.partition('  (')
    extra = '; '.join([extra.rstrip(')')] + list(texts[i:])) if extra else '; '.join(texts[i:])
    return main, extra


def from_line(b, word, head, body, extra):
    """The caption made from a file line (`head`: the word as written)."""
    base = head.removesuffix(' (theme)').rsplit(' ', 1)[-1]
    head = head.removesuffix(' (theme)')
    if base == 'theme':
        return f'Theme: {body}'
    if base == 'site':
        m = SIZE.search(f'({extra})') or SIZE.search(extra)
        return f'Site: {m[1]} x {m[2]} blocks' if m else f'Site: {body}'
    themed = re.search(r'theme: ([^;]+)', extra, re.I)
    parts = phrases(clean(body))
    name = name_of(head, base)
    if base == 'box':
        m = BOX.match(body)
        if m:
            parts = [f'{m[1]} x {m[2]}, {m[3]} tall'] + parts[3:]
    if base == 'storeys' and extra:                  # '3', each 5 tall
        parts += [p[:1].lower() + p[1:] for p in phrases(clean(extra)) if not p.lower().startswith('a floor')]
    if base in THINGS and parts:
        name, parts = parts[0][:1].upper() + parts[0][1:], parts[1:]
    if themed and base not in ('box', 'storeys', 'at', 'site'):
        parts = [p for p in phrases(themed[1]) if p not in parts] + parts
    parts = [p for p in parts if keep(p, base)]
    if not parts and base == 'at':
        return None                                   # a placing alone: the picture shows it
    return capped(name, parts)


def computed(text):
    """The caption of a label Mason worked out, cleaned."""
    text = text.split('; theme:')[0]
    head, colon, body = text.partition(': ')
    if not colon:
        return capped('', [p for p in phrases(clean(text)) if keep(p, '')]) or clean(text)
    parts = [p for p in phrases(clean(body)) if keep(p, '')]
    return capped(clean(head), parts)


def caption(b, word, texts):
    """One caption for a label's pieces (`word`: its part, labels.label_word's), or None to leave it out."""
    if word and (mine := given(b, word)):
        main, _ = joined(texts)
        head = main.partition(': ')[0].removesuffix(' (theme)')
        if head in written_words(b):                  # the line itself, not a label worked out from it
            return mine
    main, extra = joined(texts)
    head, colon, body = main.partition(': ')
    if quotes(b, head, colon, body):
        return from_line(b, word, head, body, extra)
    text = computed(main)
    if re.fullmatch(r'\w+ \d+', text):               # 'Path 1': nothing its line's label doesn't say
        return None
    if ' ' not in text and word:                     # 'Bands': the line's phrase that names them
        return named(b, word, text) or text
    return text


def named(b, word, text):
    """The phrase of `word`'s line that names `text` ('Bands' -> 'Deepslate
    brick band'), without its placing; '' when none does."""
    whose = written_words(b).get(b.words.get(word, word)) or next(
        ((o, word[len(t) + 1:]) for t, o in b.others.items() if word.startswith(t + ' ')), None)
    said = whose[0].said.get(whose[1], '') if whose else ''
    stem = text.lower().rstrip('s')
    hit = next((p for p in phrases(said) if re.search(rf'\b{re.escape(stem)}', p)), '')
    hit = re.sub(r' \d+ (?:high|tall|wide|deep)\b', '', hit.split(' at ')[0]).strip()
    return hit[:1].upper() + hit[1:] if hit else ''


def quotes(b, head, colon, body):
    """Whether a label 'head: body' quotes a file line, or a line the theme gave ('walls (theme): ...')."""
    return (head.removesuffix(' (theme)') in written_words(b) or head.endswith(' (theme)')) and bool(colon or not body)


def is_line(b, texts):
    """Whether a label's pieces quote a file line (not a label Mason worked out)."""
    return quotes(b, *joined(texts)[0].partition(': '))


def captioned(b, labs, part, given=()):
    """The labels, each run of pieces at one point as one caption (`part`:
    a label -> its part, tidy.part), in their order -> [(part, Label, whether
    it quotes a file line or is one of `given`, the sidecar's own labels,
    which keep their words)]."""
    out = []
    for g in label_groups(labs):
        first = labs[g[0]]
        word = part(b, first)
        texts = [labs[i].text for i in g]
        own = first.text in given
        text = first.text if own else caption(b, word if word != first.text else '', texts)
        if text:
            out.append((word, Label(text, first.at, first.side, first.free), own or is_line(b, texts)))
    return out


def near(pairs, cam, merge=MERGE):
    """[(part, Label)] with each two whose points stand within `merge`
    blocks on screen (camera `cam`) as one: 'A; b' when that is short
    enough, else the first alone, so no two leaders run to one spot."""
    out, spots = [], []
    for word, lb in pairs:
        x, y, _ = cam.project(lb.at)
        hit = next((i for i, (sx, sy) in enumerate(spots) if abs(sx - x) <= merge and abs(sy - y) <= merge), None)
        if hit is None:
            out.append((word, lb))
            spots.append((x, y))
            continue
        w, first = out[hit]
        norm = lambda t: re.sub(r'[^a-z0-9 ]', '', t.lower())   # noqa: E731
        if norm(lb.text.partition(': ')[2] or lb.text) in norm(first.text) or norm(lb.text) in norm(first.text):
            continue                                  # says nothing the first doesn't
        both = f'{first.text}; {lb.text[:1].lower()}{lb.text[1:]}'
        if len(both) <= MERGED:
            out[hit] = (w, Label(both, first.at, first.side, first.free))
        else:
            out.append((word, lb))
            spots.append((x, y))
    return out
