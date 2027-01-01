// The live Mason editor's layout (docs/mason/editor.md; specification in
// docs/tools/site-pages.md, "The live Mason editor").
//
// With a mouse: the editor, the 3D view and the Reference pane side by side
// (Reference closes and opens from the bar); each pane folds to a slim strip
// that opens it again (never all three: the last one open can't fold). On a touch screen (a coarse
// pointer, such as a tablet), bigger text and targets and a key bar for the
// punctuation YAML needs, and:
// - landscape: three columns, editor | 3D | Reference, with dividers to drag;
//   Edit / 3D / Docs widen one column (Edit keeps the Reference beside it),
//   Split shows all three;
// - portrait: the editor full width, the 3D view a picture-in-picture, the
//   Reference a sheet at the bottom (the 3D view shrinks above it in 3D).
// The app is sized to the visible part of the window (window.visualViewport):
// when the on-screen keyboard is up it is pinned over the page in the space
// above the keyboard, with a slim bar and the key bar right above the keys.
// Full screen asks the browser for full screen and hides the site around the
// editor; where full screen is refused it still hides the site (focus mode).
// `?layout=touch` or `?layout=desktop` picks a layout; `?keyboard=overlay`
// tries Chrome's VirtualKeyboard API (the keyboard over the page, its height
// from navigator.virtualKeyboard) instead of the browser resizing the page.

const KEYS = [   // the key bar: [label, action, title]
  ['⇥', 'indent', 'Indent the line'], ['⇤', 'outdent', 'Outdent the line'], ['- ', 'text:- ', 'A list item'],
  [':', 'text::', 'Colon'], ['{ }', 'pair:{}', 'Braces: a mapping on one line'], ['[ ]', 'pair:[]', 'Brackets: a list'],
  [',', 'text:, ', 'Comma'], ['#', 'text:# ', 'A note'], ['↶', 'undo', 'Undo'], ['↷', 'redo', 'Redo'],
  ['◀', 'left', 'Cursor left'], ['▶', 'right', 'Cursor right'],
];
const COLS = { left: 40, right: 35, ref: 25 };     // the landscape columns' default shares
const MIN_COL = 14;                                // no column narrower than this share
const SHORT = 700;                                 // px: under this the bar is one slim row
const KEYBOARD = 120;                              // px: the view this much shorter while typing = a keyboard
const KEEP = 'minecraft-render:mason-live:v1:';    // sessionStorage: the columns and full screen; localStorage: folded panes
const PANES = ['left', 'right', 'ref'];            // the folding panes, as in parts below

