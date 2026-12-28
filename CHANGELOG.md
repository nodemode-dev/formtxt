# Changelog

## 0.43.0 · 2026-12-25

A release about keeping your work: in two windows, after a slip, and in the files FormTxt opens and saves.

- Two windows with the same document no longer overwrite each other. Changes are merged, and FormTxt asks only when the same text changed in both. Before, the last window to save won.
- Delete tab asks first, and Undo brings the tab and its text back. Undo also takes back a changed style, a style set, a page setup and an inserted section.
- Closing the window right after typing keeps your last words in long documents too.
- Suggestions on pictures, equations, form fields and table rows stay after a save and can be accepted or rejected. The `.ftxt` format has new keys for them (`docs/FORMAT.md`).
- OpenDocument files (`.odt`) keep tracked changes and comments, with replies and resolved threads, both when you open and when you save one. When the chosen format cannot hold all of a review, Download As says what will be missing and asks first.
- Word files: charts, text boxes and tables in headers are read, the fields of a form open as fields you can fill in, the page colour is kept, and FormTxt lists what it could not keep.
- Exported PDFs have the table of contents, index, bibliography, signature lines and notes, with footnotes at the foot of their page. Lines are as far apart as in the window, so pages break in the same places; a PDF can have more pages than before. A heading before a paragraph longer than a page no longer stops the export.
- Numbered lists go on across page breaks and past bullets, on screen and in every file. Multilevel numbers and numbered headings are in exported files too; Markdown has plain numbers.
- Filled-in form fields and merge fields are in every exported file.
- Hebrew and Arabic paragraphs keep their direction when you open and save Word, OpenDocument, RTF and web files.
- Typing keeps up in long documents.
- Replace goes on to the next match, regular expressions replace what they found, and All replaces every match, also past 5000.
- A list pasted from a web page, Google Docs or Word stays a list with its levels. Ctrl+Enter in a table no longer cuts the table in two.
- A picture that would make a document too large to open is refused with the reason, and a file FormTxt cannot read stays on the Home page with the reason.
- A footnote of several paragraphs keeps the space between its words. Links in a document, in exported web pages and in EPUB files lead only to addresses.

## 0.42.1 · 2026-12-23

A small fix release.

- Right-clicking the window no longer opens the browser's menu (Back, Refresh, Save as, Print). The document you are editing, text fields and the terminal keep Cut, Copy and Paste, and FormTxt's own right-click menus work as before.
- In the desktop app that is also so in the player of an online video in a document. The player's own right-click menu still opens.

## 0.42.0 · 2026-12-21

A safer start on Windows, one command for agents, and the parts every Form app now shares.

- Windows: two ways a start could hang are closed. The engine no longer asks a Windows service (WMI) that may never answer, and nothing it loads or starts can wait on the pipe to its window, which stopped FormWav on one PC. Neither was reported for FormTxt. The Windows app's engine is now a folder beside the app, so nothing is unpacked at each start.
- `./formtxt run mcp` starts FormTxt's MCP server for Claude Code and other agents, from the source or the installed app, also while the window is closed; a tool that needs the window opens it. `run mcp --check` says whether it works.
- The agent dock's tour shows the first time the dock opens and not again, whether you finish it, skip it or close the dock. Show agent dock tour again in Preferences, Privacy brings it back.
- Menus open from the keyboard on Windows and Linux: Alt with the first letter of a menu, and Alt or F10 on Home, where there is no ribbon. In an open menu, type to jump to a command.
- The lists of the choice boxes follow the theme and scroll inside the window.
- All 26 family themes are in Preferences, with Graphite, Dusk, Fjord, Aurora and Cocoa new, and FormTxt's own 13 looks under More looks.
- Home's side panel: double-click its edge for the usual width, or use the arrow keys on it. Recent documents come before the demos.
- The desktop window keeps its theme, panel sizes and other choices between starts.
- Preferences shows which keys are saved without opening the system's password store, so it asks for your password less often. A key is read only when something uses it.
- The gear is the last button of the title bar, and the arrow keys move through the sections of Preferences.
- The browser demos show this version.

## 0.41.1 · 2026-12-16

A small fix release.

