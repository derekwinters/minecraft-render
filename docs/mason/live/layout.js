// The live Mason editor's layout (docs/mason/editor.md; specification in
// docs/tools/site-pages.md, "The live Mason editor").
//
// With a mouse: the editor, the 3D view and the Reference pane side by side
// (Reference closes and opens from the bar). On a touch screen (a coarse
// pointer, such as a tablet): an Edit / 3D / Docs switcher and a Split toggle
// (Edit and 3D together), bigger text and targets, a key bar for the
// punctuation YAML needs, and the Reference as a sheet at the bottom, the 3D
// view shrinking to the space above it; in portrait the 3D view is a
// picture-in-picture over the editor. The app fills the visible height (window.visualViewport), so the key bar sits
// above the on-screen keyboard. `?layout=touch` or `?layout=desktop` picks one.

const KEYS = [   // the key bar: [label, action, title]
  ['⇥', 'indent', 'Indent the line'], ['⇤', 'outdent', 'Outdent the line'], ['- ', 'text:- ', 'A list item'],
  [':', 'text::', 'Colon'], ['{ }', 'pair:{}', 'Braces: a mapping on one line'], ['[ ]', 'pair:[]', 'Brackets: a list'],
  [',', 'text:, ', 'Comma'], ['#', 'text:# ', 'A note'], ['↶', 'undo', 'Undo'], ['↷', 'redo', 'Redo'],
  ['◀', 'left', 'Cursor left'], ['▶', 'right', 'Cursor right'],
];

