// The live Mason editor's Reference pane and its edits (docs/mason/editor.md;
// specification in docs/tools/site-pages.md, "The live Mason editor").
//
// The pane shows Mason's reference (reference-<h>.json, which the site build
// writes from `python -m blockrender.mason reference --json`) for the YAML key
// under the cursor: a word ('roof:') or one of its keys ('style:' under it, or
// in its { } mapping). Nothing in it is written here: every sentence, choice
// and example is the reference's. The edits it offers (tap a choice, insert
// or replace with the example) change the text as a person would, so they
// are checked and built like typing.

// ------------------------------------------------------------ reading the YAML
// One line -> {indent (of its key), dash, key, value, at (where the value starts),
// comment}; a line with no key has key ''.
export function parseLine(s) {
  const body = stripComment(s);
  const m = /^(\s*)((?:-\s+)*)(.*)$/.exec(body);
  const indent = m[1].length + m[2].length;
  const k = /^([^:{}\[\],#"'\s][^:{}\[\],#"']*?)\s*:(?=\s|$)\s*(.*)$/.exec(m[3]);
  const blank = !m[3].trim() && !m[2];
  if (!k) return { indent, dash: !!m[2], key: '', value: m[3].trim(), at: indent, blank, comment: s.slice(body.length) };
  const at = indent + m[3].length - k[2].length;
  return { indent, dash: !!m[2], key: k[1].trim().toLowerCase(), value: k[2].trimEnd(), at, blank,
           comment: s.slice(body.length) };
}

// The line without its '# note' (a '#' at the start or after a space, outside quotes).
function stripComment(s) {
  let q = '';
  for (let i = 0; i < s.length; i++) {
    const c = s[i];
    if (q) { if (c === q) q = ''; continue; }
    if (c === '"' || c === "'") { if (i === 0 || /[\s{\[,:]/.test(s[i - 1])) q = c; continue; }
    if (c === '#' && (i === 0 || /\s/.test(s[i - 1]))) return s.slice(0, i).replace(/\s+$/, '');
  }
  return s;
}

// A { } mapping's text -> [{key, value, from, to}] of its top-level parts (from/to
// within the text), or null when it isn't one.
export function flowParts(text) {
  const t = text.trim();
  if (!t.startsWith('{') || !t.endsWith('}')) return null;
  const off = text.indexOf('{') + 1, inner = t.slice(1, -1);
  const out = [];
  let depth = 0, q = '', start = 0;
  const push = end => {
    const seg = inner.slice(start, end);
    const m = /^\s*([^:]+?)\s*:\s*(.*?)\s*$/.exec(seg);
    if (m) out.push({ key: m[1].toLowerCase(), value: m[2], from: off + start, to: off + end });
  };
  for (let i = 0; i < inner.length; i++) {
    const c = inner[i];
    if (q) { if (c === q) q = ''; continue; }
    if (c === '"' || c === "'") q = c;
    else if (c === '{' || c === '[') depth++;
    else if (c === '}' || c === ']') depth--;
    else if (c === ',' && depth === 0) { push(i); start = i + 1; }
  }
  if (inner.trim()) push(inner.length);
  return out;
}

// The keys from the top of the file down to the cursor: ['buildings', 'roof', 'style'].
export function pathAt(lines, li, col) {
  const cur = parseLine(lines[li] || '');
  const path = [];
  let need;
  if (cur.key) {
    path.push(cur.key);
    if (col > cur.at) {
      const parts = flowParts(cur.value);
      const inside = parts && parts.find(p => col - cur.at >= p.from - 1 && col - cur.at <= p.to + 1);
      if (inside) path.push(inside.key);
    }
    need = cur.indent;
  } else {
    need = cur.blank ? Math.min(col, (lines[li] || '').length || col) : cur.indent;
  }
  for (let j = li - 1; j >= 0 && need > 0; j--) {
    const p = parseLine(lines[j]);
    if (p.blank || !p.key && !p.dash) continue;
    if (p.key && p.indent < need) { path.unshift(p.key); need = p.indent; }
    else if (p.dash && p.indent - 2 < need) need = Math.min(need, p.indent);   // a list item's '- '
  }
  return path;
}

// ------------------------------------------------------------ the reference
export class Reference {
  constructor(data) {
    this.data = data;
    this.words = data.words;
    this.alias = {};
    for (const [w, e] of Object.entries(this.words)) {
      this.alias[w] = w;
      for (const a of e.aliases || []) this.alias[a] = w;
    }
  }

  // the word Mason knows by this name: 'porch' -> 'patio', 'window' -> 'windows'
  known(name) {
    const n = (name || '').toLowerCase().trim().replace(/\s+/g, ' ');
    return this.alias[n] || this.alias[n.replace(/s$/, '')] || this.alias[n + 's'] || null;
  }

  // the word and key a path is at: {word, key, sub} (key and sub may be '')
  at(path) {
    for (let i = 0; i < path.length; i++) {
      const word = this.known(path[i]);
      if (!word) continue;
      const e = this.words[word];
      const k = e.keys.find(x => x.key === path[i + 1]);
      const sub = k && k.keys ? (k.keys.find(x => x.key === path[i + 2]) || {}).key || '' : '';
      return { word, key: k ? k.key : '', sub };
    }
    return null;
  }

  names() {
    return Object.keys(this.alias).sort();
  }
}

// ------------------------------------------------------------ edits
// The part of the file a word goes in: a building's entry, or the top of the file.
// -> {start, end (lines, inclusive), indent (of its keys), top}
export function entryOf(lines, li, scope) {
  const b = lines.findIndex(l => /^buildings\s*:/.test(l));
  if (scope === 'site' || b < 0) {
    const end = b < 0 ? lines.length - 1 : b - 1;
    return { start: 0, end, indent: 0, top: true, before: b };
  }
  const items = [];
  for (let j = b + 1; j < lines.length; j++) {
    const p = parseLine(lines[j]);
    if (!p.blank && p.indent === 0 && p.key && !p.dash) break;          // the next top-level key
    if (p.dash && !items.length || p.dash && p.indent === items[0].indent) items.push({ start: j, indent: p.indent });
    if (items.length) items[items.length - 1].end = j;
  }
  if (!items.length) return { start: b + 1, end: b, indent: 4, top: false, empty: true, buildings: b };
  for (const it of items) it.end = lastFilled(lines, it.start, it.end);
  return items.find(it => li >= it.start && li <= it.end) || items[0];
}

function lastFilled(lines, a, b) {
  while (b > a && !lines[b].trim()) b--;
  return b;
}

// The line of one of `names` among an entry's keys, and the last line of its block.
export function findKey(lines, entry, names) {
  for (let j = entry.start; j <= entry.end; j++) {
    const p = parseLine(lines[j]);
    if (p.key && p.indent === entry.indent && names.includes(p.key)) {
      let end = j;
      for (let k = j + 1; k <= entry.end; k++) {
        const q = parseLine(lines[k]);
        if (q.blank) continue;
        if (q.indent > p.indent && !(q.dash && q.indent - 2 < p.indent)) end = k; else break;
      }
      return { line: j, end, p };
    }
  }
  return null;
}

// A { } mapping with `key` set to `value` (added at the end when it has none).
export function flowSet(text, key, value) {
  const parts = flowParts(text) || [];
  const kv = parts.map(p => [p.key, p.value]);
  const i = kv.findIndex(([k]) => k === key);
  if (i >= 0) kv[i][1] = value; else kv.push([key, value]);
  return '{' + kv.map(([k, v]) => `${k}: ${v}`).join(', ') + '}';
}

// The value `key` has on a word's line: from a { } mapping, the lines under it,
// or (a Mason line) the choice among `choices` that is one of its parts.
export function valueOf(lines, at, key, choices) {
  const v = at.p.value.trim();
  const parts = flowParts(v);
  if (parts) { const f = parts.find(p => p.key === key); return f ? f.value : ''; }
  if (!v) {
    for (let k = at.line + 1; k <= at.end; k++) {
      const q = parseLine(lines[k]);
      if (q.key === key) return q.value.trim();
    }
    return '';
  }
  const said = v.split(',').map(s => s.trim().toLowerCase());
  return (choices || []).find(c => said.includes(c)) || '';
}

// ------------------------------------------------------------ the pane
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

// The reference's Markdown, as written: `code`, [text](#anchor) and **bold**.
export function inline(md, docUrl) {
  return esc(md)
    .replace(/\[([^\]]+)\]\(#([a-z0-9-]+)\)/g, (_, t, a) => `<a href="${esc(docUrl)}#${a}" target="_blank" rel="noopener">${t}</a>`)
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>');
}

// The first sentences of a summary, about `n` characters (never just "Optional."),
// and whether there is more; a first sentence far longer is cut at a ';' (with '…').
export function lead(md, n = 260) {
  const depthAt = i => { let d = 0; for (const c of md.slice(0, i)) d += c === '(' ? 1 : c === ')' ? -1 : 0; return d; };
  const re = /\.(?=\s+[A-Z`(])/g;
  let m, cut = -1;
  while ((m = re.exec(md))) {
    if (depthAt(m.index)) continue;
    if (m.index + 1 > n && cut >= 40) break;
    cut = m.index + 1;
    if (cut >= n) break;
  }
  if (cut < 0) cut = md.length;
  if (cut > 3 * n) {
    const semi = /;\s/g;
    while ((m = semi.exec(md)) && m.index < cut) {
      if (m.index >= 40 && !depthAt(m.index)) return [md.slice(0, m.index) + ' …', true];
    }
  }
  return cut < md.length - 1 ? [md.slice(0, cut), true] : [md, false];
}

const KIND_SAYS = { number: 'a number', numbers: 'numbers, a list', words: 'words', block: 'a block', place: 'a wall or corner',
                    blocks: 'blocks, a list', list: 'a list', choice: 'one of', 'yes/no': 'yes or no', fixed: '', mapping: 'a mapping',
                    group: 'a list of mappings', style: 'a roof style' };

export function keyText(k) {
  const kinds = k.kinds.filter(x => x !== 'choice' && x !== 'fixed' && x !== 'yes/no').map(x => KIND_SAYS[x] || x);
  const choices = (k.choices || []).filter(c => !(k.kinds.includes('yes/no') && (c === 'yes' || c === 'no')));
  const out = [];
  if (k.kinds.includes('yes/no')) out.push('yes or no');
  if (choices.length) out.push(choices.join(' · '));
  out.push(...kinds);
  return out.join(', ') || 'a mapping';
}

// A summary as one line of plain text for the list: no Markdown, no leading "Optional."
export function oneLine(md) {
  return (md || '').replace(/\[([^\]]+)\]\([^)]*\)/g, '$1').replace(/[`*]/g, '')
    .replace(/^Optional(?: \([^)]*\))?[^.(]*?\.\s*/, '').replace(/\s+/g, ' ').trim();
}

// The words a building uses: its top-level keys and its entries' keys, as Mason knows them.
export function usedWords(text, ref) {
  const out = new Set();
  let entry = -1;
  for (const line of text.split('\n')) {
    const p = parseLine(line);
    if (!p.key) continue;
    if (p.dash) entry = p.indent;
    if (p.indent === 0 || p.indent === entry) { const w = ref.known(p.key); if (w) out.add(w); }
  }
  return out;
}

// The groups shown folded at first (long lists of whole buildings' parts).
const FOLDED = new Set(['structures', 'other']);

// The pane: its home (every word, by group, with a search) when no word is shown;
// render(word, key) shows a word's page; the page's hooks do the edits.
export function makePane(el, ref, hooks) {
  const body = el.querySelector('.ml-ref-body');
  const S = { word: '', key: '', pinned: false, more: false, allKeys: false, filter: '', folded: new Set(FOLDED), view: '' };
  const groups = ref.data.groups || [{ id: 'all', title: 'Words', words: Object.keys(ref.words).sort(), sets: [Object.keys(ref.words).sort()] }];
  const back = el.querySelector('.ml-ref-back'), close = el.querySelector('.ml-ref-close');
  const pin = el.querySelector('.ml-ref-pin');
  const search = el.querySelector('.ml-ref-search');

  // ---- home: every word, by what it is for
  function matches(w, q) {
    if (!q) return '';
    if (w.includes(q)) return w;
    return (ref.words[w].aliases || []).find(a => a.includes(q)) || null;
  }
  function home() {
    S.word = ''; S.key = ''; S.view = 'home';
    el.dataset.view = 'home';
    el.querySelector('.ml-ref-name').textContent = '';
    back.hidden = true; pin.hidden = true;
    close.title = 'Close the Reference'; close.setAttribute('aria-label', 'Close the Reference');
    const q = S.filter.toLowerCase().trim().replace(/\s+/g, ' ');
    const used = hooks.used ? hooks.used() : new Set();
    const html = [q ? '' : '<p class="ml-ref-hint">Put the cursor on a key, like <code>roof:</code>, to see what it means, or pick a word.</p>'];
    let shown = 0;
    for (const g of groups) {
      const rows = [];
      for (const set of g.sets || [g.words]) {
        const hits = set.filter(w => !q || matches(w, q) !== null);
        if (!hits.length) continue;
        if (g.id === 'structures' && set.length > 1 && !q) rows.push(`<li class="ml-set">${esc(set[0])} and its parts</li>`);
        for (const w of hits) {
          const via = q ? matches(w, q) : '';
          rows.push(`<li><button type="button" class="ml-entry${used.has(w) ? ' ml-used' : ''}" data-act="open" data-word="${esc(w)}">` +
            `<code>${esc(w)}</code>${via && via !== w ? ` <span class="ml-via">(${esc(via)})</span>` : ''}` +
            `<span class="ml-entry-sum">${esc(oneLine(ref.words[w].summary))}</span></button></li>`);
        }
      }
      const n = rows.filter(r => r.includes('ml-entry')).length;
      if (!n) continue;
      shown += n;
      const open = q || !S.folded.has(g.id);
      html.push(`<section class="ml-group" data-group="${esc(g.id)}"><h3><button type="button" class="ml-group-head" data-act="fold" ` +
        `data-group="${esc(g.id)}" aria-expanded="${open}">${esc(g.title)} <span class="ml-count">${n}</span></button></h3>` +
        (open ? `<ul class="ml-entries">${rows.join('')}</ul>` : '') + '</section>');
    }
    if (!shown) html.push(`<p class="ml-ref-empty">No word has '${esc(S.filter)}' in it.</p>`);
    else if (used.size && !q) html.push('<p class="ml-ref-also"><span class="ml-dot"></span> in this building</p>');
    body.innerHTML = html.join('');
  }
  // the dots, after an edit, without drawing the list again
  function marks() {
    if (S.view !== 'home' || !hooks.used) return;
    const used = hooks.used();
    for (const b of body.querySelectorAll('.ml-entry')) b.classList.toggle('ml-used', used.has(b.dataset.word));
  }

  function render(word, key, ctxKey) {
    if (!word) { home(); return; }
    if (word !== S.word) { S.more = false; S.allKeys = false; }
    S.word = word; S.key = key || ''; S.view = 'word';
    el.dataset.view = 'word';
    el.querySelector('.ml-ref-name').textContent = word + (S.key ? '.' + S.key : '');
    back.hidden = false; pin.hidden = false;
    close.title = 'Back to all the words'; close.setAttribute('aria-label', 'Back to all the words');
    const e = ref.words[word];
    const docUrl = hooks.docUrl();
    const html = [];
    if (e.aliases) html.push(`<p class="ml-ref-also">Also read as ${e.aliases.map(a => `<code>${esc(a)}</code>`).join(', ')}.</p>`);
    if (e.line_of) html.push(`<p class="ml-ref-also">Read onto the <code>${esc(e.line_of)}:</code> line.</p>`);
    if (e.summary) {
      const [first, more] = lead(e.summary);
      html.push(`<div class="ml-ref-lead">${inline(S.more ? e.summary : first, docUrl)}` +
                (more ? ` <button type="button" class="ml-link" data-act="more">${S.more ? 'Less' : 'More'}</button>` : '') + '</div>');
    }
    // the key to try: the one the cursor is on, else the word's first with choices
    const keys = e.keys || [];
    const tryKey = keys.find(k => k.key === S.key && (k.choices || []).length) ||
                   (!S.key && keys.find(k => k.kinds.includes('choice') && (k.choices || []).length > 1));
    if (tryKey) {
      const now = hooks.valueOf(word, tryKey.key, tryKey.choices);
      html.push(`<section><h3>${esc(tryKey.key)}: tap to try</h3><div class="ml-chips">` +
        tryKey.choices.map(c => `<button type="button" class="ml-chip${c === now ? ' on' : ''}" data-act="try" ` +
                                `data-key="${esc(tryKey.key)}" data-value="${esc(c)}">${esc(c)}</button>`).join('') + '</div></section>');
    }
    if (S.key) {
      const k = keys.find(x => x.key === S.key);
      if (k && k.samples) html.push(`<section><h3>${esc(k.key)}</h3><p class="ml-ref-key">${esc(keyText(k))}. ` +
        `In YAML ${k.samples.map(v => `<code>${esc(k.key)}: ${esc(v)}</code>`).join(' or ')}; on a Mason line ` +
        `${k.mason.map(m => `<code>${esc(m)}</code>`).join(' or ')}.</p></section>`);
    }
    if (keys.length) {
      const shown = S.allKeys ? keys : keys.slice(0, 8);
      html.push(`<section><h3>Keys in YAML (${keys.length})</h3><table class="ml-keys">` +
        shown.map(k => `<tr${k.key === S.key ? ' class="on"' : ''}><td><button type="button" class="ml-keyname" data-act="key" ` +
                       `data-key="${esc(k.key)}">${esc(k.key)}</button></td><td>${esc(keyText(k))}` +
                       (k.keys ? ': ' + k.keys.map(s => `<code>${esc(s.key)}</code>`).join(', ') : '') + '</td></tr>').join('') +
        '</table>' + (keys.length > shown.length ? `<button type="button" class="ml-link" data-act="allkeys">Show all ${keys.length} keys</button>` : '') +
        '</section>');
    } else if (e.example) {
      html.push('<section><h3>Keys in YAML</h3><p class="ml-ref-key">None: the line is its words, as on a Mason line.</p></section>');
    }
    if (e.example) {
      const have = hooks.has(word);
      html.push(`<section><h3>Example</h3><pre class="ml-snip">${esc(e.example.yaml)}</pre><div class="ml-row">` +
        `<button type="button" class="ml-btn" data-act="insert">${have ? 'Replace my line' : 'Insert'}</button>` +
        `<button type="button" class="ml-btn" data-act="copy">Copy</button></div></section>`);
    }
    const steps = (e.steps || []).map(n => [n, ref.data.steps[n]]).filter(([, s]) => s);
    if (steps.length) {
      html.push('<section><h3>In the Mason ladder</h3><div class="ml-steps">' + steps.slice(0, 4).map(([n, s]) =>
        `<figure>${s.image ? `<img loading="lazy" src="${esc(hooks.url(s.image))}" alt="">` : ''}` +
        `<figcaption><b>Step ${esc(n)}</b> ${esc(s.what)}</figcaption></figure>`).join('') + '</div>' +
        (steps.length > 4 ? `<p class="ml-ref-also">Also step ${steps.slice(4).map(([n]) => esc(n)).join(', ')}.</p>` : '') + '</section>');
    }
    const see = [`<a href="${esc(docUrl)}#${esc(ref.data.words_anchor)}" target="_blank" rel="noopener">Words: ${esc(word)}</a>`]
      .concat((e.see || []).map(s => `<a href="${esc(docUrl)}#${esc(s.anchor)}" target="_blank" rel="noopener">${esc(s.title)}</a>`));
    html.push(`<section class="ml-see"><h3>Full reference</h3>${see.join('')}</section>`);
    body.innerHTML = html.join('');
  }

  body.addEventListener('click', ev => {
    const b = ev.target.closest('[data-act]');
    if (!b) return;
    const act = b.dataset.act;
    if (act === 'open') { render(b.dataset.word, ''); body.scrollTop = 0; hooks.opened(); return; }
    if (act === 'fold') { const g = b.dataset.group; if (S.folded.has(g)) S.folded.delete(g); else S.folded.add(g); home(); return; }
    if (act === 'more') { S.more = !S.more; render(S.word, S.key); }
    else if (act === 'allkeys') { S.allKeys = true; render(S.word, S.key); }
    else if (act === 'key') render(S.word, b.dataset.key === S.key ? '' : b.dataset.key);
    else if (act === 'try') hooks.setKey(S.word, b.dataset.key, b.dataset.value).then(ok => { if (ok) render(S.word, S.key); });
    else if (act === 'insert') hooks.insertExample(S.word).then(() => render(S.word, S.key));
    else if (act === 'copy') {
      const t = ref.words[S.word].example.yaml;
      (navigator.clipboard ? navigator.clipboard.writeText(t) : Promise.reject()).then(
        () => { b.textContent = 'Copied'; }, () => { b.textContent = 'Select the text to copy'; });
    }
  });

  // a tap on the pane's buttons leaves the focus where it was, so an on-screen keyboard stays up
  for (const ev of ['pointerdown', 'mousedown']) el.addEventListener(ev, e => { if (e.target.closest('button')) e.preventDefault(); });
  const setPin = on => { S.pinned = on; pin.setAttribute('aria-pressed', String(on)); pin.classList.toggle('on', on); };
  pin.onclick = () => setPin(!S.pinned);
  // back to the list: ‹, or ✕ on a word's page (✕ on the list closes the pane: layout.js)
  const toHome = () => { setPin(false); home(); body.scrollTop = 0; };
  back.onclick = toHome;
  close.addEventListener('click', e => { if (S.view === 'word') { e.stopImmediatePropagation(); toHome(); } }, true);
  // the search filters the list as it is typed; Enter on a word's whole name opens it, pinned
  search.addEventListener('input', () => {
    S.filter = search.value;
    if (S.view !== 'home') setPin(false);
    home();
    if (S.filter) hooks.opened();
  });
  search.addEventListener('keydown', e => {
    if (e.key !== 'Enter') return;
    const w = ref.known(search.value) || (body.querySelectorAll('.ml-entry').length === 1 ? body.querySelector('.ml-entry').dataset.word : null);
    if (!w) return;
    S.filter = ''; search.value = ''; search.blur();
    setPin(true); render(w, '');
    hooks.opened();
  });

  return {
    // the cursor's word, or the list when it is on no key (unless a word is pinned or the list filtered)
    follow(at) {
      if (S.pinned) return;
      if (at) {
        if (S.filter) { S.filter = ''; search.value = ''; }
        if (at.word !== S.word || at.key !== S.key || S.view !== 'word') render(at.word, at.key);
      }
      else if (S.view !== 'home') home();
      else marks();
    },
    show: (w, k) => render(w, k),
    refresh: () => render(S.word, S.key),
    marks,
    state: S,
  };
}
