// The live Mason editor (docs/mason/editor.md; specification in
// docs/tools/site-pages.md, "The live Mason editor").
//
// Two tabs: the building, and the theme it is built in. The theme picker
// loads a theme's text into the Theme tab; an edited theme is built in its
// place (the worker writes it beside the building as <name>-live.theme).
//
// Type Mason; 300 ms after the typing stops a Web Worker (worker.js) runs
// Mason's own check, underlines each mistake and lists it, and, when the
// check passes, compiles the building and shows it in the library's 3D
// viewer (blockrender/viewer.html, in the frame), keeping the camera where it
// was. The theme picker builds again in another theme. "Render now" draws the
// house-style picture in a second worker, so the live view never waits for it.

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

async function codeMirrorEditor(parent, text, onChange) {
  const [{ EditorView, basicSetup }, { StreamLanguage }, lint] = await Promise.all([
    import('codemirror'), import('@codemirror/language'), import('@codemirror/lint')]);
  const view = new EditorView({
    doc: text, parent,
    extensions: [basicSetup, masonLanguage(StreamLanguage), lint.lintGutter(), EditorView.lineWrapping,
                 EditorView.updateListener.of(u => { if (u.docChanged) onChange(); })],
  });
  return {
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
    },
    goTo(n) {
      const line = view.state.doc.line(Math.min(Math.max(1, n), view.state.doc.lines));
      view.dispatch({ selection: { anchor: line.from, head: line.to }, scrollIntoView: true });
      view.focus();
    },
    view,
  };
}

function textareaEditor(parent, text, onChange) {
  const ta = document.createElement('textarea');
  ta.className = 'ml-textarea'; ta.spellcheck = false; ta.value = text;
  ta.setAttribute('aria-label', 'Mason text');
  ta.addEventListener('input', onChange);
  parent.appendChild(ta);
  return {
    kind: 'textarea',
    get: () => ta.value,
    set: t => { ta.value = t; onChange(); },
    problems(list) { ta.classList.toggle('ml-bad', list.length > 0); },
    goTo(n) {
      const rows = ta.value.split('\n'); let at = 0;
      for (let i = 0; i < Math.min(n - 1, rows.length); i++) at += rows[i].length + 1;
      ta.focus(); ta.setSelectionRange(at, at + (rows[n - 1] || '').length);
    },
  };
}

