// The live Mason editor (docs/mason/editor.md; specification in
// docs/tools/site-pages.md, "The live Mason editor").
//
// Two tabs: the building, and the theme it is built in. The theme picker
// loads a theme's text into the Theme tab; an edited theme is built in its
// place (the worker writes it beside the building as <name>-live.theme).
//
// Type a building in Mason's YAML form (the only form the page edits); 300 ms
// after the typing stops a Web Worker (worker.js) runs
// Mason's own check, underlines each mistake and lists it, and, when the
// check passes, compiles the building and shows it in the library's 3D
// viewer (blockrender/viewer.html, in the frame), keeping the camera where it
// was. The theme picker builds again in another theme. "Render now" draws the
// house-style picture in a second worker, so the live view never waits for it.
//
// Each problem is also shown under its line, with a Fix button when Mason
// guessed ("Did you mean 'gable'?"). The Reference pane (reference.js) says what
// the key under the cursor means; its buttons edit the text here. layout.js
// lays the page out for a mouse or a touch screen. designs.js keeps the
// visitor's designs in this browser (My designs, the working copy, files and
// share links).

import { Reference, makePane, pathAt, entryOf, findKey, flowParts, flowSet, parseLine, valueOf, usedWords } from './reference.js';
import { setupLayout } from './layout.js';
import { setupDesigns } from './designs.js';

const CFG = window.MASON_LIVE;
const DEBOUNCE_MS = 300;
const $ = id => document.getElementById(id);
const status = (text, kind) => { const s = $('ml-status'); s.textContent = text; s.dataset.kind = kind || ''; };

// ------------------------------------------------------------ workers
function startWorker() {
  const w = new Worker(CFG.base + 'worker.js', { type: 'module' });
  const waiting = new Map();
  let next = 1;
  w.onmessage = e => { const p = waiting.get(e.data.id); if (p) { waiting.delete(e.data.id); p(e.data); } };
  w.onerror = e => { for (const p of waiting.values()) p({ ok: false, error: e.message || 'the worker stopped' }); waiting.clear(); };
  return (msg, transfer) => new Promise(res => { const id = next++; waiting.set(id, res); w.postMessage({ ...msg, id }, transfer || []); });
}