- The Android app builds again. It asked for a PDF reading library that needs a newer picture library than Android has, so the build could not finish; on Android it now uses the previous release of that library, which reads PDFs the same way. The desktop apps are unchanged.
- The download of the Python runtime the Android app carries could be turned away by a busy server, which stopped the build. It now tries a second copy of the same file and checks that the file is exactly the expected one.
- The browser demos show this version.

## 0.41.0 · 2026-12-15

The Android suite release, shared with the rest of the Form family.

- FormTxt for Android: the same window and engine on Android 14 and newer (64-bit Arm), for tablets, Samsung DeX, Chromebooks and phones. A wide window with a mouse gets the desktop layout, tablets get touch-sized menus and buttons, and phones get one column; the full menu row shows on every form factor and scrolls sideways when it is too narrow.
- On Android, open or share `.ftxt`, Word, OpenDocument text, RTF, Markdown, HTML and plain text files to FormTxt, or share text to start a document. Downloads and exports go through Android's save sheet.
- On Android, Claude Code, Codex, OpenCode and Grok Build run in Termux from the dock's Termux agents tab, which lists only the agents Termux has and explains the two setup steps when it cannot reach them. Terminal tabs, Cursor, Antigravity and reading text from scanned PDFs stay on the desktop, and say so.
- AI providers: Preferences, AI and the AI settings dialog offer OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama and LM Studio, plus your own OpenAI-compatible provider with a name, address, key and model. Each provider keeps its own key and model, and List models asks the provider which models it offers. Your existing AI settings and key move over the first time FormTxt starts. AI stays off until you turn it on.
- OpenCode models are sent to the endpoint they need (GPT models to Responses, Anthropic models to Messages, the rest to chat completions). Ollama and LM Studio can be on another computer: change their address.
- The terminal dock adds OpenCode and Ollama tabs when those programs are on this computer, and View > Install Agent Program installs them. Grok is now named Grok Build. A Providers tab in the dock shows the provider FormTxt's AI features use. `./formtxt agents install` also registers FormTxt with OpenCode.
- Linux and Windows: FormTxt draws its own titlebar, with the app mark, the menus, the title, the window buttons and resize edges. On Linux, Preferences, Interface, Window has "Use the desktop's titlebar" to put the desktop's back, with FormTxt's menus in a row under it.
- macOS: the menus are only in the menu bar at the top of the screen; FormTxt never draws a menu bar inside its window there.
- Keys and passwords: where there is no system password store, FormTxt keeps them in an encrypted file only you can read (its key in the Android Keystore on Android). Keys saved as plain files before are encrypted the first time they are read.
- FormSlot Status in the View menu says whether FormSlot, the codebase memory agents use, is available. The Android app carries FormSlot as its own program; its code there is GPL-3.0 (see NOTICE.md).
- The browser demos show this version.

## 0.40.0 · 2026-12-11

The FormAI suite release, shared with the rest of the Form family.

