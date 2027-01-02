// The live Mason editor's saved designs (docs/mason/editor.md, "Saving your
// designs"; specification in docs/tools/site-pages.md, "The live Mason editor").
//
// Everything stays in this browser: there is no server. A design is the
// building's YAML, the theme picked, and the Theme tab's text when it was
// edited. This file keeps them in localStorage (each design a key of its own,
// under a prefix of this site's and a format version, since every site on the
// same github.io host shares one storage), keeps a working copy as the
// visitor types so a reload loses nothing, reads and writes files (a
// building, a theme, a backup of every design), and packs a design into a
// share link's #fragment, which a browser never sends to the server.
//
// localStorage rather than IndexedDB: a design is a few kB of text, the
// working copy must be written as the page closes (synchronously), and a
// key per design keeps one design's damage from touching another.

export const PREFIX = 'minecraft-render:mason-live:v1:';
export const FORMAT = 1;                         // the "v" of every record written here
const KEY = { design: id => PREFIX + 'design:' + id, thumb: id => PREFIX + 'thumb:' + id,
              working: PREFIX + 'working', previous: PREFIX + 'previous' };
const AUTOSAVE_MS = 800;
const LONG_LINK = 8000;                          // characters: past this some apps cut a link
const BACKUP = 'minecraft-render/mason-live-backup';

// ------------------------------------------------------------ the format
// content: {building, file, title, theme, themeName, themeText}; themeText is
// null unless the Theme tab was edited. A stored design is the content and
// {v, id, name, created, changed} (times in ms since 1970).
const CONTENT = ['building', 'file', 'title', 'theme', 'themeName', 'themeText'];
export function contentOf(o) {
  const c = {};
  for (const k of CONTENT) c[k] = o[k] ?? (k === 'themeText' ? null : '');
  if (typeof c.building !== 'string') throw new Error('no building text');
  for (const k of CONTENT) if (c[k] !== null && typeof c[k] !== 'string') c[k] = String(c[k]);
  return c;
}
// What makes two designs the same to a visitor (the file and title are where it came from).
export function fingerprint(c) {
  const s = JSON.stringify([c.building, c.theme || '', c.themeText == null ? null : [c.themeName, c.themeText]]);
  let h = 0x811c9dc5;
  for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0; }
  return h.toString(36) + ':' + s.length;
}
// A record read back -> a record in this format, or null. A later format adds its
// own steps here; a record from a newer page than this one is left alone.
export function migrate(rec) {
  if (!rec || typeof rec !== 'object' || typeof rec.v !== 'number' || rec.v > FORMAT) return null;
  return rec;
}
const newId = () => 'd' + Date.now().toString(36) + Math.random().toString(36).slice(2, 7);

// ------------------------------------------------------------ storage
// Every call catches its own errors: a full or missing storage never stops the editor.
export class Store {
  constructor(storage) {
    try {
      this.s = storage === undefined ? window.localStorage : storage;
      const k = PREFIX + 'probe';
      this.s.setItem(k, '1'); this.s.removeItem(k);
      this.ok = true;
    } catch (e) { this.ok = false; this.why = e; }
  }
  read(key) {
    if (!this.ok) return null;
    try { const t = this.s.getItem(key); return t == null ? null : migrate(JSON.parse(t)); } catch (e) { return null; }
  }
  // -> true, or throws (QuotaExceededError when full)
  write(key, value) { if (!this.ok) throw this.why || new Error('storage unavailable'); this.s.setItem(key, JSON.stringify(value)); return true; }
  remove(key) { try { if (this.ok) this.s.removeItem(key); } catch (e) { /* gone already */ } }
  keys(prefix) {
    const out = [];
    if (!this.ok) return out;
    try { for (let i = 0; i < this.s.length; i++) { const k = this.s.key(i); if (k && k.startsWith(prefix)) out.push(k); } } catch (e) { /* none */ }
    return out;
  }
  list() {
    return this.keys(PREFIX + 'design:').map(k => this.read(k)).filter(d => d && d.id && typeof d.building === 'string')
      .sort((a, b) => (b.changed || 0) - (a.changed || 0));
  }
  get(id) { return this.read(KEY.design(id)); }
  thumb(id) { const t = this.read(KEY.thumb(id)); return t && t.src; }
  // a design, then its picture (a picture that doesn't fit is left out, not the design)
  put(d, thumb) {
    this.write(KEY.design(d.id), d);
    if (thumb) { try { this.write(KEY.thumb(d.id), { v: FORMAT, src: thumb }); } catch (e) { this.remove(KEY.thumb(d.id)); } }
  }
  drop(id) { this.remove(KEY.design(id)); this.remove(KEY.thumb(id)); }
}
export const isQuota = e => !!e && (e.name === 'QuotaExceededError' || e.name === 'NS_ERROR_DOM_QUOTA_REACHED' || e.code === 22 || e.code === 1014);

