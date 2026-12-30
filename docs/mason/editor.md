---
title: Live editor
hide:
  - navigation
  - toc
---

# Live editor

Write a Mason building and watch it change. A moment after you stop
typing, Mason checks the text, underlines any mistake and lists it below
the editor; when the check passes, the 3D view shows the building, with
the camera left where you put it. **Theme** builds it in another look,
and the **Theme** tab lets you edit that theme too; **Render now** draws
the full house-style picture. It all runs in your
browser (the first visit downloads Python, about 13 MB), and nothing you
type leaves the page; see [How it works](#how-it-works).

<div class="ml-app" id="ml-app">
  <div class="ml-bar">
    <label>Example <select id="ml-example"></select></label>
    <label>Form <select id="ml-form" title="Mason lines (.mason) or the YAML form (.mason.yaml); Auto tells them apart"><option value="auto">Auto</option><option value="lines">Mason lines</option><option value="yaml">YAML</option></select></label>
    <button id="ml-convert" class="md-button" type="button" title="Write the building in the other form">Convert form</button>
    <label>Theme <select id="ml-theme" title="Build in another theme without changing the text"><option value="">As the file says</option></select></label>
    <button id="ml-render" class="md-button md-button--primary" type="button" disabled>Render now</button>
  </div>
  <div class="ml-main">
    <div class="ml-left">
      <div class="ml-tabs" role="tablist">
        <button id="ml-tab-building" class="ml-tab" role="tab" type="button" aria-selected="true">Building</button>
        <button id="ml-tab-theme" class="ml-tab" role="tab" type="button" aria-selected="false">Theme: <span id="ml-theme-name">plain</span></button>
        <span class="ml-tools">
          <button id="ml-theme-reset" class="ml-small" type="button" hidden title="Back to the theme as it was">Reset</button>
          <button id="ml-download" class="ml-small" type="button" title="Save the text shown as a file">Download</button>
        </span>
      </div>
      <div id="ml-editor" class="ml-editor"></div>
      <div id="ml-theme-editor" class="ml-editor" hidden></div>
      <p id="ml-plain" class="ml-note" hidden>The code editor could not be loaded, so this is a plain text box: mistakes are listed below but not underlined.</p>
      <p id="ml-problems-head" class="ml-problems-head">Problems</p>
      <ul id="ml-problems" class="ml-problems"></ul>
    </div>
    <div class="ml-right">
      <iframe id="ml-view" class="ml-view" title="3D view of the building"></iframe>
    </div>
  </div>
  <p id="ml-status" class="ml-status" role="status" aria-live="polite">This editor needs JavaScript.</p>
  <div id="ml-picture" class="ml-picture">
    <p id="ml-render-status" class="ml-note"></p>
    <img id="ml-png" class="no-lightbox" alt="The house-style picture of the building" hidden>
  </div>
</div>
<script src="LIVE_BASE/boot.js"></script>

## Editing a theme

The **Theme** tab holds the theme the building is built in: the one the
building's `theme:` line names, or the one picked in **Theme**. It is a
`.theme` file, Mason lines that say what each part is made of when the
building's own lines don't (`walls: stone bricks, cobblestone at the
foot, weathered`), and may start from another theme (`theme: seaside`)
and swap blocks (`swap: oak with spruce`); the
[language reference](../tools/mason.md#themes) has the rules. Edit it and
the 3D view follows, as it does for the building; the tab then says
*(edited)*, and **Reset** puts the theme back as it was. A part the
building names a block for keeps the building's block, so the theme
shows best on a building that leaves the blocks to it, such as the
*Theme 1* example. A mistake in the theme is underlined in its tab and
listed with the theme's name; Mason reads a theme one line at a time and
stops at its first mistake, so only that one is shown until it is
fixed. **Download** saves the tab you are on as a file (`.mason`,
`.mason.yaml` or `.theme`); nothing is kept anywhere else.

## How it works

The page is the library itself, run in the browser: Mason, unchanged,
under [Pyodide](https://pyodide.org) (Python compiled to WebAssembly).
When the site is built, the library's Python files and Mason's themes
are packed into one download, with each block's viewer colours and
textures worked out ahead (so the 3D view needs neither numpy nor
Pillow). A Web Worker loads them into Pyodide and, for each change, runs
the same check and compiler as `python -m blockrender.mason build`; the
3D view is the same viewer the build writes as `<name>_viewer.html`.
Checking and compiling a building usually takes a few milliseconds; the
picture takes several seconds, which is why it waits for the button, and
its first use also downloads numpy and Pillow, a few MB more.

To keep a building, copy the text into a `.mason` or `.mason.yaml` file;
the [language reference](../tools/mason.md) lists every word. The details
are in [Site pages](../tools/site-pages.md#the-live-mason-editor).
