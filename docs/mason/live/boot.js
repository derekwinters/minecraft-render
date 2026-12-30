// The live Mason editor's loader (docs/mason/editor.md). A plain script, so it
// runs before any module: it picks where Pyodide and CodeMirror come from,
// writes the import map CodeMirror's modules need, then starts editor.js.
//
// Both come from the jsDelivr CDN at the pinned versions below. For a local
// test (or a mirror) the page takes two query parameters:
//   ?pyodide=http://localhost:8001/pyodide/        a folder holding pyodide.mjs
//   ?codemirror=http://localhost:8001/cm/{name}/{path}
//                                                  a URL pattern for each package
//                                                  file ({name}, {version}, {path})
//   ?codemirror=none                               the plain text box instead
(function () {
  'use strict';
  var PYODIDE_VERSION = '314.0.8';
  var PYODIDE = 'https://cdn.jsdelivr.net/pyodide/v' + PYODIDE_VERSION + '/full/';
  var CODEMIRROR = 'https://cdn.jsdelivr.net/npm/{name}@{version}/{path}';
  // every package CodeMirror's modules import, at one version each: [version, ES module file]
  var PACKAGES = {
    'codemirror': ['6.0.2', 'dist/index.js'],
    '@codemirror/autocomplete': ['6.20.4', 'dist/index.js'],
    '@codemirror/commands': ['6.11.2', 'dist/index.js'],
    '@codemirror/lang-yaml': ['6.1.4', 'dist/index.js'],
    '@codemirror/language': ['6.13.1', 'dist/index.js'],
    '@codemirror/lint': ['6.9.8', 'dist/index.js'],
    '@codemirror/search': ['6.7.3', 'dist/index.js'],
    '@codemirror/state': ['6.7.6', 'dist/index.js'],
    '@codemirror/streamparser': ['6.0.0', 'dist/index.js'],
    '@codemirror/view': ['6.44.5', 'dist/index.js'],
    '@lezer/common': ['1.5.7', 'dist/index.js'],
    '@lezer/highlight': ['1.2.5', 'dist/index.js'],
    '@lezer/lr': ['1.4.14', 'dist/index.js'],
    '@lezer/yaml': ['1.1.0', 'dist/index.js'],
    '@marijn/find-cluster-break': ['1.0.4', 'src/index.js'],
    'crelt': ['1.0.7', 'index.js'],
    'style-mod': ['4.1.5', 'src/style-mod.js'],
    'w3c-keyname': ['2.2.8', 'index.js'],
  };
  var q = new URLSearchParams(location.search);
  var here = document.currentScript.src.replace(/[^/]*$/, '');      // .../mason/live/
  var css = document.createElement('link');
  css.rel = 'stylesheet'; css.href = here + 'editor.css';
  document.head.appendChild(css);
  var pattern = q.get('codemirror') || CODEMIRROR;
  var imports = {};
  if (pattern !== 'none') {
    Object.keys(PACKAGES).forEach(function (name) {
      imports[name] = pattern.replace('{name}', name).replace('{version}', PACKAGES[name][0])
                             .replace('{path}', PACKAGES[name][1]);
    });
    var map = document.createElement('script');
    map.type = 'importmap';
    map.textContent = JSON.stringify({ imports: imports });
    document.currentScript.after(map);
  }
  window.MASON_LIVE = {
    base: here,
    pyodide: (q.get('pyodide') || PYODIDE).replace(/\/?$/, '/'),
    pyodideVersion: PYODIDE_VERSION,
    codemirror: pattern !== 'none',
  };
  import(here + 'editor.js').catch(function (e) {
    var s = document.getElementById('ml-status');
    if (s) s.textContent = 'The editor could not start: ' + e.message;
  });
})();