// ------------------------------------------------------------ share links
// #design=1z.<base64url of the deflate-raw'd JSON>, or 1j.<base64url of the JSON>
// where the browser can't compress. The fragment never reaches the server.
const b64url = bytes => { let s = ''; for (let i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
                          return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); };
const unb64url = s => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0));
async function through(bytes, stream) {
  const out = new Response(new Blob([bytes]).stream().pipeThrough(stream));
  return new Uint8Array(await out.arrayBuffer());
}
export async function encodeShare(name, c) {
  const o = { v: FORMAT, n: name, b: c.building, f: c.file, t: c.theme };
  if (c.themeText != null) { o.tn = c.themeName; o.tt = c.themeText; }
  const raw = new TextEncoder().encode(JSON.stringify(o));
  if (typeof CompressionStream === 'function') {
    try { return '1z.' + b64url(await through(raw, new CompressionStream('deflate-raw'))); } catch (e) { /* plain below */ }
  }
  return '1j.' + b64url(raw);
}
// -> {name, content}; throws with a message a visitor can read
export async function decodeShare(code) {
  const m = /^(\d+)([zj])\.([A-Za-z0-9_-]+)$/.exec(code || '');
  if (!m) throw new Error('the link is not a design link, or it was cut short');
  if (+m[1] > FORMAT) throw new Error('the link was made by a newer version of this page');
  let bytes;
  try { bytes = unb64url(m[3]); } catch (e) { throw new Error('the link was cut short or changed'); }
  if (m[2] === 'z') {
    if (typeof DecompressionStream !== 'function') throw new Error("this browser can't open compressed links; try another browser");
    try { bytes = await through(bytes, new DecompressionStream('deflate-raw')); } catch (e) { throw new Error('the link was cut short or changed'); }
  }
  let o;
  try { o = JSON.parse(new TextDecoder().decode(bytes)); } catch (e) { throw new Error('the link was cut short or changed'); }
  if (!o || typeof o.b !== 'string') throw new Error('the link holds no building');
  return { name: typeof o.n === 'string' && o.n ? o.n : 'Shared design',
           content: contentOf({ building: o.b, file: o.f, theme: o.t, themeName: o.tn, themeText: o.tt ?? null }) };
}

