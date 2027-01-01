---
title: Live editor
hide:
  - navigation
  - toc
---

# Live editor

Write a Mason building in YAML and watch it change. Buildings here are
in Mason's YAML form (`.mason.yaml`, the form these pages lead with),
and every example is shown in it. A moment after you stop typing, Mason checks the text, underlines any mistake and lists it below
the editor; when the check passes, the 3D view shows the building, with
the camera left where you put it. **Example** opens one of a few
starting points, and **Style building** opens any building from the
Styles pages (type in its box to find one by name
or style). **Theme** builds it in another look,
and the **Theme** tab lets you edit that theme too; **Render now** draws
the full house-style picture. The **Reference** beside the editor says
what the key under the cursor means, with its choices to tap, an example
to insert and the steps of the [Mason ladder](../styles/examples/index.md) that add it. It all runs in your
browser (the first visit downloads Python, about 13 MB), and nothing you
type leaves the page; see [How it works](#how-it-works). **Save** keeps
your design in this browser, and **My designs** (the folder button) lists
what you have saved; see [Saving your designs](#saving-your-designs).

<div class="ml-app" id="ml-app">
  <div class="ml-bar">
    <label><span class="ml-lab">Example</span> <select id="ml-example"></select></label>
    <span class="ml-pick"><span class="ml-lab" id="ml-building-lab">Style building</span> <button id="ml-building" class="ml-pickbtn" type="button" aria-haspopup="listbox" aria-expanded="false" aria-controls="ml-bpanel" aria-labelledby="ml-building-lab ml-building-name" title="Open a building from a style"><span id="ml-building-name" class="ml-bname"></span></button></span>
    <label><span class="ml-lab">Theme</span> <select id="ml-theme" title="Build in another theme without changing the text"><option value="">As the file says</option></select></label>
    <span class="ml-switch" role="group" aria-label="Show">
      <button type="button" data-mode="edit">Edit</button><button type="button" data-mode="view">3D</button><button type="button" data-mode="docs">Docs</button>
    </span>
    <button id="ml-split" class="ml-small ml-touch-only" type="button" title="Edit and 3D side by side">Split</button>
    <button id="ml-designs" class="ml-small ml-designs" type="button" aria-haspopup="dialog" aria-expanded="false" aria-controls="ml-dpanel"><span class="ml-dname">Designs</span><span class="ml-dirty" hidden aria-label="unsaved changes">●</span></button>
    <button id="ml-save" class="ml-small" type="button" title="Save this design in this browser (Ctrl+S)">Save</button>
    <span class="ml-fill"></span>
    <button id="ml-ref-toggle" class="ml-small" type="button" title="Show or hide the Reference">Reference</button>
    <button id="ml-render" class="md-button md-button--primary" type="button" disabled>Render now</button>
    <button id="ml-full" class="ml-small ml-touch-only ml-full" type="button" aria-pressed="false">⛶<span>Full screen</span></button>
  </div>
  <div class="ml-main">
    <div class="ml-left" id="ml-left">
      <button class="ml-strip" type="button" aria-expanded="false" aria-controls="ml-left" title="Open the editor"><span class="ml-chev" aria-hidden="true">›</span><span class="ml-strip-lab">Editor</span></button>
      <div class="ml-tabs" role="tablist">
        <button id="ml-tab-building" class="ml-tab" role="tab" type="button" aria-selected="true">Building</button>
        <button id="ml-tab-theme" class="ml-tab" role="tab" type="button" aria-selected="false">Theme: <span id="ml-theme-name">plain</span></button>
        <span class="ml-tools">
          <button id="ml-theme-reset" class="ml-small" type="button" hidden title="Back to the theme as it was">Reset</button>
          <button id="ml-download" class="ml-small" type="button" title="Save the text shown as a file">Download</button>
          <button class="ml-small ml-fold" data-fold="left" type="button" aria-expanded="true" aria-controls="ml-left" title="Fold the editor to a strip" aria-label="Fold the editor">‹</button>
        </span>
      </div>
      <div id="ml-editor" class="ml-editor"></div>
      <div id="ml-theme-editor" class="ml-editor" hidden></div>
      <div class="ml-keybar" role="toolbar" aria-label="Keys"></div>
      <p id="ml-plain" class="ml-note" hidden>The code editor could not be loaded, so this is a plain text box: mistakes are listed below but not underlined.</p>
      <p id="ml-problems-head" class="ml-problems-head">Problems</p>
      <ul id="ml-problems" class="ml-problems"></ul>
    </div>
    <div class="ml-div" role="separator" aria-orientation="vertical" title="Drag to widen a column; double-tap for the usual widths"></div>
    <div class="ml-right" id="ml-right">
      <button class="ml-strip" type="button" aria-expanded="false" aria-controls="ml-right" title="Open the 3D view"><span class="ml-chev" aria-hidden="true">‹›</span><span class="ml-strip-lab">3D view</span></button>
      <button class="ml-small ml-fold" data-fold="right" type="button" aria-expanded="true" aria-controls="ml-right" title="Fold the 3D view to a strip" aria-label="Fold the 3D view">›‹</button>
      <iframe id="ml-view" class="ml-view" title="3D view of the building"></iframe>
      <button class="ml-pip-open" type="button"><span>3D · tap to open</span></button>
    </div>
    <div class="ml-div" role="separator" aria-orientation="vertical" title="Drag to widen a column; double-tap for the usual widths"></div>
    <aside id="ml-ref" class="ml-ref" aria-label="Reference">
      <button class="ml-strip" type="button" aria-expanded="false" aria-controls="ml-ref" title="Open the Reference"><span class="ml-chev" aria-hidden="true">‹</span><span class="ml-strip-lab">Reference</span></button>
      <div class="ml-ref-head">
        <button class="ml-ref-grab" type="button" title="Open or fold the Reference" aria-label="Open or fold the Reference"></button>
        <button class="ml-ref-back ml-small" type="button" hidden title="Back to all the words" aria-label="Back to all the words">‹</button>
        <span class="ml-ref-name"></span>
        <input class="ml-ref-search" type="search" placeholder="Find a word" aria-label="Find a word" autocapitalize="off" autocomplete="off">
        <button class="ml-ref-pin ml-small" type="button" aria-pressed="false" title="Keep this word, wherever the cursor goes">Pin</button>
        <button class="ml-small ml-fold" data-fold="ref" type="button" aria-expanded="true" aria-controls="ml-ref" title="Fold the Reference to a strip" aria-label="Fold the Reference">›</button>
        <button class="ml-ref-close ml-small" type="button" title="Close the Reference" aria-label="Close the Reference">✕</button>
      </div>
      <div class="ml-ref-body"><p class="ml-ref-empty">Loading the reference…</p></div>
    </aside>
  </div>
  <div id="ml-dpanel" class="ml-dpanel" role="dialog" aria-label="My designs" hidden></div>
  <div id="ml-bpanel" class="ml-bpanel" hidden>
    <input id="ml-bfind" class="ml-bfind" type="search" placeholder="Find a building or style" aria-label="Find a style building" autocapitalize="off" autocomplete="off" enterkeyhint="go" role="combobox" aria-expanded="true" aria-controls="ml-blist" aria-autocomplete="list">
    <div id="ml-blist" class="ml-blist" role="listbox" aria-label="Style buildings"></div>
    <p id="ml-bnone" class="ml-bnone" hidden>No building matches.</p>
  </div>
  <div id="ml-toast" class="ml-toast" role="status" aria-live="polite" hidden></div>
  <p id="ml-status" class="ml-status" role="status" aria-live="polite">This editor needs JavaScript.</p>
  <div id="ml-picture" class="ml-picture">
    <p id="ml-render-status" class="ml-note"></p>
    <img id="ml-png" class="no-lightbox" alt="The house-style picture of the building" hidden>
  </div>
</div>
<script src="LIVE_BASE/boot.js"></script>

## Folding the panes

With a mouse, each of the three panes folds out of the way: **‹** beside
**Download** folds the editor, **›‹** at the top right of the 3D view folds
it, and **›** beside ✕ folds the Reference. A folded pane stays as a slim
strip with its name and a chevron; click the strip to open it again. The
other panes take the room, and the 3D view frames the building again in
its new shape. The last pane open can't fold, so something always shows.
**Reference** in the bar opens a folded Reference too; ✕ still closes it
altogether. The page remembers which panes are folded in this browser.
On a touch screen the **Edit / 3D / Docs** switcher does this instead.

The 3D view's own panel, with the layer slider, folds too. Where the view
is wide, **‹** at the panel's top right folds it to a strip down the left
edge (**Layers & controls**) that opens it again; where it is narrow
(the usual widths, with all three panes open), **▾** beside **Controls**
hides the bar with the layer slider behind a small **▴ Layers & controls**
tab at the bottom. The viewer remembers the choice.

## The Reference

With the cursor on no key (a blank line or a note), the Reference lists
every word Mason knows, grouped by what it is for: the site and the
file, the box and its storeys, walls, roofs, doors and windows, chimneys
and towers, outside, inside, other buildings and structures. Each word
has the start of what it means, and a green dot marks the words this
building already uses. Tap a group's name to fold it; the long groups
start folded. Typing in **Find a word** narrows the list as you type,
by a word's name or another name for it (`porch` finds `patio`); Enter
opens the word when only one is left. Tap a word to open its page.

Put the cursor on a key, such as `roof:`, and the Reference shows what
Mason's [language reference](../tools/mason.md#words) says about it: the
first sentences (**More** for the rest), the keys it takes in YAML, an
example, and the steps of the ladder that add it, with their pictures.
On a key with a set of choices (`style:` under a roof) the choices are
buttons: tap one and the line changes and builds, as if you had typed
it. **Insert** adds the example to the building the cursor is in, or
**Replace my line** puts it in place of the one you have. **Pin** keeps
the word shown wherever the cursor goes. **‹** or **✕** on a word's page
goes back to the list; **✕** on the list closes the Reference
(**Reference** in the bar, or **Docs** in portrait, opens it again).
Everything in it
comes from Mason's own reference (`python -m blockrender.mason
reference`), so it says only what the language reference says.

## On a tablet

On a touch screen the page switches to a touch layout, with larger text
and buttons and a row of keys under the editor for what an on-screen
keyboard hides (indent and outdent, `- `, `:`, `{ }`, `[ ]`, `,`, `#`,
undo, redo, and **Check now**). A mistake is shown under its line, and
when Mason has a guess ("Did you mean 'gable'?") a **Fix** button puts
it in.

- **Landscape**: three columns side by side, the editor, the 3D view and
  the Reference. Drag the handles between them to widen one (double-tap
  a handle for the usual widths). **Edit** widens the editor and keeps
  the Reference beside it, **3D** and **Docs** show one pane, and tapping
  the same button again (or **Split**) brings back all three. ✕ on the
  Reference closes its column; **Reference** opens it again.
- **Portrait**: the editor is full width, the 3D view a small picture at
  the top right (tap it to see the building full screen), and the
  Reference a sheet at the bottom; tap its handle to read it all. The
  sheet never covers the text: the editor (or, in **3D**, the 3D view)
  stops above it.

When the on-screen keyboard comes up, the editor fills the space above
it: the bar becomes one slim row, the problems move above the row of
keys, the row of keys sits right on top of the keyboard, and the line
you are typing stays in sight. In landscape all three columns stay, and
the 3D view frames the building again in its shorter box; in portrait
the small 3D picture hides (**3D** shows it) and the Reference folds to
one row. **My designs** opens as a panel over the panes, with big
buttons.

## Full screen

**⛶** in the bar (on a touch screen) shows only the editor: it asks the
browser for full screen, which hides the browser's address bar and
buttons, and hides the site's header, menus and this page's text. Where
the browser won't go full screen for a page (Safari on an iPhone or
iPad), the site is still hidden and the editor fills the window. **✕**
in the same place, or Esc, brings everything back. The page remembers
the choice until the tab is closed; after a reload the site stays
hidden, and a tap on **✕** then **⛶** asks for full screen again.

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
fixed. **Download** saves the tab you are on as a file
(`<name>.mason.yaml` or `<name>.theme`).

