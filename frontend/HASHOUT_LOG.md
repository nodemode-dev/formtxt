# HASHOUT_LOG · frontend · formtxt

Living log of comment content, rationale and removed code for the frontend. Source files stay comment-free; read this first, then edit surgically.

Current build version: v0.43.0
Last updated: 2026-12-25 · v0.43.0: two windows on one document, undo for styles, pages and tabs, suggestions on pictures and table rows, find and replace, pasted lists, typing in long documents, the last save on close (entries below); in the three browser demo pages only the version line moves, their code is still that of 0.42.0. Before: 2026-12-23 · v0.42.1, right-click no longer opens the browser's menu, and es-toolkit 1.53.2 for `npm audit` (entries below); in the three browser demo pages only the version line moves. Before: 2026-12-21 · v0.42.0, the family pass: the dock tour once, menu keys, value lists, Home's side panel, all 26 family themes, the gear (entries below); the three browser demo pages are rebuilt and carry 0.42.0. Before: 2026-12-16 · v0.41.1 has no change in the window; the Android build fixes are in the backend log, and the three browser demo pages are rebuilt and carry 0.41.1. Before: 2026-12-15 · v0.41.0, the Android suite: providers in AI settings and Preferences, OpenCode and Ollama in the dock, the own titlebar and the macOS global menu only, the window on Android with Termux agents and Providers (entries below, headed "after v0.40.0"); the three browser demo pages are rebuilt and carry 0.41.0. Before: 2026-12-11 · v0.40.0, the FormAI suite: the shared dock 2.3.1 with Grok and Install buttons, the applications menu notice, interface size, the 26 themes with FORM-DARK and readable text on the accent (entries below, headed "after v0.39.1 (the FormAI suite, ...)"); the three browser demo pages are rebuilt and carry 0.40.0. Before: 2026-11-30 · v0.39.1 has no change in the window; the Windows build tries the Tauri build once more when it stops (setup/desktop_build.bat), and the three browser demo pages are rebuilt and carry 0.39.1. Before: 2026-11-30 · v0.39.0: menus keep under the menu bar, take a three-quarter cap and show the more-below hint, bar, ribbon and right-click menus alike (entries in [shell](#shell) and [editor](#editor)); the three browser demo pages are rebuilt and carry 0.39.0. Before: 2026-11-20 · after v0.36.0: Preferences' sentence on outside agents names all four agent programs (entry below, headed "after v0.36.0"). Before: 2026-11-19 · v0.36.0 has no change in the frontend; the engine's start and stop are in the backend log. Before: 2026-11-19 · v0.35.0: the family's dock module 2.2.0 with Antigravity as the fourth agent tab, and the finder's sentences read as a missing program (entries below, headed "after v0.34.0" as they were written); the three browser demo pages were not rebuilt, so they still say 0.32.0 and carry the old dock. Before: 2026-11-19 · v0.34.0: the family's terminal dock at the bottom or the right, its question about outside agents, Block all agents, database merge data, repeating rows, groups and totals, report run (entries below, headed "v0.34.0, not released yet" as they were written); the three browser demo pages were not rebuilt, so they still say 0.32.0 and carry the old dock. Before: 2026-11-17 · v0.33.0: AMOLED Black, a true-black theme, and Dark Page at full inversion under it (entries below); the three browser demo pages were not rebuilt, so they still say 0.32.0 and do not offer the theme. Before: 2026-11-14 · v0.32.1 has no change in the window; the macOS freeze fix is in the backend log, and the three browser demo pages were not rebuilt, so they still say 0.32.0. Before: 2026-11-13 · v0.32.0: Read and Focus mode show the document again, the sparkle ban covers insertable icons and emoji, the inline mark in the title bar and About, browser demo pages (entries below). Before: 2026-11-13 · the v0.31.0 family release pass: Home, the terminal dock with Claude Code, demos, no sparkle icon (entries below). Before: 2026-11-13 · the v0.30.8 review fixes, second pass.

- v0.43.0 (two windows on one document, 2026-12-25). `io/saver.ts` (new) :: `saveDocument`, `reconcile`, `noteOpened`, `bindSaver`; `engine/merge.ts` (new) :: `mergeDocuments`; `ui/save-clash.ts` (new) :: `askClash`; `app.ts` :: `flush`, `settle`, `leave`, `enter`; `editor/editor.ts` :: `adoptSaved`; `editor/ext/plugins.ts` :: `onDocumentAdopted`; `editor/ext/collab/session.ts` :: `sharedTab` · every window writes the whole document, so the last one to save used to undo the others. All saves now go through `saveDocument`, one at a time, with the time of the copy they started from; when the engine answers 412 the window reads the file, merges it with its own copy against the last copy it saw, takes the result into the editor and saves again. A refusal alone would not do: two windows on one document co-edit the open tab over the live session and both save all the time. In a live session the open tab is the window's own, since the others' steps are already in it; that holds only when every save since was made by a window of that session (`sharedTab`), so a window whose link is down is merged block by block instead. Only text blocks changed on both sides ask the person; a setting, style or comment field changed on both sides is the later one. Closing the question keeps this window's version as a new document, so no answer loses text by accident. Break blocks have no lasting id and are matched by the block before them. What FormTxt computes itself (field results, note and caption numbers, the entries of contents, notes and bibliographies: `COMPUTED`, `authored`) is not a change of the text: every window works it out on its own, so a clock field, or a version restored while such a field was being updated, asked the person about text nobody had typed.
- v0.43.0 (list numbers, 2026-12-25). `styles/editor.css` :: the `l0` to `l8` counters; `styles/ext-objects.css` :: numbered headings; `editor/pages.ts` :: `cloneEl`; `editor/ext/ai/markdown.ts` · the paginator's spacers stand between the blocks as siblings and reset the counters, so a list began again at 1 on every page, and so did a bullet between two steps. Widgets, page and column breaks and other list items no longer reset; the rule is in docs/FORMAT.md. In text columns a paragraph that breaks over two columns is drawn twice; the copy takes back the count it added (`--ft-uncount`). Numbered headings had their own `counter-reset`, which replaced the one that ends a list.
- v0.43.0 (suggesting on pictures, controls and table rows, 2026-12-25). `editor/convert.ts` :: `reviewed`, `withReview`, `cleanStamp`; `editor/schema.ts` :: `table_row`, `rowReview`; `editor/ext/review/track.ts` :: `markGone`, `markAdded`, `markRowsGone`, `rowsCut`, `settleRows`, `collectChanges`; `editor/ext/versions-codec.ts` :: `marksOut`; `styles/ext-review.css` · the editor always put `ins` and `del` on pictures, equations and chips, but the file had no place for them, so the suggestion was gone 700 ms later. The other way, deleting such a thing outright in Suggesting, would have hidden a reviewer's deletion, so the file now keeps the marks. A content control holds text and is not an atom, so it takes a node mark (`addNodeMark`), and changes inside it are listed on their own. Deleting rows is one command of many steps (row, spans of the rows around it): `rowsCut` sees it whole, keeps the table as it was and marks the rows, so Reject gives the same table back; Accept uses prosemirror-tables' `removeRow`, which mends the spans. Your own added row just goes. Added columns are still not tracked.
- v0.43.0 (typing in long documents, 2026-12-25). `editor/convert.ts` :: `fromPM`, `converted`, `blocksOf`; `editor/editor.ts` :: `words`, `wordCounts` · every keystroke converted the whole document and counted its words four times. Editor nodes never change, so each top-level node now keeps its converted block and its word count, and a keystroke pays for the paragraph it is in. Putting the conversion on the save timer instead would have left `ed.doc` behind the text for whoever reads it in between. The blocks are shared from now on: never change what `current()` returns in place, copy it. Checked in Chrome with 6000 paragraphs: a key held at 30 per second keeps up, and the saved file equals the document.
- v0.43.0 (what an import left out, 2026-12-25). `ui/left-out.ts` (new) :: `showLeftOut`; `app.ts` :: `importFiles`, the Android inbox; `editor/ext/exchange.ts` :: `exchange.open` · the engine names what it could not keep from a Word file. It is a box and not a toast, because a toast is gone after five seconds and the person needs the list to compare with the file.
- v0.43.0 (right to left, 2026-12-25). `editor/ext/proofing/semantics.ts` :: `build` · a style's own indent stayed on the left in a right-to-left paragraph while a paragraph's own indent was mirrored; exports mirror both.
- v0.43.0 (documents that cannot be opened, 2026-12-25). `ui/home.ts` :: `renderDocs`, `openMenu`, `cannotOpen`; `styles/home.css`; `editor/ext/review/compare.ts` :: `listOthers` · the engine lists files it cannot read (`unreadable`, `reason`); the card is grey, says why, does not open and offers the file itself.
- v0.43.0 (the last save on close, 2026-12-25). `io/close-wait.ts` (new) :: `onWindowClose`, `askOnCloseAgain`; `app.ts` :: `beforeunload`, `failed`, `leave`; `editor/ext/versions/props.ts` :: `keepUnloadCopy`, `dropUnloadCopy`, `getCopy`; `ui/shell/native-menu.ts` :: `quit` · in the desktop app the window waits for the save (`src-tauri/src/close_wait.rs`, backend log). A browser tab cannot wait, and a request over 64 KB may be cut off, so the tab first writes a recovery copy to localStorage, which is written before the page goes; IndexedDB is not. Never for a document with a password. The copy is dropped after the next save. A save that failed counts as unsaved until one works, so closing asks about it. On a Mac, Quit in the menu closes the window instead of ending the process, so it waits too.
- v0.43.0 (find and replace, 2026-12-25). `editor/plugins.ts` :: `findMatches`, `expandMatch`, `findPlugin`, `Match`; `editor/editor.ts` :: `findStep`, `replace`, `showMatch`, `syncFind`; `editor/word-commands.ts` (the result count) · each match keeps the pattern's own result (`hit`), so a replacement is filled in from it; running the pattern again over the matched words alone loses lookarounds and anchors. In that result a picture, a tab or a line break is a `\n`, which is dropped from what is written back, except in a code block. Replace sends the place where its text ends (`after`), and the plugin makes the first match from there current; `ended` means there is none, and only Next or Previous leaves it. Between edits the current match is followed by position, not by number, because Suggesting mode rebuilds the change and the old text still matches. 5000 is the limit of what is highlighted, never of what All replaces: All reads the document again without it, in one step, so one Undo takes everything back. A match whose replacement is the same text is left alone and not counted.
- v0.43.0 (breaks inside tables, 2026-12-25). `editor/commands.ts` :: `insertBreakNode`, `NO_BREAK_HERE`; `editor/editor.ts` :: `breakKey`, `insertBreak` · a break is a block of the document itself, so putting one in a cell made ProseMirror split every parent up to the document: the table came apart and the cell's text with it. The test is the depth of the selection, which also covers components and form controls. The keys answer with a toast and still count as handled, or the browser would put in a line of its own; the commands throw, so the menus show the sentence and an agent reads it. A section break goes after the whole table, as before.
- v0.43.0 (pasted lists, 2026-12-25). `editor/paste-lists.ts` (new) :: `pastedLists`, `pastedSlice`, `ListReader`; `editor/editor.ts` :: `transformPastedHTML`, `transformPasted`; `editor/schema.ts` :: `bold` · a list item is one paragraph here, while Google Docs writes a `p` inside each `li` and the schema has a rule for both, so every item came in as an empty item and a plain paragraph. The clipboard's HTML is now rewritten to FormTxt's own list paragraphs before ProseMirror reads it; the schema is not touched, because nesting, a second paragraph in an item, checkboxes and Word's marks (`mso-list` on a `p`, the number as text in a span marked Ignore) cannot be said in parse rules. HTML without `li` and `mso-list` passes through as it is, so a copy made in FormTxt is not affected. A number style equal to the level's own default is left out. `start` is written only where counting on would give another number, or where a second numbered list follows other text. The first pasted block joins the paragraph the cursor is in, which would drop the first marker, so a foreign list pasted into an empty paragraph replaces it. Breaks in a pasted piece are left out inside a table for the reason under "breaks inside tables". Google Docs wraps everything it copies in `<b style="font-weight:normal">`; that `b` no longer makes the text bold.
- v0.43.0 (undo for styles and pages, 2026-12-25). `editor/doc-step.ts` (new) :: `DocStep`; `editor/editor.ts` :: `change`, `showParts`, `groupId`, `sectionsIn`, `current`, `emitChange`, `insertSectionBreak`, `insertCover`, `updatePage`, `updateSectionById`, `setStyles`; `editor/register.ts` :: `insert.sectionBreak` · styles, sections and page settings live beside the ProseMirror document, so Undo passed them by and took back the typing before them instead. prosemirror-history keeps only transactions that hold steps, so the change travels as a step that leaves the text alone and names each style, section or setting with its value before and after; `dispatchTransaction` applies it to `doc`. It names single entries, not whole maps, so an Undo in one tab does not take back a later change made in another. In a live session it reaches the other windows with the other steps; it leaves the text as it was, so `editor/ext/collab/session.ts` sends when the session's own state changed and not only when the text did. The steps of one action, such as a page setup for every section, share a `composition` mark, which is how the history puts them in one Undo. The step carries `SYSTEM`, since a restricted document let these changes through before. Left out of the history: settings that other code has to apply (hyphenation, heading numbers) or that no one would undo (embedded fonts).
- v0.43.0 (sections no break names, 2026-12-25). `editor/editor.ts` :: `sectionsIn`, `knownSections` · a new section and its break are now one step, so Undo takes both. A section whose break is deleted leaves the document at the next save, and so do sections an older version left behind; they made the page area as wide as the widest of them. Every section seen since the document opened is remembered, so when Undo or a restored tab brings its break back, it comes back with its page setup. A document with a break that names no section keeps all of them.
- v0.43.0 (deleting a tab, 2026-12-25). `editor/editor.ts` :: `deleteTab`, `restoreTab`, `askDeleteTab`, `undoLast`, `DeletedTab`; `editor/register.ts` :: `tabs.delete`; `automation/actor.ts` :: `agentActing` · a tab is not part of any ProseMirror document, so deleting one was in no undo history. The deleted tab is kept with its place, its text and its own history until another document opens. Undo in the message, or Ctrl+Z, puts it back: Ctrl+Z only while the tab the deletion left on screen has as many undo steps as it had then, so typing done after it is undone first. A tab that another window changed meanwhile comes back with the next merge; it then leaves the list of deleted tabs (`adoptSaved`), or Undo would add it twice. A person is asked first, whether from the outline, the menu, the ribbon or the palette, and Cancel has the focus; an agent's call deletes at once, because the dialog would wait for someone who may not be there, and leaves the same Undo.
- v0.43.0 (what a PDF leaves out, 2026-12-25). `editor/ext/print/pdf.ts` :: `exportPdf` · the message after an export says everything the engine left out; it said only the first.
- v0.43.0 (what a file cannot hold of the review, 2026-12-25). `editor/ext/exchange/not-kept.ts` (new) :: `notKept`, `askNotKept`; `editor/ext/exchange.ts` :: `exchange.download` · formats other than Word drop part or all of the comments and tracked changes, and nothing said so. The document is looked through before the export, and a question lists what will be missing; an agent is not asked, it gets the same sentences in `notKept`. Word files are not asked about. `rvIns` and `rvDel` are the marks of tracked table rows.
- v0.43.0 (links in the window, 2026-12-25). `editor/address.ts` (new) :: `address`; `editor/schema.ts` :: `link`; `editor/ext/refs-spec.ts` :: `link_chip`; `editor/ext/refs.ts` :: the click on a chip · a link and a link chip are drawn as links only when they lead to an address, as in exported web pages. The document keeps what it holds, so nothing changes in the file.
- v0.42.1 (right-click, 2026-12-23). `ui/browser-menu.ts` (new, the family's shared file, never edited here) :: `hideBrowserMenu`, `keepsBrowserMenu`; `main.ts`; `public/splash.html` (one line, it loads no module) · the window is a web page, so a right-click where FormTxt has no menu of its own opened the web view's (Back, Refresh, Save as, Print). One listener on `document`, in the bubble phase, hides it, so the table, proofing, ribbon, quick access and Home menus open first, as before. The menu stays only where text is typed: the document while it can be edited, where it carries copy, paste and spelling, and the text fields. In Viewing the document takes no typing, so right-click there opens nothing and Ctrl+C copies. `closest("input")` alone would also keep it on sliders, checkboxes and colour swatches, so those types are left out by name. The terminal keeps it because xterm moves its text box under the pointer, and the menu there is Cut, Copy and Paste. Android is skipped: a long press there selects text and no browser menu exists. The player of an online video in a document is another site's page in a frame, which this window cannot reach; in the desktop app the shell hides the browser's menu there (`src-tauri/src/browser_menu.rs`, backend log), and the player's own menu still opens.
- v0.42.0 (the family pass, the dock tour, 2026-12-21). `dock-tour.ts` (new) :: `DockTour`; `dock-adapter.ts` :: `DOCK_KEY`, `dockTourStore`, `firstRun`, `tourClose`; `app.ts`; `ui/prefs/dialog.ts` :: `tourRow`, `showTourAgain`, `onDockTourAgain` · the shared dock module marks its tour as seen in localStorage and only on Skip, Esc and Done, so closing the dock half way, or an engine on another port, brought it back. `src/dock/` changes only as a whole new version, so `DockTour` stands beside it: it watches the tour's card, saves `dockTourSeen` in the engine's settings whenever the card goes away, and takes the module's mark out of localStorage. A mark from an earlier version moves the same way. The tour does not start over a dialog. Show agent dock tour again is in Preferences, Privacy, beside the outside agents.
- v0.42.0 (the family pass, the menu bar). `ui/shell/menu.ts` :: `MenuBar.barKey`, `altUp`, `openKeyed`, `menuKey`, `free`; `ui/shell/key-tips.ts` :: `takes`; `shell.ts` · FormVis's menu keys. Alt and F10 stay with the ribbon's key tips while there is a ribbon; on Home the tips used to float over the page where no ribbon is, so there Alt and F10 go to the menus. Alt with a letter opens a menu everywhere but in the dock, whose terminal needs Alt. Home, End, Tab and typed letters work in an open menu, and focus goes back where it was.
- v0.42.0 (the family pass, value lists). `ui/select-list.ts` (new) :: `installSelectLists`; `styles/select-list.css` (new) · a native select's list is drawn by the system and ignores the theme on Windows and Linux. The app's own list opens under every `<select>`, at most 75% of the window, with the fade and pill of the menus. The `<select>` itself stays as it is, on screen and as the truth, and still fires input and change, so no layout or owner changed; this is why FormVis's version, which puts a button in place of each select, was not copied. Events inside the list are taken at the window, so a popup that closes on a press outside it stays open. Touch screens keep the system's picker. Opt out with `data-native`.
- v0.42.0 (the family pass, Home, settings, themes, gear). `ui/home.ts` :: `sidePanel`; `ui/prefs/dialog.ts` :: `expandGears`, the rail's keydown; `ui/prefs/dialog-shell.ts` (Tab stays in the window); `ui/themes.ts` :: `FIRST_OWN_LOOK`; `index.html` :: `PROFILES`; `ui/icons-chrome.ts` :: `tbGear`; `ui/icons.ts` :: `settings`; `ui/shell/titlebar.ts` · the seam beside Home's panel takes a double click, the arrow keys, Home, End and Enter, and hiding by dragging keeps the old width. Recent documents come before Demos. The gear is FormDeck's and the last button of the title bar. All 26 family themes are offered, Graphite, Dusk, Fjord, Aurora and Cocoa new, then FormTxt's 13 looks under More looks; this replaces the rule of exactly 26.
- after v0.40.0 (the Android suite, providers, 2026-12-15). `editor/ext/ai/state.ts` :: `AIStatus`, `ProviderRow`, `ADD_CUSTOM`, `listModels`, `requireOn`; `editor/ext/ai/settings-dialog.ts` :: `openSettings`; `ui/prefs/dialog.ts` :: `aiProvider`, `aiName`, `aiRemove`, `aiModels`, `aiModelList`, `listAiModels`, `syncAi` · the AI settings dialog and Preferences, AI keep their rows and gain the family's providers (sprint contract C2): the Provider list is the engine's (nine presets, then the person's own, marked "(your own)"), with "Add your own provider..." last. Name and Remove this provider show only for one of your own; hiding them moves only rows below them inside the open group. The Model field has a datalist filled from the provider's models when it answers (List models, and on each provider change), else the old suggestions. The list is rebuilt only when the set of providers changes (`dataset.list`), so syncing never re-renders the select.
- after v0.40.0 (the Android suite, the dock's programs). `dock-adapter.ts` :: `DockExtra`, `DESKTOP_TABS`, `ALL_AGENTS`, `formtxtDock` · the adapter is `DockAdapter<'antigravity' | 'grok' | 'opencode' | 'ollama'>` and lists `opencode` and `ollama` (sprint contract C3), in the order Claude Code, Codex, OpenCode, Grok Build, Cursor, Antigravity, Ollama. The shared module is unchanged: its `grok` string and the two guide sentences are overridden through `strings`, and its fallback shows the status row's `label` for the two new kinds. `formtxtDock` takes the window's own tabs as a second argument. `app.ts` registers `terminal.install.opencode` and `terminal.install.ollama`, and View > Install Agent Program lists all seven. The Outside agents note in Preferences names OpenCode and Grok Build.
- after v0.40.0 (the Android suite, the titlebar and menus). `ui/shell/caption-buttons.ts` :: `TitlebarState`, `titlebarState`, `TITLEBAR_EVENT`, `useDesktopTitlebar`, `customTitleBarWanted`, `CaptionButtons`; `ui/shell/native-menu.ts` :: `wantsNativeMenus`; `index.html` (boot script); `styles/chrome.css` :: `.ft-tb-icon`, `.ft-resize-edges`, `.ft-resize`; `ui/prefs/dialog.ts` :: `titlebarRow`, `titlebarGroup` · sprint contract C4. On Linux and Windows the window's header is the titlebar: the app mark at the far left (absolutely placed, so the header's grid is untouched), the menu bar, the centred title, the tools, and minimise, maximise or restore and close at the far right; empty titlebar space drags and a double-click toggles maximise, as before. On Linux, eight edges and corners (`.ft-resize`, fixed, `--z-overlay`) start `startResizeDragging`, since an undecorated GTK window has none of its own; Windows keeps its own resize border. Which titlebar is used comes from the shell (`__FORMTXT_TITLEBAR`), and `index.html` sets `has-caption-buttons` before the first paint, so the header's padding never moves after load; `formtxt.customTitleBar` is no longer read. Preferences, Interface ends with a Window group, shown only in the Linux app, holding "Use the desktop's titlebar": on, the desktop draws the titlebar and FormTxt's header with its menus is a row under it. macOS: the menus are only in the global menu bar. `formtxt.menusInWindow`, which drew the menu bar inside the window on macOS, is gone, and the boot script sets `has-native-menus` before the first paint, so the in-window menu bar never shows there, not even while the native menu is built. Menus, shortcuts, the palette and the AI panel all read the one command registry, as before.
- after v0.40.0 (the Android suite, the window on Android). `android.ts` (new) :: `onAndroid`, `formFactor`, `startAndroid`, `saveBlob`, `importInbox`, `termuxCheck`, `termuxAllow`, `termuxRun`; `dock-tabs.ts` (new) :: `ownTabs`; `styles/android.css` (new); `index.html` (boot script); `dock-adapter.ts` :: `tabs`; `app.ts` · sprint contracts C3, C4 and C5. The window reads `window.__FORM_PLATFORM__` (`{os: "android", form}`, set by the shell at document start) and the boot script sets `ft-form-desktop`, `-tablet` or `-phone` before the first paint; `form-platform` events switch it without a reload. Desktop keeps the desktop layout; tablet gets touch-sized menu buttons and title-bar buttons; phone stacks the header into the menu row, the title and the tools. The window's own menu row shows every top-level menu on every form factor, with or without a keyboard, and scrolls sideways when it is too narrow (orchestrator clarification of C4). On Android the dock has no terminal or program tabs (Android cannot run them) and opens on Termux agents, then Providers; Providers shows on the desktop too, after the program tabs, so the C2 providers are always in the dock (C3). Termux agents asks the shell which of claude, codex, opencode and grok Termux has, lists only those with Start, or shows the two setup steps and Allow; its rows are patched in place by key (`patchList`), never rebuilt. Providers shows the active provider, whether AI is on and the model, follows `onStatus`, and opens AI Settings or the AI panel through the command registry. A file Android hands to the app arrives as `__formtxtOpen([path])` and is imported through `POST /api/documents/import-inbox`, then opened. Downloads: on Android `HTMLAnchorElement.prototype.click` is wrapped once, so any `<a download>` the window clicks (blob or signed address) is fetched and handed to the shell's save sheet as base64 (`FormtxtAndroid.save`); elsewhere nothing changes.
- after v0.39.1 (the FormAI suite, shared dock 2.3.1, 2026-12-11). `dock/` · the family module 2.3.1, copied whole with its MANIFEST.json: Grok (`grok`) after Antigravity, an Install button for a missing program (`menu.install.[kind]`, `note.install`) when the adapter gives `install`, and Claude Code as the tab the dock opens on when Chat was not the last tab. 2.3.1 gives both Install buttons `classes.button` too. `setup/agents.py` `DOCK.tabs` lists `grok`; `agents/manifest.json` was rewritten by `./formtxt agents sync`.
- after v0.39.1 (the FormAI suite, Grok). `dock-adapter.ts` :: `formtxtDock` · the adapter is `DockAdapter<'antigravity' | 'grok'>` and lists `grok` in `tabs().builtin`; `agentStatus()` passes the engine's status, which now reports Grok. `ui/prefs/dialog.ts` · the Outside agents note names Grok among the dock's programs allowed without asking.
- after v0.39.1 (the FormAI suite, install buttons). `io/terminal-api.ts` :: `term.installAgent`; `dock-adapter.ts` :: `install` · the adapter gives the dock module's `install(kind, {cols, rows})`, which calls `POST /api/agents/install` and returns the tab, so the dock shows an Install button for a missing program in More agents and in Claude Code's not-installed note; the module opens the program when the install tab ends and the program is found. `app.ts` registers `terminal.install.claude`, `.codex`, `.cursor`, `.antigravity` and `.grok` ("Install Claude Code" and so on, group Agent), which run `dock.install(kind)`; they sit under View > Install Agent Program (`ui/shell/word-menus.ts`) and in the palette. The `terminal.` prefix is already in `PERSON_ONLY`, so agents, macros and add-ins cannot run them.
- after v0.39.1 (the FormAI suite, applications menu). `ui/desktop-entry.ts` (new) :: `desktopEntryStatus`, `setDesktopEntry`, `desktopEntryNotice`; `app.ts` :: `startApp`; `ui/prefs/dialog.ts` :: `menuEntryRow`, `menuEntryGroup`, `refreshMenuEntry` · the window asks the shell `desktop_entry_status` once after it is revealed (through `__TAURI_INTERNALS__`, nothing in a browser). When the answer is `added` it shows one notice in FormTxt's own toast, which floats over the window and moves nothing: "FormTxt was added to your applications menu. You can remove it now or turn this off at any time in Preferences, General.", with Remove (`desktop_entry_set(false)`, then the text says it was removed) and Close, for 20 s. Preferences, General ends with an Applications menu group holding "Add to the applications menu (AppImage)", shown only when the shell says `appimage`; it is the last group, so showing it moves nothing above it. FormTxt's name for Settings is Preferences, so the notice names it.
- after v0.39.1 (the FormAI suite, interface size engine). `ui/ui-scale.ts` (new, the family reference as it is) :: `bootScale`, `syncScale`, `setScale`, `zoomIn`, `zoomOut`, `zoomReset`, `scaleChord`; `main.ts` · `bootScale()` is the entry's first statement, before the app module loads: in a browser tab it sets CSS `zoom` on the root from `formai.uiScale` before first paint; in the desktop app it does nothing, because the shell has already set the web view's page zoom. `syncScale()` copies the shell's saved value into the page's storage, since the page's origin follows the engine's port. `../src-tauri/src/ui_scale.rs` (new, the reference as it is) keeps the value in `ui-scale.json` in the app's config folder and applies it first in the main window's `on_page_load`, so a reload never paints at the wrong size; `ui_scale_get` and `ui_scale_set` are registered, listed in `build.rs` and allowed in the capability with `core:webview:allow-set-webview-zoom`. Page zoom keeps text sharp, and each monitor's own scaling still applies on top. The Interface text size preference stays: it changes the `--ft-*` font tokens only and is not an interface scale.
- after v0.39.1 (the FormAI suite, interface size settings). `ui/prefs/dialog.ts` :: `scaleRow`, `scaleCustomRow`, `syncScaleRows`, `registerPrefsCommands`; `ui/shell/word-menus.ts` · Preferences, Interface, Text and Scale has Interface size (75, 90, 100, 110, 125 and 150%, and Custom) and Custom size (%), a number from 50 to 200 that is always shown, so choosing Custom moves nothing. Both follow `formai:ui-scale`, so a change from the menu shows in an open dialog. `view.interfaceZoomIn`, `view.interfaceZoomOut` and `view.interfaceActualSize` ("Interface Size: Zoom In" and so on in the palette) step by 10% or go back to 100%; View has them as Interface Size > Zoom In, Zoom Out, Actual Size, beside the document's own zoom. No keys: Ctrl/Cmd `=` is Subscript and Ctrl/Cmd `-` inserts an optional hyphen, and the document zoom already has Alt+Ctrl/Cmd `=` and `-`, so `scaleChord` is not bound. The window is English only; there are no language tables to fill.
- after v0.39.1 (the FormAI suite, themes and accent). `ui/themes.ts` :: `THEMES`, `ThemeProfile.retired`, `DEFAULT_THEME`, `DEFAULT_ACCENT`, `LEGACY_ACCENT`, `pickerThemes`, `accentInk`, `applyTheme`; `index.html` (the boot script); `ui/prefs/dialog.ts` :: `keptThemes`, `lightRow`, `darkRow`, `syncTheme`, `show`, `contrastBtn`; `ui/prefs/store.ts` :: `DEFAULT_PREFS.themeDark`; `app.ts` :: `setTheme`; `styles/tokens.css`, `shell.css`, `prefs.css`, `chrome.css`, `ext-objects.css` · the picker offers exactly 26 themes, 13 of them light. FormTxt's own 13 (90s, Duck, Pro Dark, Pro Medium Gray, Pro Light Gray, Pro Light, Classic, Solarized Dark, Adwaita Light, Adwaita Dark, Breeze Dark, Soft Light, Soft Dark) and 13 from the family set: FORM-DARK, Studio Dark, NodeMode Dark, Light, GitHub Dark, Midnight Blue, Forest, Sand, AMOLED Black, Paper, Mist, Sage and Blossom. The family's dark themes were dropped from the end of its list to make room: Cocoa, Aurora, Fjord, Dusk and Graphite were never in FormTxt, and Ember, Violet Haze, Slate, Mono Ink, Deep Ocean, Rose Noir, Terminal Green and High Contrast are `retired`: they stay in `THEMES` and in the boot script, so a saved one still applies exactly, and Preferences lists a retired theme only for the person who has it saved as the theme or as the light or dark theme when the dialog opens (`keptThemes`; a choice made inside the open dialog hides nothing). Accessibility's "Use the High Contrast theme" still applies High Contrast and keeps it listed. FORM-DARK carries the greys AMOLED Black had (raised areas `#141414`) and is `oled`; AMOLED Black is now `#000000` on every surface, raised areas and inputs included (`--bg-tertiary`, which `--bg-input` follows). New people get FORM-DARK and `#7aa2ff`, FormTxt's hue in the family; the Light/Dark switch and Match System Appearance fall back to FORM-DARK when nothing is saved. Saved choices are read exactly as before and no storage version moved: `appearance` stays 3; a saved theme, accent or intensity is kept, and the very old `formtxt.theme = light` key keeps the orange it always showed (`LEGACY_ACCENT`). `--accent-ink` already means accent-tinted text here, so the readable colour on the accent is `--accent-contrast`, black or white from `accentInk()` by contrast, set by the boot script and by `applyTheme`; primary buttons, the active Preferences tab, the Share button, the title-bar badge and a video's play button on hover use it. `--text-on-accent` stays white for the close button's red hover.
- after v0.39.1 (the FormAI suite, a fix). `styles/prefs.css` :: `.ft-prefs-group[hidden]` · a Preferences group's `display: flex` beat the `hidden` attribute, so the Applications menu group showed in a browser and in the deb and rpm apps; a hidden group now takes no space.
- after v0.39.1 (the family MCP standard, 2026-12-09). `io/window-key.ts` :: `claimCode`, `claimKey`, `loadSigningKey`, `signingKey`; `io/signed-url.ts` (copied from the family kit, parameters `ftx` and `fts`) :: `signedUrl` · the window takes the key the shell gives, else its kept key if it still works, else claims with the `#claim=` code from the address, which is removed from the address bar before the request and never stored. It then fetches the per-boot signing key and signs the addresses it loads without a header: picture media and object files (`editor/schema.ts` `mediaUrl`, `editor/ext/objects/util.ts` `objectUrl`), template previews and document thumbnails (`ui/home.ts`), stock thumbnails (`editor/stock.ts`), version thumbnails (`editor/ext/versions/history.ts`), library and embedded fonts (`editor/ext/objects/fonts.ts`) and the document download link (`editor/ext/collab/share.ts`). Fetches that had no header now send the key: notices, the PDF and format exports, the HTML export and add-in scripts. `dock-adapter.ts` :: `SAFE_CHOICES`, `SETTLE_MS`, `changed` · with no offered answers the fallback is Deny and Allow once; an answer within one second of the question set changing, or one that was not offered, is ignored and the question shown again. `automation/bridge.ts` · a run that arrives over the bridge refuses any param the command does not declare or marks `path: true` (`engine/registry.ts` `CommandParam.path`), after the engine has refused it first.
- after v0.38.0 (third-party notices). `ui/notices.ts` (new) :: `thirdPartyNotices`; `editor/word-commands.ts` :: the About FormTxt dialog; `styles/word-commands.css` :: `.ft-wc-notices`, `.ft-wc-notices-text` · Help > About FormTxt ends with a closed Third-party notices section that shows `THIRD-PARTY-NOTICES.txt` as the engine serves it (`GET /api/notices`). The text is fetched the first time the section opens, not with the dialog, because it is about 1.6 MB. The box has a fixed 240 px height from the start and scrolls inside itself, so the text arriving moves nothing; a failed fetch says so in the same box and is asked again on the next opening.

- after v0.38.0 (commands only the person runs). `automation/person-only.ts` :: `PERSON_ONLY`, `personOnly` · the window's copy of the engine's list in `backend/app/services/person_only.py` (same ids, lower case, matched as prefixes). `editor/ext/collab/macros.ts` :: `runMacro` refuses a step macro holding one of them before any step runs, so a macro saved before the engine refused them cannot run it either; recording leaves them out. `editor/ext/collab/sandbox.ts` :: `allowed` refuses them whatever prefixes an add-in or script was granted.

- after v0.36.0 (family dock, module 2.2.1). `dock/` copied whole and byte for byte from FormVis 23b01889 `frontend/src/dock/`, every file with `MANIFEST.json`: `strings.ts` (the guide's two sentences about Claude Code now say that Codex, Cursor and Antigravity each get a button when they are on this computer), `CONTRACT.md` and `MANIFEST.json` changed, the rest the same bytes. FormTxt's checks pin no module version and FormTxt has no translations of the panel's sentences, so nothing else changed. Checked: `tests/test_dock_manifest.py` 7 passed, `setup/agents.py check` clean.

- after v0.36.0 (the agent programs named in Preferences). `ui/prefs/dialog.ts` :: the note under Outside agents · the sentence that lists the programs allowed without asking now reads "Claude Code, Codex, Cursor, Antigravity and Chat in the terminal dock": an Antigravity tab gets its own key from the engine as the Codex and Cursor tabs do (`agent_programs.open_terminal`), so it was allowed already and the sentence left it out. FormTxt carries no translations of Preferences, so there is no table to change. Found with a search for "Cursor" across the frontend's strings; the dock's own sentences are the shared module's.

- after v0.34.0 (family dock, module 2.2.0, and Antigravity as the fourth agent tab). `dock/` (the family's shared module 2.2.0, copied whole and byte for byte from FormVis ddc893ae `frontend/src/dock/`: 16 entries with `MANIFEST.json`, `agents.ts` is new, `MANIFEST.json` and 9 others changed), `dock-adapter.ts` :: `formtxtDock`.
  - The module takes its agent kinds from the adapter. The adapter is typed `DockAdapter<'antigravity'>` and `tabs().builtin` ends with `'antigravity'`. Nothing else in the adapter changed: `agentStatus()` already passes on the engine's `/agents/status` answer, which has the `antigravity` key (`installed`, `version`, `install`, `signedIn: null`), and `terminal.open` already sends every kind that is not `shell` or `claude` to `POST /terminal/agent`, which now takes `antigravity`. `app.ts` holds the dock without a written type, so it is inferred.
  - Not done: `note` (the engine's own sentence on the row of a missing program), the automation ids on `data-dock-part`, `status` on a terminal record. `keyHeaders` stays, FormTxt uses it.
  - Known difference in the DOM, from the module: every control has `data-dock-part`, agent tabs carry `is-program`, and a kind the adapter does not list has no hidden button or row.
  - Checked: `tsc --noEmit` exit 0. Not looked at in a browser; the engine side was run with a stand-in `agy` (backend log).

- after v0.34.0 (the agent finder's sentences). `dock-adapter.ts` :: `errors.kind`. The engine now refuses a tab or Chat for a program it cannot find or start with the finder's own sentence (`Codex was not found. Looked in: ...`, `Claude Code was found at ... but does not start: ...`) where it said `... is not installed`. The test for `notInstalled` is `/not installed|was not found\. Looked in|but does not start/i` (it was `/not installed/i`), so the dock still opens its program menu for these refusals; the sentence itself already reaches the person through `errors.message`. Nothing in `dock/` is touched and no node is created, moved or rebuilt. Left as it was: the adapter's `t` still answers the module's English, so the menu row for a missing program and the Chat lead still use the module's general sentences, not the finder's `said` per program (FormVis's adapter keeps the last `said` per program for that; it is more than one change and was not made here). `tsc --noEmit` clean; not opened in a browser.
- v0.34.0, not released yet (family dock, module 2.1.0). `dock/` (the family's shared module 2.1.0, copied whole and byte for byte from FormVis 8bbdf61b `frontend/src/dock/`, the same 15 file names, 11 of them changed, none added or gone), `dock-adapter.ts`, `app.ts`, `ui/shortcuts.ts` :: `Shortcuts.dockKeeps`, `styles/terminal.css`, `backend/tests/test_dock_manifest.py`.
  - Keys. The module now answers the question itself, so the adapter's copy of its rule is removed: `import { ownsEvent } from './dock/keys';` and `export function dockKeeps(e: KeyboardEvent): boolean { return ownsEvent(e) && !isDockChord(e) && !passKey(e); }`, with `import { dockKeeps } from '../dock-adapter';` in `ui/shortcuts.ts`. `Shortcuts` has a `dockKeeps` member that answers false until `app.ts` sets it to `(e) => dock.keeps(e)` right after the dock is built; the capture-phase listener asks it where it asked the adapter.
  - The guide. `legacy: ['formtxt.terminal']` is now `legacy: jsonLegacy(['formtxt.terminal'], true)`: a layout moved from the old key is stored with `seen: true`, so a person who already had a dock opens it on a shell, as before, and is not shown the first-run guide. A new person still gets it. A layout that a 2.0.1 build already moved has no old key left and is not asked again (2.0.1 was never released).
  - The chord. A held chord toggles the dock once, as on module 2.0.1: `isDockChord` is `(e.metaKey || e.ctrlKey) && !e.shiftKey && !e.altKey && e.code === 'KeyJ'`, the module toggles on the first press and prevents and stops the repeats, so they reach neither the shell nor the `view.terminal` command's declared Ctrl+J. The commit that brought 2.1.0 (863eba9) had added `&& !e.repeat` to that test, removed again here; with it the module left a repeat alone, and when the first press had closed the dock and focus was back in the page, the repeat reached `view.terminal` and opened the dock again. Seen after the removal, chord held about a second (one press and nine repeats): from the editor with the dock closed it opened once and the text was unchanged; from a terminal tab and from the ask line with the dock open it closed once. origin/main's own listener had `!e.repeat`; this is the one place FormTxt differs from it.
  - Styles. Removed `.ft-dock-ask-input.ft-input { width: auto; min-height: 28px; padding: 0 var(--space-2); }`, which named a class the module does not publish; `.ft-dock-ask .ft-input { width: auto; min-height: 0; padding: 0 var(--space-2); }` names the published slot and FormTxt's own class, and leaves the height to the module's `--dock-ask-ctl-h` (28 px by default, the height it had). `.ft-chat-status.ft-note` stays: the module sets no font size there and publishes no name for it.
  - Left as it was: the consent note stays one paragraph (2.1.0 draws each note as its own line, so four sentences passed apart would be four lines); `--dock-ask-ctl-h`, `--dock-stage-pad` and `--dock-tab-accent` are not set, their defaults are what the dock showed.
  - Seen in headless Chrome at 1440 by 900 against Vite (33810) and a source engine (33811) with stand-in agents: dock closed, open on a shell and open on Chat differ from the 2.0.1 captures by 0 pixels each (one earlier run of the same code differed in the closed capture by 11 pixels, one to four levels in a channel on the rounded corners of the title bar's button at x 1342 to 1427, y 14 to 15; the next run of the same code gave 0); under 4x CPU a switch from a shell to Chat and back kept one layout in each of 330 frames; the ask line opened a Claude Code tab from a shell tab and sent to Chat from Chat; keys typed in the ask line reached no document listener, Ctrl+Shift+G opened nothing from a terminal and Word count from the page, Ctrl+comma opened Preferences from a terminal and Ctrl+Shift+P the palette from the ask line. tsc --noEmit clean, also with noUnusedLocals and noUnusedParameters inside `dock/`.

- v0.34.0, not released yet (family dock, module 2.0.1). `dock/` (the family's shared module 2.0.1, copied whole and byte for byte from FormVis 1ee307fc `frontend/src/dock/`, 15 files; new there: `CONTRACT.md`, `consent.ts`, `keys.ts`, `placement.ts`, `terminal.ts`, `tour.ts`; nothing of 1.0.0-stage1 is gone), `dock-adapter.ts` :: `formtxtDock(openSettings)`, `outsideAgents`, `dockKeeps`, `socketChannel`; `app.ts`; `automation/bridge.ts`; `ui/shortcuts.ts`; `shell.ts`; `ui/prefs/dialog.ts` :: `blockRow`; `styles/dock-tokens.css`; `styles/terminal.css`.
  - Adapter against the 2.0 type: `words` (the Chat lead is FormTxt's own sentence there, no longer an override through `t`; `t` returns the English it is given); `placement` own, key `formtxt.dock` (the dock's own key since 1.0.0-stage1, used by nothing else; the module adds `seen` to it), legacy `formtxt.terminal`; `tabs()`; `errors.kind` (403 refused, a fetch `TypeError` or 502 to 504 unreachable, "Not Found" on 404 or 405 old engine, "not installed" in the message, 409 busy); `terminal.channel` wraps the engine's socket (text frames are output, a binary `{"type": "exit"}` frame is the end, input and resize go as JSON text); `agentStatus` is one `GET /api/agents/status` (the older two-request path only when that route answers 404); `chat.subscribe` over `/api/agent/claude/stream` with the three modes.
  - The chord. origin/main's dock toggled on `(metaKey || ctrlKey) && !shiftKey && !altKey && code === 'KeyJ'` on every platform, labelled Cmd+J on macOS and Ctrl+J elsewhere. The 1.0.0-stage1 module took only a key code and decided the modifier itself, and module 2's default is Cmd+J only on macOS, so the adapter gives `isDockChord` with origin/main's test and `chordLabel` with origin/main's label: Cmd+J and Ctrl+J both toggle on macOS, Ctrl+J and Meta+J both toggle elsewhere. One difference from origin/main is the module's: a held chord toggles once and its repeats are swallowed, where origin/main let the repeats fall through to whatever had focus.
  - Keys. The module stops every key typed in the dock at the dock's root. FormTxt also listens in the capture phase (`ui/shortcuts.ts`, custom and global shortcuts), which runs before that, so that listener now returns when `dockKeeps(event)`: the event is inside `.ft-dock`, `.ft-consent` or `.ft-tour` and is neither the chord nor a `passKey` key. `passKey` names Ctrl or Cmd with comma (Preferences, where the outside-agent settings are) and Ctrl or Cmd with Shift+P (the command palette): both open a dialog and neither changes the document. Key tips (`shell.ts`) do not start from Alt or F10 while focus is in the dock, the consent dialog or the guide.
  - Consent. `ui/agent-confirm.ts` is removed (quoted below); the module's dialog asks. `automation/bridge.ts` hands the engine's `__consent__` event to `outsideAgents.arrive(id, params, reply)`, a `withdrawn` event to `outsideAgents.gone(id)`, and a closed socket to `outsideAgents.lost()` (the engine sends what is still waiting again when the window reconnects). Each request carries the engine's `agent`, `what`, `answers` as `offers`, `always` (`all` here, so the button reads "Always allow all outside agents"), `expiresAt` as `expires`, `escape: 'deny'` (the old dialog's close was a refusal, and the engine has no "not answered" reply), and one note that keeps what the old paragraph told the person (changes show and can be undone, a report saves a file where the agent asks, Preferences, Privacy). Answers: Deny `{allowed: false}`, Allow once `{allowed: true, once: true}`, Always `{allowed: true}`; the engine stores the choice, so the old `POST /api/settings` after Allow is gone. `storedChoice` reads `agentsAllowed`, `agentsBlocked` and `sealBroken` from `GET /api/settings`; a broken seal shows the module's notice, worded through `strings.consentChanged` as "The Allow outside agents setting was changed outside FormTxt, so FormTxt asks again." (the old text said "back to Ask", and FormTxt has no control with that name). The dock menu's Outside agents entry opens Preferences on Privacy, which gains a Block all agents switch beside Allow outside agents.
  - Mount. `new Dock(adapter)` builds nothing in the page; `dock.mount(root, shell.status.root)` is called once the shell exists and `onTab` is set, where `root.insertBefore(dock.root, shell.status.root)` was. The pre-paint script in `index.html` is unchanged: it already sets the attributes and sizes the module reads.
  - CSS. `--dock-fs-md` is `--ft-14`, FormTxt's dialog title size, for the consent dialog and the guide. `terminal.css` loses `.ft-chat-bar .ft-input { width: auto; }` (the module now resets its Chat bar controls); the ask input rule and the chat status size stay because the module sizes neither.
  - Removed `ui/agent-confirm.ts`, whole: `class AgentConfirmDialog extends Dialog { private readonly text = el('<p class="ft-note"></p>'); private readonly deny: HTMLButtonElement; private answer: ((ok: boolean) => void) | null = null; constructor() { super('Allow outside agents?', 460); this.body.append(this.text); this.deny = this.button("Don't Allow", 'ghost', () => this.settle(false)); this.button('Allow', 'primary', () => this.settle(true)); } ask(text: string): Promise<boolean> { setText(this.text, text); this.open(this.deny); return new Promise((ok) => { this.answer = ok; }); } close(): void { const a = this.answer; this.answer = null; super.close(); a?.(false); } private settle(ok: boolean): void { const a = this.answer; this.answer = null; if (a) { super.close(); a(ok); } } }` and `askAgents()`, which read `lastClient` from `/mcp/status` and `sealBroken` from `/settings`, asked "... asks to run FormTxt commands on the document you have open. You see each change happen and Undo reverses it. It can also run a report, which saves a file on this computer where the agent asks. Allow outside agents now and from now on? You can turn this off in Preferences, under Privacy." and posted `{agentsAllowed: true}` to `/settings` after Allow.
  - Checked in headless Chrome at 1440 by 900 against Vite and a source engine: closed, open on a shell and open on Chat are pixel for pixel what 1.0.0-stage1 drew (0 differing pixels in each); the commit and the report list the rest.
- v0.34.0, not released yet (family dock). `dock/` (new, the family's shared module 1.0.0-stage1, copied whole and byte for byte from FormVis 38148cba `frontend/src/dock/`; never edited here, `./formtxt agents check` fails when a file differs from its `MANIFEST.json`), `dock-adapter.ts` :: `formtxtDock`, `styles/dock-tokens.css`, `app.ts` (`new Dock(formtxtDock())` where `new TerminalDock()` was), `index.html` (pre-paint and two stylesheets), `styles/terminal.css` · the dock is the module every app shares (DOCK_SPEC). Removed: `ui/terminal-dock.ts` and `ui/chat-pane.ts`, whose behaviour the module carries (same tab model, the read-only `agent` tab FormTxt's manifest calls Activity included, Chat with its permission cards, the ask bar, the note with Copy). `io/terminal-api.ts` stays: the adapter maps the module's calls onto it. The adapter: name FormTxt, noun document, start `./formtxt`; state under `formtxt.dock` ({open, side, h, w, tab}) with a one-time move from `formtxt.terminal` ({open, h}), done by the module's `moveLegacy` on construction; shortcut Ctrl+J (Cmd+J), the chord the old dock used; tabs chat, shell, claude, codex, cursor; classes `ft-tt-btn`, `ft-btn sm`, `ft-input`, `ft-note`; `t` returns the English, except the Chat lead, for which it returns FormTxt's own sentence ("It works through FormTxt's commands"), because the module's English says "tools" and the wording would otherwise change; `onTheme` is `nm:ui-settings-changed`; `mount` puts the dock before `#app > .ft-status` when the status bar is there. The module calls `mount` inside its constructor, and `app.ts` builds the dock before `mountShell` adds the status bar (its commands close over `dock`), so `mount` finds no status bar at that moment and `app.ts` keeps its own `root.insertBefore(dock.root, shell.status.root)`, in the same synchronous boot, before any paint. The token map gives each `--dock-*` token the FormTxt token the old `terminal.css` rule used (AMOLED Black and the other themes set those tokens on the root, so the dock follows them). `terminal.css` now holds only FormTxt's own layout: the grid row at the bottom, the right column (`#app` gets a second column of `--ft-dock-w`; the title bar and status bar span both columns, the ribbon and the main area stay in the first, the dock fills rows 2 and 3, so it sits between the title bar and the status bar), Home stopping at the column, Focus mode hiding the dock and its column, and three rules where FormTxt's own classes size what the module's sheet leaves alone: `.ft-input` is `width: 100%` with a minimum height of `--ctl`, so the ask input and the mode select get `width: auto` (and the input its 28 px height and padding), and `.ft-note` is 13 px, so the chat status line keeps 12 px. Pre-paint reads `formtxt.dock`, else `formtxt.terminal`, and sets `data-ft-dock`, `data-ft-dock-side`, `data-ft-dock-h`, `data-ft-dock-w`, `--ft-dock-size` and `--ft-dock-wsize`, so the reserved row or column is there in the first frame. The page itself does not reflow: the sheets are a fixed width (816 px for Letter) and pagination does not depend on the window, so the right column only narrows the scrolling area; checked with a five-page document, five pages and the same text height with the dock closed, at the bottom, at the right at 440 and 864 px, and with the window at 1000 and 700 px. Checked in headless Chrome against Vite and a source engine: see the commit for the pixel comparison and the checks.
- v0.34.0, not released yet (broken seal shown). `ui/agent-confirm.ts` :: `askAgents` · when `GET /api/settings` says `sealBroken` (the stored Allow outside agents choice was changed outside the app and the engine reset it to Ask), the question's text starts with "The saved agent permission was changed outside FormTxt, so it is back to Ask." It is part of the dialog's one paragraph, set with `setText` before the dialog opens, so nothing shifts and nothing is rebuilt. It shows each time the question is asked while the seal is broken; Allow writes a new seal and it stops. FormTxt keeps its strings in English inside the code, there is no language table to extend. Checked in headless Chrome against Vite and a source engine with a stand-in file keyring: with a stored `agentsAllowed: true` and a wrong seal the engine reported `seal: broken`, an MCP call opened the dialog with the sentence first, and Allow made the seal `ok`; with no hand edit the dialog has no sentence.
- v0.34.0, not released yet (key order on reload). `io/window-key.ts` :: `loadWindowKey`, `stillWorks` · from source, a reload used to ask `POST /api/window/key` first, which the engine answers once, so every reload after the first was refused (409) and the engine counted a second window claim that never happened. The key kept in `sessionStorage` is now tried first, with one `GET /api/collab/links?doc=d_0` (a read that needs the key and returns nothing for an id that does not exist); the bootstrap is asked only when the kept key is missing or refused, for example after the engine restarted. FormTxt has no stream ticket route, so that keyed read is the cheap check the other apps make with their ticket. Checked in headless Chrome against Vite and a source engine: load and two reloads gave one bootstrap request (200, none after), the probe 200 on each reload, the page's own catalogue write 200 each time, and a write with the kept key 200; after an engine restart the kept key was refused (403) and the bootstrap gave a new key (200) and a write worked.
- v0.34.0, not released yet (consent wording). `ui/agent-confirm.ts` :: `askAgents` · the one sentence in the Allow outside agents dialog now also says that an agent can run a report, which saves a file on this computer where the agent asks, because the same Allow covers `POST /api/reports/run`. The text is set with `setText` on the dialog's one paragraph before it opens, so nothing moves.
- v0.34.0, not released yet (window key). `io/window-key.ts` :: `loadWindowKey` takes the key once at boot from `window.__FORMTXT_WINDOW_KEY` (set by the desktop shell's initialization script, only on the engine's own origin) and deletes the global; without it, from source, it claims `POST /api/window/key` once and keeps the key in `sessionStorage` so a reload of the same tab keeps working. `keyHeaders` is added by `io/api.ts` (`call` and `upload`) to every request, and by hand to the raw writes: the keepalive save in `app.ts`, `exchange/transfer.ts` export and import, `versions/api.ts` data parse, `objects/fonts.ts` upload, `print/pdf.ts` export and open, the PDF drop in `ui/home.ts`. `keyedSocket` opens a WebSocket and sends `{"type": "key"}` as its first message; its open listener is added before any caller sets `onopen`, so it always goes first. Used by `automation/bridge.ts` (`/api/live`), `io/terminal-api.ts` `socketTo` (terminal and Chat streams) and `collab/session.ts` when there is no share-link token. `app.ts` awaits the key right after the shell is mounted, so the first paint does not wait. No visible change. Checked in headless Chrome against the Vite dev server: the page claimed the key, mirrored the catalogue, made a document, saved typed text, ran a mail merge database query, all 200 with no 403; a reload kept working; a second browser profile got no key.
- v0.34.0, not released yet (database merge data). `editor/ext/versions/merge.ts` :: `Data.query` (`{path, sql}`), `listTables`, `setQuery`, `refreshQuery`, `fillTables`; `setData` keeps `query` only when it is given, so choosing a CSV or Excel file or pasting data drops it. The Mail merge panel always shows Database file (a path field; leaving it lists the tables), Table (picking one writes `select * from "table"` into SQL), SQL and Run query and Refresh data, so nothing appears or moves when a query loads; `paint` fills the path and SQL from `settings.mailMerge.query` without touching a focused field, and the table options are replaced only when the list changes. `versions/api.ts` :: `vx.sqlite` posts to `/api/data/sqlite`. `ext/versions.ts` :: commands `merge.setQuery` (`path`, `sql`) and `merge.refresh`. Checked in headless Chrome against the Vite dev server: `merge.setQuery path=/tmp/orders-txt.db sql="select * from orders"` then `merge.info` reports 3 records, the saved document holds the query, and a DELETE is refused with the engine's text.
- v0.34.0, not released yet (repeating rows). `editor/schema.ts` :: `table_row` gains `repeat` (default false; `data-repeat="true"` and a title on the `tr`), `editor/convert.ts` :: `tableToPM` and the row writer carry `repeat`. `ext/versions/merge.ts` :: `toggleRepeatRow` flips it on the row at the cursor with one `setNodeMarkup`; `finishMerge(ed, title, mode)` sends `mode`. `ext/versions.ts` :: `merge.repeatRow`, and `merge.finish` takes `mode` (`pages` or `list`). `styles/ext-versions.css`: the marker is an inset 3 px accent box-shadow on the row's first cell, screen only, so it takes no space and nothing moves when it appears. Checked in headless Chrome: the cursor placed in the row, `merge.repeatRow` returns `{repeat: true}`, the first cell's box-shadow reads the accent, and `merge.finish mode=list` over 3 records opens one document with 3 data rows and no page break.
- v0.34.0, not released yet (groups and totals). `editor/ext/versions-spec.ts` :: `MERGE_AGGS`; `merge_field` gains `agg` (default empty; `data-agg`, drawn as `«sum of amount»`). `versions-codec.ts` :: `mergefield` reads `agg` only when it is one of `MERGE_AGGS` and writes it only when set. `ext/versions/merge.ts` :: `insertMergeField(ed, name, agg)`, `total` (the preview of a total field covers every record, since the window does not group), `finishMerge(..., groupBy)` checks the column first. The panel's Total menu (None, Sum, Count, Average, Minimum, Maximum) sits under Merge field and is always there. `ext/versions.ts` :: `merge.insertField` takes `agg`, `merge.finish` takes `groupBy`. Checked in headless Chrome: `merge.insertField name=amount agg=avg` inserts the field and the saved run keeps `agg`; `merge.finish mode=list groupBy=order_id` gives a page per order with Total 300 for 1001 and 260 for 1002.
- v0.34.0, not released yet (report run). `ext/versions.ts` :: `report.run` (`mode` list by default, `groupBy`, `format` pdf, docx or ftxt, `title`) is `finishMerge` on the open document and its mail merge data, then `print.exportPdf` or `exchange.download` with the new document's id; `ftxt` only opens it. It does not call `/api/reports/run` and takes no `out`: the window saves through the person's own export, and a file path written by the engine stays behind the outside-agent consent of that route (`./formtxt report run`). `commands` is now imported from the registry beside `CommandRegistry`. Checked in headless Chrome: `report.run groupBy=order_id format=ftxt` and `report.run format=pdf` return the new document; an unknown format is refused. The PDF download itself was not looked at.
- v0.33.0 (AMOLED Black). A true-black theme, id `amoled`, in `src/ui/themes.ts` and in the pre-paint table in `index.html`; a profile flag `oled` puts `data-oled` on `html`, and three CSS rules hang on it: hover and soft borders in `styles/tokens.css`, the ribbon body in `styles/ribbon.css`, and Dark Page at full inversion in `styles/editor.css`, so the page is black too. Entries: [themes](#themes), [index](#index), [tokens](#tokens), [dark page](#dark-page). Checked in headless Chrome at 1440 by 900, 4x CPU and a slow network with the cache off: on a cold load and on a hard reload every frame after navigation is `#000000` at the corners and centre, a live switch between Studio Dark and AMOLED Black in Preferences changes colours only, and layout shift is 0 in all three. The three browser demo pages were not rebuilt, so they do not offer the theme.

- v0.32.0 (Read and Focus mode). Since the terminal dock, `#app` has five grid rows (title bar, ribbon, main, dock, status) and only `.ft-dock` was pinned. Read mode hides `.ft-ribbon-host`, so `.ft-main` moved up into the ribbon's `auto` row and measured 0 px, and the status bar took the 1fr row: the window showed no document. `styles/terminal.css` now pins `#app > .ft-main { grid-row: 3; }` and `#app > .ft-status { grid-row: 5; }`. Focus mode's own template had three rows, so the ribbon filled the window and the page sat out of sight; `styles/editor.css` changed `body.ft-focus #app { grid-template-rows: 0 1fr 0; }` to `0 0 minmax(0, 1fr) 0 0` and hides the ribbon host with the title bar and status bar. `editor/ext/refs/footnotes.ts` :: `pageFootnotes` laid footnotes at the foot of each page only when `ed.viewMode === 'print'`, so entering Read mode moved them after the text and the paper demo went from 4 pages to 5; the test is now `ed.viewMode !== 'draft'`. Checked in headless Chrome with all three demos and a new document at 1440 and 900 px, panes and dock open and closed, throttled 4x: one frame each way. Left as they are: at 900 px with a side pane open the 816 px page scrolls sideways (Print layout does the same), and Draft view keeps a stale `.ft-sheet-notes` box.
- v0.32.0 (sparkle ban on content). The ban now covers what a person can insert. `src/data/retired-icons.json` lists FNV-1a hashes of the outline and filled paths of 38 Tabler icons (sparkle, sparkles, stars, flare, wand, moon-stars, image-generation, vip-2, subtitles-ai and every `-spark` and `-sparkle` icon) and 5 emoji codepoints. `editor/retired-icons.ts` :: `retiredPath`, `retiredEmoji` read it; `editor/icons-dialog.ts` :: `load` and `editor/emoji.ts` :: `loadEmoji`, `readRecent` drop them, so the picker, `insert.icon name=` and the emoji panel cannot offer them; `editor/shape.ts` :: `ShapeView.apply` draws an empty path for a retired icon, so a document that already holds one opens and keeps the frame's size. `tabler-icons.json` itself is unchanged: it is one 1.6 MB line with no generator, and it may not be rewritten by script, so the retired list sits beside it. `north-star` (crossing lines, an asterisk) is kept. `setup/icon_rules.py` gains `insertable_problems` with an outline test for four-point stars; `./formtxt icons --check` fails if a sparkle returns in the data. `editor/register.ts` :: `insert.icon` description counts went from "4,808 outline and 1,009 filled" to "4,770 outline and 1,005 filled".
- v0.32.0 (inline mark). `ui/shell/titlebar.ts` :: `TitleBar` draws `brandMark(16)`; removed: `<img class="ft-logo ft-tb-logo" src="/formtxt-logo.png" width="16" height="16" alt="" draggable="false">`, and from `index.html`: `<link rel="preload" href="/formtxt-logo.png" as="image">`. `styles/chrome.css` adds `.ft-tb-title .ft-mark`. `editor/word-commands.ts` :: `aboutDialog` draws `brandMark(64, 'FormTxt')` in a `.ft-wc-about-logo` box; removed: `el('<img class="ft-logo ft-wc-about-logo" src="/formtxt-logo.png" width="64" height="64" alt="FormTxt" draggable="false">')`. The window no longer loads the PNG logo; the file stays for the desktop shell and the README.
- v0.32.0 (browser demo pages). `frontend/vite.demo.config.ts` (demoPage, demoCovers, dataPacks, sharedAssets, assetUrl, escapeSymbols, classicScript) builds `demo/` (review), `demos/paper/` and `demos/newsletter/` from the real window, one `--mode` each, with `npm run demo`. For these demo files the engine's import only unzips the package and gives the document a new id, so `demo/src/shim/library.ts` and `ftxt.ts` do exactly that in the page and keep the documents in memory for the tab: reading, typing and saving are live. `GET /templates` answers an empty list; every other `/api` route answers 503 with the needs-the-engine message and the status bar reads Engine offline. Fonts, covers and the icon data are stored once in `demo/assets`. The page links show in the status bar from 1600 px wide. About 39 MB committed.

- v0.31.0 (no sparkle icon). `src/ui/icons-wordcmd.ts` :: `whatsNew` draws a page with a new-item dot. Removed: `whatsNew: L('<path d="M12 3.5l1.9 4.6 4.6 1.9-4.6 1.9L12 16.5l-1.9-4.6L5.5 10l4.6-1.9z" stroke-linejoin="round"/><path d="M18.5 15.5v4M16.5 17.5h4"/>'),`. The three-star sparkle is banned in every family app, and this pass removes anything that reads as one. `setup/icon_rules.py` (`./formtxt icons --check`, and a CI step) ports formvis's `SPARKLE_BANNED` pattern and adds a geometric check for four-point stars; it skips `src/data`, because the Tabler `sparkles` there is insertable document content, not interface. `src/ui/icons.ts` :: `agent` is now the family robot head, with `agentChat`, `terminal` and `send` added through `L()`. Removed: `agent: L('<rect x="5" y="7.5" width="14" height="11" rx="3"/><path d="M12 4v3.5M9.5 12.5h.01M14.5 12.5h.01M9.5 15.5h5"/>'),`.
- v0.31.0 (Home). `src/ui/home.ts` :: `Home.sidePanel` is formdeck 0.26.1's resizer and hide and show tabs (180 to 420 px, collapses under 120), in Home and backstage mode, stored in `formtxt.homeNav` and `formtxt.homeNavHidden` and applied in the constructor before the root is attached. `src/ui/brand.ts` :: `brandMark` is an inline SVG of the formtxt mark and the brand block reads "formtxt by nodemode.ai"; it replaces `<img class="ft-logo" src="/formtxt-logo.png" width="28" height="28">FormTxt`. The Agents group is three `data-cmd` items (`agent.claudeCode`, `agent.chat`, `view.terminal`) in place of the single item; removed from `wire()`: `else if (a === 'agents') toast('Agents drive the open window through the command bridge: ./formtxt cli list, ./formtxt cli run <id>, or POST /api/commands/<id>. An MCP server is not built yet.');`. `styles/home.css` maps to formtxt's existing tokens (`--bg-secondary`, `--border-color`, `--border-light`, `--bg-tertiary`), since it has no `--surface-*` or `--line-*`.
- v0.31.0 (demos). `src/demos/index.ts` :: `DEMOS`, `openDemo` (one at a time; fetches `public/demos/<file>`, imports it through `/api/documents/import`, opens it), `registerDemoCommands` (`demo.review`, `demo.paper`, `demo.newsletter`; `demo.paper` runs `references.updateAll` after opening). Three 16:9 cards in Home after the hero (boxes reserved by CSS), and Help > Demos in `ui/shell/word-menus.ts`. The three `.ftxt` files and their WebP covers in `public/demos/` are generated by `scripts/demo-docs.py` from the app's own model; pictures are drawn with Pillow; no stock photos and no vendor building-block names.
- v0.31.0 (terminal dock). `src/ui/terminal-dock.ts` :: `TerminalDock` and `src/ui/chat-pane.ts` :: `ChatPane` are formvis's with `ft-` classes (`ft-tt-btn`, `ft-btn sm`, `ft-input`, `ft-note`); `src/io/terminal-api.ts` holds the API methods and `socketTo`. `styles/terminal.css`: `#app` gets a fifth grid row and `.ft-dock { grid-row: 4 }`; focus mode hides the dock; Home stops above it. Token mapping, no new tokens: `--fs-*` to `--ft-*`, `--line-2` to `--border-light`, `--surface-raised` to `--bg-tertiary`, `--accent-line` to `--accent-color-dim`, `--accent-ink` to `--accent-color`, `--radius-xs` to `--radius-sm`, `--danger-text` to `--danger-soft`. `index.html` reserves the row before first paint from `formtxt.terminal`. `src/app.ts` registers `view.terminal` (Mod+J, since Shift+Mod+J is Justify), `view.newTerminal`, `agent.claudeCode`, `agent.chat`; `ui/shell/titlebar.ts` :: `syncDock` lights three title bar buttons; the commands sit at the foot of the View menu and in a Terminal group on the View tab. Dependencies `@xterm/xterm` 6.0.0 and `@xterm/addon-fit` 0.11.0 (MIT, NOTICE row). Layout shift measured 0 under 4x CPU and network throttling with the dock closed and open.
- v0.31.0 (outside agents). `src/ui/agent-confirm.ts` :: `askAgents` names the asking client and starts on Don't Allow; `automation/bridge.ts` answers the engine's `__consent__` request; `ui/prefs/dialog.ts` Privacy gains "Allow outside agents" on `/api/settings` `agentsAllowed`.
- v0.31.0 (open then, closed in v0.32.0 except the last): the read view and focus mode layout, the PNG logo in the title bar and About, and the README Demo section are done in v0.32.0 (entries above). Still open: a manual or wiki Terminal page is not written.

Earlier, v0.30.8: 2026-11-12 · the v0.30.7 review fixes.

- v0.30.8 (review, editor core). `src/editor/editor.ts` :: `toolbarSynced` is a new exported Set of zero-argument callbacks run at the end of `syncToolbar()`; the shell uses it to refresh ribbon state after every transaction. `editor/commands.ts` :: `KEEP_MARKS` (link, ins, del, comment, fmt, lang) is skipped by `clearFormatting` and by `editor.ts` :: `applyPainter`, which also no longer copies those marks; both loops used `t.name !== 'link'` and so accepted or rejected tracked changes, unanchored comments and reset the language. `editor/dialogs.ts` :: `pageGeometry` takes the current page and keeps a custom width and height (swapped on an orientation change), and Page setup lists a Custom option; `register.ts` :: `layout.setPage` does the same. `editor/mermaid.ts` :: `sanitizeSvg` removes a `style` element that holds `@import`, a non-local `url()`, `image-set(`, `expression(`, `javascript:` or a backslash escape, and tests every attribute, not only `style`. `editor/schema.ts` :: `hexColor` guards paragraph and cell shading, borders and the colour and highlight marks; `editor/convert.ts` drops non `#rrggbb` values on load; `editor.ts` :: `styleSheet` takes only `#rrggbb` and a known alignment. `editor/word-commands.ts` :: `insert.blankPage` maps the split position with bias -1 (the forward bias split one character late). `editor/word-commands.ts` :: `runClose` awaits the command for the Sort, Cell margins, Watermark and Page colour dialogs and toasts its error; the old `try { void run() } catch` could never catch. `editor/shape.ts` :: `ShapeView.destroy` releases `shapeEditing.view` and destroys the inner editor. `editor/register.ts` :: the six object double-click handlers require `ed.view.dom.contains(target)`, since the split pane shares the root class and `posAtDOM` returned -1 there. `editor/dialogs.ts` :: the chart editor passes `target: undefined` so a target can be cleared. `editor/icons-dialog.ts` :: the grid is patched with `patchList` keyed by icon name instead of `innerHTML` on every keystroke (law two). `editor/editor.ts` :: a failed picture paste or drop is toasted. `src/app.ts` :: `flush(keep)` uses `fetch` with `keepalive` for bodies under 60000 bytes, and `beforeunload` flushes and asks to confirm while a save is pending (skipped in the desktop shell). `automation/bridge.ts` :: the catalogue is mirrored again when the bridge opens.
- v0.30.8 (review, extensions). `editor/ext/versions/props.ts` :: `capture` skips password-protected documents (`isSealed`, asked once per document and cached; a failed request counts as protected) and `setSealed` drops the copy when a password is set; removed from `capture`: the unconditional `void putCopy({ id: doc.id, savedAt: Date.now(), hash: hashOf(doc.tabs), doc });`. `ext/ai/panel.ts` :: `revise` sends 600 paragraphs per request with offsets, `addSource` refuses a 13th source or 9th file, `ext/ai/state.ts` :: `ask` caps text, instruction, sources, files and history at the engine's limits, and `src/io/api.ts` :: `readable` turns an array `detail` into text (it showed "[object Object]"). `ext/collab/session.ts` :: `onInit` keeps `sendableSteps` across a whole-document replace and re-applies them, with a toast; they go back at their old positions because the engine no longer has the steps in between. `ext/refs/ops.ts` :: notes, citations and cross-references insert after the selection. `ext/proofing/spell.ts` :: a failed request no longer caches the batch as correct and retries after 20 s; removed from the catch: `for (const w of batch) unknown.set(key(lang, w), false);`. `ext/review/compare.ts` :: `applyDocument` merges the incoming media under the document's own. `ext/proofing/actions.ts` :: `replaceIssue` refuses when the text at the stored range has changed.
- v0.30.8 (review, shell and ribbon; each reproduced in headless Chrome before the change and re-run after). `src/shell.ts` :: a once-per-frame `kick` registered in `toolbarSynced` replaces the direct `selectionchange` call to `cmdStateChanged`, so the font, size and style boxes follow the caret and toggles follow keyboard formatting. `ui/shortcuts.ts` :: the recorder's `once` listener removes itself when the dialog is hidden, plain keys are refused as bindings unless they are function keys, and custom bindings do not fire in text fields or while a dialog is open. `ui/shell/controls-b/kit.ts` :: `sweep`, `controls/state.ts`, `controls/applystyles.ts` call `registry.get(id)?.run({})` directly so state reads are not recorded into macros. `ui/shell/ribbon.ts` :: `openMenu(b, byKey)` focuses the first item when opened by key and returns focus on close; saved custom tabs are filtered to well-formed entries (a malformed setup threw and left the window blank). `ui/dialog.ts` :: `close()` removes the root and `open()` re-attaches it, so closed dialogs no longer pile up. `ui/shell/qat.ts` :: the spelling entry is `proofing.checkDocument` and `file.save` is gone; `controls/panels-layout.ts` :: removed the Text Wrapping row, whose command `insert.lineBreak` does not exist. `frontend/index.html` :: the boot script honours Match System Appearance before first paint.
- v0.30.8 (open, not changed): unknown block and inline types are still not kept on save (needs opaque pass-through nodes, a schema change); the desktop shell does not hold the window close until the last save lands; a clean Mermaid `style` element can still restyle the app with plain unscoped rules; `text-align` and cell `valign` reach inline style unchecked; the global `Alt+Mod+=` and `Alt+Mod+-` bindings in `app.ts` never match, because `comboOf` builds `Mod+Alt+...`; the Breaks menu row descriptions in `panels-layout.ts` should be checked against the vendor-text rule.

Earlier: 2026-10-31 · no frontend change in 0.30.4 (Windows MIME types and Linux media packages, see backend log).

- v0.30.7 (review): three fixes, none run in a browser. `src/ui/shell/word-slots.ts` :: `tile` sets the style id and title as properties on the built button instead of placing them inside the template's attributes; style ids come from the document and a crafted one injected markup into the Styles gallery. `src/ui/shell/controls-b/slots-table.ts` :: `styleItems` passes saved table style shadings through `hexOnly` before `thumb()` puts them into SVG. `src/editor/ext/versions/protect.ts` :: `allowed` no longer passes on the `review` meta in comments-only mode (Accept all, Reject all and Suggest edits rewrote the text; adding and removing a comment still passes through the comment mark step rule), and exempts `collabRemote` and `collabInit`, the metas `collab/session.ts` really sets, where it named `collab` and `remote`, which nothing sets.
- v0.30.7 (review, open and not changed): Clear formatting and the Format Painter strip `ins`, `del`, `comment`, `fmt` and `lang` marks (`editor/commands.ts` :: `clearFormatting`, `editor/editor.ts` :: `applyPainter`); document colours and Mermaid `style` elements reach CSS unchecked (`editor/schema.ts`, `editor/convert.ts`, `editor/mermaid.ts`); Page setup resets a custom page size to Letter; `insert.blankPage` splits one character late; unknown block types are not kept on save; password-protected documents keep an unencrypted recovery copy (`ext/versions/props.ts`); AI requests over the engine's limits fail with an unreadable message; a closed Keyboard shortcuts dialog keeps capturing the next key (`ui/shortcuts.ts`); the ribbon's font, size and style boxes lag one selection behind; ribbon state reads are recorded into macros; ribbon drop-down menus cannot be used from the keyboard; a malformed saved ribbon setup blanks the window. Before: no frontend change in 0.30.3

- v0.30.2 (ledger FB-161): `public/splash.html` centred its logo, line and bar as three flex items of the body, so a paint that landed after the logo but before the rest centred the logo alone and moved it when the line and bar arrived (layout shift 1.05e-4 when the page is sent in two parts 1 s apart, found by the F7 window smoke on `/splash.html`; about 1 load in 6 to 10 on a real load). The three now sit in `.stack`, fixed at 180 by 127 px, with the line at a fixed 16 px height, so the logo's place no longer depends on later siblings. Checked: the two-part server gives shift 0 after the change.
- v0.29.5: `src/styles/doc-fonts.css` imports `./full-fonts.css` where the twelve Fontsource imports of Playfair Display, Lora and Merriweather were. That sheet declares a normal and an italic face per family over the file's weight range (Playfair 400 to 900, Lora 400 to 700, Merriweather 300 to 900), pointing at the unmodified upstream variable TTFs in `public/fonts/full` (google/fonts e7db6ca, each folder with OFL.txt). The three `@fontsource` packages are uninstalled. Reason: those families declare a Reserved Font Name, and a subset may not keep it. Checked: tsc clean, vite build copies the three folders to `dist/fonts/full` and the built CSS points at them.

---

## Org-navi-map

```
frontend/
├── index.html               pre-paint theme, font preloads, style links
├── vite.config.ts           5210 and 5310, host false, proxy to 8210
├── package.json             formtxt 0.1.0
└── src/
    ├── main.ts              boots app.ts
    ├── app.ts               shell mount, first commands, engine status
    ├── version.ts           VERSION, read by ./formtxt help
    ├── engine/model.ts      .ftxt types mirrored from the engine
    ├── engine/registry.ts   the command registry
    ├── automation/catalogue.ts  mirrors the registry to /api/commands
    ├── io/api.ts            fetch helpers and EngineError
    ├── ui/dom.ts            patch helpers (from FormDeck)
    ├── ui/icons.ts          inline currentColor SVG icons
    ├── ui/browser-menu.ts   hides the browser's right-click menu outside text (family file)
    ├── ui/themes.ts         theme profiles, the saved choice, applyTheme
    ├── ui/home.ts           Home: Start, Recent, Templates, Trash, template preview
    ├── editor/schema.ts     ProseMirror schema shaped like WordprocessingML
    ├── editor/convert.ts    .ftxt body to and from the ProseMirror document
    ├── editor/commands.ts   styles, lists, indents, alignment, marks, page break, links
    ├── editor/plugins.ts    input rules, unique ids, find and replace
    ├── editor/editor.ts     DocEditor: toolbar, page, outline, find panel, autosave hooks
    ├── editor/register.ts   editor commands in the registry, toolbar wiring
    ├── editor/dialogs.ts    paragraph settings, style editor, page setup, header and footer, word count
    ├── editor/pages.ts      Paginator: page sheets, spacer decorations, page number formats, line numbers
    ├── editor/ruler.ts      the ruler: margins, indent markers, tab stops
    ├── automation/bridge.ts WebSocket to /api/live so the CLI runs commands in the window
    ├── ui/palette.ts        Find a Command
    ├── ui/shortcuts.ts      custom and global shortcuts, the shortcuts dialog
    ├── ui/dialog.ts         modal dialog in #overlay-root
    ├── ui/toast.ts          toasts and the undo toast in #toast-root
    └── styles/              fonts, tokens (with the z scale), light mode, shell, components, home, reader
```

---

## Table of contents

- [index.html](#index)
- [src/app.ts](#app)
- [src/styles/tokens.css](#tokens)
- [src/ui/themes.ts](#themes)
- [src/ui/home.ts](#home)
- [src/ui/reader.ts](#reader)
- [src/editor/](#editor)
- [App icon and brand glyph](#app-icon)
- [src/ui/palette.ts, shortcuts.ts, automation/bridge.ts](#commands-ui)
- [Vendor feature names out of the UI](#vendor-names)
- [Equation gallery: Common equations](#equation-gallery)

---

## Equation gallery: Common equations {#equation-gallery}

- refers-to: src/ui/shell/controls-b/slots-eq.ts :: EQUATIONS, q.equation popHead; src/ui/shell/controls/panels-insert.ts :: EQUATIONS, the equation panel's heading
- kind: rationale
- logged: v0.29.3 · 2026-10-23

The owner's copyright plan (C6, approved 2026-10-23). Both galleries had Word's built-in equation list, with Word's names, order and "Built-In" heading. They now share one FormTxt set of twelve in its own order and sentence-case names under "Common equations": Pythagorean theorem, Quadratic formula, Area of a circle, Binomial theorem, Binomial series, Euler's identity, Exponential series, Pythagorean identity, Fourier series, Mass-energy equivalence, Compound interest, Normal distribution. Word's sum-to-product "Trig Identity" is dropped; Euler's identity, compound interest and the normal distribution are added to the ribbon panel. Bug fixed on the way: panels-insert.ts had the binomial formulas swapped (the series under "Binomial Theorem" and the summation under "Expansion of a Sum"); both lists now put the summation under Binomial theorem and the series under Binomial series. The formulas are standard mathematics written here; keep the names and set FormTxt's own.

---

## Vendor feature names out of the UI {#vendor-names}

- refers-to: src/editor/register.ts :: insert.wordArt, shape.properties, shape.wordArt, insert.diagram; src/editor/shape.ts :: SHAPE_LABELS.wordArt; src/editor/dialogs.ts :: shape notes, shapePropertiesDialog; src/editor/editor.ts :: Insert toolbar titles; src/app.ts :: file.open description; src/ui/shell/word-menus.ts :: Insert menu; src/ui/shell/word-tabs.ts :: Insert tab, Shape Format, IntelligentArt Design; src/ui/shell/controls/panels-insert.ts :: diagram and Text Art panels; src/ui/shell/controls-b/slots-shape.ts, slots-chart.ts :: style galleries
- kind: rationale
- logged: v0.29.3 · 2026-10-23

The owner's trademark plan (rename table approved 2026-10-23) takes Microsoft's feature names out of FormTxt's own labels: WordArt is Text Art, SmartArt is IntelligentArt, Backstage is the View Stager. Only visible labels and descriptions changed. Command ids (`insert.wordArt`, `shape.wordArt`, `insert.diagram`), slot ids (`s.wordart`, `d.styles`), ribbon ids (`wordart`, `smartart`, `smartart-design`), the `wordArt` shape kind, the `WORDART` and `SMARTART` lists and the `Backstage` class keep their names, so saved documents, shortcuts, QAT entries and agent scripts still work. Do not bring the vendor names back into labels; they may appear only where FormTxt says a .docx object is read or written.

## App icon and brand glyph {#app-icon}

### app icon · the form family icon (owner's design)
- refers-to: public/favicon.svg; src/ui/icons.ts `brand`; ../src-tauri/icons/ (icon.icns, icon.ico, icon.png, 32x32.png, 128x128.png); ../src-tauri/tauri.conf.json `bundle.icon`
- kind: rationale
- logged: v0.5.1 · 2026-10-21 (designed by the owner on branch feat/app-icon-redesign at e26a2c3, re-made here by hand on main)
- The orange T tile becomes the form family icon: the dark tile with bloom, rim and drop shadow; a dark glass page with its own edge and shadow; a raised pilcrow in one diagonal spectrum gradient (#3A7BFF, #9A5CFF, #FF4F7A, #FFAE2B) with gloss, a soft blurred highlight and a light inset rim; two typed lines sunk into the page and a glowing text caret after the second. favicon.svg is the vector source. The macOS .icns uses the 824 px tile in a 1024 canvas with a 100 px margin; .ico and the PNGs are full bleed, and icon.png is a 1024 px master. icon.icns and icon.ico are new and listed in `bundle.icon` so macOS and Windows bundles use them instead of converting the PNG. The `brand` glyph keeps its filled currentColor tile with the pilcrow knocked out in `--bg-secondary`.

## src/ui/palette.ts, src/ui/shortcuts.ts, src/automation/bridge.ts {#commands-ui}

### palette · only commands without values
- refers-to: src/ui/palette.ts :: render()
- kind: rationale
- logged: v0.4.0 · 2026-10-21
- Find a Command lists commands that run without parameters; value commands (font, size, colour, style) stay on the toolbar and in the CLI, so the palette never runs one with a missing value.

### shortcuts · custom keys first
- refers-to: src/ui/shortcuts.ts :: constructor keydown capture
- kind: rationale
- logged: v0.4.0 · 2026-10-21
- A capture-phase listener runs custom bindings (saved as `keys` in settings) and a few global ones (palette, shortcuts, word count, Format Painter) before ProseMirror sees the key, so a rebinding wins; the editor's built-in keymap still answers everything else.

### bridge · the window runs commands for the CLI
- refers-to: src/automation/bridge.ts :: connectBridge()
- kind: explainer
- logged: v0.4.0 · 2026-10-21
- The window keeps a WebSocket to `/api/live` (reconnecting with backoff up to 10 s) and answers `run` messages with the registry's result, so `./formtxt cli run` and `POST /api/commands/<id>` act on exactly what the person sees.

## src/ui/home.ts {#home}

### home · ported from FormDeck
- refers-to: src/ui/home.ts :: class Home
- kind: explainer
- logged: v0.2.0 · 2026-10-21
- Structure, nav, hero dropzone, card grids, context menu, inline confirm bar, multi-select and the undo toast follow FormDeck 0.23.0's `ui/home.ts`, renamed `ft-` and pointed at documents.

### home · no shift on list changes
- refers-to: src/ui/home.ts :: trashDocs(), restore(), upsert()
- kind: rationale
- logged: v0.2.0 · 2026-10-21
- Delete and Undo update the grid at the click, before the engine answers, so the cards move inside the browser's input window instead of a second later. Opening or creating a document calls `upsert` while Home is hidden, so reopening Home never inserts a card under the pointer. Verified: zero layout-shift entries over the whole throttled run.

### home · recent grid and the empty card
- refers-to: src/ui/home.ts :: renderDocs()
- kind: explainer
- logged: v0.2.0 · 2026-10-21
- The skeleton card holds the first row until the library loads; the empty card lives in its own grid so `patchList` never removes and re-adds it.

### home · first paint
- refers-to: src/app.ts :: startApp() Promise.all before revealApp
- kind: rationale
- logged: v0.2.0 · 2026-10-21
- The app is revealed after the library and templates load (capped at 1.5 s) and fonts are ready, so Home appears complete.

## src/ui/reader.ts {#reader}

### reader · removed in v0.3.0
- refers-to: src/ui/reader.ts (deleted)
- kind: removed-code
- logged: v0.3.0 · 2026-10-21
- The read-only page view (class Reader: one continuous sheet, styles resolved through `basedOn` into inline CSS per block) was replaced by `src/editor/editor.ts`. Its page styling lives on in `styles/reader.css` (`.ft-page` and the template layout rules), which the editor uses.

## src/editor/ {#editor}

### editor · a Word-shaped schema, not Form.md's
- refers-to: src/editor/schema.ts :: nodes, marks
- kind: rationale
- logged: v0.3.0 · 2026-10-21
- Form.md's schema is block-tree and Notion-shaped. FormTxt's mirrors WordprocessingML instead: a heading is a paragraph with a heading style, a list item is a paragraph with list kind and level (Word's numbering), and direct formatting lives in paragraph attributes and marks. That keeps `.docx` mapping 1:1 in Phase 7. The ProseMirror plumbing (history, input rules, keymaps) follows Form.md's usage.

### editor · styles as one stylesheet
- refers-to: src/editor/editor.ts :: styleSheet(), load()
- kind: rationale
- logged: v0.3.0 · 2026-10-21
- Paragraph styles become one `<style id="ft-doc-styles">` keyed on `p[data-style]`, rewritten only when a document loads, so restyling never touches paragraph nodes. Direct formatting rides on the paragraph's inline style and wins.

### editor · fonts before the document shows
- refers-to: src/editor/editor.ts :: loadFonts()
- kind: rationale
- logged: v0.3.0 · 2026-10-21
- Every font a document names is loaded (regular and bold, capped at 1.5 s) before its content is mounted, so text never reflows after it appears.

### editor · lists drawn with CSS counters
- refers-to: src/styles/editor.css :: p[data-list]
- kind: explainer
- logged: v0.3.0 · 2026-10-21
- Numbers count with CSS counters l0 to l8 that reset on any non-numbered block; bullets cycle disc, circle, square by level; a checklist box is the paragraph's ::before and a mousedown inside it toggles `checked`.

### editor · Enter and next style
- refers-to: src/editor/commands.ts :: splitWithNextStyle()
- kind: explainer
- logged: v0.3.0 · 2026-10-21
- Enter at the end of a paragraph gives the new one the style's `next` (a heading is followed by Normal); Enter on an empty list item leaves the list, as Word and Docs do. Duplicate ids from splits are renumbered by the `uniqueIds` plugin outside history.

### editor · autosave
- refers-to: src/app.ts :: flush(), DocEditor hooks.changed
- kind: explainer
- logged: v0.3.0 · 2026-10-21
- Saves 700 ms after the last change with a full PUT of the document, serialised through one promise chain so saves never overlap; leaving for Home, opening another document or closing the window flushes first.

### editor · document tabs
- refers-to: src/editor/editor.ts :: states, selectTab(), addTab(), current()
- kind: rationale
- logged: v0.4.0 · 2026-10-21
- One EditorView, one EditorState per tab kept in a map, swapped with `updateState`, so each tab keeps its own undo history and switching never remounts the page. `current()` serialises every tab that has a state; untouched tabs pass through as loaded.

### editor · collapsible headings
- refers-to: src/editor/plugins.ts :: collapsePlugin; editor.ts mousedown left of a heading
- kind: explainer
- logged: v0.4.0 · 2026-10-21
- `collapsed` is a paragraph attribute (saved, like Docs keeps the default per document); the plugin adds `ft-folded` node decorations from a folded heading to the next heading of the same or a higher level. The caret is the heading's ::after in the left margin, and a mousedown left of the heading box toggles it.

### editor · Format Painter
- refers-to: src/editor/editor.ts :: togglePainter(), applyPainter()
- kind: explainer
- logged: v0.4.0 · 2026-10-21
- One-shot: copies the marks at the cursor and the paragraph's style and direct formatting; the next mouseup in the page applies them (marks only to a non-empty selection), as Word's single click does.

### editor · styles outside undo
- refers-to: src/editor/editor.ts :: setStyles(); src/editor/dialogs.ts :: stylesDialog()
- kind: warning-context
- logged: v0.4.0 · 2026-10-21
- Style edits change `doc.styles` and rewrite the stylesheet. Until v0.42.1 they were not part of ProseMirror's undo history; since v0.43.0 they are, as a `DocStep` (entry "undo for styles and pages" above).

### editor · pagination options stored ahead of layout
- refers-to: src/editor/dialogs.ts :: paragraphDialog()
- kind: todo
- logged: v0.4.0 · 2026-10-21
- keepNext, keepLines, widowControl and tab stop positions are saved and shown in the dialog; they only change rendering once Phase 3 lays out pages. Tab stops today set the paragraph's `tab-size` from the first stop.

### pages · one flow, spacers between pages
- refers-to: src/editor/pages.ts :: Paginator.layout()
- kind: rationale
- logged: v0.5.0 · 2026-10-21
- The document stays one contenteditable flow. After each change, in one animation frame and before paint, the paginator clears its decorations, measures every block and every line in natural flow, then places spacer widgets: a block spacer to move a whole paragraph (or a keep-with-next chain of up to five) to the next page, or an inline block-display spacer at a line start to split a paragraph, honouring widow and orphan control and keep lines together. The page sheets (background, header, footer, watermark) are absolutely positioned behind the flow and patched per page.

### pages · measuring traps found and fixed
- refers-to: src/editor/pages.ts :: layout(); styles/editor.css .ft-pm-root display flow-root
- kind: warning-context
- logged: v0.5.0 · 2026-10-21
- Three traps, each found by a throttled run that checked every line against its page body: the first paragraph's margin collapsed through the editor root and offset every coordinate (fixed with `display: flow-root`); the paged-mode CSS (page breaks lose their margins) was applied after measuring on the first pass (the mode is now set before measuring); and CSS `zoom` changed line wrapping, so zoom is now a transform that never alters layout. Spacer heights get a correction pass against their target page tops, which absorbs margin collapse and line-box rounding.

### pages · margins and scroll anchoring (v0.6.0)
- refers-to: src/editor/pages.ts :: layout() force and block breaks, lineStart(); styles/editor.css .ft-scroll overflow-anchor
- kind: warning-context
- logged: v0.6.0 · 2026-10-21
- Two more traps, both found by the per-line check. A moved block's own top margin (a cover title has 220 pt before it) sits between the spacer and the block, so the running offset is now set from where the block actually lands (next page top plus its top margin), and a page-top test subtracts that margin so a tall block can never loop. And CSS scroll anchoring moved the scroll position while spacer heights were being corrected, which shifted every later measurement whenever the view was scrolled; the scroll area turns anchoring off and each correction re-reads the root's position. Line starts are found from text ranges, not screen coordinates, so splits work for paragraphs scrolled out of view.

### ruler and views
- refers-to: src/editor/ruler.ts; src/editor/editor.ts :: setView(), insertCover()
- kind: explainer
- logged: v0.6.0 · 2026-10-21
- The ruler is sticky above the pages and patched from the selection (ticks rebuilt only when page width, margins or zoom change); dragging a marker sets the paragraph's indent, first-line indent or right indent on release, snapped to 4.5 pt. Views are not saved: Draft lays out like pageless with no sheets, Read mode turns editing off, Focus hides the chrome; Esc returns to Print layout. Line numbers are measured after pagination and drawn on the sheets, so they never affect the flow.

### tabs · widths set before pagination
- refers-to: src/editor/tabs.ts :: layoutTabs(); src/editor/pages.ts :: beforeMeasure
- kind: rationale
- logged: v0.7.0 · 2026-10-21
- A tab is an atom span whose width is set from the paragraph's stops. Widths change line wrapping, so the paginator calls `layoutTabs` after clearing its spacers and before measuring; every tab is reset to zero first and measured left to right from the page margin. Right, centre and decimal stops measure the text up to the next tab (decimal up to the first `.`). Past the last custom stop it falls back to the default stop every 36 pt, as Word does.

### sections · one geometry, many sections
- refers-to: src/editor/pages.ts :: sectionStarts, paint() plan; src/editor/editor.ts :: insertSectionBreak(), updateSectionById()
- kind: warning-context
- logged: v0.7.0 · 2026-10-21
- A section break forces a new page and records which page its section starts on; painting then picks each sheet's section, its first, even or default header and footer, and its page number (restarting where `pageNumberStart` is set, continuing otherwise). Page size, orientation, margins and columns still come from the first section, because the whole tab is one flow with one width. Mixed orientation and columns need blocks positioned per page, which is a later phase. Until v0.42.1 deleting a break left its section entry in `sections`; since v0.43.0 it goes with the break (entry "sections no break names" above).

### header and footer · typed on the page
- refers-to: src/editor/register.ts :: dblclick handler
- kind: explainer
- logged: v0.7.0 · 2026-10-21
- Double-click turns the sheet's header or footer `contenteditable="plaintext-only"`; Enter or leaving it saves through `updateSectionById` for that sheet's section and which part (first, even or default), Esc puts the text back. Painting skips a header that is being edited so a relayout never overwrites typing.

### tables · prosemirror-tables with a Word-shaped file
- refers-to: src/editor/schema.ts :: table nodes; src/editor/table.ts; src/editor/convert.ts :: tableToPM(), tableFromPM()
- kind: rationale
- logged: v0.8.0 · 2026-10-21
- Cell selection, merging, splitting, column resizing and keeping rows rectangular come from prosemirror-tables (MIT), the same model Word uses (spans, a column grid). The editor keeps widths per cell in pixels (`colwidth`); the file keeps one `columns` list in points, rebuilt from the table map on save. Table nodes are declared after `paragraph` in the schema because ProseMirror fills `block+` with the first block type, and a new document must start with a paragraph. `FtTableView` extends the library's view only to mirror look, repeat and alignment onto the `<table>` element by attribute, so a change never rebuilds the table.

### tables · rows split across pages
- refers-to: src/editor/pages.ts :: layout() table branch, rowSpacer(), repeatRow()
- kind: warning-context
- logged: v0.8.0 · 2026-10-21
- A table that crosses the page bottom gets a spacer `<tr>` widget before the first row that does not fit, then a clone of each header row (when `repeatHeader` is on and those rows are all `<th>`). Both are widgets inside the table body, so the rows around them are never re-rendered; the clones are `contenteditable=false`, `aria-hidden` and keyed by a hash of their HTML so an edited header refreshes them. The header and first body row stay together: if they cannot fit, the whole table moves. A row taller than a page is not split, matching Word with "allow row to break across pages" off. Borders belong to cells, not the `<table>`, so the spacer row draws no side lines across the page gap.

### tables · toolbar kept short
- refers-to: src/editor/editor.ts :: toolbar; src/editor/register.ts :: table context menu
- kind: rationale
- logged: v0.8.0 · 2026-10-21
- Only Insert table and Table properties sit on the toolbar (properties is disabled outside a table, by attribute, so the toolbar never changes width). Row, column, merge and header actions live in a right-click menu on cells, rendered in `#overlay-root`, and every action is also a `table.*` command for the palette and CLI.

### pictures · one inline node, six wraps
- refers-to: src/editor/schema.ts :: image; src/editor/picture.ts :: PictureView; styles/editor.css .ft-pic
- kind: rationale
- logged: v0.9.0 · 2026-10-21
- Every picture is an inline atom anchored where it sits in the text, like Word's anchor. Wrapping is CSS on the same node: inline-block for inline, float for square and tight (tight adds `shape-outside` from the picture's alpha), a shrink-wrapped block for top and bottom, and absolute positioning from the paragraph (paragraphs are `position: relative`) for behind and in front. `.ft-pm-root` is `isolation: isolate`, so `--z-behind` puts a picture under the text but still above the page sheet; a selected behind-text picture is raised so it can be dragged. Floats and inline pictures take part in line measuring, so the paginator never splits a page through one.

### pictures · edits without re-rendering
- refers-to: src/editor/picture.ts :: down(), move(), commit()
- kind: rationale
- logged: v0.9.0 · 2026-10-21
- Resize handles and moving a free picture change only inline styles while the pointer is down, then commit one `setNodeMarkup` on release; `update()` patches styles in place, so the image element is never replaced and never reloads. Pointer distances are divided by the ratio of the picture box's on-screen width to its layout width, which covers zoom; the ratio comes from the outer box because a rotated frame's bounding box is wider than its layout box (a throttled run caught a rotated picture moving 18 percent short). Crop shows the picture inside a clipped frame sized to the cropped area. Corner handles keep proportions unless Shift is held.

### pictures · media
- refers-to: src/editor/editor.ts :: insertPictures(); src/editor/schema.ts :: mediaUrl()
- kind: warning-context
- logged: v0.9.0 · 2026-10-21
- Files go to `POST /api/documents/{id}/media` first and come back named by content hash; the editor reads the natural size, records metadata in `doc.media` and inserts the picture fitted to the page body. Paste and drop of image files use the same path. Pictures copied between two documents are copied across on paste (see "pictures · pasting between documents", v0.10.0). Media is never pruned when a picture is deleted, so Undo always works; compacting the package is later work.

### charts · Form.md's renderer, FormTxt's data
- refers-to: src/editor/chart/chartdraw.ts, chartkinds.ts (ported), chart/chart.ts :: toResult(), ChartView
- kind: rationale
- logged: v0.10.0 · 2026-10-21
- The two drawing files are Form.md's, kept as close to the original as possible (double quotes and all) so fixes can travel between the repos. They draw into an SVG by keyed element reuse, so a chart edit patches marks in place rather than rebuilding the SVG. Form.md feeds them query results; FormTxt keeps a chart's own table (`categories` by `series`) in the node and `toResult` turns it into the same shape: the first series' aggregate is the big number, `dots` treats each series as a group of points, and `calendar` keys categories by date. Notes carried over from the original comments: `fitText` tries the full value then the compact one at the largest size that fits; axis day labels drop the current year; legends wrap onto more rows and shrink to 10 then 9 px instead of dropping items, never clipping an item's value tail; the doughnut and gauge totals are sized to the hole's chord at the text's cap height; data labels fall back from full to compact values, then drop the smaller of each colliding pair, and stay inside the chart box.

### charts · locale
- refers-to: src/editor/chart/types.ts :: locale()
- kind: warning-context
- logged: v0.10.0 · 2026-10-21
- `navigator.language` can be a POSIX-style tag such as `en-US@posix` (the headless test browser reports exactly that), which `Intl.NumberFormat` rejects; inserting a chart then threw. The locale is canonicalised once, with `en-US` as the fallback.

### charts · colours on paper
- refers-to: styles/editor.css figure.ft-chart
- kind: rationale
- logged: v0.10.0 · 2026-10-21
- Chart colours are fixed light-theme values scoped to `figure.ft-chart`, not app tokens, because the page is paper in both themes and an exported chart must look the same as the page. The first series takes the document's template accent.

### pictures · pasting between documents
- refers-to: src/editor/schema.ts :: image parseDOM, from; src/editor/editor.ts :: adoptForeignMedia()
- kind: explainer
- logged: v0.10.0 · 2026-10-21
- Copied pictures carry their source document in the image URL, which parsing turns into a transient `from` attribute (never saved). While `from` is set the picture shows from the source document; after a paste or drop the editor fetches the file, uploads it here (the content-hash name stays the same), records its metadata and clears `from` outside undo history. Crop, rotation and adjustments travel in `data-pic`.

### shapes · one node for shapes, text boxes and WordArt
- refers-to: src/editor/shape.ts :: shapePath(), ShapeView; styles/editor.css .ft-shape
- kind: rationale
- logged: v0.11.0 · 2026-10-21
- Shapes reuse the picture model: an inline atom anchored in its paragraph, the same wrap modes (minus tight) and the same handle, drag and commit-on-release maths, with the ratio taken from the outer box so zoom and rotation do not skew distances. Outlines are SVG paths generated for the current size (the stroke is inset by half its width so it never clips); text is an HTML layer on top so it wraps and takes document fonts. Text is plain, typed in place after a double-click (`plaintext-only`, Ctrl+Enter or leaving saves, Esc cancels); rich paragraphs inside text boxes would need nested editors and are later work. WordArt is the same node with no outline and a style class; its colours come from CSS variables, so the inline text colour is not set for WordArt (a throttled run caught the fill style rendering black when it was).

### equations · KaTeX
- refers-to: src/editor/math.ts :: MathView, loadMathFonts(); styles/doc-fonts.css
- kind: rationale
- logged: v0.11.0 · 2026-10-21
- Equations store LaTeX and render with KaTeX (`throwOnError: false`, so bad input shows its source in red instead of throwing). The view re-renders only when the source or display flag changes. KaTeX's fonts load before a document containing equations is shown, and the equation dialog loads them while the preview is open, so an inserted equation never reflows when its font arrives. Inserting while an equation, shape or picture is selected replaces it, as in Word; the dialog edits the selected equation in place.

### shapes · icons and ink are paths, not new node types
- refers-to: src/editor/shape.ts :: ShapeView.apply(); src/editor/icons-dialog.ts; src/editor/ink.ts :: InkTool
- kind: rationale
- logged: v0.12.0 · 2026-10-21
- Icons and ink strokes are shape runs with a stored `path`, so they get wrapping, handles, rotation, dragging and the properties dialog for free. Icons keep Tabler's 24 by 24 box with `preserveAspectRatio` meet and its stroke of 2 box units, so the line weight scales with the icon as in the library; ink keeps the drawn box stretched (`none`) with `vector-effect: non-scaling-stroke`, so a resized stroke keeps its pen width. The icon library (1.6 MB) is fetched only when the picker or `insert.icon` first needs it, and the picker draws at most 240 matches.
- Ink: Draw mode lays a transparent layer over the pages (stacked at `--z-chrome` inside `.ft-pages`), draws the live stroke in that layer, and on release anchors a shape to the paragraph under the stroke's top left with `x` and `y` measured from that paragraph, so the stroke lands where it was drawn (a throttled run matched to the pixel). Points closer than 1.5 screen pixels are skipped.

### pictures and shapes · rotation handle and effects
- refers-to: src/editor/picture.ts, src/editor/shape.ts :: angleOf()
- kind: explainer
- logged: v0.12.0 · 2026-10-21
- The round handle above a selected picture or shape rotates it by the angle swept around the box centre from where the drag started, added to the current rotation (so grabbing a rotated object never makes it jump); Shift snaps to 15 degrees. Picture borders are an inset box shadow on a `::after` layer so they sit over the image without changing its size; rounded corners clip through the frame's `overflow: hidden`. Shape gradients are a per-view `linearGradient` with a random id.

### diagrams · FormDeck's layouts, FormTxt's renderer
- refers-to: src/editor/diagram.ts :: generate(), renderDiagram(), DiagramView
- kind: rationale
- logged: v0.13.0 · 2026-10-21
- The 12 layout functions are FormDeck's, kept line for line where possible. FormDeck emits slide shapes with theme colour references; here each layout emits plain boxes (geometry, frame, hex colours, text lines), drawn as SVG paths with a positioned HTML text layer so text wraps and fits like FormDeck's shrink-on-overflow (the same size search). Colours: colourful cycles the document accent and five fixed hues; the shade schemes darken then lighten one hue across the items, as FormDeck's lumMod and lumOff do. Items are a plain tree with no ids; text is edited as indented lines. The view redraws only when layout, items, style, colours, size or the accent change.

### pictures · cropping on the picture
- refers-to: src/editor/picture.ts :: cropMode(), cropDown(), paintCrop()
- kind: explainer
- logged: v0.14.0 · 2026-10-21
- Crop mode keeps the image element where it is (it already sits at the uncropped size, offset by the crop) and lets the frame overflow, then lays a box over the whole image with a window for the kept area; the window's huge white box shadow, clipped by the box, dims what will be cut. Handles move the window's edges (at least 5 percent stays, at most 90 percent is removed per axis), dragging inside moves the window, and pointer distances are turned into the picture's own axes so rotated pictures crop along their edges. Nothing is written to the document until the mode ends: Enter, clicking elsewhere or deselecting applies one `setNodeMarkup` with the new crop and a size that keeps the image's scale; Esc discards. While cropping the view ignores attribute updates and PM ignores its pointer events.

### pictures and shapes · fixed to the page
- refers-to: src/editor/editor.ts :: placePageAnchored(); picture.ts and shape.ts apply()
- kind: rationale
- logged: v0.14.0 · 2026-10-21
- An object stays a run in its paragraph, so it moves between pages with the text that anchors it; with `relative: page` its offset is measured from that page instead. After every layout the editor finds each page-anchored object's paragraph, which page it is on, and writes the paragraph-to-page offset into `data-ox` and `data-oy`; the views add those offsets to `x` and `y`, and a drag subtracts them before saving. The objects are absolutely positioned, so placing them never changes the flow and cannot loop the paginator.

### shapes · formatted text in a nested editor
- refers-to: src/editor/shape.ts :: edit(), finish(), renderText(), shapeEditing; src/editor/editor.ts :: run()
- kind: rationale
- logged: v0.15.0 · 2026-10-21
- A shape stays an inline atom, so its text cannot be ordinary document content. Double-clicking mounts a second ProseMirror view with the same schema inside the shape (history, Ctrl+B, I and U, base keys); finishing turns its doc into paragraph blocks with `fromPM` and stores them in `content`, plus the plain text in `text`. Text with no formatting is stored as plain `text` only, so simple boxes stay simple. While a box is open, `DocEditor.run` sends commands to the nested view first, so the toolbar and palette format inside the box; focus moving to the toolbar (a select takes focus) does not close the box, anything else does. Outside editing the box shows a static DOMSerializer copy, rebuilt only when `content` changes. Normal-style paragraphs inside boxes inherit the shape's font, size, colour and alignment; other styles keep their own.

### shapes · connectors follow layout
- refers-to: src/editor/shape.ts :: placeConnectors(), edgePoint(), ShapeView.placeConnector()
- kind: warning-context
- logged: v0.15.0 · 2026-10-21
- A connector is a shape run that names two shape ids; it is placed after every layout (and live while a connected shape is dragged or resized) from the two shapes' frames, between the facing edge midpoints, relative to the connector's own paragraph. A connector whose shape is missing is hidden; a hidden element has no `offsetParent`, so the placer falls back to the connector's paragraph, otherwise an Undo that restores the shape left the connector hidden for good (caught by a throttled delete-and-undo run). Shapes get ids when inserted, and older shapes get one the first time they are connected.

### pages · atom blocks at a page break
- refers-to: src/editor/pages.ts :: layout() posOf()
- kind: warning-context
- logged: v0.13.0 · 2026-10-21
- `posAtDOM(element, 0)` returns the position inside a node with content but the position before an atom block such as a chart or diagram, so `- 1` put the page break before the previous block: a chart or diagram that did not fit pushed the block above it to the next page as well (present since charts arrived in 0.10.0, seen in a diagram screenshot). `posOf` now checks `nodeDOM` and only steps back for nodes with content.

### app · word count on open
- refers-to: src/app.ts :: openDocument()
- kind: warning-context
- logged: v0.11.0 · 2026-10-21
- The recent-card word count read `r.text` on every run, so any document with a tab, picture, shape or equation run raised "Cannot read properties of undefined (reading 'split')" in a toast on open (since 0.7.0; the document still opened). Only text runs are counted now.

### pages · cost
- refers-to: src/editor/pages.ts :: layout()
- kind: todo
- logged: v0.5.0 · 2026-10-21
- Every layout measures the whole tab, so very long documents cost a forced layout per change (26 pages stays smooth under 4x CPU throttling). Starting from the first changed page moves to a later phase.

### toolbar · focus
- refers-to: src/editor/register.ts :: registerEditorCommands() mousedown
- kind: rationale
- logged: v0.3.0 · 2026-10-21
- Toolbar buttons cancel mousedown so the selection never leaves the page; selects and colour inputs run their command on change with the chosen value.

### fields · recalculation
- refers-to: src/editor/fields.ts :: updateFields(); src/editor/editor.ts :: scheduleFields()
- kind: rationale
- logged: v0.16.0 · 2026-10-21
- Formula fields are plain inline atoms rendered by `toDOM`; only their `result` attr changes, so a recalculation swaps one text node and nothing reflows beyond the cell. Any document change (other than the paginator's and the fields' own) schedules a 400 ms debounced pass; opening a document runs one at once, and F9 or `fields.update` forces one. A pass sends every formula with its table grid in one request and repeats up to three times so a formula that reads another formula's cell settles. Result updates skip the undo history, and a pass whose document changed under it is dropped and left to the next one.

### fields · grid text
- refers-to: src/editor/fields.ts :: gridOf()
- kind: explainer
- logged: v0.16.0 · 2026-10-21
- The grid is built from `TableMap`, so merged cells report their text at their top-left slot and blanks elsewhere, and a cell that holds a field contributes the field's last result, which is what lets `=SUM(ABOVE)` see a subtotal formula above it.

### fields · dialog preview
- refers-to: src/editor/dialogs.ts :: formulaDialog()
- kind: explainer
- logged: v0.16.0 · 2026-10-21
- The preview places a probe field at the selection in a throwaway transaction to learn its table cell, then asks the engine for the result, so the dialog shows exactly what Insert will produce, including syntax errors and their message.

### tables · cell borders
- refers-to: src/editor/table.ts :: setCellBorders(); src/editor/schema.ts :: bordersAttr
- kind: rationale
- logged: v0.17.0 · 2026-10-21
- Borders live per cell and per side and are written as inline `border-*` styles, which beat the table look's class rules, so a look still draws every edge nobody set. Outside and inside are measured from the selected rectangle, not each cell, as Word does. Tables use collapsed borders, so `none` is drawn as `hidden`, which also removes the neighbour's shared line; a removed edge then stays gone whichever cell set it. Double lines need at least 3 px to show both strokes, so narrower double borders are drawn at 3 px.

### lists · number formats
- refers-to: src/editor/schema.ts :: paraAttrs() listFmt; src/styles/editor.css :: data-fmt rules
- kind: rationale
- logged: v0.17.0 · 2026-10-21
- CSS `counter()` cannot take its style from a variable, so each level has one rule per number style keyed on `data-fmt` (54 rules), while the text before and after the number travels as `--ft-num-pre` and `--ft-num-suf` custom properties set inline on the paragraph, which `::before` content can read. A restart is an inline `counter-reset` on the item itself (start minus one, since the item's own increment runs after it) that also resets the deeper levels. Enter copies the format to the new item but drops `start`, so only the item that was restarted restarts. Long markers widen the marker box through `--ft-num-w` instead of wrapping.

### styles · style sets
- refers-to: src/editor/stylesets.ts :: applyStyleSet(); src/editor/editor.ts :: applyStyleSet()
- kind: rationale
- logged: v0.17.0 · 2026-10-21
- A style set patches font, size, colour and spacing on Normal, Title, Subtitle, Quote and Heading1 to Heading9 and leaves every other key (keep with next, outline level, indents) alone. The set's fonts are loaded before the style sheet is swapped, so the page restyles once in its final fonts rather than reflowing again when a web font arrives; the gallery waits for all nine sets' fonts before it opens for the same reason. Like other style edits, applying a set is not in the undo history; Standard restores the defaults.

### chips · the @ menu
- refers-to: src/editor/chips.ts :: chipPlugin, ChipMenu
- kind: rationale
- logged: v0.18.0 · 2026-10-21
- Typing @ at the start of a paragraph or after a space or bracket opens the menu; after a letter it does not, so email addresses typed as text stay text. The plugin state is only `{active, from, query}`, mapped through every transaction and dropped when the cursor leaves the paragraph, the query grows past 40 characters or holds two spaces, or the @ is deleted. The menu is created once in `#overlay-root` and patched by key on every keystroke, so filtering never rebuilds it. The plugin sits ahead of the keymaps in the plugin list so Enter, Tab and the arrows reach the menu before they split paragraphs or indent.

### chips · data loading
- refers-to: src/editor/chips.ts :: loadDocs(), loadAuthor(), peopleIn()
- kind: explainer
- logged: v0.18.0 · 2026-10-21
- The document list (cached 30 s) and the author name load when @ is typed; the menu first shows dates, people and dropdowns and the documents group appears when the list arrives. People come from person chips already in the document plus the author preference; there is no contacts directory.

### chips · class name
- refers-to: src/editor/schema.ts :: chip toDOM
- kind: gotcha
- logged: v0.18.0 · 2026-10-21
- The in-document chip is `.ft-smart-chip`, not `.ft-chip`: Home's filter chips already own `.ft-chip` in `components.css`, and sharing it gave every smart chip Home's border.

### chips · click actions
- refers-to: src/editor/chips.ts :: chipActions(), openChipActions()
- kind: explainer
- logged: v0.18.0 · 2026-10-21
- Clicking a chip selects it and opens the same menu in actions mode at the chip: options for a dropdown, Today, Change date or Turn into text for a date, Email and Copy email for a person, Open document for a document chip. Edits replace the chip's attrs in one transaction, so Undo restores the previous value.

### fields · class name
- refers-to: src/editor/schema.ts :: field toDOM
- kind: gotcha
- logged: v0.19.0 · 2026-10-21
- The in-document field is `.ft-docfield`. From 0.16.0 to 0.18.0 it was `.ft-field`, which the dialogs' form rows own in `components.css` (`display: grid` and a top margin), so formula results drew as blocks; variables made it obvious. Like `.ft-smart-chip`, document node classes avoid names the chrome already uses.

### fields · variables
- refers-to: src/editor/fields.ts :: syncVariables(), insertVariable(); src/editor/editor.ts :: setVariables()
- kind: rationale
- logged: v0.19.0 · 2026-10-21
- Variables live on the document (`variables`) and are shown by `field` runs of kind `variable`; the value is copied into the run's `result` so other readers show it. Changing a value rewrites the affected fields in one transaction outside the undo history, like formula results; inserting a variable writes its value straight into the new field so it never appears empty first. A field naming a missing variable shows `!name` in the error colour.

### chips · placeholders
- refers-to: src/editor/chips.ts :: fillPlaceholders(), placeholderNames()
- kind: explainer
- logged: v0.19.0 · 2026-10-21
- A placeholder is a chip kind whose only data is a name. Typing @ and any text offers "Placeholder: text"; names already in the document are listed first. Filling replaces each matching chip with plain text carrying the marks at its position, in one undoable transaction, last match first so positions stay valid.

### blocks · building blocks
- refers-to: src/editor/blocks.ts :: builtInBlocks(), insertBlock(), selectionBlocks()
- kind: rationale
- logged: v0.19.0 · 2026-10-21
- Built-in blocks are written as `.ftxt` block JSON and go through the same `blocksToNodes` as an opened document, so they use chips, placeholders, lists and tables exactly as saved files do; table columns are sized from the current body width when inserted. Saved blocks are the selection's blocks with ids and sections stripped (so inserting one twice cannot duplicate ids) and pictures removed by the engine, since media belongs to one document's package. Inserting into an empty paragraph replaces it rather than leaving a blank line above. Built-in blocks also appear in the @ menu, as in Google Docs.

### pages · rows breaking across pages
- refers-to: src/editor/pages.ts :: splitRow(), maskSplitTables()
- kind: rationale
- logged: v0.20.0 · 2026-10-21
- A row that crosses the page bottom is split when at least one line of one cell fits on the current page; otherwise the row moves whole, as before. Each cell is cut independently: its paragraphs' lines (and any other blocks as whole units) are walked, and the first unit that crosses the body bottom gets the same spacer widget paragraphs use (inline between lines, a block before a paragraph or other block), sized to land on the next page body top plus 6 px of cell padding; the existing spacer correction pass then trims it to the pixel. The row grows by the largest cell's push, and later rows follow on from there. Header rows never split. The cells still draw borders and shading through the bottom margin, gap and next top margin, so a split table gets a CSS mask whose transparent bands cover body bottom to next body top on every page it crosses; the mask is cleared in pageless view and when the table no longer splits. Repeated header rows are not inserted inside a split row (Word does repeat them), and the split edges have no closing border line.

### tables · styles
- refers-to: src/editor/table.ts :: captureTableStyle(), applyTableStyle(); src/editor/dialogs.ts :: saveTableStyle()
- kind: rationale
- logged: v0.20.0 · 2026-10-21
- A table style is a snapshot of four cell roles (header row, first column, body, banded body row) read from the table at the cursor, each kept only when it differs from body, plus the table's look, alignment and repeat-header flag. It lives in the document's `styles` with `type: table`, and styled tables carry its id in `tstyle`, so saving the same name again re-applies it to every table in the open tab that uses it. Like other style edits the definition is outside the undo history, while the cell changes are undoable.

### tables · pinned header in pageless view
- refers-to: src/styles/editor.css :: pageless sticky th
- kind: gotcha
- logged: v0.20.0 · 2026-10-21
- The sticky header cells only stick once the table's `.tableWrapper` stops being a scroll container: its `overflow-x: auto` made it the sticky ancestor, so the header never moved. In pageless view a wrapper holding a repeating-header table gets `overflow: visible` (selected with `:has`), and plain and rows-only looks get the page colour behind the pinned cells so text does not show through.

### mermaid · stored drawing
- refers-to: src/editor/mermaid.ts :: MermaidView, renderMermaid(), sanitizeSvg()
- kind: rationale
- logged: v0.21.0 · 2026-10-21
- The Mermaid library (several MB with d3 and its layout engines) loads only when a diagram is drawn or edited; each block stores its sanitised SVG and natural size, so opening a document shows every diagram at its final size with no library download and no layout shift (checked under 50 kB/s: the module was never fetched). Renders run one at a time through a queue because Mermaid measures text in a shared off-screen node. HTML labels are off (top level and per diagram type) so labels are SVG text: the sanitiser strips foreignObject, scripts, event attributes and outside links, which also makes a stored SVG from someone else's file safe to inline. Inline SVG (not an img) keeps the document's fonts, so text measured by Mermaid fits. Inserting while a block is selected goes after it (`placeBlock`) instead of replacing it.

### mermaid · KaTeX override
- refers-to: package.json :: overrides
- kind: gotcha
- logged: v0.21.0 · 2026-10-21
- Mermaid 12.1.0 bundles KaTeX older than 0.18.2 (a low advisory about prototype pollution bypassing trust); `overrides` pins Mermaid's KaTeX to the 0.19.0 the editor already ships, which clears `npm audit` without taking Mermaid 12.2.0 (eight days old at the time). Mermaid is also in `optimizeDeps.include` so the dev server never re-optimises and reloads the page the first time a diagram is drawn.

### mermaid · es-toolkit 1.53.2 · GHSA-mc5p-3gj7-h877
- refers-to: package-lock.json :: node_modules/es-toolkit; ../THIRD-PARTY-NOTICES.txt :: npm: es-toolkit
- kind: dependency
- logged: v0.42.1, before its release · 2026-12-23
- GHSA-mc5p-3gj7-h877 (high) covers `template` in the `compat` part of es-toolkit 1.26.0 to 1.53.0, so `npm audit --audit-level=low` in CI failed on 1.52.0. es-toolkit comes with Mermaid, which asks for `^1.45.1`, so only the lock file moves. 1.53.2 is the newest release of the first fixed minor. Mermaid takes `memoize`, `merge`, `isEmpty` and `clone` from it and not `template`, so the window was not affected. The notices name the new version; the licence text is the same. Checked: `npm ci`, `npm audit --audit-level=low` (0 vulnerabilities), `npm run typecheck`, `npm run build`, `python setup/notices.py --check`.

### emoji · picker
- refers-to: src/editor/emoji.ts :: emojiDialog(), searchEmoji()
- kind: explainer
- logged: v0.21.0 · 2026-10-21
- Emoji data comes from emojibase-data's compact English set, loaded on first use (about 0.6 MB), so no emoji characters live in FormTxt's own source. Search scores whole-label matches first, then label words, then tags. Skin tone and recently used live in localStorage behind try/catch; a tone only applies to emoji that have all five variants. Under 50 kB/s the first load can outlast the CLI bridge's 60 s wait (the emoji still lands).

### stock · picker
- refers-to: src/editor/stock.ts :: stockDialog(); src/editor/editor.ts :: insertStockPicture()
- kind: rationale
- logged: v0.21.0 · 2026-10-21
- Every request goes to the engine: thumbnails load from `/api/stock/thumb/...`, so the window itself only ever talks to localhost and no third party sees the user's browser. A picked picture is downloaded by the engine into the document's media with its credit, then inserted like an uploaded one; the credit line is a small grey italic paragraph after the picture's paragraph. The key row takes the search row's place on the Pexels tab until a key works, and a refused key brings it back, so the dialog height never changes; More results keeps its space with visibility instead of display.

### shapes · linked text boxes
- refers-to: src/editor/shape.ts :: flowTextBoxes(), overflowUnit(), clipAt(); ShapeView.showFlow()
- kind: rationale
- logged: v0.22.0 · 2026-10-21
- The story lives once, in the chain's first box, so editing, undo and saving stay one node's attrs. After every layout the flow pass walks each chain: the first box shows the whole story; the first character (or atom, or line break) whose bottom passes the box's padding edge is found by binary search over the rendered text, and the next box shows the story cut at that character's position, at its own width, and so on. Characters and inline atoms are counted the same way in the DOM and in the document (text characters one each, chips, fields, tabs and breaks one each), which is what lets a DOM index become a cut position. Each box is clipped with clip-path at the top of the first line that went on, so no half line shows twice. A box only re-renders when its slice changes, so layouts that move nothing repaint nothing. Double-clicking any box edits the first box (deferred one tick so the double-click's own focus handling cannot pull focus back to the page) with its clip lifted and a dashed outline; Ctrl+Home and Ctrl+End stay inside the box editor, because Chrome otherwise moves the caret to the end of the outer page and typing replaces the selected box. Linking requires an empty target and refuses cycles and a box that already continues another. Rotated boxes are measured unrotated.

### pages · page geometry by section
- refers-to: src/editor/pages.ts :: layout() pageTop, bodyTop, bottomOf, secAt, startAt; paint() sheetGeo
- kind: rationale
- logged: v0.23.0 · 2026-10-21
- The paginator no longer assumes one page height: page p's top is the sum of the earlier pages' own heights plus the gaps, measured from page 0's body top (the root's origin), and its body runs from its section's top margin to its bottom margin. A section break records which page the new section owns from (moved one page on when an odd or even start needs a blank page), and the page-top cache is cut back from that page so later pages are recomputed with the new height. Everything that used `page * stride` now asks `bodyTop(page)`, which keeps one code path for single-section documents (the 28-page regression is unchanged). Sheets are drawn at their own size and centred in the widest page, each carrying its section's header and footer insets; page-anchored pictures and shapes measure from their own page's corner.

### sections · width and side margins
- refers-to: src/editor/sections.ts :: sectionsPlugin, sectionGeometry()
- kind: rationale
- logged: v0.23.0 · 2026-10-21
- The editable flow is one column sized to the first section's body, centred in the widest page. A later section whose body width or left edge differs gets node decorations on its top-level blocks: `position: relative; left` moves the block to its page's left margin and a `margin-right` adjustment (on top of the paragraph's own right indent) sets its width, which leaves paragraph indents, list markers and alignment untouched. The decorations are rebuilt only when the document or the section geometry changes, so pagination passes never add or remove them. Known gap: centred figures and charts in a different-width section line up from the left edge of the new width; the ruler still shows the first section.

### pages · layout fast path
- refers-to: src/editor/pages.ts :: scheduleEdit(), unchanged(), remember(); src/editor/editor.ts :: dispatchTransaction
- kind: rationale
- logged: v0.24.0 · 2026-10-21
- A full pagination pass clears the spacer decorations, measures every block and places them again, which costs about 85 to 137 ms per keystroke on the 28-page document at 4x CPU. Most keystrokes change no block's height. An edit now records which top-level blocks its steps touched; the next frame skips the pass when the block count is the same and every touched block is still the same element, holds no spacer, repeated header row or split-table mask, and has the height cached at the end of the last full pass (within half a pixel). The spacer decorations need no work in that case because the pages plugin maps them through the edit. Anything else (a structural change, a height change, a transaction a plugin appended to, a call to `schedule()` from geometry, zoom or tab changes) runs the full pass. Keystroke to second frame dropped to about 21 to 34 ms at 4x CPU, and the spacers after a run of fast-path edits match a forced full pass exactly.

### pages · text columns
- refers-to: src/editor/pages.ts :: layout() column branch, jumpEl(), cloneEl(), cloneHit(), selectionMoved(); src/editor/sections.ts :: columnsOf(), sectionGeometry()
- kind: rationale
- logged: v0.25.0 · 2026-10-21
- The editable flow stays one column of blocks, so editing, the caret and undo are untouched; layout moves blocks into columns. A column section's blocks are sized to the column width through the section decorations. The paginator walks slots (page, column) instead of pages: a block that does not fit moves to the next column through a jump widget, a zero-height spacer whose negative bottom margin lifts the next block to the column's top, corrected after rendering against the next block's measured top (live, in document order, so earlier corrections are seen by later ones). Blocks in column 1 and on are moved sideways with `translate`, which leaves the flow and the measurements alone. Flow coordinates still equal screen coordinates, so sheets, line numbers, page-anchored objects and the fast path keep working unchanged.
- A paragraph cannot be in two places, so a paragraph that breaks between columns is drawn twice: the real paragraph in one column, clipped with clip-path to its lines there, and an `aria-hidden` copy (taken during measuring, keyed by a hash of its HTML so it refreshes when the text changes) in the other column, showing the remaining lines. The real paragraph sits where the caret is: a selection that crosses into the copied part triggers a layout that swaps them, and a mouse press on a copy is mapped to the same text node and offset in the real paragraph by its child-index path. Splits use the widow and orphan rules; tables and rows move whole between columns. The 0.24.0 design note planned windows onto the flow with no copies; CSS cannot draw one element twice, so copies are the only way and the note is corrected.

### pages · column bands, balancing and column breaks
- refers-to: src/editor/pages.ts :: layout() curCols, band, slotTop(), limitOf(), balanceFrom(), pendingBand, colForce
- kind: rationale
- logged: v0.26.0 · 2026-10-21
- The column count follows the flow, not the page: it changes at every section break, so a continuous section starts a band on the same page. A band's top is the lowest point anything reached on the page so far (`bandMax`); when the previous band had columns, the first block of the new one gets a jump to that point, and columns in the band jump back to the band's top, not the page's. A band that ends at a continuous break is balanced: its blocks' total measured height divided by the column count (plus 2 px) caps every column but the last on the page where it starts, so the columns come out about even and the last column takes any remainder; a band longer than the page is not balanced. A column break sets a flag that moves the next block to the next column's top, or acts as a page break in the last column or a one-column band. `atTop` measures against the band's top in a column band, but the first column of a band starting mid-page is not treated as being at the top, so a block that does not fit there still moves on.

### editor · split window
- refers-to: src/editor/editor.ts :: toggleSplit(), splitState(), splitDispatch(), forwardToSplit(), reseedSplit(), nodeViews()
- kind: rationale
- logged: v0.24.0 · 2026-10-21
- The lower pane is a second EditorView with its own state (own selection and scroll) over the same document, shown as draft view without pagination. The two docs are kept identical by forwarding steps: an edit in the pane is applied there (with anything its table plugins append), then its steps are dispatched to the main view marked `fromSplit`, so history, saving, fields and pagination all run in one place; every transaction the main view applies, including appended ones such as new block ids, is forwarded back except the one that came from the pane. A step that fails to apply reseeds the pane from the main doc, as do loading a document and switching tabs. Undo and redo in the pane run the main view's history. The pane has no chip menu, collapse or find plugins, so those stay main-pane features. Main paragraphs are patched, not recreated, while typing in the pane (0 block removals under 4x CPU).

### tables · the cell menu keeps under the menu bar
- refers-to: src/editor/register.ts :: the table cell `contextmenu` listener and its `.ft-menu` (`menu`, `menuList`); styles/ribbon.css :: .ft-menu > .ft-pm-list
- kind: removed-code
- logged: v0.39.0 · 2026-11-30
- FORM-MENU-OVERLAP-FIX 1.2.0 section 3b. The right-click menu on a table cell (18 entries, about 464 px) had no cap at all and clamped its top to 4 px from the window top, so in a short window it covered the menu bar and ran off the bottom. Its rows now live in a `.ft-pm-list` inside the card with the shared pill (`moreHint()` from `ui/shell/menu.ts`), built once; on each opening it takes `barFloor()` and `menuCap(floor)` while hidden, keeps its pointer-corner placement but never goes above the floor, and sets the hint with `showMore(menu, menuList, true)` before it shows. It closes on `resize`, so the cap never goes stale. `.ft-menu` is already a flex column; the list is a grid so the buttons keep their full width and 30 px height. The card's look is unchanged.
- Removed:

```ts
menu.style.top = `${Math.round(Math.max(4, Math.min(e.clientY, window.innerHeight - h - 4)))}px`;
```

## index.html {#index}

### index · theme before first paint
- refers-to: index.html :: inline script in head
- kind: rationale
- logged: v0.1.0 · 2026-10-21
- `data-theme` is set on `html` from `localStorage['formtxt.theme']` before any stylesheet applies, and light-mode tokens hang off `:root[data-theme="light"]`, so a reload in light never paints dark first. `#app` stays hidden until `revealApp`.

### index · the OLED flag before first paint
- refers-to: index.html :: inline script in head, `OLED`, `PROFILES`
- kind: warning-context
- logged: v0.33.0 · 2026-11-17
- `PROFILES` and `LIGHT` here are a second copy of `THEMES` in `src/ui/themes.ts`; a theme added to one and not the other paints Studio Dark first and then switches. `OLED` is the same kind of copy for the `oled` flag: the script sets `data-oled` on `html` beside `data-theme`, so the true-black rules (`styles/tokens.css`, `styles/ribbon.css`, the Dark Page rule in `styles/editor.css`) apply on the first frame. The tenth column of a `PROFILES` row is `--bg-node`.

### index · font preloads
- refers-to: index.html :: link rel=preload
- kind: warning-context
- logged: v0.1.0 · 2026-10-21
- The preload hrefs point into `node_modules`, which the dev server serves; in a production build they 404 harmlessly (FormDeck has the same pattern). Revisit when `./formtxt serve` lands.

## src/app.ts {#app}

### app · mount once, patch after
- refers-to: src/app.ts :: startApp()
- kind: rationale
- logged: v0.1.0 · 2026-10-21
- The shell is mounted once into an empty `#app`; afterwards only the document name, engine text, status dot and theme button icon are patched. Their slots are reserved in CSS (fixed docname height, 220px engine min-width, tabular numerals), so nothing around them moves.

### app · engine status
- refers-to: src/app.ts :: startApp() delayedIndicator
- kind: explainer
- logged: v0.1.0 · 2026-10-21
- "Connecting to the engine" appears only if the health check takes over 300 ms, so a fast engine never flashes it.

### app · reveal after fonts
- refers-to: src/app.ts :: fontsReady()
- kind: rationale
- logged: v0.1.0 · 2026-10-21
- The app is revealed after `document.fonts.ready` (capped at 1.5 s) so Inter never swaps in after first paint.

## src/styles/tokens.css {#tokens}

### tokens · stacking scale
- refers-to: src/styles/tokens.css :: --z-*
- kind: rationale
- logged: v0.1.0 · 2026-10-21
- The one declared scale, a subset of FormDeck's: behind (-1, added in v0.9.0 for pictures behind text, only meaningful inside the isolated `.ft-pm-root`), base, raised, chrome, menu, modal, context, toast, home, home-modal, overlay. Anything that must escape its container renders into `#overlay-root`, a direct child of `body`.

### tokens · hover and soft border under data-oled
- refers-to: src/styles/tokens.css :: `:root[data-oled]`, src/styles/ribbon.css :: `:root[data-oled]`
- kind: rationale
- logged: v0.33.0 · 2026-11-17
- `--bg-hover` and `--border-soft` are white at 6% and 8%. Over `#000000` that is `#0f0f0f` and `#141414`, a contrast of 1.10 and 1.14 against the surface, where Studio Dark gets 1.17 and 1.24 from the same tokens, and an OLED panel crushes the darkest greys further. Under `data-oled` they are 10% and 12% (`#1a1a1a` at 1.21, `#1f1f1f` at 1.27), so a hovered control and a soft divider read as they do in Studio Dark. `--rb-body-bg` mixes 6% of the text colour into the ribbon body, which made the 96 px ribbon `#0e0e0e`, 8.6% of a 1440 by 900 window; under `data-oled` it is `--bg-secondary`.

### tokens · the family's names and values (FormVis)
- refers-to: src/styles/tokens.css :: `:root`, `:root[data-oled]`, src/styles/light-mode.css :: `:root[data-theme="light"]`, src/ui/themes.ts :: THEMES `--text-muted`, index.html :: PROFILES
- kind: rationale
- logged: v0.38.0 · 2026-11-20
- The family's design decision: FormVis's token names are the family's names and its Studio Dark values the family's values, except the accent, the base font size and the z-index values. Every one of FormVis's 154 names now resolves here: the 92 that were missing are added with FormVis's values (FormTxt's own sheets read none of them yet), and under `data-oled` and the light theme the same overrides FormVis has (`--surface-1`, `--line-0`, `--group-head`, `--surface-raised`, `--shadow-window`). Own names that mean the same thing are aliases: `--ft-11` to `--ft-16` read `--fs-*`, `--ft-status-h` reads `--cv-status-h`, `--z-behind` reads `--z-under`, each with the same value as before. `--ft-titlebar-h` stays 44 px (FormVis's bar is 40 px; the bar's layout is not part of this pass) and `--ft-20` has no counterpart. Values that take FormVis's: `--text-muted` (Studio Dark `#717072`, the light layer `#8b887a`, and the muted grey of 16 theme profiles in `THEMES` and the boot table, which must stay equal), `--shadow-window` (dark and light) and `--font-ui` (the system UI font first, Inter after it). The page, the document's fonts and colours, the accent, the z scale and the base size are unchanged.

## src/ui/themes.ts {#themes}

### themes · AMOLED Black and the oled flag
- refers-to: src/ui/themes.ts :: `THEMES['amoled']`, `ThemeProfile.oled`, `applyTheme`
- kind: rationale
- logged: v0.33.0 · 2026-11-17
- A true-black theme for OLED screens, where a `#000000` pixel is off. High Contrast is not that theme: its panels are `#0a0a0a` and `#161616` and its borders are bright. AMOLED Black puts `--bg-primary`, `--bg-secondary`, `--bg-node` and `--canvas-bg` at `#000000`, so panels are told apart by `--border-color` `#262626` and `--border-light` `#3a3a3a` alone. `--bg-tertiary` stays a grey, `#141414`, because inputs, menus, the ruler and selected rows use it as their only fill and would vanish at black. Text is `#ededed`, `#a6a6a6` and `#858585` (17.9, 8.6 and 5.7 to 1 on black; 5.0 to 1 for the muted grey on `#141414`), off-white rather than `#ffffff` to limit halation on black.
- `oled: true` on a profile makes `applyTheme` set `data-oled` on `html` (removed for every other theme); CSS hangs the true-black exceptions on it instead of on the theme id, so another OLED profile only needs the flag. The id is `amoled`; other NodeMode apps that read `nodemode_ui_settings` and do not know it fall back to their default theme.
## src/editor/ext/ {#ext}

### ext · area seams
- refers-to: src/editor/ext/index.ts, specs.ts, codecs.ts, ui.ts, plugins.ts
- kind: rationale
- logged: v0.27.0 · 2026-10-21
- Phases 5 to 11 were built as nine areas (refs, review, versions, exchange, print, proofing, ai, objects, collab) plus views, so parallel work never touched the same file. Each area owns `<area>-spec.ts` (nodes, marks, paraAttrs with `dom()`), `<area>-codec.ts` (inline, block and mark codecs) and `<area>.ts` exporting `register(reg, ed)`. schema.ts merges EXT_NODES, EXT_MARKS and EXT_PARA_ATTRS; convert.ts asks the codecs before its own fallbacks; editor.ts spreads EXT_PLUGINS and EXT_NODE_VIEWS and runs EXT_LOADED after every load. ui.ts owns the menu bar order (File, Insert, Format, References, Review, Tools, AI, View, Share) and the one side panel (`openPanel`, `togglePanel`, `panelOpen`, `closePanel`), so two areas cannot open overlapping panels.

### ext · views
- refers-to: src/editor/ext/views.ts :: view.multiPage, view.onePage, view.gridlines
- kind: rationale
- logged: v0.27.0 · 2026-10-21
- Multiple pages uses CSS multicol on `.ft-pages[data-multi="on"]` with one column per page pitch, and generated nth-child rules translate the sheets. Multicol is switched off in `beforeMeasure` and back on in `onLayout` so the paginator always measures one column; no node is rebuilt, which keeps the toggle flash-free under 4x CPU.

### ext · review tracking
- refers-to: src/editor/ext/review/track.ts :: suggestAs(), fmt mark, rvSplit, rvJoin
- kind: rationale
- logged: v0.27.0 · 2026-10-21
- `suggestAs(author, fn)` records every change made inside `fn` under that name, which is how AI document edits arrive as tracked suggestions. Formatting changes are a `fmt` mark holding the previous marks; paragraph splits and joins are the `rvSplit` and `rvJoin` paraAttrs so reject can rejoin or split back. Appended transactions that only change attributes (uniqueIds) keep the size, so the tracker tolerates them (`sizeKept`); without this Enter was never tracked.
- kind: gotcha
- `editorsWithHistory()` merges editors named in version history with marks in the text; the engine answers `GET /api/versions/{id}/editors`.

### ext · footnotes at the page foot
- refers-to: src/editor/pages.ts :: reserve; src/editor/ext/refs/footnotes.ts
- kind: rationale
- logged: v0.27.0 · 2026-10-21
- The paginator takes `reserve(page)`, subtracted in `bottomOf`, so each page leaves room for the notes referenced on it; footnotes.ts measures the note block per page and draws it in the reserved band. Endnotes keep the refs block with `data-which`.

### ext · ink tools
- refers-to: src/editor/ink.ts; register.ts :: view.draw
- kind: rationale
- logged: v0.27.0 · 2026-10-21
- `view.draw tool=pen|highlighter|eraser`. Highlighter strokes are ink shapes with `wrap: 'behind'` and `opacity: 0.45` (the shape attr `opacity` is new in 0.27.0), so they sit under the text like a marker. The `.ft-ink-bar` toolbar picks colour and width.

### ext · PDF drawings
- refers-to: src/editor/ext/print/raster.ts :: rasterize(), shapeKey(), drawings()
- kind: rationale
- logged: v0.27.0 · 2026-10-21
- The engine cannot draw shapes, diagrams, Mermaid or every chart kind, so the window rasterizes them (foreignObject SVG with inlined computed styles, at 2x) and posts them as `_drawings` with the document. Blocks are keyed by id; shapes by `shapeKey`, which the engine computes the same way (`writer.py shape_key`). Pictures inside a drawing are removed before rasterizing because a tainted canvas cannot export.

### ext · agents and actors
- refers-to: src/automation/actor.ts :: asAgent(), noteEdit(), takeEditor()
- kind: rationale
- logged: v0.27.0 · 2026-10-21
- Commands that arrive over the live bridge run inside `asAgent`, so the next save carries `?by=agent:<name>` and Activity names the agent rather than the person.

### ext · keystroke budget
- refers-to: src/editor/editor.ts :: makeState
- kind: gotcha
- logged: v0.27.0 · 2026-10-21
- With all area plugins loaded, a keystroke on a 400-paragraph document at 4x CPU takes 40 to 57 ms (23 to 37 ms at 0.26.0). The proofing and review plugins are the largest share; moving their scans to idle time is the next step.

## src/shell.ts, src/ui/shell/ {#shell}

### shell · why a facade over the registry
- refers-to: src/ui/shell/cmd.ts :: Commands, setCmdState, cmdStateChanged
- kind: rationale
- logged: v0.28.0 · 2026-10-21
- FormDeck's ribbon, menus and QAT expect a Commands object with label, keys, icon, enabled and checked. FormTxt's registry has none of the UI fields, so cmd.ts wraps it and keeps a per-id state table; the editor and shell fill icons and checked tests there, and every change calls cmdStateChanged so the ribbon, native menus and status bar patch together.

### shell · the old toolbar stays as a hidden state source
- refers-to: src/shell.ts :: checkedFromToolbar; styles/word-shell.css
- kind: rationale
- logged: v0.28.0 · 2026-10-21
- editor.ts already computes bold, alignment, list, style, font and size for its toolbar on every selection change. Rather than duplicate that logic, the toolbar is kept in the DOM with display none and the ribbon's checked tests and the Styles, font and size slots read it. Removing the toolbar means moving syncToolbar's results into the state table first.

### shell · mount order
- refers-to: src/app.ts :: mountShell
- kind: gotcha
- logged: v0.28.0 · 2026-10-21
- The ribbon builds every tab once and skips commands that are not registered at that moment, so mountShell runs after the last commands.register in app.ts. A command registered later never appears in the ribbon or menus.

### shell · class collision
- refers-to: src/ui/shell/menu.ts, styles/ribbon.css :: .ft-popm
- kind: gotcha
- logged: v0.28.0 · 2026-10-21
- The ported menus first used .ft-pm, which is also the class of the document's ProseMirror mount, so the page took the menu's dark panel style. Menus use .ft-popm; never reuse .ft-pm.

### shell · keys
- refers-to: src/ui/shortcuts.ts :: declaredMatch; src/editor/editor.ts keymap
- kind: rationale
- logged: v0.28.0 · 2026-10-21
- Declared command keys run from a bubble-phase listener gated on defaultPrevented, so ProseMirror and word-commands win and nothing runs twice. Subscript and superscript follow Word (Ctrl+= and Ctrl+Shift+=) so Ctrl+, can be Preferences as on macOS; zoom moved to Ctrl+Alt+= and Ctrl+Alt+-.

### shell · ribbon fitting
- refers-to: src/ui/shell/ribbon.ts :: fit, candidates
- kind: rationale
- logged: v0.28.0 · 2026-10-21
- Word collapses the Styles gallery first and then whole groups from the right into one labelled drop-down. The icon-only intermediate level FormDeck uses was dropped. The ResizeObserver fits in the same frame so the first visible ribbon is already final.

### shell · boot
- refers-to: src/ui/dom.ts :: revealApp; public/splash.html; src-tauri/src/reveal.rs
- kind: rationale
- logged: v0.28.0 · 2026-10-21
- Ported unchanged from formvis 1.96.4 so the family opens the same way: splash at least 2.6 s, main window concealed (alpha 0 on macOS, because a hidden web view stops animation frames) until the page calls app_ready two frames after app-ready, 20 s fallback.

### shell · bar menus and their submenus: three-quarter cap, never above the bar
- refers-to: src/ui/shell/menu.ts :: MENU_SHARE, MENU_PAD, menuCap, PopupMenu.floor, PopupMenu.openAt (the `below` path), PopupMenu.openBeside
- kind: removed-code
- logged: v0.39.0 · 2026-11-30
- FORM-MENU-OVERLAP-FIX 1.2.0 (FormVis 2.8.3). Bar menus (`MenuBar.open`) and the ribbon's split-button menus (`Ribbon.openMenu`) already opened at `y` under their button with no flip, but the cap was the room left below with a 160 px minimum, so in a short window the minimum pushed the menu past the bottom, and nothing kept it to three quarters of the window. Submenus clamped their top to 4 px from the window top, so a long submenu could sit over the menu bar. Now the `below` path stores `floor = y` and caps at `menuCap(y)` (at most 75% of `innerHeight` and never past `innerHeight - y - 4`); `openBeside` reads the root menu's floor, sets `menuCap(floor)` before measuring and never places the submenu above the floor. Both are set while the panel is `visibility: hidden`, so it never paints at the wrong size or place. `MenuBar` already closes on `resize`.
- Removed:

```ts
const MIN_DROP = 160;
this.panel.style.maxHeight = below ? `${Math.max(MIN_DROP, window.innerHeight - y - 8)}px` : '';
const w = this.panel.offsetWidth, h = this.panel.offsetHeight, pad = 4;
const y = Math.max(pad, Math.min(row.top - pad, window.innerHeight - h - pad));
```

### shell · the more-below hint
- refers-to: src/ui/shell/menu.ts :: menuCard, showMore, PopupMenu.list, PopupMenu constructor, setItems, showSub, openAt, openBeside; src/ui/icons.ts :: menuMore; styles/ribbon.css :: .ft-pm-card, .ft-pm-list, .ft-pm-more, --pm-more
- kind: rationale
- logged: v0.39.0 · 2026-11-30
- FORM-MENU-OVERLAP-FIX 1.2.0 rule 8 (FormVis 2.8.4). A menu cut off by its cap fades its bottom rows into the card and shows a 56 by 12 pill with a thin down chevron, 6 px above the bottom, while rows remain below; at the last row both go in 160 ms, and come back over 490 ms when scrolled up. The rows now live in `.ft-pm-list` inside the card (`menuCard()`), because a mask on the card itself would fade its border and shadow too; the mask is on the list, the pill is the card's last child, `max-height` stays on the card. Every row append, the clear in `setItems`, `subTop` and each `scrollTop = 0` moved from the panel to the list; the scroll listener moved with them and also calls `showMore`. `openAt` and `openBeside` call `showMore(panel, list, true)` while the card is still `visibility: hidden`: `no-fade` turns the transitions off, `has-more` is set, a style read commits it, and `no-fade` comes off, so the hint is in place on the first painted frame and never fades in on opening. `--pm-more` is a registered `@property` so the mask animates; where an engine lacks it, the fade switches without animating. `scroll-padding-block-end` keeps an arrowed-to row out of the fade. The card's look is unchanged; the pill uses `--glass-bg`, `--glass-border` and `--text-secondary`. `.ft-pm-card` scopes the flex card, because the ribbon's `BMenu` (`controls-b/kit.ts`) also wears `.ft-popm` with its rows on the panel and still scrolls the panel. The chevron is `menuMore` in `icons.ts` (viewBox 12 by 8, stroke 1.5), drawn through `icon('menuMore', 12)`, whose square box centres it. Nothing outside `menu.ts` reads the panel's children or `scrollTop`.

### shell · right-click menus: floor, cap and hint
- refers-to: src/ui/shell/menu.ts :: barFloor, moreHint, ActionMenu (constructor, open), PopupMenu.openAt (the point path), PopupMenu constructor (standalone); styles/ribbon.css :: .ft-pm-card
- kind: removed-code
- logged: v0.39.0 · 2026-11-30
- FORM-MENU-OVERLAP-FIX 1.2.0 section 3b. `ActionMenu` (the ribbon's and the Quick Access Toolbar's right-click menu, and its anchored menus) clamped its top to 4 px from the window top with only the stylesheet's `calc(100vh - 8px)` as a cap, so a long one could sit over the menu bar. `barFloor()` is the bottom of `header.ft-titlebar > .ft-menubar` plus 4 px, or 4 px when the bar has no height (macOS system menus hide it). `ActionMenu` is now the same card as `PopupMenu` (`menuCard()`, rows in the list, the pill), sets `menuCap(floor)` and `scrollTop = 0` while hidden, keeps its pointer-corner placement with the floor as the lowest top, sets the hint before it shows and updates it on scroll, and closes on `resize`. `PopupMenu.openAt` without `below` (no caller today) now stores `barFloor()` as its floor, takes the same cap and the floor as its lowest top, so its submenus inherit both. A standalone `PopupMenu` (the ribbon's split-button menus) also closes on `resize`, as `MenuBar` already did, so a cap never goes stale. `.ft-pm-card` now carries the flex card and hint rules on its own, so the table cell menu (`.ft-menu`) shares them.
- The same card, floor, cap, hint and close on `resize` went to the other menus opened at a point: Home's document card menu (`ui/home.ts` :: `Home.menu`, `menuList`, `openMenu`; rows rebuilt into the list while hidden, as before) and the spelling and grammar suggestions (`editor/ext/proofing/menu.ts` :: `ensure`, `openMenu`; `setHtml` now fills the list). Each kept its placement at the pointer (or the caret, for `openAtCaret`) and its own `.ft-menu` look. Not changed: the ribbon's `BMenu` (`controls-b/kit.ts`), opened under a ribbon control, not at a point, and the @ chip list (`chips.ts`), a listbox that follows the caret and already scrolls its own `.ft-chip-menu-list`.
- Removed from `ui/home.ts` and `editor/ext/proofing/menu.ts`:

```ts
this.menu = el('<div class="ft-menu" role="menu" hidden></div>');
this.menu.style.top = `${Math.round(Math.max(4, Math.min(y, window.innerHeight - h - 4)))}px`;
pop = el('<div class="ft-menu ft-pf-menu" role="menu" aria-label="Spelling and grammar suggestions" hidden></div>');
box.style.top = `${Math.max(4, Math.min(y, window.innerHeight - r.height - 8))}px`;
```
- Removed:

```ts
private readonly panel = el('<div class="ft-popm" role="menu" hidden></div>');
const top = Math.max(4, Math.min(y + h <= window.innerHeight - 4 ? y : y - h, window.innerHeight - h - 4));
const top = below ? y : Math.max(4, Math.min(fitsBelow ? y : y - h, window.innerHeight - h - 4));
this.panel.style.maxHeight = below ? `${menuCap(y)}px` : '';
.ft-popm.ft-pm-card:not([hidden]) { display: flex; flex-direction: column; overflow: hidden; }
```

## src/editor/word-commands.ts {#word-commands}

### word-commands · marks without layout change
- refers-to: src/editor/word-commands.ts :: view.formattingMarks; styles/word-commands.css
- kind: rationale
- logged: v0.28.0 · 2026-10-21
- Paragraph marks are a zero-width inline-block ::after, spaces become dots through a direct decorations prop (capped at 30000), so turning marks on never changes line breaks or pagination.

### word-commands · AutoFit to contents
- refers-to: src/editor/word-commands.ts :: table.autofit
- kind: rationale
- logged: v0.28.0 · 2026-10-21
- Measures by switching the table to auto layout with the colgroup hidden, reads the widths and restores in the same tick, so nothing paints in between; widths go into the existing colwidth attribute.

## src/ui/shell/controls/, controls-b/ {#ribbon-controls}

### controls · panels built once
- refers-to: src/ui/shell/controls/index.ts :: registerPanel, openPanel; controls-b/kit.ts
- kind: rationale
- logged: v0.29.0 · 2026-10-22
- Every picker is a panel registered by id, portaled into #overlay-root at startup, hidden, and patched on open from DOM state and read-only commands (layout.sections, styles.list), so opening never rebuilds and reading never fires cmdStateChanged. mousedown is prevented so the editor keeps focus. Recents (colours, fonts, symbols, pens) live in formtxt.* localStorage keys.

### fonts · system fonts
- refers-to: src/ui/system-fonts.ts; src-tauri/src/main.rs :: system_fonts
- kind: rationale
- logged: v0.29.0 · 2026-10-22
- Installed fonts come from fontdb in the desktop app (an async command, so thousands of faces never block the main thread) and from the Local Font Access API in a browser. They load the first time the font box opens, because the browser API asks permission. The PDF writer embeds only bundled faces, so a system font falls back in PDF.

## build_app {#build-app}

### desktop · what the frozen engine must carry
- refers-to: setup/freeze_backend
- kind: gotcha
- logged: v0.29.0 · 2026-10-22
- The engine reads files at run time: proofing/data dictionaries, @fontsource faces for PDF, WordNet for the thesaurus and grammar lexicon. --collect-data app did not pick up the dictionaries, so each is an explicit --add-data. Check a new data file is listed there or the built app silently loses the feature.

### desktop · engine lifetime
- refers-to: backend/formtxt_engine.py :: watch_parent
- kind: rationale
- logged: v0.29.0 · 2026-10-22
- The shell passes FORMTXT_PARENT_PID; the engine exits when that process is gone, so a crashed or force-quit app never leaves the onefile bootloader and engine running.

## branding {#branding}

### logo · one image, many sizes
- refers-to: frontend/public/formtxt-logo.png, assets/formtxt_icon.png, src-tauri/icons
- kind: rationale
- logged: v0.29.1 · 2026-10-22
- assets/formtxt_icon.png is the 1024 source; tauri icon regenerates src-tauri/icons from it. The web side uses formtxt-logo.png (256, preloaded in index.html) with fixed width and height on every img so nothing shifts when it loads. .ft-logo sets pointer-events none so the title bar logo never blocks the drag region.

## dark page {#dark-page}

### view.darkPage · invert instead of recolour
- refers-to: frontend/src/editor/word-commands.ts :: view.darkPage, frontend/src/styles/editor.css :: data-page-dark
- kind: rationale
- logged: v0.29.1 · 2026-10-22
- Documents carry inline colours from .docx and styles, so swapping tokens would miss them. A screen-only invert(0.9) hue-rotate(180deg) on .ft-pages and the split page turns black ink light and white paper dark while hues survive; img, video, canvas, iframe and picture get invert(1) hue-rotate(180deg) back. It is per viewer (localStorage formtxt.darkPage), set in the index.html boot script before first paint, and under @media screen so print and exports are untouched.

### view.darkPage · full inversion under an OLED theme
- refers-to: frontend/src/styles/editor.css :: `:root[data-page-dark][data-oled]`
- kind: rationale
- logged: v0.33.0 · 2026-11-17
- invert(0.9) turns white paper into `#1a1a1a`, so with AMOLED Black the page, the largest surface in the window, stayed lit. Under `data-oled` the same whole-page filter runs at invert(1): white paper is `#000000` and the default ink `#1a1a1a` is `#e5e5e5`. Pictures already get invert(1) hue-rotate(180deg) back, which now restores them exactly. The page edge is still drawn: the 1 px ring in `--page-shadow` inverts to white at 16%, `#292929` on black. It is still one global toggle and one filter over the whole page, with no per-object or per-colour work, as `CLAUDE.md` requires. Every other theme keeps invert(0.9).
- Measured in headless Chrome at 1440 by 900 with the review demo open and Dark Page on: 90% of pixels are `#000000`, against 19% in High Contrast and 0% in Studio Dark. With Dark Page off the page stays white, as in every theme, and the share is 53%.

### ruler · theme tokens
- refers-to: frontend/src/styles/tokens.css :: --ruler-*, frontend/src/styles/light-mode.css
- kind: rationale
- logged: v0.29.1 · 2026-10-22
- The ruler used to take the document page colour with hard-coded greys. It now uses --ruler-* tokens derived from each theme's own variables, so every dark and light theme gets a matching ruler without per-theme entries.

## gallery names {#gallery-names}

### built-in galleries · FormTxt's own names and sets
- refers-to: frontend/src/ui/shell/controls-b/slots-refs.ts :: TOC items, controls-b/slots-table.ts :: presets, controls/panels-insert.ts :: textbox, editor/word-commands.ts, controls/panels-design.ts, word-tabs.ts :: WATERMARKS
- kind: rationale
- logged: v0.29.4 · 2026-10-23
- The family IP review's originality check (C5) compared FormTxt's galleries with the other suite's built-in building blocks. Five names were exact matches and are now FormTxt's own: the contents gallery is Linked Contents, Linked Table of Contents and Typed Contents; the text box gallery's first tile is Plain Text Box; the table looks Full Grid and No Borders. The watermark presets were the other suite's six in its order; they are now Draft, Confidential, Internal, Review, Do Not Copy and Sample. Ids (`auto1`, `auto2`, `manual`, `look:grid`, `look:plain`) are unchanged, so saved documents and agent calls that name a variant keep working; a `design.watermark` preset of ASAP or Urgent is now refused with the new list, and `text` still takes any wording. Cover pages, headers and footers, style sets, the bibliography headings (common academic terms) and the document templates were checked and are FormTxt's own.

## dev dependencies {#dev-dependencies}

### vite 8.3.5 · the dev server's launch-editor advisories
- refers-to: frontend/package.json :: devDependencies.vite, frontend/package-lock.json :: node_modules/vite
- kind: dependency
- logged: v0.29.8 · 2026-10-25
- Family rule from `FAMILY_DEV_PLAN.md` v0.4.x Phase 2b (formai_dev sidecar): every frontend installs with zero `npm audit` findings. Vite 8.3.0 carries a `launch-editor` with two command-injection advisories in the dev server (ledger FB-004); 8.3.5 clears them. Dev dependency only, nothing in the shipped bundle changed; the pin stays exact. Checked: `npm install` then `npm audit` reports 0 vulnerabilities; `npm run typecheck` passes; `vite build` succeeds into an outDir outside the repo; `vite` dev starts as v8.3.5 on localhost:5199 only (no Network address) and answers 200.

### vite 8.3.8 · GHSA-p4f5-76q4-ffq7
- refers-to: frontend/package.json :: devDependencies.vite, frontend/package-lock.json :: node_modules/vite
- kind: dependency
- logged: after v0.41.1, no release · 2026-12-16
- GHSA-p4f5-76q4-ffq7 (critical): Vite 8.3.0 to 8.3.6 lets a dev server exposed to the network run code sent to it, so `npm audit --audit-level=low` in CI failed with the pin at 8.3.5. FormTxt's dev server is never exposed (`server.host` is false) and Vite does not ship in the app, so no user was at risk; the move keeps the family rule above. The pin stays exact, now 8.3.8, the newest 8.3 release (the fix landed in 8.3.7), not 8.4.x, so the window stays on the minor it was built and checked with. The lock file is the output of `npm install --save-exact vite@8.3.8`; only Vite's own dependencies moved with it (rolldown 1.2.19 and its bindings, postcss, source-map-js, @oxc-project/types). Checked: `npm ci` on a clean `node_modules`, `npm audit --audit-level=low` (0 vulnerabilities), `npm run typecheck` and `npm run build` all pass.