export function setupLayout({ app, editor, check, refresh, reveal }) {
  const params = new URLSearchParams(location.search);
  const q = params.get('layout');
  const coarse = matchMedia('(pointer: coarse)');
  const portraitQ = matchMedia('(orientation: portrait)');
  const st = { touch: false, portrait: false, mode: 'split', refOpen: true, sheet: false, kb: false, focus: false, fullscreen: false, short: false };
  const $ = s => app.querySelector(s);
  // Portrait or landscape: the window's shape, except while typing: a keyboard that
  // shrinks the window (interactive-widget=resizes-content) makes a portrait window
  // look landscape, so then the orientation stays as it was (or, if the width
  // changed, the tablet turned, the screen's shape says)
  let lastW = 0;
  function portrait() {
    const w = innerWidth, same = w === lastW;
    lastW = w;
    if (!editing()) return portraitQ.matches;
    return same ? st.portrait : screen.width < screen.height;
  }
  const session = (k, v) => { try { if (v === undefined) return sessionStorage.getItem(KEEP + k); sessionStorage.setItem(KEEP + k, v); } catch (e) { return null; } };
  const local = (k, v) => { try { if (v === undefined) return localStorage.getItem(KEEP + k); localStorage.setItem(KEEP + k, v); } catch (e) { return null; } };
  const vk = navigator.virtualKeyboard;
  const overlay = params.get('keyboard') === 'overlay' && !!vk;
  if (overlay) { vk.overlaysContent = true; vk.addEventListener('geometrychange', () => fit()); }

  // ---- the key bar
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

  // ---- the switcher, Split, Reference and Full screen
  const modes = [...app.querySelectorAll('[data-mode]')];
  for (const b of modes) b.onclick = () => setMode(st.mode === b.dataset.mode && !st.portrait ? 'split' : b.dataset.mode);
  $('#ml-split').onclick = () => setMode(st.mode === 'split' ? 'edit' : 'split');
  // Reference in the bar: opens a closed or folded Reference, closes an open one
  $('#ml-ref-toggle').onclick = () => {
    if (st.refOpen && folds.ref && !st.touch) { folds.ref = false; keepFolds(); apply(); return; }
    st.refOpen = !st.refOpen; if (st.refOpen) { st.sheet = true; folds.ref = false; keepFolds(); } apply();
  };
  $('.ml-ref-close').onclick = () => {
    if (st.touch && st.mode === 'docs') setMode('split'); else { st.refOpen = false; apply(); }
  };
  $('.ml-ref-grab').onclick = () => { st.sheet = !st.sheet; apply(); };
  $('.ml-pip-open').onclick = () => setMode('view');
  $('#ml-full').onclick = () => setFocus(!st.focus, true);

  // ---- folding a pane to a strip (with a mouse): its fold button, or the strip to open it again
  const folds = { left: false, right: false, ref: false };
  try { Object.assign(folds, JSON.parse(local('folds') || '{}')); } catch (e) { /* none folded */ }
  const keepFolds = () => local('folds', JSON.stringify(folds));
  const unfolded = () => PANES.filter(k => !folds[k] && (k !== 'ref' || st.refOpen));
  function setFold(k, on) {
    if (on && unfolded().every(o => o === k)) return;        // the last pane open stays open
    folds[k] = on; keepFolds(); apply();
    const to = app.querySelector(on ? `#ml-${k} > .ml-strip` : `.ml-fold[data-fold="${k}"]`);
    if (to) to.focus();
  }
  for (const b of app.querySelectorAll('.ml-fold')) b.onclick = () => setFold(b.dataset.fold, true);
  for (const k of PANES) app.querySelector(`#ml-${k} > .ml-strip`).onclick = () => setFold(k, false);

  function setMode(m) { st.mode = m; if (m === 'docs') st.refOpen = true; apply(); }
  function showDocs() {
    st.refOpen = true;
    if (folds.ref) { folds.ref = false; keepFolds(); }
    if (st.touch && st.mode === 'view') st.mode = 'split';
    st.sheet = true;
    apply();
  }

  // ---- full screen: the browser's, when it allows it, and the site hidden around the editor
  const root = document.documentElement;
  async function setFocus(on, asked) {
    st.focus = on;
    session('focus', on ? '1' : '0');
    if (on && asked && root.requestFullscreen && !document.fullscreenElement) {
      try { await root.requestFullscreen({ navigationUI: 'hide' }); } catch (e) { /* refused (iOS, headless): focus mode only */ }
    }
    if (!on && document.fullscreenElement && document.exitFullscreen) { try { await document.exitFullscreen(); } catch (e) { /* already out */ } }
    apply(); toTop();
  }
  document.addEventListener('fullscreenchange', () => {
    st.fullscreen = !!document.fullscreenElement;
    if (!st.fullscreen && st.focus && st.wasFull) setFocus(false);   // Esc or the back gesture left full screen: leave it all
    st.wasFull = st.fullscreen;
    fit();
  });
  document.addEventListener('keydown', e => {
    if (e.key !== 'Escape' || !st.focus || document.fullscreenElement) return;
    if (e.target.closest && e.target.closest('.cm-editor, .ml-dpanel, input, textarea, select')) return;
    setFocus(false);
  });

  function apply() {
    st.touch = q === 'touch' || (q !== 'desktop' && coarse.matches);
    st.portrait = portrait();
    const c = app.classList;
    c.toggle('ml-touch', st.touch);
    c.toggle('ml-portrait', st.touch && st.portrait);
    c.toggle('ml-landscape', st.touch && !st.portrait);
    for (const m of ['split', 'edit', 'view', 'docs']) c.toggle('ml-mode-' + m, st.touch && st.mode === m);
    c.toggle('ml-ref-closed', !st.refOpen);
    if (!st.touch && !unfolded().length) { folds.right = false; keepFolds(); }   // e.g. ✕ on the last one open
    const lone = unfolded().length < 2;
    for (const k of PANES) {
      const on = !st.touch && folds[k];
      c.toggle('ml-fold-' + k, on);
      parts[k].classList.toggle('ml-folded', on);
      const b = app.querySelector(`.ml-fold[data-fold="${k}"]`);
      b.disabled = lone && !folds[k];
      b.setAttribute('aria-expanded', String(!on));
      b.title = b.disabled ? 'The last pane open can\'t fold' : b.getAttribute('aria-label') + ' to a strip';
    }
    c.toggle('ml-sheet-open', st.sheet);
    for (const b of modes) {
      const on = st.mode === b.dataset.mode || st.mode === 'split' && b.dataset.mode !== 'docs' && (st.portrait || b.dataset.mode !== 'docs' || st.refOpen);
      b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on));
    }
    $('#ml-split').setAttribute('aria-pressed', String(st.mode === 'split'));
    $('#ml-split').classList.toggle('on', st.mode === 'split');
    const refShown = st.refOpen && (st.touch || !folds.ref);
    $('#ml-ref-toggle').setAttribute('aria-pressed', String(refShown));
    $('#ml-ref-toggle').classList.toggle('on', refShown);
    const full = $('#ml-full');
    full.setAttribute('aria-pressed', String(st.focus));
    full.title = st.focus ? 'Leave full screen' : 'Full screen: only the editor, without the site and the browser around it';
    full.firstChild.textContent = st.focus ? '✕' : '⛶';
    full.querySelector('span').textContent = st.focus ? 'Exit full screen' : 'Full screen';
    document.body.classList.toggle('ml-focus-page', st.touch && st.focus);
    columns();
    fit();
    shrink();
    pip();
    refresh();
  }

  // ---- landscape: the columns and their dividers
  const parts = { left: $('.ml-left'), right: $('.ml-right'), ref: $('.ml-ref') };
  const dividers = [...app.querySelectorAll('.ml-div')];
  const shares = { ...COLS };
  try { Object.assign(shares, JSON.parse(session('cols') || '{}')); } catch (e) { /* the defaults */ }
  let shown = [];
  function visible() {
    if (st.mode === 'view') return ['right'];
    if (st.mode === 'docs') return ['ref'];
    const v = st.mode === 'edit' ? ['left'] : ['left', 'right'];
    if (st.refOpen) v.push('ref');
    return v;
  }
  function columns() {
    const main = $('.ml-main');
    if (!st.touch || st.portrait) {                    // the stylesheet's layout
      main.style.gridTemplateColumns = '';
      for (const el of [...Object.values(parts), ...dividers]) { el.style.gridColumn = ''; el.style.display = ''; }
      shown = [];
      return;
    }
    shown = visible();
    const cols = [];
    shown.forEach((k, i) => { if (i) cols.push('14px'); cols.push(`minmax(0, ${shares[k]}fr)`); });
    main.style.gridTemplateColumns = cols.join(' ');
    for (const [k, el] of Object.entries(parts)) {
      const i = shown.indexOf(k);
      el.style.display = i < 0 ? 'none' : '';
      el.style.gridColumn = i < 0 ? '' : String(2 * i + 1);
    }
    dividers.forEach((d, i) => {
      const on = i < shown.length - 1;
      d.style.display = on ? '' : 'none';
      d.style.gridColumn = on ? String(2 * i + 2) : '';
      d.dataset.a = on ? shown[i] : ''; d.dataset.b = on ? shown[i + 1] : '';
    });
  }
  for (const d of dividers) {
    d.addEventListener('pointerdown', e => {
      if (!d.dataset.a) return;
      e.preventDefault();
      d.setPointerCapture(e.pointerId);
      d.classList.add('on');
      const a = d.dataset.a, b = d.dataset.b;
      const ra = parts[a].getBoundingClientRect(), rb = parts[b].getBoundingClientRect();
      const sum = shares[a] + shares[b], px = ra.width + rb.width;
      const move = ev => {
        const x = Math.min(Math.max(ev.clientX - ra.left, 0), px);
        const total = shown.reduce((t, k) => t + shares[k], 0);
        const min = MIN_COL * total / 100;
        shares[a] = Math.min(Math.max(sum * x / px, min), sum - min);
        shares[b] = sum - shares[a];
        columns();
      };
      const up = () => {
        d.classList.remove('on');
        d.removeEventListener('pointermove', move); d.removeEventListener('pointerup', up); d.removeEventListener('pointercancel', up);
        session('cols', JSON.stringify(shares));
        refresh();
      };
      d.addEventListener('pointermove', move); d.addEventListener('pointerup', up); d.addEventListener('pointercancel', up);
    });
    d.addEventListener('dblclick', () => { Object.assign(shares, COLS); session('cols', JSON.stringify(shares)); columns(); refresh(); });
  }

  // ---- the keyboard: the app as tall as what is visible above it
  const tallest = { portrait: 0, landscape: 0 };     // the visible height seen with no keyboard up
  const editing = () => {
    const a = document.activeElement;
    return !!a && app.contains(a) && (a.isContentEditable || a.tagName === 'TEXTAREA' ||
      a.tagName === 'INPUT' && /^(text|search|)$/.test(a.type));
  };
  const holder = document.createElement('div');      // keeps the page's length while the app is pinned
  holder.className = 'ml-holder';
  function fit() {
    const vv = window.visualViewport;
    if (!st.touch) {
      app.style.removeProperty('--ml-h');
      unpin(); app.classList.remove('ml-kb', 'ml-short');
      return;
    }
    if (portrait() !== st.portrait) { apply(); return; }    // turned (apply fits again)
    const o = st.portrait ? 'portrait' : 'landscape';
    const kbPx = overlay && vk.boundingRect ? vk.boundingRect.height : 0;
    const seen = vv ? vv.height : innerHeight;
    const typing = editing();
    if (!typing && !kbPx) tallest[o] = Math.max(tallest[o], seen);
    else tallest[o] = Math.max(tallest[o], innerHeight > seen + KEYBOARD ? innerHeight : 0);
    const was = st.kb;
    st.kb = typing && (kbPx > 0 || tallest[o] - seen > KEYBOARD);
    const h = Math.round(seen - kbPx);
    st.short = h < SHORT;
    const c = app.classList;
    c.toggle('ml-kb', st.kb);
    c.toggle('ml-short', st.short);
    if (st.kb || st.focus) pin(vv, h); else unpin();
    // the panes: what is left of the app under the bar (and the status line, when shown)
    const header = document.querySelector('.md-header');
    const top = st.kb || st.focus ? 0 : (header ? header.getBoundingClientRect().height : 0);
    const status = $('.ml-status');
    const used = $('.ml-bar').offsetHeight + (status.offsetParent ? status.offsetHeight : 0) + (st.kb || st.focus ? 16 : 24);
    app.style.setProperty('--ml-h', Math.max(160, Math.round(h - top - used)) + 'px');
    requestAnimationFrame(() => { under(); shrink(); if (was !== st.kb) pip(); refresh(); if (reveal) reveal(); });
  }
  function pin(vv, h) {
    if (!app.classList.contains('ml-pinned')) {
      holder.style.height = app.offsetHeight + 'px';
      app.before(holder);
      app.classList.add('ml-pinned');
    }
    app.style.top = (vv ? Math.round(vv.offsetTop) : 0) + 'px';
    app.style.left = (vv ? Math.round(vv.offsetLeft) : 0) + 'px';
    app.style.width = (vv ? Math.round(vv.width) : innerWidth) + 'px';
    app.style.height = h + 'px';
  }
  function unpin() {
    if (!app.classList.contains('ml-pinned')) return;
    app.classList.remove('ml-pinned');
    for (const p of ['top', 'left', 'width', 'height']) app.style[p] = '';
    holder.remove();
  }
  // where the sheet over the editor stops: above the key bar and what is under the editor
  function under() {
    const main = $('.ml-main').getBoundingClientRect(), ed = $('.ml-left .ml-editor:not([hidden])');
    const edTop = ed ? ed.getBoundingClientRect().top : main.top;
    let top = main.bottom;
    for (const el of app.querySelectorAll('.ml-left > :not(.ml-editor):not([hidden])')) {   // what is under the editor
      const r = el.getBoundingClientRect();
      if (r.height > 0 && r.top > edTop) top = Math.min(top, r.top);
    }
    app.style.setProperty('--ml-under', Math.max(0, Math.round(main.bottom - top)) + 'px');
  }

  // ---- portrait: the sheet takes its height off the editor (Split, Edit) or the 3D view (3D)
  const sheet = parts.ref;
  function shrink() {
    const p = st.touch && st.portrait && st.refOpen;
    const below = p && st.mode === 'view', over = p && (st.mode === 'split' || st.mode === 'edit');
    app.classList.toggle('ml-shrink', below);
    app.classList.toggle('ml-over', over);
    app.style.setProperty('--ml-sheet', below || over ? Math.round(sheet.getBoundingClientRect().height + 6) + 'px' : '0px');
  }
  if (window.ResizeObserver) new ResizeObserver(() => shrink()).observe(sheet);
  // the viewer's own panel hides where the view is small: the picture-in-picture, and while typing
  function pip() {
    try {
      const body = frameEl.contentDocument.body;
      body.classList.toggle('ml-pip', st.touch && (st.portrait && st.mode === 'split' || st.kb));
      frameEl.contentWindow.dispatchEvent(new Event('resize'));
    } catch (e) { /* not loaded yet: apply() runs again when it has */ }
  }

  // When the view's shape changes (columns, the keyboard, the sheet, the
  // picture-in-picture) the camera moves so the building fits: the viewer's
  // lens is fixed top to bottom, so what fits across goes with the view's
  // width over its height. FIT_ASPECT is about where an iso view of a build is
  // as wide as it is tall. The distance is the viewer's own framing (for a
  // view at least that wide) times max(1, FIT_ASPECT * height / width); the
  // visitor's own zoom and the angle are kept, as the change is a ratio.
  const FIT_ASPECT = 1.1;
  const frameEl = $('#ml-view');
  let k = 0, watched = null;
  const viewRect = () => { const w = frameEl.contentWindow, el = w && w.document && w.document.getElementById('view'); return el ? el.getBoundingClientRect() : null; };
  const fitOf = r => r && r.width > 0 && r.height > 0 ? Math.max(1, FIT_ASPECT * r.height / r.width) : 0;
  function refit() {
    const w = frameEl.contentWindow, v = w && w.viewer;
    if (!v || !v.camera || !v.camera.dist || !k) return;
    const f = fitOf(viewRect());
    if (!f || Math.abs(f - k) < 1e-3) return;
    v.camera.dist *= f / k;
    k = f;
    v.draw();
  }
  function watch() {
    const w = frameEl.contentWindow, el = w && w.document && w.document.getElementById('view');
    if (!el || el === watched || !w.ResizeObserver) return;
    watched = el;
    new w.ResizeObserver(refit).observe(el);
  }
  frameEl.addEventListener('load', () => { k = 0; watch(); apply(); });
  // built(): a build was shown; on the first, the viewer framed it (backing off by
  // (h/w)^0.75 on a tall view), and this puts it at this file's framing instead
  const built = () => {
    watch();
    if (k) return;
    const v = frameEl.contentWindow.viewer, r = viewRect(), f = fitOf(r);
    if (!v || !v.camera || !f) return;
    const own = Math.pow(Math.max(1, r.height / r.width), 0.75);
    v.camera.dist *= f / own;
    k = f;
    v.draw();
  };

  function toTop() {
    if (!st.touch || st.kb || st.focus) return;
    const header = document.querySelector('.md-header');
    const top = header ? header.getBoundingClientRect().height : 0;
    window.scrollTo({ top: app.getBoundingClientRect().top + window.scrollY - top - 4 });
  }
  const again = () => { apply(); toTop(); };
  coarse.addEventListener('change', again);
  portraitQ.addEventListener('change', again);

  addEventListener('resize', () => fit());
  if (window.visualViewport) { visualViewport.addEventListener('resize', () => fit()); visualViewport.addEventListener('scroll', () => { if (st.kb || st.focus) fit(); }); }
  // the keyboard comes and goes with the focus; the viewport events follow a moment later
  app.addEventListener('focusin', () => { fit(); setTimeout(fit, 350); });
  app.addEventListener('focusout', () => setTimeout(fit, 100));
  st.focus = session('focus') === '1';        // the choice is kept for the session (full screen itself needs a tap)
  apply();
  toTop();
  return { state: st, showDocs, setMode, apply, built, fit, setFocus };
}