// ------------------------------------------------------------ Mason in CodeMirror
function masonLanguage(StreamLanguage) {
  return StreamLanguage.define({
    name: 'mason',
    startState: () => ({ value: false }),
    token(stream, state) {
      if (stream.sol()) state.value = false;
      if (stream.eatSpace()) return null;
      if (stream.peek() === '#') { stream.skipToEnd(); return 'comment'; }
      if (!state.value) {
        if (stream.match(/^-\s+/)) return 'punctuation';
        // a word and its colon: 'roof:', 'shed walls:', 'per wall:'
        if (stream.match(/^[A-Za-z][\w' -]*?(?=\s*:(\s|$))/)) return 'keyword';
        if (stream.eat(':')) { state.value = true; return 'punctuation'; }
      }
      if (stream.match(/^-?\d+(\.\d+)?/)) return 'number';
      if (stream.match(/^(yes|no|true|false|not)\b/)) return 'atom';
      if (stream.match(/^[{}\[\],:]/)) return 'punctuation';
      if (stream.match(/^[^\s{}\[\],:#]+/)) return 'string';
      stream.next();
      return null;
    },
    languageData: { commentTokens: { line: '#' } },
  });
}

// kind 'yaml': a building (CodeMirror's YAML language); 'theme': a .theme file, Mason lines.
// hooks: {onCursor(), fixOf(problem, lineText) -> {at, len, text} | null, onFix()}
async function codeMirrorEditor(parent, text, onChange, kind, hooks = {}) {
  const [{ EditorView, basicSetup }, { StreamLanguage }, lint, { yaml }, view6, state6, commands] = await Promise.all([
    import('codemirror'), import('@codemirror/language'), import('@codemirror/lint'), import('@codemirror/lang-yaml'),
    import('@codemirror/view'), import('@codemirror/state'), import('@codemirror/commands')]);
  const { Decoration, WidgetType } = view6;
  const { StateField, StateEffect } = state6;

  // each problem under its line, with a one-tap fix when Mason's message says "Did you mean 'x'?"
  const setInline = StateEffect.define();
  class ProblemWidget extends WidgetType {
    constructor(p, fix) { super(); this.p = p; this.fix = fix; }
    eq(o) { return o.p.msg === this.p.msg && o.p.line === this.p.line; }
    toDOM() {
      const d = document.createElement('div');
      d.className = 'ml-inline';
      d.append(document.createTextNode(`line ${this.p.line}: ${this.p.msg.replace(/ Did you mean '[^']+'\?.*$/s, '')}`));
      if (this.fix) {
        d.append(document.createTextNode(` Did you mean '${this.fix.text}'? `));
        const b = document.createElement('button');
        b.type = 'button'; b.className = 'ml-fix'; b.textContent = `Fix: ${this.fix.text}`;
        b.onmousedown = e => e.preventDefault();
        b.onclick = () => applyFix(this.p.line, this.fix);
        d.append(b);
      }
      return d;
    }
    ignoreEvent() { return true; }
  }
  const inlineField = StateField.define({
    create: () => Decoration.none,
    update(deco, tr) {
      deco = deco.map(tr.changes);
      for (const e of tr.effects) if (e.is(setInline)) deco = e.value;
      return deco;
    },
    provide: f => EditorView.decorations.from(f),
  });

  const view = new EditorView({
    doc: text, parent,
    extensions: [basicSetup, kind === 'yaml' ? yaml() : masonLanguage(StreamLanguage), lint.lintGutter(), EditorView.lineWrapping,
                 inlineField,
                 EditorView.updateListener.of(u => {
                   if (u.docChanged) onChange();
                   if ((u.selectionSet || u.docChanged) && hooks.onCursor) hooks.onCursor();
                 })],
  });
  function applyFix(n, fix) {
    const line = view.state.doc.line(n);
    view.dispatch({ changes: { from: line.from + fix.at, to: line.from + fix.at + fix.len, insert: fix.text },
                    selection: { anchor: line.from + fix.at + fix.text.length } });
    if (hooks.onFix) hooks.onFix();
  }
  const ed = {
    kind: 'codemirror',
    get: () => view.state.doc.toString(),
    set: t => view.dispatch({ changes: { from: 0, to: view.state.doc.length, insert: t } }),
    problems(list) {
      const doc = view.state.doc;
      const diags = list.filter(p => p.line).map(p => {
        const line = doc.line(Math.min(Math.max(1, p.line), doc.lines));
        const from = p.col ? Math.min(line.from + p.col - 1, line.to) : line.from;
        return { from, to: Math.max(line.to, from), severity: 'error', message: p.msg };
      });
      view.dispatch(lint.setDiagnostics(view.state, diags));
      const seen = new Set(), widgets = [];
      for (const p of list) {
        if (!p.line || seen.has(p.line) || p.line > doc.lines) continue;
        seen.add(p.line);
        const line = doc.line(p.line);
        const fix = hooks.fixOf ? hooks.fixOf(p, line.text) : null;
        widgets.push(Decoration.widget({ widget: new ProblemWidget(p, fix), block: true, side: 1 }).range(line.to));
      }
      const effects = [setInline.of(Decoration.set(widgets, true))];
      // a problem on the line being typed: its note (and Fix) in sight under it
      const here = doc.lineAt(view.state.selection.main.head);
      if (view.hasFocus && seen.has(here.number)) effects.push(EditorView.scrollIntoView(here.to, { y: 'nearest', yMargin: 80 }));
      view.dispatch({ effects });
    },
    goTo(n) {
      const line = view.state.doc.line(Math.min(Math.max(1, n), view.state.doc.lines));
      view.dispatch({ selection: { anchor: line.from, head: line.to }, scrollIntoView: true });
      view.focus();
    },
    // the cursor: {line (from 1), col (from 0)}
    cursor() {
      const h = view.state.selection.main.head, line = view.state.doc.lineAt(h);
      return { line: line.number, col: h - line.from };
    },
    // lines a..b (from 1, inclusive; b = a - 1 inserts before a) -> rows, selected
    replaceLines(a, b, rows) {
      const doc = view.state.doc;
      const insert = rows.join('\n');
      let from, to, text;
      if (a > doc.lines) { from = to = doc.length; text = '\n' + insert; }
      else if (b < a) { from = to = doc.line(a).from; text = insert + '\n'; }
      else { from = doc.line(a).from; to = doc.line(b).to; text = insert; }
      const start = from + (text.startsWith('\n') ? 1 : 0);
      view.dispatch({ changes: { from, to, insert: text }, selection: { anchor: start, head: start + insert.length },
                      scrollIntoView: true });
    },
    insert(t, back = 0) {
      const r = view.state.selection.main;
      view.dispatch({ changes: { from: r.from, to: r.to, insert: t }, selection: { anchor: r.from + t.length - back },
                      scrollIntoView: true });
    },
    command(name) {
      const c = { indent: commands.indentMore, outdent: commands.indentLess, undo: commands.undo, redo: commands.redo,
                  left: commands.cursorCharLeft, right: commands.cursorCharRight }[name];
      if (c) c(view);
    },
    focus: () => view.focus(),
    hasFocus: () => view.hasFocus,
    // the cursor's line back in sight (the editor got shorter: the keyboard came up)
    reveal: () => view.dispatch({ effects: EditorView.scrollIntoView(view.state.selection.main.head, { y: 'nearest', yMargin: 24 }) }),
    applyFix,
    view,
  };
  return ed;
}

function textareaEditor(parent, text, onChange, hooks = {}) {
  const ta = document.createElement('textarea');
  ta.className = 'ml-textarea'; ta.spellcheck = false; ta.value = text;
  ta.setAttribute('aria-label', 'Mason text');
  ta.setAttribute('autocapitalize', 'off'); ta.setAttribute('autocomplete', 'off');
  ta.addEventListener('input', () => { onChange(); if (hooks.onCursor) hooks.onCursor(); });
  for (const ev of ['click', 'keyup', 'select']) ta.addEventListener(ev, () => hooks.onCursor && hooks.onCursor());
  parent.appendChild(ta);
  const rowsStart = n => { const rows = ta.value.split('\n'); let at = 0; for (let i = 0; i < Math.min(n - 1, rows.length); i++) at += rows[i].length + 1; return at; };
  const ed = {
    kind: 'textarea',
    get: () => ta.value,
    set: t => { ta.value = t; onChange(); },
    problems(list) { ta.classList.toggle('ml-bad', list.length > 0); },
    goTo(n) {
      const at = rowsStart(n);
      ta.focus(); ta.setSelectionRange(at, at + (ta.value.split('\n')[n - 1] || '').length);
    },
    cursor() {
      const before = ta.value.slice(0, ta.selectionStart).split('\n');
      return { line: before.length, col: before[before.length - 1].length };
    },
    replaceLines(a, b, rows) {
      const all = ta.value.split('\n');
      const at = Math.min(a - 1, all.length);
      all.splice(at, Math.max(0, b - a + 1), ...rows);
      ta.value = all.join('\n');
      const start = rowsStart(at + 1);
      ta.focus(); ta.setSelectionRange(start, start + rows.join('\n').length);
      onChange();
    },
    insert(t, back = 0) {
      ta.setRangeText(t, ta.selectionStart, ta.selectionEnd, 'end');
      ta.selectionStart = ta.selectionEnd = ta.selectionEnd - back;
      ta.focus(); onChange();
    },
    command(name) {
      if (name === 'undo' || name === 'redo') { ta.focus(); document.execCommand(name); return; }
      if (name === 'left' || name === 'right') {
        const p = Math.max(0, ta.selectionStart + (name === 'left' ? -1 : 1));
        ta.setSelectionRange(p, p); return;
      }
      const c = ed.cursor(), start = rowsStart(c.line);
      if (name === 'indent') { ta.setRangeText('  ', start, start, 'end'); }
      else if (name === 'outdent' && ta.value.startsWith('  ', start)) { ta.setRangeText('', start, start + 2, 'end'); }
      onChange();
    },
    focus: () => ta.focus(),
    hasFocus: () => document.activeElement === ta,
    applyFix(n, fix) {
      const start = rowsStart(n) + fix.at;
      ta.setRangeText(fix.text, start, start + fix.len, 'end'); onChange();
      if (hooks.onFix) hooks.onFix();
    },
  };
  return ed;
}

// A one-tap fix for a problem whose message says "Did you mean 'x'?": the quoted
// word just before it ('gabel' in "'gabel' is not a roof style. Did you mean
// 'gable'?") is replaced by x, where the problem's column puts it on its line,
// else where it first appears there. -> {at, len, text} or null.
export function fixOf(p, lineText) {
  const m = /Did you mean '([^']+)'\?/.exec(p.msg || '');
  if (!m) return null;
  const quoted = [...p.msg.slice(0, m.index).matchAll(/'([^']+)'/g)].map(q => q[1]).filter(q => !q.endsWith(':'));
  const wrong = quoted.pop();
  if (!wrong) return null;
  const low = lineText.toLowerCase();
  let at = p.col && low.startsWith(wrong.toLowerCase(), p.col - 1) ? p.col - 1 : low.indexOf(wrong.toLowerCase());
  if (at < 0) return null;
  return { at, len: wrong.length, text: m[1] };
}

// ------------------------------------------------------------ the page

async function main() {
  status('Loading…');
  const manifest = await (await fetch(CFG.base + 'manifest.json', { cache: 'no-cache' })).json();
  const url = f => new URL(f, CFG.base).href;
  const S = {                                   // what is being edited
    file: '', theme: '', title: 'building', example: null, tab: 'building',
    edited: 0, timer: 0, wait: 0, busy: false, again: false, ready: false, renderId: 0,
  };
  // the Theme tab: which theme it holds, its text as loaded, and whether it was edited since
  const T = { name: '', original: '', edited: false, loading: false, missing: false };
  const stats = window.masonLive = { builds: 0, last: null, boot: null };

  // the pickers
  const ex = $('ml-example');
  manifest.examples.forEach((e, i) => ex.add(new Option(e.label, String(i))));
  const th = $('ml-theme');
  manifest.themes.forEach(t => th.add(new Option(t, t)));

  // the Style building picker: every building a module page links to, by style (manifest.buildings).
  // Its text comes from the bundle the worker unpacked; it then opens as that page's link opens it.
  const B = { groups: manifest.buildings || [], byFile: new Map(), opts: [], act: null, token: 0 };
  const bBtn = $('ml-building'), bPanel = $('ml-bpanel'), bFind = $('ml-bfind'), bList = $('ml-blist');
  const fold = t => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  B.groups.forEach((g, gi) => {
    const box = document.createElement('div'), head = document.createElement('div'), n = document.createElement('span');
    box.setAttribute('role', 'group'); box.setAttribute('aria-labelledby', `ml-bg-${gi}`);
    head.className = 'ml-bgroup'; head.id = `ml-bg-${gi}`; head.textContent = g.title; head.append(n);
    box.append(head);
    const opts = g.buildings.map((b, i) => {
      const li = document.createElement('div');
      li.className = 'ml-bopt'; li.id = `ml-b-${gi}-${i}`; li.setAttribute('role', 'option'); li.setAttribute('aria-selected', 'false');
      li.textContent = b.label; li.title = b.file;
      li.addEventListener('click', () => openBuilding(b.file));
      B.byFile.set(b.file, { ...b, group: g.title, li });
      return { li, box, n, file: b.file, key: fold(`${b.label} ${g.title} ${b.file}`) };
    });
    box.append(...opts.map(o => o.li));
    B.opts.push(...opts);
    bList.append(box);
  });
  const shown = () => B.opts.filter(o => !o.li.hidden);
  function bActive(o) {
    if (B.act) B.act.li.classList.remove('ml-act');
    B.act = o || null;
    if (B.act) { B.act.li.classList.add('ml-act'); B.act.li.scrollIntoView({ block: 'nearest' }); bFind.setAttribute('aria-activedescendant', B.act.li.id); }
    else bFind.removeAttribute('aria-activedescendant');
  }
  function bFilter() {
    const terms = fold(bFind.value).split(/\s+/).filter(Boolean);
    const counts = new Map();
    for (const o of B.opts) {
      o.li.hidden = !terms.every(t => o.key.includes(t));
      if (!o.li.hidden) counts.set(o.box, (counts.get(o.box) || 0) + 1);
    }
    for (const o of B.opts) { o.box.hidden = !counts.get(o.box); o.n.textContent = counts.get(o.box) || ''; }
    $('ml-bnone').hidden = counts.size > 0;
    bActive(terms.length ? shown()[0] : null);
  }
  function bShow() {
    const app = $('ml-app');
    bPanel.hidden = false; bBtn.setAttribute('aria-expanded', 'true');
    const a = app.getBoundingClientRect(), r = bBtn.getBoundingClientRect();
    const top = r.bottom - a.top + 4;
    bPanel.style.top = top + 'px';
    bPanel.style.left = Math.max(0, Math.min(r.left - a.left, a.width - bPanel.offsetWidth)) + 'px';
    // pinned (full screen, the keyboard up), the app clips what overflows it: the list stays inside
    bPanel.style.maxHeight = app.classList.contains('ml-pinned') ? Math.max(160, a.height - top - 8) + 'px' : '';
    bFind.value = ''; bFilter();
    const cur = B.byFile.get(S.file);
    if (cur) cur.li.scrollIntoView({ block: 'center' }); else bList.scrollTop = 0;
    if (!$('ml-app').classList.contains('ml-touch')) bFind.focus();   // no keyboard popping up over the list on a phone
  }
  function bClose(focus) {
    if (bPanel.hidden) return;
    bPanel.hidden = true; bBtn.setAttribute('aria-expanded', 'false'); bActive(null);
    if (focus) bBtn.focus();
  }
  bBtn.addEventListener('click', () => bPanel.hidden ? bShow() : bClose());
  bFind.addEventListener('input', bFilter);
  bFind.addEventListener('keydown', e => {
    const list = shown(), i = list.indexOf(B.act);
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault();
      bActive(list[e.key === 'ArrowDown' ? Math.min(list.length - 1, i + 1) : Math.max(0, i < 0 ? 0 : i - 1)]);
    } else if (e.key === 'Enter') {
      e.preventDefault();
      const o = B.act || list[0];
      if (o) openBuilding(o.file);
    } else if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); bClose(true); }
  });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') bClose(true); });
  document.addEventListener('pointerdown', e => { if (!bPanel.hidden && !bPanel.contains(e.target) && !bBtn.contains(e.target)) bClose(); });
  // the picker shows the building open now (a style building's name; blank for the visitor's own)
  function markBuilding() {
    const cur = B.byFile.get(S.file);
    $('ml-building-name').textContent = cur ? cur.label : '';
    bBtn.title = cur ? `${cur.group}: ${cur.label} (${cur.file})` : 'Open a building from a style';
    for (const b of B.byFile.values()) b.li.setAttribute('aria-selected', String(b === cur));
  }
  let pyReady = null;
  const pyStarted = new Promise(res => { pyReady = res; });
  async function openBuilding(file) {
    const b = B.byFile.get(file);
    bClose(true);
    if (!b) return;
    const token = ++B.token;                      // a second pick while the first loads wins
    if (!S.ready) status(`Opening ${b.label} once Python has started…`, 'busy');
    await pyStarted;
    const r = await send({ type: 'read', file });
    if (token !== B.token) return;
    if (!r.ok) { status(`${b.label} could not be opened: ${r.error}`, 'error'); return; }
    // what the module page's "Open in the live editor" link holds (site_live.share_code), opened
    // as an example is: unsaved changes to what was open are put aside, with a button to bring them back
    designs.open({ building: r.text, file, title: '', theme: '', themeName: '', themeText: null }, { name: b.label }, '');
  }
  stats.openBuilding = openBuilding;              // for tests

  let designs = null;                             // designs.js, once the editors are up
  const changed = () => { S.edited = performance.now(); schedule(DEBOUNCE_MS); if (designs) designs.changed(); };
  const themeChanged = () => {
    if (T.loading) return;
    T.edited = te.get() !== T.original;
    themeLabel();
    changed();
  };
  // the Reference pane follows the building editor's cursor (reference.js)
  let pane = null, cursorTimer = 0, layout = null, quietUntil = 0;
  const follow = () => {
    if (performance.now() < quietUntil) return;   // an edit the pane made: it stays on its word
    cancelAnimationFrame(cursorTimer);
    cursorTimer = requestAnimationFrame(() => {
      if (!pane || !ed || S.tab !== 'building') return;
      const c = ed.cursor();
      pane.follow(pane.ref.at(pathAt(ed.get().split('\n'), c.line - 1, c.col)));   // null: the list of words
    });
  };
  const fixed = () => { S.edited = performance.now(); schedule(0); };
  const edHooks = { onCursor: follow, fixOf, onFix: fixed };
  const teHooks = { fixOf, onFix: fixed };
  const first = manifest.examples[0] || { file: '', label: 'building', text: 'box: 7 wide, 5 deep, 4 tall\n', themes: {} };
  let ed = null, te = null;
  if (CFG.codemirror) {
    try {
      ed = await codeMirrorEditor($('ml-editor'), first.text, changed, 'yaml', edHooks);
      te = await codeMirrorEditor($('ml-theme-editor'), '', themeChanged, 'theme', teHooks);
    } catch (e) { console.warn('CodeMirror did not load; using a plain text box.', e); ed = null; }
  }
  if (!ed) {
    $('ml-editor').innerHTML = $('ml-theme-editor').innerHTML = '';
    ed = textareaEditor($('ml-editor'), first.text, changed, edHooks);
    te = textareaEditor($('ml-theme-editor'), '', themeChanged, teHooks);
    $('ml-plain').hidden = false;
  }
  stats.editor = ed.kind;
  const editors = { building: ed, theme: te };
  stats.text = tab => editors[tab || 'building'].get();     // for tests: the text in a tab
  const active = () => editors[S.tab];
  layout = setupLayout({ app: $('ml-app'), editor: active, check: () => { S.edited = performance.now(); schedule(0); },
                         reveal: () => { const e = active(); if (e.reveal && e.hasFocus()) e.reveal(); },
                         refresh: () => { for (const e of Object.values(editors)) if (e.view) e.view.requestMeasure(); } });
  stats.layout = layout.state;
  const refReady = fetch(url(manifest.reference)).then(r => r.ok ? r.json() : Promise.reject(new Error('HTTP ' + r.status)))
    .then(data => {
      const ref = new Reference(data);
      pane = makePane($('ml-ref'), ref, paneHooks());
      pane.ref = ref;
      stats.reference = Object.keys(data.words).length;
      pane.show('', '');
      follow();
    }).catch(e => { $('ml-ref').querySelector('.ml-ref-body').textContent = 'The reference could not be loaded: ' + e.message; });

  // ---- tabs
  function showTab(tab) {
    S.tab = tab;
    for (const [k, id] of [['building', 'ml-tab-building'], ['theme', 'ml-tab-theme']]) {
      $(id).setAttribute('aria-selected', String(k === tab));
      $(id).classList.toggle('on', k === tab);
    }
    $('ml-editor').hidden = tab !== 'building';
    $('ml-theme-editor').hidden = tab !== 'theme';
    $('ml-theme-reset').hidden = tab !== 'theme' || !T.edited;
    $('ml-download').textContent = tab === 'theme' ? 'Download .theme' : 'Download';
    const e = editors[tab];
    if (e.view) e.view.requestMeasure();
    if (typeof follow === 'function') follow();
  }
  $('ml-tab-building').onclick = () => showTab('building');
  $('ml-tab-theme').onclick = () => showTab('theme');
  showTab('building');

  // ---- the theme in the Theme tab
  // Mason's order: the building's folder (an example's themes, or the folder's, for a building
  // opened by a module page's link), then the shared themes
  const themeText = name => (S.example && S.example.themes && S.example.themes[name]) ??
    ((manifest.folder_themes || {})[S.file.replace(/\/[^/]*$/, '')] || {})[name] ?? manifest.theme_texts[name];
  function themeLabel() {
    $('ml-theme-name').textContent = T.name + (T.edited ? ' (edited)' : '');
    $('ml-theme-reset').hidden = S.tab !== 'theme' || !T.edited;
  }
  function loadTheme(name) {
    const text = themeText(name);
    T.name = name; T.edited = false;
    T.original = text ?? `# The theme '${name}' is not in this page's download, so it can't be edited here.\n`;
    T.loading = true; te.set(T.original); T.loading = false;
    T.missing = text === undefined;
    themeLabel();
  }
  // an edited theme's text, put back (a saved design, a .theme file)
  function setThemeText(name, text) {
    T.name = name || 'theme';
    const orig = themeText(T.name);
    T.original = orig ?? ''; T.missing = false;
    T.loading = true; te.set(text); T.loading = false;
    T.edited = text !== T.original;
    themeLabel();
  }
  $('ml-theme-reset').onclick = () => { loadTheme(T.name); S.edited = performance.now(); schedule(0); if (designs) designs.changed(); };

  // ---- downloads: nothing is kept on a server; this saves the text as a file
  $('ml-download').onclick = () => {
    const theme = S.tab === 'theme';
    const text = (theme ? te : ed).get();
    const base = S.file ? S.file.split('/').pop().replace(/\.mason(\.ya?ml)?$/, '') : 'building';
    const name = theme ? T.name + '.theme' : base + '.mason.yaml';
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([text], { type: 'text/plain' }));
    a.download = name;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  };

  let send = null;                                // the live worker, once the viewer is up
  // ---- the Reference pane's edits: as typing would, so they are checked and built the same way
  function docUrl() {
    const a = document.querySelector('.md-content a[href*="tools/mason"]');
    return a ? a.getAttribute('href').split('#')[0] : '../../tools/mason/';
  }
  function wordAt(word, scope) {
    const lines = ed.get().split('\n'), c = ed.cursor();
    const entry = entryOf(lines, c.line - 1, scope);
    const e = pane.ref.words[word];
    const names = [word, ...(e.aliases || [])];
    return { lines, entry, at: findKey(lines, entry, names) };
  }
  function paneHooks() {
    return {
      docUrl,
      url: f => url(f),
      has: word => !!wordAt(word, pane.ref.words[word].scope).at,
      valueOf(word, key, choices) {
        const { lines, at } = wordAt(word, pane.ref.words[word].scope);
        return at ? valueOf(lines, at, key, choices) : '';
      },
      async setKey(word, key, value) {
        quietUntil = performance.now() + 500;
        const scope = pane.ref.words[word].scope;
        const { lines, entry, at } = wordAt(word, scope);
        const pad = ' '.repeat(entry.indent);
        if (!at) {                                    // no such line yet: add it
          insertRows(lines, entry, [`${pad}${word}: {${key}: ${value}}`]);
          return true;
        }
        const p = at.p, v = p.value.trim();
        const line = lines[at.line];
        if (!v) {                                     // a mapping on the lines under it
          for (let k = at.line + 1; k <= at.end; k++) {
            const q = parseLine(lines[k]);
            if (q.key === key && q.indent > p.indent) { ed.replaceLines(k + 1, k + 1, [`${' '.repeat(q.indent)}${key}: ${value}${q.comment}`]); return true; }
          }
          const child = at.end > at.line ? parseLine(lines[at.line + 1]).indent : p.indent + 2;
          ed.replaceLines(at.end + 2, at.end + 1, [`${' '.repeat(child)}${key}: ${value}`]);
          return true;
        }
        let map = flowParts(v) ? v : '';
        if (!map) {                                   // a Mason line: its keys, from Mason itself
          if (!S.ready) { status('Python is still starting; try again in a moment.', 'busy'); return false; }
          const r = await send({ type: 'mapping', word, text: v });
          map = r.ok ? r.text : '';
          if (!map) { status(`This ${word} line doesn't split into keys; change it as text.`, 'error'); return false; }
        }
        ed.replaceLines(at.line + 1, at.line + 1, [line.slice(0, p.at) + flowSet(map, key, value) + p.comment]);
        return true;
      },
      async insertExample(word) {
        quietUntil = performance.now() + 500;
        const e = pane.ref.words[word];
        const { lines, entry, at } = wordAt(word, e.scope);
        const pad = ' '.repeat(entry.indent);
        const rows = e.example.yaml.split('\n').map(r => pad + r);
        if (at) ed.replaceLines(at.line + 1, at.end + 1, rows);
        else insertRows(lines, entry, rows);
      },
      opened: () => layout.showDocs(),
      used: () => usedWords(ed.get(), pane.ref),
    };
  }
  // new rows at the end of an entry (a building's, or the top of the file, before 'buildings:')
  function insertRows(lines, entry, rows) {
    if (entry.empty) { ed.replaceLines(entry.buildings + 2, entry.buildings + 1, ['  - name: house', ...rows]); return; }
    let end = entry.end;
    while (end >= entry.start && (!lines[end].trim() || entry.top && lines[end].trim().startsWith('#') && end === entry.end)) end--;
    if (entry.top && end < entry.start) {                 // only notes: after them
      end = -1;
      while (end + 1 < lines.length && lines[end + 1].trim().startsWith('#')) end++;
    }
    ed.replaceLines(end + 2, end + 1, rows);
  }

  // ---- what is being edited, as one design (designs.js saves and opens these)
  const exampleContent = e => ({ building: e.text, file: e.file, title: e.label, theme: '', themeName: '', themeText: null });
  const page = {
    get: () => ({ building: ed.get(), file: S.file, title: S.title, theme: S.theme, themeName: T.name,
                  themeText: T.edited && !T.missing ? te.get() : null }),
    put(c) {
      S.file = c.file || ''; S.title = c.title || 'building';
      const i = S.file ? manifest.examples.findIndex(e => e.file === S.file) : -1;
      S.example = i >= 0 ? manifest.examples[i] : null;
      if (i < 0 && !ex.querySelector('option[value=""]')) ex.add(new Option('Your own building', ''));
      const none = ex.querySelector('option[value=""]');
      if (none) none.text = B.byFile.has(S.file) ? '—' : 'Your own building';   // a style building: its picker names it
      ex.value = i >= 0 ? String(i) : '';         // a building of the visitor's own: no example's name
      markBuilding();
      S.theme = manifest.themes.includes(c.theme) ? c.theme : '';
      th.value = S.theme;
      ed.set(c.building);
      if (c.themeText != null) setThemeText(c.themeName, c.themeText);
      else if (S.theme) loadTheme(S.theme);
      else { const n = c.themeName || T.name; if (n) loadTheme(n); else T.edited = false; }
      themeLabel();
      S.edited = performance.now(); schedule(0);
    },
    // a small picture of the 3D view for the list (the viewer keeps its drawing buffer)
    thumb() {
      try {
        const cv = frame.contentDocument.getElementById('gl');
        if (!cv || cv.width < 16 || cv.height < 16 || !stats.builds) return null;   // none while the 3D view is folded
        const W = 160, H = 120, t = document.createElement('canvas');
        t.width = W; t.height = H;
        const g = t.getContext('2d');
        g.fillStyle = '#ece9e2'; g.fillRect(0, 0, W, H);
        const k = Math.min(W / cv.width, H / cv.height) * 1.15, w = cv.width * k, h = cv.height * k;
        g.drawImage(cv, (W - w) / 2, (H - h) / 2, w, h);
        return t.toDataURL('image/jpeg', 0.75);
      } catch (e) { return null; }
    },
    example: () => ({ name: first.label, content: exampleContent(first) }),
    showTab: tab => showTab(tab),
  };
  ex.onchange = () => { if (ex.value === '') return; const e = manifest.examples[+ex.value]; designs.open(exampleContent(e), { name: e.label }, ''); };
  th.onchange = () => {
    S.theme = th.value;
    if (th.value) loadTheme(th.value);
    else T.edited = false;                    // the file's own theme: loaded once it has built
    themeLabel();
    S.edited = performance.now(); schedule(0);
    designs.changed();
  };
  // what to build with: the picked theme (or the one the file names), and its edited text when edited
  const themeArgs = () => T.edited && !T.missing ? { theme: T.name, themeText: te.get() } : { theme: S.theme, themeText: null };

  // the viewer frame, before the first design is put in (its picture is the list's thumbnail)
  const frame = $('ml-view');
  designs = setupDesigns($('ml-app'), page);
  stats.designs = designs;
  await designs.start();

  // the viewer, in a frame so its page and the site's keep their own styles
  const viewerReady = new Promise(res => { frame.onload = res; });
  frame.src = url(manifest.viewer);
  await viewerReady;

  // the live worker
  send = startWorker();
  status('Starting Python (Pyodide ' + CFG.pyodideVersion + '): the first visit downloads about 13 MB…');
  const t0 = performance.now();
  const init = { type: 'init', pyodide: CFG.pyodide, bundle: url(manifest.bundle), looks: url(manifest.looks), atlas: url(manifest.atlas) };
  const r = await send(init);
  if (!r.ok) { status('Python could not start: ' + r.error, 'error'); return; }
  stats.boot = { ...r.ms, total: Math.round(performance.now() - t0) };
  S.ready = true;
  pyReady();                                      // a style building picked meanwhile opens now
  S.edited = performance.now(); schedule(0);      // what designs.start() put in the editor

  function schedule(ms) {
    clearTimeout(S.timer);
    S.wait = ms;
    if (S.ready) S.timer = setTimeout(build, ms);
  }

  async function build() {
    if (S.busy) { S.again = true; return; }      // one at a time; only the newest text is built next
    S.busy = true; S.again = false;
    const text = ed.get(), edited = S.edited, wait = S.wait;
    status('Checking…', 'busy');
    const res = await send({ type: 'build', text, file: S.file, title: S.title, ...themeArgs() });
    S.busy = false;
    if (S.again) { build(); return; }               // typed meanwhile: this answer is already old
    if (!res.ok) { status('Something went wrong: ' + res.error, 'error'); return; }
    showProblems(res.problems || []);
    if (!res.data) {
      const n = res.problems.length;
      status(n === 1 ? '1 problem: the 3D view shows the last version that built.' :
             n + ' problems: the 3D view shows the last version that built.', 'error');
      return;
    }
    // "As the file says": the Theme tab follows the theme the file names, until it is edited
    const plainName = res.theme.replace(/ \(edited\)$/, '');
    if (!S.theme && !T.edited && plainName !== T.name) loadTheme(plainName);
    res.data.atlas.url = url(manifest.atlas);
    frame.contentWindow.viewer.load(res.data);
    layout.built();
    await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));   // drawn
    const total = Math.round(performance.now() - edited);
    stats.builds++;
    stats.last = { ...res.ms, blocks: res.blocks, theme: res.theme, sinceEdit: total, waited: wait,
                   ids: [...new Set(res.data.palette.map(e => e.id))].sort() };
    status(`${res.blocks} blocks, theme ${res.theme}. ` +
           `Checked in ${res.ms.check} ms, built in ${res.ms.compile} ms; shown ${total} ms after the last change` +
           (wait ? ` (${wait} ms of it waiting for the typing to stop).` : '.'), 'ok');
  }

  function showProblems(list) {
    ed.problems(list.filter(p => p.file === 'building'));
    te.problems(list.filter(p => p.file === 'theme'));
    $('ml-tab-building').classList.toggle('ml-has-problems', list.some(p => p.file === 'building'));
    $('ml-tab-theme').classList.toggle('ml-has-problems', list.some(p => p.file === 'theme'));
    const ul = $('ml-problems');
    ul.innerHTML = '';
    $('ml-problems-head').textContent = list.length ? `Problems (${list.length})` : 'Problems: none';
    for (const p of list) {
      const li = document.createElement('li');
      const where = p.file === 'theme' ? T.name + '.theme' : p.file === 'building' ? 'building' : p.file;
      const tab = p.file === 'theme' ? 'theme' : p.file === 'building' ? 'building' : null;
      const at = document.createElement(p.line && tab ? 'button' : 'span');
      at.className = 'ml-at';
      at.textContent = where + (p.line ? ', line ' + p.line : '');
      if (p.line && tab) at.onclick = () => { showTab(tab); editors[tab].goTo(p.line); };
      li.append(at, document.createTextNode(' ' + p.msg));
      const ln = tab && p.line ? editors[tab].get().split('\n')[p.line - 1] : null;
      const fix = ln != null ? fixOf(p, ln) : null;
      if (fix) {
        const b = document.createElement('button');
        b.type = 'button'; b.className = 'ml-fix'; b.textContent = `Fix: ${fix.text}`;
        b.onclick = () => editors[tab].applyFix(p.line, fix);
        li.append(' ', b);
      }
      ul.appendChild(li);
    }
  }

  // Render now: the house-style picture, in a worker of its own
  let renderSend = null;
  $('ml-render').onclick = async () => {
    const btn = $('ml-render'), out = $('ml-picture'), msg = $('ml-render-status');
    const id = ++S.renderId;
    btn.disabled = true; out.classList.add('ml-loading'); msg.textContent = 'Drawing the picture… (the first one also loads numpy and Pillow)';
    const t = performance.now();
    if (!renderSend) {
      renderSend = startWorker();
      const r = await renderSend(init);
      if (!r.ok) { renderSend = null; done('Could not start Python for the picture: ' + r.error); return; }
    }
    const text = ed.get();
    const res = await renderSend({ type: 'render', text, file: S.file, title: S.title, ...themeArgs() });
    if (id !== S.renderId) return;
    if (!res.ok) { done(res.error); return; }
    const img = $('ml-png');
    if (img.src.startsWith('blob:')) URL.revokeObjectURL(img.src);
    img.src = URL.createObjectURL(new Blob([res.png], { type: 'image/png' }));
    img.hidden = false;
    done(`Drawn in ${((performance.now() - t) / 1000).toFixed(1)} s.`);
    function done(text) { btn.disabled = false; out.classList.remove('ml-loading'); msg.textContent = text; }
  };
  $('ml-render').disabled = false;
}

main().catch(e => { status('The editor stopped: ' + e.message, 'error'); console.error(e); });