export function setupLayout({ app, editor, check, refresh }) {
  const q = new URLSearchParams(location.search).get('layout');
  const coarse = matchMedia('(pointer: coarse)');
  const portraitQ = matchMedia('(orientation: portrait)');
  const st = { touch: false, portrait: false, mode: 'split', refOpen: true, sheet: false };
  const $ = s => app.querySelector(s);

  // the key bar
  const bar = $('.ml-keybar');
  bar.innerHTML = '';
  for (const [label, act, title] of KEYS) bar.append(button(label, act, title));
  const gap = document.createElement('span'); gap.className = 'ml-gap'; bar.append(gap);
  bar.append(button('Check now', 'check', 'Check and build now', 'ml-go'));
  function button(label, act, title, cls) {
    const b = document.createElement('button');
    b.type = 'button'; b.textContent = label; b.title = title; b.dataset.k = act;
    if (cls) b.className = cls;
    return b;
  }
  // a key bar button never takes the focus, so the keyboard stays up
  bar.addEventListener('pointerdown', e => { if (e.target.closest('button')) e.preventDefault(); });
  bar.addEventListener('mousedown', e => { if (e.target.closest('button')) e.preventDefault(); });
  bar.addEventListener('click', e => {
    const b = e.target.closest('button');
    if (!b) return;
    const k = b.dataset.k, ed = editor();
    if (k === 'check') return check();
    if (!ed.hasFocus()) ed.focus();
    if (k.startsWith('text:')) ed.insert(k.slice(5));
    else if (k.startsWith('pair:')) ed.insert(k.slice(5), 1);
    else ed.command(k);
  });

  // the switcher, Split and Reference
  const modes = [...app.querySelectorAll('[data-mode]')];
  for (const b of modes) b.onclick = () => setMode(b.dataset.mode);
  $('#ml-split').onclick = () => setMode(st.mode === 'split' ? 'edit' : 'split');
  $('#ml-ref-toggle').onclick = () => { st.refOpen = !st.refOpen; if (st.refOpen) st.sheet = true; apply(); };
  $('.ml-ref-close').onclick = () => {
    if (st.touch && st.mode === 'docs') setMode('split'); else { st.refOpen = false; apply(); }
  };
  $('.ml-ref-grab').onclick = () => { st.sheet = !st.sheet; apply(); };
  $('.ml-pip-open').onclick = () => setMode('view');

  function setMode(m) { st.mode = m; if (m === 'docs') st.refOpen = true; apply(); }
  function showDocs() {
    st.refOpen = true;
    if (st.touch && st.mode === 'view') st.mode = 'split';
    st.sheet = true;
    apply();
  }

  function apply() {
    st.touch = q === 'touch' || (q !== 'desktop' && coarse.matches);
    st.portrait = portraitQ.matches;
    const c = app.classList;
    c.toggle('ml-touch', st.touch);
    c.toggle('ml-portrait', st.touch && st.portrait);
    for (const m of ['split', 'edit', 'view', 'docs']) c.toggle('ml-mode-' + m, st.touch && st.mode === m);
    c.toggle('ml-ref-closed', !st.refOpen);
    c.toggle('ml-sheet-open', st.sheet);
    for (const b of modes) {
      const on = st.mode === b.dataset.mode || st.mode === 'split' && b.dataset.mode !== 'docs';
      b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on));
    }
    $('#ml-split').setAttribute('aria-pressed', String(st.mode === 'split'));
    $('#ml-split').classList.toggle('on', st.mode === 'split');
    $('#ml-ref-toggle').setAttribute('aria-pressed', String(st.refOpen));
    $('#ml-ref-toggle').classList.toggle('on', st.refOpen);
    shrink();
    try {                                          // the viewer's own panel hides in the picture-in-picture
      const body = app.querySelector('#ml-view').contentDocument.body;
      body.classList.toggle('ml-pip', st.touch && st.portrait && st.mode === 'split');
      app.querySelector('#ml-view').contentWindow.dispatchEvent(new Event('resize'));
    } catch (e) { /* not loaded yet: apply() runs again when it has */ }
    fit();
    refresh();
  }

  // the 3D view shrinks to the space above the sheet when the sheet is under it
  // (Split in landscape, and 3D), so the whole building stays in sight; the
  // viewer's own ResizeObserver resizes its canvas and keeps the camera
  const sheet = $('.ml-ref');
  function under() {
    return st.touch && st.refOpen && (st.mode === 'view' || st.mode === 'split' && !st.portrait);
  }
  function shrink() {
    const on = under();
    app.classList.toggle('ml-shrink', on);
    app.style.setProperty('--ml-sheet', on ? Math.round(sheet.getBoundingClientRect().height + 6) + 'px' : '0px');
  }
  if (window.ResizeObserver) new ResizeObserver(shrink).observe(sheet);

  // When the view's shape changes (the sheet, Split, 3D, the picture-in-picture),
  // the camera backs off so the building still fits across a narrower view: the
  // viewer's lens is fixed top to bottom, so what fits across goes with the
  // view's width over its height. FIT_ASPECT is about where an iso view of a
  // build is as wide as it is tall. The camera never comes in closer than the
  // first build put it, and its angle (and any zoom of the visitor's) is kept.
  const FIT_ASPECT = 1.1;
  const frameEl = app.querySelector('#ml-view');
  let fit0 = 0, mult = 1, watched = null;
  const fitOf = el => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 ? Math.max(1, FIT_ASPECT * r.height / r.width) : 0; };
  function refit() {
    const w = frameEl.contentWindow, v = w && w.viewer, el = w && w.document.getElementById('view');
    if (!v || !v.camera || !el || !v.camera.dist || !fit0) return;
    const f = fitOf(el);
    if (!f) return;
    const next = Math.max(1, f / fit0);
    if (Math.abs(next - mult) < 1e-3) return;
    v.camera.dist *= next / mult;
    mult = next;
    v.draw();
  }
  function watch() {
    const w = frameEl.contentWindow, el = w && w.document && w.document.getElementById('view');
    if (!el || el === watched || !w.ResizeObserver) return;
    watched = el;
    new w.ResizeObserver(refit).observe(el);
  }
  frameEl.addEventListener('load', () => { fit0 = 0; mult = 1; watch(); });

  // the app as tall as what is visible under the site's header, the keyboard taken off
  function fit() {
    if (!st.touch) { app.style.removeProperty('--ml-h'); return; }
    const vv = window.visualViewport;
    const h = vv ? vv.height : innerHeight;
    const header = document.querySelector('.md-header');
    const top = header ? header.getBoundingClientRect().height : 0;
    const used = $('.ml-bar').offsetHeight + $('.ml-status').offsetHeight + 24;
    app.style.setProperty('--ml-h', Math.max(320, Math.round(h - top - used)) + 'px');
    // the sheet over the editor stops above the key bar and the problems under it
    requestAnimationFrame(() => {
      const main = $('.ml-main').getBoundingClientRect(), ed = editor().view ? editor().view.dom.getBoundingClientRect()
        : $('.ml-left .ml-editor:not([hidden])').getBoundingClientRect();
      app.style.setProperty('--ml-under', Math.max(0, Math.round(main.bottom - ed.bottom)) + 'px');
    });
  }
  function toTop() {
    if (!st.touch) return;
    const header = document.querySelector('.md-header');
    const top = header ? header.getBoundingClientRect().height : 0;
    window.scrollTo({ top: app.getBoundingClientRect().top + window.scrollY - top - 4 });
  }
  const again = () => { apply(); toTop(); };
  coarse.addEventListener('change', again);
  portraitQ.addEventListener('change', again);
  addEventListener('resize', fit);
  if (window.visualViewport) visualViewport.addEventListener('resize', () => { fit(); refresh(); });
  app.querySelector('#ml-view').addEventListener('load', () => apply());
  apply();
  toTop();
  // built(): a build was shown; the first one sets the camera, which the fit starts from
  const built = () => {
    watch();
    if (!fit0) { const el = frameEl.contentWindow.document.getElementById('view'); fit0 = el ? fitOf(el) : 0; mult = 1; }
  };
  return { state: st, showDocs, setMode, apply, built };
}
