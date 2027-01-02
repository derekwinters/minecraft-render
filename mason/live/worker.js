// The live Mason editor's Web Worker (docs/mason/editor.md): Python under
// Pyodide, off the page's thread, so typing never waits for it.
//
// Messages in (each with an id, answered with the same id); `text` is always
// a building in Mason's YAML form:
//   {type: 'init', pyodide, bundle, looks, atlas}   load Pyodide and the bundle
//   {type: 'build', text, file, theme, title, themeText}
//                                                     check, compile, viewer data;
//                                                     themeText: the theme edited (or null)
//   {type: 'mapping', word, text}                    a word's Mason line as a YAML
//                                                     mapping on one line ('' if not)
//   {type: 'render', text, file, theme, title, themeText}
//                                                     the house-style PNG (loads
//                                                     numpy and Pillow first time)
//   {type: 'read', file}                             {text}: a Mason file under scenes/
//                                                     from the unpacked bundle (the
//                                                     Style building picker)
// Messages out: {id, ok: true, ...result} or {id, ok: false, error}.
// The page runs a second copy of this worker for 'render', so a picture that
// takes seconds never holds up the live view.

let py = null, live = null, booting = null, heavy = null;
const ROOT = '/home/pyodide/mason';

async function boot(m) {
  const t0 = performance.now();
  const { loadPyodide } = await import(m.pyodide + 'pyodide.mjs');
  py = await loadPyodide({ indexURL: m.pyodide });
  const tPy = performance.now();
  const [zip, looks] = await Promise.all([
    fetch(m.bundle).then(r => { if (!r.ok) throw new Error('bundle: HTTP ' + r.status); return r.arrayBuffer(); }),
    fetch(m.looks).then(r => { if (!r.ok) throw new Error('viewer data: HTTP ' + r.status); return r.text(); }),
  ]);
  py.unpackArchive(zip, 'zip', { extractDir: ROOT });
  py.runPython(`import sys; sys.path.insert(0, ${JSON.stringify(ROOT)})`);
  live = py.pyimport('mason_live');
  live.init(looks, m.atlas);
  return { boot: Math.round(tPy - t0), load: Math.round(performance.now() - tPy) };
}

// numpy and Pillow, the first time a picture is asked for
function loadHeavy() {
  if (!heavy) heavy = py.loadPackage(['numpy', 'pillow']).then(() => {
    py.runPython('import numpy, PIL.Image');      // fails here, clearly, if either did not arrive
  });
  return heavy;
}

self.onmessage = async (e) => {
  const m = e.data;
  try {
    if (m.type === 'init') {
      if (!booting) booting = boot(m);
      const ms = await booting;
      self.postMessage({ id: m.id, ok: true, ms });
      return;
    }
    if (!booting) throw new Error('not started: send init first');
    await booting;
    if (m.type === 'build') {
      const t0 = performance.now();
      const out = JSON.parse(live.build(m.text, m.file || '', m.theme || '', m.title || 'building', m.themeText ?? undefined));
      out.ms.worker = Math.round(performance.now() - t0);
      self.postMessage({ id: m.id, ok: true, ...out });
    } else if (m.type === 'read') {
      const f = String(m.file || '');
      if (!/^scenes\/[\w./-]+\.mason\.ya?ml$/.test(f) || f.split('/').includes('..')) throw new Error('not a Mason file in the bundle: ' + f);
      self.postMessage({ id: m.id, ok: true, text: py.FS.readFile(ROOT + '/' + f, { encoding: 'utf8' }) });
    } else if (m.type === 'mapping') {
      self.postMessage({ id: m.id, ok: true, text: live.as_mapping(m.word, m.text) });
    } else if (m.type === 'render') {
      const t0 = performance.now();
      try {
        await loadHeavy();
      } catch (err) {
        heavy = null;                                 // try again next time
        const why = String(err.message || err).match(/\w+Error: [^\n]*/g);   // the error's own line, not the traceback
        throw new Error('The picture needs numpy and Pillow, and they could not be loaded here' +
                        (why ? ' (' + why.pop() + ')' : '') + '.');
      }
      const tLoad = performance.now();
      const res = live.render_png(m.text, m.file || '', m.theme || '', m.title || 'building', m.themeText ?? undefined);
      const png = res.toJs();
      res.destroy();
      self.postMessage({ id: m.id, ok: true, png, ms: { load: Math.round(tLoad - t0), render: Math.round(performance.now() - tLoad) } },
                       [png.buffer]);
    } else {
      throw new Error('unknown message ' + m.type);
    }
  } catch (err) {
    // a Python error's message is its whole traceback: its last line says what went wrong
    const text = String(err && err.message || err).trim();
    self.postMessage({ id: m.id, ok: false, error: err && err.type ? text.split('\n').pop() : text });
  }
};