## Saving your designs

**Save** keeps the design you are working on in this browser: the
building, the theme picked in **Theme**, and the Theme tab's text if you
edited it. The first time, it asks for a name. The folder button shows
the design's name, with a dot while it has changes that aren't saved;
**Save** (or Ctrl+S) saves them. The button opens **My designs**:

- **This design**: its name (change it and **Save** to rename it),
  **Save**, **Save as new** (keeps the saved one as it is), and **Start
  again from the example**.
- **Saved in this browser**: each design with a small picture of its 3D
  view and when it last changed, and **Open**, **Rename**, **Duplicate**
  and **Delete**. **Delete** deletes at once and offers **Undo** for a
  few seconds.
- **Import a file**: a building (`.mason.yaml`) opens as a new, unsaved
  design; a theme (`.theme`) goes into the Theme tab. **Export** saves
  the design as files: the building, and its theme when edited.
- **Copy share link**: a link that holds the whole design, packed into
  the part after `#`, which the browser never sends to the site. Whoever
  opens it gets the design as an unsaved copy; their own saved designs
  are not touched. The panel says how long the link is and warns when it
  is long enough that some apps may cut it. The address bar itself never
  changes as you type; only this button makes a link.
- Every building page under Styles that is written in Mason has an
  **Open in the live editor** button: it opens that building here the
  same way, as an unsaved design built with its own folder's themes.
  **Style building** in the bar opens the same buildings without leaving
  this page; it shows the building open now, and is blank for one of
  your own.