// ------------------------------------------------------------ small helpers
const el = (tag, props = {}, ...kids) => {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (k === 'class') e.className = v; else if (k === 'text') e.textContent = v;
    else if (k.startsWith('on')) e[k] = v; else if (v !== false && v != null) e.setAttribute(k, v === true ? '' : v);
  }
  e.append(...kids.filter(k => k != null));
  return e;
};
export function when(t, now = Date.now()) {
  const s = Math.round((now - t) / 1000);
  if (s < 45) return 'just now';
  if (s < 3600) return Math.max(1, Math.round(s / 60)) + ' min ago';
  const d = new Date(t), today = new Date(now);
  const hm = d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  if (d.toDateString() === today.toDateString()) return 'today ' + hm;
  return d.toLocaleDateString([], { day: 'numeric', month: 'short', year: d.getFullYear() === today.getFullYear() ? undefined : 'numeric' }) + ' ' + hm;
}
export const slug = s => (s || 'design').trim().replace(/[^\w.-]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 60) || 'design';
function download(name, text, type = 'text/plain') {
  const a = el('a', { download: name });
  a.href = URL.createObjectURL(new Blob([text], { type }));
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
const readFile = f => new Promise((res, rej) => { const r = new FileReader(); r.onload = () => res(String(r.result)); r.onerror = () => rej(r.error); r.readAsText(f); });

// ------------------------------------------------------------ the panel
// page: {get() -> content, put(content), thumb() -> data URL or null, example() ->
// {name, content} (the first example), status(text, kind), showTab(tab)}
export function setupDesigns(app, page) {
  const store = new Store();
  const $ = s => app.querySelector(s);
  // what is open: a saved design (id) or not (id null); base: the fingerprint it was opened or saved at
  const cur = { id: null, name: '', base: null, saved: 0 };
  let timer = 0, warned = false, asked = false;
  const dirty = () => cur.base !== fingerprint(page.get());

  // ---- the bar: the design's name, a dot when it has unsaved changes, and Save
  const nameEl = $('#ml-designs .ml-dname'), dot = $('#ml-designs .ml-dirty');
  function mark() {
    const d = dirty();
    nameEl.textContent = cur.name || 'Designs';
    dot.hidden = !d;
    $('#ml-designs').title = (cur.id ? `'${cur.name}', saved in this browser` : `'${cur.name}', not saved yet`) +
      (d ? ' (unsaved changes)' : '') + '. Open My designs to save, open or share.';
    app.classList.toggle('ml-unsaved', d);
    if (!panel.hidden) renderHead();
  }

  // ---- the toast: one at a time, with an action (Undo, Bring back)
  const toastEl = $('#ml-toast');
  let toastTimer = 0, untilEdit = false;
  // untilEdit: the toast also goes at the next edit (the notice on load)
  function toast(text, action, ms = 9000, edit = false) {
    clearTimeout(toastTimer);
    untilEdit = edit;
    toastEl.innerHTML = '';
    toastEl.append(el('span', { text }));
    if (action) toastEl.append(el('button', { type: 'button', class: 'ml-btn', text: action.label,
      onclick: () => { hide(); action.run(); } }));
    toastEl.append(el('button', { type: 'button', class: 'ml-toast-x', 'aria-label': 'Dismiss', text: '✕', onclick: hide }));
    toastEl.hidden = false;
    toastTimer = setTimeout(hide, ms);
  }
  function hide() { clearTimeout(toastTimer); toastEl.hidden = true; untilEdit = false; }
  const storageMessage = e => isQuota(e)
    ? "The browser's storage for this site is full"
    : "This browser isn't letting the page keep anything (private browsing, or site data blocked)";

  // ---- the working copy: written a moment after each change, and as the page closes
  function working() {
    return { v: FORMAT, at: Date.now(), id: cur.id, name: cur.name, base: cur.base, content: page.get() };
  }
  function autosave() {
    clearTimeout(timer);
    if (!store.ok) return;
    try { store.write(KEY.working, working()); }
    catch (e) {
      if (!warned) { warned = true; toast(storageMessage(e) + ": your work can't be kept for a reload. It is still in the editor; save it as files (My designs → Export) to keep it.", null, 15000); }
    }
  }
  function changed() {
    mark(); clearTimeout(timer); timer = setTimeout(autosave, AUTOSAVE_MS);
    if (untilEdit && dirty()) hide();
  }
  addEventListener('pagehide', autosave);
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'hidden') autosave(); });

  // ---- replacing what is open: unsaved changes are put aside first, never dropped
  function putAside() {
    if (!dirty()) return false;
    const w = working();
    try { store.write(KEY.previous, w); } catch (e) { /* the toast below still offers them back from memory */ }
    return w;
  }
  function open(content, state, why) {
    const aside = putAside();
    page.put(content);
    Object.assign(cur, { id: state.id ?? null, name: state.name || 'Untitled', saved: state.saved || 0 });
    cur.base = state.dirty ? (state.base ?? null) : fingerprint(page.get());
    mark(); autosave();
    if (aside) toast(`${why ? why + ' ' : ''}Your unsaved changes to '${aside.name}' were put aside.`,
                     { label: 'Bring them back', run: () => restoreWorking(aside, 'Brought back') }, 15000);
    else if (why) toast(why);
  }
  function restoreWorking(w, why) {
    open(contentOf(w.content), { id: w.id && store.get(w.id) ? w.id : null, name: w.name, dirty: true, base: w.base }, why ? why + ` '${w.name}'.` : '');
  }

  // ---- saving
  function persist() {
    if (asked || !navigator.storage || !navigator.storage.persist) return;
    asked = true;
    navigator.storage.persisted().then(p => p || navigator.storage.persist()).catch(() => {});
  }
  // -> the design written, or null (and says why)
  function save({ asNew = false, name } = {}) {
    if (!store.ok) { toast(storageMessage(store.why) + ': nothing can be saved here. Use Export to keep your design as files.', null, 15000); return null; }
    const content = page.get(), now = Date.now();
    const old = !asNew && cur.id ? store.get(cur.id) : null;
    name = (name ?? cur.name ?? '').trim() || 'Untitled';
    name = old ? (name === old.name ? name : unique(name, old.id)) : unique(name);
    const d = { v: FORMAT, id: old ? old.id : newId(), name, created: old ? old.created : now, changed: now, ...content };
    try { store.put(d, page.thumb()); }
    catch (e) { toast(storageMessage(e) + `: '${name}' was not saved. Your text is still in the editor; delete an old design, or Export this one as files.`, null, 15000); return null; }
    persist();
    Object.assign(cur, { id: d.id, name: d.name, base: fingerprint(content), saved: now });
    mark(); autosave(); renderList();
    toast(old ? `Saved '${d.name}'.` : `Saved '${d.name}' in this browser.`, null, 4000);
    return d;
  }
  // a name no other design has: 'House', 'House (2)', ...
  function unique(name, except) {
    const taken = new Set(store.list().filter(d => d.id !== except).map(d => d.name.toLowerCase()));
    if (!taken.has(name.toLowerCase())) return name;
    const stem = name.replace(/ \(\d+\)$/, '');
    for (let n = 2; ; n++) if (!taken.has(`${stem} (${n})`.toLowerCase())) return `${stem} (${n})`;
  }
  function rename(id, name) {
    name = (name || '').trim();
    const d = store.get(id);
    if (!d || !name || name === d.name) return;
    d.name = unique(name, id); d.changed = Date.now();
    try { store.write(KEY.design(id), d); } catch (e) { toast(storageMessage(e) + ': the name was not changed.'); return; }
    if (cur.id === id) { cur.name = d.name; mark(); autosave(); }
    renderList();
  }
  function duplicate(id) {
    const d = store.get(id);
    if (!d) return;
    const copy = { ...d, id: newId(), name: unique(d.name + ' copy'), created: Date.now(), changed: Date.now() };
    try { store.put(copy, store.thumb(id)); } catch (e) { toast(storageMessage(e) + ': no copy was made.'); return; }
    renderList();
    toast(`Made '${copy.name}'.`, null, 4000);
  }
  function remove(id) {
    const d = store.get(id), thumb = store.thumb(id);
    if (!d) return;
    store.drop(id);
    const wasOpen = cur.id === id;
    if (wasOpen) { cur.id = null; cur.base = null; mark(); autosave(); }
    renderList();
    toast(`Deleted '${d.name}'.`, { label: 'Undo', run: () => {
      try { store.put(d, thumb); } catch (e) { toast(storageMessage(e) + `: '${d.name}' could not be put back.`); return; }
      if (wasOpen && !cur.id && cur.name === d.name) { cur.id = d.id; cur.base = fingerprint(contentOf(d)); mark(); autosave(); }
      renderList();
    } }, 10000);
  }

  // ---- files
  function exportFiles() {
    const c = page.get(), base = slug(cur.name);
    download(base + '.mason.yaml', c.building);
    if (c.themeText != null) setTimeout(() => download(slug(c.themeName) + '.theme', c.themeText), 300);
  }
  async function importFile(f) {
    const text = await readFile(f), name = f.name;
    if (/\.theme$/i.test(name)) {
      const c = page.get();
      page.put({ ...c, themeName: slug(name.replace(/\.theme$/i, '')), themeText: text });
      page.showTab('theme');
      changed();
      toast(`Put ${name} in the Theme tab.`, null, 5000);
    } else if (/\.(ya?ml)$/i.test(name)) {
      const stem = name.replace(/(\.mason)?\.ya?ml$/i, '');
      open(contentOf({ building: text, title: stem }), { name: stem, dirty: true, base: null }, `Opened ${name}.`);
      page.showTab('building');
    } else if (/\.mason$/i.test(name)) {
      toast(`${name} is in Mason's own form; this page edits the YAML form. Turn it into YAML with python -m blockrender.mason to-yaml, then import that.`, null, 15000);
    } else toast(`${name} is not a building (.mason.yaml) or a theme (.theme).`, null, 8000);
  }
  function backup() {
    const designs = store.list().map(d => ({ ...d, thumb: store.thumb(d.id) || undefined }));
    if (!designs.length) { toast('There are no saved designs to back up yet.'); return; }
    const day = new Date().toISOString().slice(0, 10);
    download(`minecraft-render-designs-${day}.json`, JSON.stringify({ format: BACKUP, v: FORMAT, exported: new Date().toISOString(), designs }, null, 1), 'application/json');
    toast(`Downloaded a backup of ${designs.length} design${designs.length === 1 ? '' : 's'}.`, null, 5000);
  }
  // -> {added, same, renamed, failed}; merges: a design already here as it is (the same
  // design, or the same name and content) is skipped, a name already taken gets a number
  function restore(text) {
    let o;
    try { o = JSON.parse(text); } catch (e) { throw new Error("the file isn't a backup (it isn't JSON)"); }
    if (!o || o.format !== BACKUP || !Array.isArray(o.designs)) throw new Error("the file isn't a backup of designs from this page");
    if (o.v > FORMAT) throw new Error('the backup was made by a newer version of this page');
    const r = { added: 0, same: 0, renamed: 0, failed: 0 };
    const have = new Map(store.list().map(d => [d.id, d]));
    const fps = new Set([...have.values()].map(d => d.name + '\n' + fingerprint(contentOf(d))));
    for (const raw of o.designs) {
      let c;
      try { c = contentOf(raw); } catch (e) { r.failed++; continue; }
      const name = typeof raw.name === 'string' && raw.name.trim() ? raw.name.trim() : 'Restored design';
      const fp = fingerprint(c), was = raw.id && have.get(raw.id);
      if (fps.has(name + '\n' + fp) || was && fingerprint(contentOf(was)) === fp) { r.same++; continue; }
      const id = raw.id && !have.has(raw.id) && /^[\w-]{1,40}$/.test(raw.id) ? raw.id : newId();
      const nm = unique(name);
      if (nm !== name) r.renamed++;
      const d = { v: FORMAT, id, name: nm, created: +raw.created || Date.now(), changed: +raw.changed || Date.now(), ...c };
      try { store.put(d, typeof raw.thumb === 'string' && raw.thumb.startsWith('data:image/') ? raw.thumb : null); }
      catch (e) { r.failed++; r.error = e; break; }
      have.set(id, d); fps.add(nm + '\n' + fp); r.added++;
    }
    persist();
    return r;
  }

  // ---- share links
  async function shareLink() {
    const code = await encodeShare(cur.name, page.get());
    return location.href.split('#')[0] + '#design=' + code;
  }
  async function openShared(code) {
    try {
      const { name, content } = await decodeShare(code);
      open(content, { name, dirty: true, base: null }, `Opened the shared design '${name}'. It isn't saved here until you save it.`);
    } catch (e) { toast(`This share link can't be opened: ${e.message}.`, null, 12000); }
    history.replaceState(null, '', location.href.split('#')[0]);     // a reload keeps the working copy instead
  }
  addEventListener('hashchange', () => { const m = /^#design=(.+)$/.exec(location.hash); if (m) openShared(m[1]); });

  // ---- the panel
  const panel = $('#ml-dpanel');
  const head = el('div', { class: 'ml-dhead' });
  const list = el('ul', { class: 'ml-dlist', 'aria-label': 'Saved designs' });
  const fileIn = el('input', { type: 'file', accept: '.yaml,.yml,.theme,.mason', hidden: true,
    onchange: async () => { const f = fileIn.files[0]; fileIn.value = ''; if (f) { close(); await importFile(f); } } });
  const backupIn = el('input', { type: 'file', accept: '.json,application/json', hidden: true,
    onchange: async () => {
      const f = backupIn.files[0]; backupIn.value = '';
      if (!f) return;
      try {
        const r = restore(await readFile(f));
        renderList();
        const bits = [`${r.added} design${r.added === 1 ? '' : 's'} added`];
        if (r.same) bits.push(`${r.same} already here`);
        if (r.renamed) bits.push(`${r.renamed} renamed, as the name was taken`);
        if (r.failed) bits.push(`${r.failed} not restored` + (r.error ? ` (${storageMessage(r.error).toLowerCase()})` : ''));
        toast('Restored from the backup: ' + bits.join(', ') + '.', null, 10000);
      } catch (e) { toast(`Nothing was restored: ${e.message}.`, null, 10000); }
    } });
  const shareOut = el('div', { class: 'ml-dshare', hidden: true });
  const filesBox = el('section', { class: 'ml-dsec' },
    el('h3', { text: 'Files and links' }),
    el('div', { class: 'ml-row' },
      el('button', { type: 'button', class: 'ml-btn', id: 'ml-d-import', text: 'Import a file', title: 'A building (.mason.yaml) or a theme (.theme) from this device', onclick: () => fileIn.click() }),
      el('button', { type: 'button', class: 'ml-btn', id: 'ml-d-export', text: 'Export', title: 'This design as files: the building, and its theme when edited', onclick: exportFiles }),
      el('button', { type: 'button', class: 'ml-btn', id: 'ml-d-share', text: 'Copy share link', title: 'A link that holds the whole design', onclick: share })),
    shareOut,
    el('div', { class: 'ml-row' },
      el('button', { type: 'button', class: 'ml-btn', id: 'ml-d-backup', text: 'Back up all designs', title: 'Every saved design in one file', onclick: backup }),
      el('button', { type: 'button', class: 'ml-btn', id: 'ml-d-restore', text: 'Restore from backup', title: 'Add the designs in a backup file to the ones here', onclick: () => backupIn.click() })),
    fileIn, backupIn);
  const note = el('p', { class: 'ml-dnote' });
  panel.append(
    el('div', { class: 'ml-dtop' }, el('h2', { text: 'My designs' }),
       el('button', { type: 'button', class: 'ml-small ml-dclose', 'aria-label': 'Close My designs', text: '✕', onclick: () => close() })),
    head, el('section', { class: 'ml-dsec' }, el('h3', { text: 'Saved in this browser' }), list), filesBox, note);

  function renderHead() {
    head.innerHTML = '';
    const d = dirty();
    const input = el('input', { type: 'text', class: 'ml-dname-in', id: 'ml-d-name', value: cur.name, 'aria-label': 'Name of this design',
      autocapitalize: 'off', autocomplete: 'off', enterkeyhint: 'done',
      onkeydown: e => { if (e.key === 'Enter') { e.preventDefault(); save({ name: input.value }); } } });
    const state = cur.id ? (d ? 'Unsaved changes' : 'Saved ' + when(cur.saved || store.get(cur.id)?.changed || Date.now()))
                         : (d ? 'Not saved yet' : 'An example or a style building: save it to keep your own copy');
    head.append(
      el('label', { class: 'ml-dlabel', for: 'ml-d-name', text: 'This design' }),
      el('div', { class: 'ml-row' }, input,
         el('button', { type: 'button', class: 'ml-btn ml-primary', id: 'ml-d-save', text: 'Save', onclick: () => save({ name: input.value }) }),
         cur.id ? el('button', { type: 'button', class: 'ml-btn', id: 'ml-d-saveas', text: 'Save as new', title: 'Keep the saved one as it is and save this as another design',
                                 onclick: () => save({ asNew: true, name: input.value === cur.name ? cur.name + ' copy' : input.value }) }) : null),
      el('p', { class: 'ml-dstate' + (d ? ' ml-warn' : ''), text: state }),
      el('div', { class: 'ml-row' }, el('button', { type: 'button', class: 'ml-link', id: 'ml-d-new', text: 'Start again from the example',
        onclick: () => { close(); const x = page.example(); open(x.content, { name: x.name }, ''); } })));
  }
  function renderList() {
    if (panel.hidden) return;
    list.innerHTML = '';
    const all = store.list();
    if (!all.length) list.append(el('li', { class: 'ml-dempty', text: store.ok ? 'No saved designs yet. Save this one to start.' : 'Nothing can be saved in this browser.' }));
    for (const d of all) {
      const src = store.thumb(d.id);
      const nameBox = el('div', { class: 'ml-dn' }, el('strong', { text: d.name }), el('span', { text: 'changed ' + when(d.changed) }));
      const li = el('li', { class: 'ml-ditem' + (d.id === cur.id ? ' on' : ''), 'data-id': d.id },
        src ? el('img', { class: 'ml-dthumb no-lightbox', src, alt: '' }) : el('span', { class: 'ml-dthumb' }),
        nameBox,
        el('div', { class: 'ml-dact' },
          d.id === cur.id ? el('span', { class: 'ml-dopen', text: 'Open now' })
            : el('button', { type: 'button', class: 'ml-btn ml-primary', 'data-act': 'open', text: 'Open', onclick: () => {
                close();
                open(contentOf(d), { id: d.id, name: d.name, saved: d.changed }, '');
              } }),
          el('button', { type: 'button', class: 'ml-btn', 'data-act': 'rename', text: 'Rename', onclick: () => {
            const inp = el('input', { type: 'text', class: 'ml-dname-in', value: d.name, 'aria-label': 'New name', enterkeyhint: 'done' });
            const ok = () => rename(d.id, inp.value);
            inp.onkeydown = e => { if (e.key === 'Enter') { e.preventDefault(); ok(); } if (e.key === 'Escape') { e.stopPropagation(); renderList(); } };
            nameBox.replaceChildren(inp, el('div', { class: 'ml-row' },
              el('button', { type: 'button', class: 'ml-btn ml-primary', 'data-act': 'rename-ok', text: 'OK', onclick: ok }),
              el('button', { type: 'button', class: 'ml-btn', text: 'Cancel', onclick: renderList })));
            inp.focus(); inp.select();
          } }),
          el('button', { type: 'button', class: 'ml-btn', 'data-act': 'duplicate', text: 'Duplicate', onclick: () => duplicate(d.id) }),
          el('button', { type: 'button', class: 'ml-btn ml-danger', 'data-act': 'delete', text: 'Delete', onclick: () => remove(d.id) })));
      list.append(li);
    }
    note.textContent = (store.ok ? '' : storageMessage(store.why) + ', so designs cannot be saved here; Export keeps one as files. ') +
      'Designs stay in this browser, on this device: they are not uploaded anywhere, and clearing this site\'s data (or the browser\'s history and data) removes them. Back up to keep them, or to move them to another device.';
  }
  async function share() {
    shareOut.hidden = false;
    shareOut.textContent = 'Making the link…';
    const link = await shareLink();
    const box = el('input', { type: 'text', readonly: true, class: 'ml-dlink', value: link, 'aria-label': 'Share link', onfocus: e => e.target.select() });
    let copied = false;
    try { await navigator.clipboard.writeText(link); copied = true; }
    catch (e) { try { box.focus(); box.select(); copied = document.execCommand('copy'); } catch (e2) { /* shown below to copy by hand */ } }
    const long = link.length > LONG_LINK;
    shareOut.replaceChildren(box, el('p', { class: 'ml-dstate' + (long ? ' ml-warn' : ''), id: 'ml-d-linkinfo',
      text: (copied ? 'Copied. ' : 'Copy the link above. ') + `The link is ${link.length.toLocaleString()} characters long and holds the whole design; ` +
            'whoever opens it gets their own unsaved copy.' + (long ? ' That is very long: some apps and sites cut links this long, so send the files (Export) if it does not open.' : '') }));
  }
  function show() {
    const main = $('.ml-main'), touch = app.classList.contains('ml-touch');
    panel.style.top = touch ? main.offsetTop + 'px' : '';         // on a touch screen, over the panes
    panel.style.height = touch ? main.offsetHeight + 'px' : '';
    panel.hidden = false; app.classList.add('ml-dopen');
    $('#ml-designs').setAttribute('aria-expanded', 'true');
    shareOut.hidden = true;
    renderHead(); renderList();
  }
  function close() {
    panel.hidden = true; app.classList.remove('ml-dopen');
    $('#ml-designs').setAttribute('aria-expanded', 'false');
  }
  $('#ml-designs').onclick = () => panel.hidden ? show() : close();
  $('#ml-save').onclick = () => { if (cur.id) save(); else { show(); const i = $('#ml-d-name'); i.focus(); i.select(); } };
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && !panel.hidden) close(); });
  document.addEventListener('pointerdown', e => {
    if (!panel.hidden && !panel.contains(e.target) && !e.target.closest('#ml-designs, #ml-toast')) close();
  });
  document.addEventListener('keydown', e => {
    if ((e.ctrlKey || e.metaKey) && !e.shiftKey && !e.altKey && e.key.toLowerCase() === 's') { e.preventDefault(); $('#ml-save').click(); }
  });
  addEventListener('storage', e => { if (e.key && e.key.startsWith(PREFIX + 'design:')) renderList(); });

  // ---- the first content: a share link, else the working copy, else the first example
  async function start() {
    const x = page.example();
    const w = store.read(KEY.working);
    let c = null;
    if (w) { try { c = contentOf(w.content); } catch (e) { c = null; } }
    if (c) {
      const savedOne = w.id ? store.get(w.id) : null;
      page.put(c);
      Object.assign(cur, { id: savedOne ? w.id : null, name: w.name || 'Untitled', base: savedOne || !w.id ? w.base ?? null : null,
                           saved: savedOne ? savedOne.changed : 0 });
      const d = dirty();
      if (d || cur.id) toast(d ? `Restored your unsaved work on '${cur.name}' (${when(w.at)}).` : `Reopened '${cur.name}', as you left it.`,
                             { label: 'Start from the example instead', run: () => open(x.content, { name: x.name }, '') }, 30000, true);
    } else {
      page.put(x.content);
      Object.assign(cur, { id: null, name: x.name, base: fingerprint(page.get()) });
    }
    mark();
    const m = /^#design=(.+)$/.exec(location.hash);
    if (m) await openShared(m[1]);
    if (!store.ok) toast(storageMessage(store.why) + ": designs can't be saved and your work won't survive a reload. Export keeps a design as files.", null, 30000);
  }

  return { start, changed, open, save, show, close, store, state: cur, dirty, shareLink };
}