- Grok (xAI's Grok Build) is the fifth agent program in the terminal dock, beside Claude Code, Codex, Cursor and Antigravity. A Grok tab gets FormTxt's commands through a `.mcp.json` in its own folder, taken out again when the tab closes.
- Install buttons: a program that is not on this computer gets an Install button in the dock, which runs its maker's official installer in a dock tab with the command shown, then looks for the program again and opens it. View > Install Agent Program and the command palette have Install Claude Code, Codex, Cursor, Antigravity and Grok.
- The dock opens on Claude Code when it is installed and Chat was not the last tab shown.
- Themes: the window offers 26 themes, 13 of them light, now including FORM-DARK, Paper, Mist, Sage and Blossom. New installs start in FORM-DARK with FormTxt's blue accent (`#7aa2ff`). If you already chose a theme or an accent, nothing changes: your theme and accent stay as saved, and you can switch at any time in Preferences, under Interface. Ember, Violet Haze, Slate, Mono Ink, Deep Ocean, Rose Noir and Terminal Green left the picker; anyone who uses one keeps it, and it stays listed for them. High Contrast stays in Preferences, Accessibility.
- AMOLED Black is now true black on every surface, raised areas and inputs included; FORM-DARK keeps the soft greys AMOLED Black had.
- Text on the accent colour (primary buttons, the active Preferences tab, the Share button, the title-bar badge) turns black or white by contrast, so it stays readable with any accent.
- Interface size: Preferences, Interface has sizes from 75 to 150% and a custom size from 50 to 200%, and View > Interface Size has Zoom In, Zoom Out and Actual Size. The desktop app uses the window's own page zoom, so text stays sharp, and the size is applied before the window first shows. Ctrl/Cmd `=`, `-` and `0` keep their meanings in the editor (subscript, optional hyphen), so the menu and the command palette carry these.
- Linux AppImage: FormTxt adds itself to your applications menu, with its icon, the first time it starts, and says so once with a Remove button. Preferences, General has "Add to the applications menu (AppImage)" to turn it off at any time. The deb and rpm are not affected.
- Linux AppImage no longer crashes at start on Wayland desktops; it uses the system's Wayland libraries when present; FORMTXT_BUNDLED_WAYLAND=1 keeps the AppImage's own copies; deb, rpm and Flatpak are not affected.
- Windows: the installer stops a running FormTxt engine before it replaces or removes files, so an update no longer stops with a file in use.
- Windows: Claude Code tabs, Chat and Codex start without words the command interpreter would refuse or change. Their connection settings now always go in a private file instead of on the command line; the instructions go in a file when needed; and a first message that cannot be passed is typed into the tab once it is ready. A program in a folder whose path has spaces is started by its short name. Chat already sends your messages on standard input.
- Windows: a terminal tab starts your shell (COMSPEC, else PowerShell, else cmd.exe) in its folder, even when the folder's path has spaces.
- A message sent from Chat to a Claude Code tab that is already open arrives whole, line breaks included.
- An Antigravity tab can be restarted like the other program tabs.
- The shared program finder is version 1.2.0 and the shared dock is version 2.3.1.
- The browser demos show this version.

## 0.39.1 · 2026-11-30

A small fix release for Windows. 0.39.0 was never published, so this release also carries everything listed under 0.39.0.

- Windows: the desktop build tries once more when it stops, because a tool that Tauri downloads to make the setup.exe installer can arrive damaged. The 0.39.0 Windows release stopped this way, with "hash mismatch of downloaded file".

## 0.39.0 · 2026-11-30

- A menu opened from the menu bar now always opens just under the bar and is at most three quarters of the window tall; the rest of it scrolls. Before, in a short window a menu could run past the bottom of the window, and a long submenu could cover the menu bar.
- A menu that is cut off shows a soft fade and a small pill with a down arrow at its bottom while there are more items below. They fade away when you reach the last item and come back when you scroll up.
- Right-click menus (on the ribbon, the Quick Access Toolbar, a table cell, a misspelled word and a document on Home) keep opening at the pointer, but never cover the menu bar, are at most three quarters of the window tall, scroll, and show the same hint. The table cell menu could run off the bottom of a short window before.
- Help > About FormTxt ends with a Third-party notices section that shows the full licence texts of everything FormTxt ships, as the engine serves them.
- Windows: agent programs are started through the form family's shared program finder, which follows npm, pnpm and bun launchers.
- The browser demos show this version.

## 0.38.1 · 2026-11-29

Fixes; nothing new.

- Step macros and add-ins can no longer run the commands that only you run from the window: the terminal and agent panel, cloud storage, and setting or removing a document's password. A macro saved earlier that holds one of them does not run. Outside agents are now also refused setting or removing a document's password, as they already were for the other commands only you run.
- Delete Permanently and Empty Trash now also remove the document's saved versions and its activity log.
- Changing a document's password replaces each saved version whole, and removing a document's versions waits for any version being saved.
- The desktop app keeps its engine on the same port between launches, so recovery copies and preferences kept in the window are found again after a restart.
- In the packaged app, Chat, a resumed agent tab and a plain terminal start in the FormTxt data folder, not inside the installed app folder.
- Windows: agent programs installed through npm start directly, without the command interpreter, where their launcher names the program. When a start still goes through the command interpreter, an argument holding a control character, a double quote or one of `& | < > ^ ( ) ! %` is refused, and the message suggests standard input or a file for long text.

## 0.38.0 · 2026-11-20

- FormTxt now uses the form family's shared design values, as FormVis does: muted text such as labels, hints and the status bar is the family's grey in Studio Dark, in the light theme and in the 16 other themes that had their own, window shadows match the family's in dark and light, and the interface font is the system's own (San Francisco on macOS, Segoe UI on Windows) with Inter after it. The accent, the text size, the document page and its fonts are unchanged.
- The README's status now says released: FormTxt is built and bundled for macOS, Windows and Linux.
- The browser demos show this version.

## 0.37.0 · 2026-11-20

- On Windows, the engine now ends with FormTxt however FormTxt ends, Task Manager included, and takes everything it started with it.
- When FormTxt cannot start its engine, the message now says what happened, shows the engine's last lines and its exit code, and says where its log is. A second copy of FormTxt on the same folder shows the engine's own line saying that FormTxt is already running there.
- FormTxt waits at most 90 seconds for its engine to start and then says so, where before it could wait without end. A missing or unstartable engine program is now a message too, where FormTxt closed without a word.
- On Windows the engine is built with no console window. Setting `FORMTXT_ENGINE_WINDOWED=0` before a build gives the old console build.
- On macOS, an engine left running that has already ended is now recognised as gone, so the next start no longer refuses with "could not stop an engine that was left running".
- Preferences names Antigravity beside Claude Code, Codex and Cursor among the agents in the terminal panel that are allowed without asking, and the terminal panel's guide says that Codex, Cursor and Antigravity each get a button when they are on this computer.
- Nothing in this release was run on Windows or macOS, and the desktop app was not built.

## 0.36.0 · 2026-11-19

- Only one FormTxt engine uses a data folder at a time. A second copy of FormTxt started on the same folder is told that FormTxt is already running there, and the first copy carries on undisturbed.
- An engine of this version that is left running after its app is gone is stopped and replaced the next time FormTxt starts. An engine left behind by 0.35.0 or older is not: it holds nothing FormTxt can recognise it by.
- The engine keeps a log: `Logs/formtxt-engine.log` in the FormTxt folder, with the three files before it. When the engine has nowhere to write its errors, they go to `Logs/formtxt-engine-errors.log` beside it.
- Opening the engine program by itself, for example with a double click in the install folder, opens FormTxt and leaves no engine running.
- When FormTxt cannot start its engine, it says so before its loading window closes, and the sentence says that a copy may already be open and where the log is.
- Not in this release: on Windows, ending FormTxt from Task Manager is not yet made to end everything the engine started, and the sentence for a failed start does not yet carry the engine's own last lines. Nothing in this release was run on Windows or macOS.

## 0.35.0 · 2026-11-19

- Antigravity, Google's `agy` program, is the fourth agent program FormTxt works with, beside Claude Code, Codex and Cursor. The terminal panel has an Antigravity tab when the program is found on this computer.
- `./formtxt agents install` also adds FormTxt to Antigravity. It keeps everything else in Antigravity's settings file, leaves alone a server named formtxt that it did not write, and a second run changes nothing.
- FormTxt finds Claude Code, Codex, Cursor and Antigravity however it was started. Started from the Dock, the Finder or the Start menu it used to report a program installed by Homebrew, npm or a version manager as not installed, and a program it did find could still fail to start in a tab or in Chat.
- When a tab or Chat cannot start because a program is missing, FormTxt says where it looked and how to install it. When the program is there but does not start, it says so and shows the program's own error line.
- An Antigravity tab runs in a folder of FormTxt's own, not in the folder of the open document.
- Windows: the engine starts when it is built without a console. An engine with no output to write to could stop at its first line.
- The terminal panel is brought up to date with the other Form apps.
- For people who build FormTxt: its tests can no longer start a real agent program on the computer that runs them.

## 0.34.0 · 2026-11-19

- Mail merge data can come from a SQLite database file: pick a table or write one SELECT. The file is opened read-only and the query is kept with the document.
- List reports: a table row can repeat once per record, a merge can finish as one list, a list can be grouped by a column with a page per group, and merge fields can total a column (sum, count, average, minimum, maximum).
- `./formtxt report run` (and `formtxt.bat report`) merges a template with a database query and writes a PDF, .docx or .ftxt with no window open. Another program on this computer, FormCel for one, can ask FormTxt for a report in the same way, and is asked about first like any outside agent.
- The terminal panel can sit at the bottom of the window or in a column at its right; its height and its width are remembered apart. It has Codex and Cursor tabs when those programs are found on this computer, and it shows a short guide the first time it is opened.
- The question about an outside agent names the agent and what it asked, and can be answered Deny, Allow once or Always allow all outside agents. It says that a report run saves a file on this computer. It is shown again after a reload and goes away when the agent stops waiting.
- Preferences, under Privacy, has Block all agents, which refuses every agent, the ones in the terminal panel included.
- Changes from outside FormTxt's window are refused: only the window can change settings, use the terminals, Claude Code and Chat, set cloud storage, or change documents directly. Outside agents come in through MCP and are asked about first, and `./formtxt cli run` is now treated as one of them.
- When the saved choice for outside agents was changed outside FormTxt, it no longer counts, and the question says so when it asks again.
- Keys typed in the terminal panel stay there. Two still reach FormTxt: Ctrl or Cmd with comma for Preferences, and Ctrl or Cmd with Shift+P for the command palette. Holding Ctrl+J or Cmd+J shows or hides the panel once.
- The desktop app waits at most 10 seconds for its engine to start and otherwise says that it did not start.
- For agents: `agents/manifest.json` says what FormTxt offers them, the MCP tools say which of them only read, and `./formtxt agents check` fails when a file of the terminal panel differs from its record.
- The README says who can change agent access and names the themes.
- macOS: the app is built so that Apple's notary accepts it. The engine carries its Python library once, as a plain file; a second copy inside a framework folder carried a signature that was wrong where it sat, and the notary refuses an app with one.

## 0.33.0 · 2026-11-17

- AMOLED Black, a theme for OLED screens: the window, panels, ribbon and canvas are true black, with thin grey borders between them. Pick it in Preferences, under Interface, in the theme grid after High Contrast, or as the Dark theme for Match System Appearance.
- With AMOLED Black, Dark Page (View tab) turns the page true black as well; in every other theme it stays the dark grey it was. Without Dark Page the page keeps the document's own colours, white for most.

## 0.32.1 · 2026-11-14

- macOS: the app starts again. In 0.32.0 the desktop app stopped at "The FormTxt engine failed to start" because macOS refused the code signature of the engine's Python library; the build now signs that library so the signature stays valid inside the app, and stops if it would not. If you have 0.32.0, update to this version.

## 0.32.0 · 2026-11-13

- The three demos also open as offline browser pages (`demo/index.html`, `demos/paper/index.html`, `demos/newsletter/index.html`) that run the real FormTxt window from `file://`; the README has a Demo section for them.
- Read mode shows the document again, and keeps footnotes at the foot of each page.
- The title bar and the About dialog draw the same inline formtxt mark as Home instead of loading the PNG logo.
- The sparkle ban covers the icons and emoji a document can insert, and `./formtxt icons --check` fails if one returns.

## 0.31.0 · 2026-11-13

FormTxt joins the Form family standard for Home, agents and demos.

- Home: the side panel can be resized or collapsed, the brand block draws the mark inline, and an Agents group lists Claude Code, Chat and Terminal.
- Terminal dock: Ctrl+J opens a dock with shell tabs, Claude Code tabs and a Chat tab, run by the engine; title bar buttons light while the dock shows them. Claude Code is your own install; FormTxt does not bundle it.
- Agents: the engine answers MCP at `/mcp` and runs commands in the open window. `./formtxt mcp`, `./formtxt agents` and `./formtxt mcpb`, the MCP configs, the plugin and two skills connect Claude Code, Codex and Cursor. Outside agents are off until you allow them in Preferences, and FormTxt asks once when one first calls.
- Demos: three demo documents (a report under review, a paper with references, a newsletter) open from Home, Help > Demos or the `demo.review`, `demo.paper` and `demo.newsletter` commands.
- Icons: the family agent, chat, terminal and send glyphs; What's new draws a page with a new-item dot instead of a sparkle.

## 0.30.8 · 2026-11-13

Fixes from a full review; nothing new.

- Ribbon: drop-down menus work from the keyboard; the font, size and style boxes follow the caret at once; a malformed saved ribbon setup is skipped instead of blanking the window; Quick Access and the Breaks menu name only commands that exist.
- Editing: closing the browser tab right after an edit keeps it; clear formatting and the format painter keep tracked changes, comments and language; notes, citations and cross-references go after a selection instead of replacing it; a blank page inserted mid-paragraph lands at the cursor; Page setup keeps a custom page size.
- Proofing and review: a spelling fix applies only where the word still is, and a failed spelling request no longer marks words correct; pictures brought in by suggested edits and combine stay in the document's media; live co-editing puts unsent edits back after a reconnect.
- Safety: password-protected documents keep no unencrypted copy in browser storage; the Mermaid sanitiser drops risky style sheets and checks every attribute; document colours reach CSS only as `#rrggbb`.
- Scripts: stopping `./formtxt` stops the engine and the dev server on older bash; `./formtxt cli` runs on Python 3.9; `./formtxt desktop dev` starts on a fresh checkout; `formtxt.bat` keeps `cli run` arguments and builds the desktop app itself; the desktop engine writes its real port to `engine.json`.

## 0.30.7 · 2026-11-12

A review of file exchange, printing and the engine. Fixes only.

- Opening files safely: damaged, password-protected or tiny crafted Word and OpenDocument files are refused with a message instead of failing or exhausting memory; packages, add-ins and workbooks that inflate past the size limit are refused; an RTF file with a negative binary length no longer freezes the engine; a style id from an opened document can no longer inject markup into the Styles gallery.
- Word, OpenDocument and RTF: RTF text in Japanese, Chinese, Korean, Cyrillic and Mac code pages reads correctly; nested tables, content controls, right-to-left runs, footnotes and header tables survive import and export; lists that start below level one and text with control characters export.
- PDF: Cyrillic, Greek and Vietnamese text prints, headers and footers included; long table rows, bordered paragraphs, tall pictures and tab-stop paragraphs no longer break the export.
- The engine: imports, PDF opening and uploads no longer freeze it; one unreadable file in a batch is reported instead of failing the batch; documents with non-Latin titles download again; restoring from Trash can no longer overwrite a newer copy.
- Review and sharing: compare and suggest mark pictures, chips and other runs as removed or added; view and comment links can no longer replace the document a live session starts from; comments-only and read-only documents hold against review commands.

## 0.30.0 to 0.30.4 · 2026-10-25 to 2026-10-31

- 0.30.0 is 0.29.10 renumbered, so that a patch number never reaches two digits.
- FormTxt has its own dev ports, 5210 and 8210.
- CI gained the test and window jobs and `npm audit`; the first backend tests and the window smoke test landed.
- Desktop: the macOS engine is signed for notarization, the Windows window keeps its script types, the Linux packages pull in the media plugins, and Windows scripts check out with CRLF.

## 0.29.0 to 0.29.10 · 2026-10-22 to 2026-10-25

- The ribbon's tabs gained their pickers, galleries and controls; the font box lists every font on the computer with previews.
- Dark Page, a dark page with light text separate from the app theme.
- Basic CI on `main`, pull requests and compile branches.
- Trademark, copyright and licence rules: FormTxt's own names (Text Art, IntelligentArt, View Stager, Common equations), its own gallery names, the trademark notice, full Reserved Font Name font families, and the copyright holder NodeAgentc, Inc.
- The engine answers only this computer's own window and agents, and refuses cross-site requests.

## 0.1.0 to 0.28.0 · 2026-10-21 to 2026-10-22

The editor was built up in these releases: the `.ftxt` model and library, the command catalogue and `./formtxt cli`, Home with templates and Trash, the ProseMirror editor, paginated and pageless layout with sections, headers, footers and columns, tables with formulas, pictures, shapes, text boxes, charts, diagrams, equations, icons and ink, smart chips, building blocks, Mermaid diagrams, stock picture search, compare and combine, PDF export, print settings, grammar checking and the thesaurus, and Word files that keep comments, tracked changes, bookmarks and fields.

## 0.0.1 · 2026-10-21

- The repository starts with the Apache-2.0 licence and a README.