// ------------------------------------------------------------ the page
// Mason lines are never indented; the YAML form has 'buildings:', indented keys or {…} values
const looksYaml = t => /^buildings[ \t]*:/m.test(t) || /^[ \t]+[^ \t#\r\n]/m.test(t) || /:[ \t]*[{\[]/.test(t);

async function main() {
  status('Loading…');
  const manifest = await (await fetch(CFG.base + 'manifest.json', { cache: 'no-cache' })).json();
  const url = f => new URL(f, CFG.base).href;
  const S = {                                   // what is being edited
    file: '', form: 'lines', theme: '', title: 'building', example: null, tab: 'building',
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

  const changed = () => { S.edited = performance.now(); schedule(DEBOUNCE_MS); };
  const themeChanged = () => {
    if (T.loading) return;
    T.edited = te.get() !== T.original;
    themeLabel();
    changed();
  };
  const first = manifest.examples[0] || { file: '', label: 'building', text: 'box: 7 wide, 5 deep, 4 tall\n', themes: {} };
  let ed = null, te = null;
  if (CFG.codemirror) {
    try {
      ed = await codeMirrorEditor($('ml-editor'), first.text, changed);
      te = await codeMirrorEditor($('ml-theme-editor'), '', themeChanged);
    } catch (e) { console.warn('CodeMirror did not load; using a plain text box.', e); ed = null; }
  }
  if (!ed) {
    $('ml-editor').innerHTML = $('ml-theme-editor').innerHTML = '';
    ed = textareaEditor($('ml-editor'), first.text, changed);
    te = textareaEditor($('ml-theme-editor'), '', themeChanged);
    $('ml-plain').hidden = false;
  }
  stats.editor = ed.kind;
  const editors = { building: ed, theme: te };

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
  }
  $('ml-tab-building').onclick = () => showTab('building');
  $('ml-tab-theme').onclick = () => showTab('theme');
  showTab('building');

  // ---- the theme in the Theme tab
  const themeText = name => (S.example && S.example.themes && S.example.themes[name]) ?? manifest.theme_texts[name];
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
  $('ml-theme-reset').onclick = () => { loadTheme(T.name); S.edited = performance.now(); schedule(0); };

  // ---- downloads: nothing is kept on a server; this saves the text as a file
  $('ml-download').onclick = () => {
    const theme = S.tab === 'theme';
    const text = (theme ? te : ed).get();
    const base = S.file ? S.file.split('/').pop().replace(/\.mason(\.ya?ml)?$/, '') : 'building';
    const name = theme ? T.name + '.theme' : base + (formOf(ed.get()) === 'yaml' ? '.mason.yaml' : '.mason');
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([text], { type: 'text/plain' }));
    a.download = name;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  };

  function pick(e) {
    S.example = e; S.file = e.file; S.title = e.label;
    S.form = /\.mason\.ya?ml$/.test(e.file) ? 'yaml' : 'lines';
    $('ml-form').value = 'auto';
    ed.set(e.text);
    S.edited = performance.now();
    schedule(0);
  }
  ex.onchange = () => pick(manifest.examples[+ex.value]);
  th.onchange = () => {
    S.theme = th.value;
    if (th.value) loadTheme(th.value);
    else T.edited = false;                    // the file's own theme: loaded once it has built
    themeLabel();
    S.edited = performance.now(); schedule(0);
  };
  $('ml-form').onchange = () => schedule(0);
  const formOf = text => { const f = $('ml-form').value; return f === 'auto' ? (looksYaml(text) ? 'yaml' : 'lines') : f; };
  // what to build with: the picked theme (or the one the file names), and its edited text when edited
  const themeArgs = () => T.edited && !T.missing ? { theme: T.name, themeText: te.get() } : { theme: S.theme, themeText: null };

  // the viewer, in a frame so its page and the site's keep their own styles
  const frame = $('ml-view');
  const viewerReady = new Promise(res => { frame.onload = res; });
  frame.src = url(manifest.viewer);
  await viewerReady;

  // the live worker
  const send = startWorker();
  status('Starting Python (Pyodide ' + CFG.pyodideVersion + '): the first visit downloads about 13 MB…');
  const t0 = performance.now();
  const init = { type: 'init', pyodide: CFG.pyodide, bundle: url(manifest.bundle), looks: url(manifest.looks), atlas: url(manifest.atlas) };
  const r = await send(init);
  if (!r.ok) { status('Python could not start: ' + r.error, 'error'); return; }
  stats.boot = { ...r.ms, total: Math.round(performance.now() - t0) };
  S.ready = true;
  pick(first);

  function schedule(ms) {
    clearTimeout(S.timer);
    S.wait = ms;
    if (S.ready) S.timer = setTimeout(build, ms);
  }

  async function build() {
    if (S.busy) { S.again = true; return; }      // one at a time; only the newest text is built next
    S.busy = true; S.again = false;
    const text = ed.get(), form = formOf(text), edited = S.edited, wait = S.wait;
    S.form = form;
    status('Checking…', 'busy');
    const res = await send({ type: 'build', text, form, file: S.file, title: S.title, ...themeArgs() });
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
    await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));   // drawn
    const total = Math.round(performance.now() - edited);
    stats.builds++;
    stats.last = { ...res.ms, blocks: res.blocks, theme: res.theme, sinceEdit: total, waited: wait, form,
                   ids: [...new Set(res.data.palette.map(e => e.id))].sort() };
    status(`${res.blocks} blocks, theme ${res.theme}, ${form === 'yaml' ? 'YAML form' : 'Mason lines'}. ` +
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
      ul.appendChild(li);
    }
  }

  // Mason lines <-> YAML form
  $('ml-convert').onclick = async () => {
    const text = ed.get(), form = formOf(text);
    const res = await send({ type: 'convert', text, form });
    if (!res.ok || res.problems) { showProblems(res.problems || [{ line: null, msg: res.error, file: 'building' }]); return; }
    $('ml-form').value = 'auto';
    showTab('building');
    ed.set(res.text);
    S.edited = performance.now();
    schedule(0);
  };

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
    const res = await renderSend({ type: 'render', text, form: formOf(text), file: S.file, title: S.title, ...themeArgs() });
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