- **Back up all designs** downloads one file with every saved design;
  **Restore from backup** adds the designs in such a file to the ones
  here (a design already here is skipped, and a name already taken gets
  a number), on this device or another.

The page also keeps a copy of what you are typing, so a reload or a
closed tab loses nothing: the next visit opens it again and says so,
with a button to start from the example instead. Opening another design,
an example, a style building or a share link while you have unsaved changes puts them
aside, with a button to bring them back.

Designs stay in this browser, on this device. Nothing is uploaded, and
clearing the site's data (or the browser's history and data) removes
them, so back up the ones you want to keep. In a private window, or
when the browser blocks site data, nothing can be saved; the page says
so, and **Export** still saves a design as files.

## How it works

The page is the library itself, run in the browser: Mason, unchanged,
under [Pyodide](https://pyodide.org) (Python compiled to WebAssembly).
When the site is built, the library's Python files and Mason's themes
are packed into one download, with each block's viewer colours and
textures worked out ahead (so the 3D view needs neither numpy nor
Pillow). A Web Worker loads them into Pyodide and, for each change, runs
the same check and compiler as `python -m blockrender.mason build`; the
3D view is the same viewer the build writes as `<name>_viewer.html`,
with the same controls (its **Grid** button, or `G`, draws block edges
for counting blocks, and its panel folds away; see
[Exports, Browser viewer](../tools/exports.md#browser-viewer)).
Checking and compiling a building usually takes a few milliseconds; the
picture takes several seconds, which is why it waits for the button, and
its first use also downloads numpy and Pillow, a few MB more.

To keep a building, save it (see [Saving your designs](#saving-your-designs)),
or download it or copy the text into a `.mason.yaml` file; the
[language reference](../tools/mason.md) lists every word. The details
are in [Site pages](../tools/site-pages.md#the-live-mason-editor).
