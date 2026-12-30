<p align="center">
  <img src="assets/app-icon/formtxt-256.png" width="128" height="128" alt="FormTxt icon: the Form family document mark">
</p>

<h1 align="center">FormTxt</h1>

<p align="center">
  <b>Word processing; the word processor of the Form family.</b><br>
  Real pages or pageless, a full ribbon, .docx and .odt round trips,<br>
  review, references and charts. Local-first, no account, and yours.
</p>

<p align="center">
  <img alt="version 0.43.0" src="https://img.shields.io/badge/version-0.43.0-eef0f4?style=flat-square">
  <img alt="TypeScript and Vite" src="https://img.shields.io/badge/TypeScript%20%2B%20Vite-3178c6?style=flat-square&logo=typescript&logoColor=white">
  <img alt="Python and FastAPI" src="https://img.shields.io/badge/Python%20%2B%20FastAPI-009688?style=flat-square">
  <img alt="macOS, Windows, Linux" src="https://img.shields.io/badge/macOS%20%C2%B7%20Windows%20%C2%B7%20Linux-native-2f7bf5?style=flat-square">
  <img alt="License: Apache-2.0" src="https://img.shields.io/badge/license-Apache--2.0-3a3a3a?style=flat-square">
  <img alt="Status: Live - v0.43.0" src="https://img.shields.io/badge/status-Live%20--%20v0.43.0-2ea043?style=flat-square">
</p>

<p align="center">
  <a href="https://formtxt.formai.tools/"><b>Download FormTxt on formai.tools</b></a> ·
  <a href="#run-it-from-source">Run it from source</a>
</p>

Version 0.43.0 · Apache-2.0 · macOS, Windows, Linux, Android (browser, the desktop app built with ./build_app, or the Android app built with setup/build_android)

<br>

<p align="center">
  <img src="docs/images/formtxt-hero.png" alt="FormTxt showing the built-in Annual Report template on a dark page: the ribbon, an outline of headings, a harbour photo and a bar chart of revenue by quarter" width="100%">
  <br>
  <sub>The Annual Report template with a photo and a chart added, shown with the Dark Page view option.</sub>
</p>

<p align="center">
  <a href="#features">Features</a> ·
  <a href="#everything-in-the-box">In the box</a> ·
  <a href="#built-for-agents">Agents</a> ·
  <a href="#under-the-hood">Under the hood</a> ·
  <a href="#download">Download</a> ·
  <a href="#run-it-from-source">Run from source</a>
</p>

<br>

<table>
  <tr>
    <td width="25%" valign="top"><h3>Real pages</h3>Paper size, margins, headers, footers, columns and sections lay out line by line, or switch to a pageless view.</td>
    <td width="25%" valign="top"><h3>Word compatible</h3>Open and save .docx, .dotx, .odt, .rtf, .html and Markdown. Word and OpenDocument files keep comments and tracked changes.</td>
    <td width="25%" valign="top"><h3>Local-first</h3>Documents live in a folder on your computer. The engine listens on this machine only, and no account is needed.</td>
    <td width="25%" valign="top"><h3>Agent-ready</h3>Every editor command also runs from a terminal with <code>./formtxt cli</code>, the same commands a person uses.</td>
  </tr>
</table>

## Features

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/images/formtxt-tables.png" alt="A table of five meadow plants with an accent header row and the table design and layout tabs open" width="100%">
      <br><sub>A table with an accent header, banded rows and table tabs.</sub>
      <h3>Tables that behave</h3>
      Merge and split cells, repeat header rows across pages, sort, and use formulas such as <code>=SUM(ABOVE)</code>.
    </td>
    <td width="50%" valign="top">
      <img src="docs/images/formtxt-charts.png" alt="A bar chart of flowering stems per square metre below a bulleted packing list and a tracked insertion" width="100%">
      <br><sub>A chart, a list and a suggested edit on page two.</sub>
      <h3>Charts, diagrams and equations</h3>
      Insert charts with live data, IntelligentArt diagrams, Mermaid diagrams and LaTeX equations.
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <img src="docs/images/formtxt-review.png" alt="The Review pane beside the page showing a comment thread on the sentence about closing the gate" width="100%">
      <br><sub>The Review pane with a comment thread on the page.</sub>
      <h3>Review with others</h3>
      Comments with replies and reactions, suggesting mode that tracks every edit, and compare and combine.
    </td>
    <td width="50%" valign="top">
      <h3>Ribbon and keyboard</h3>
      The ribbon has tabs, contextual tabs, Alt key tips and a command search (Alt+Q). Shortcuts follow Word and Google Docs and can be changed.
      <h3>References</h3>
      Tables of contents, footnotes, citations with a bibliography, captions, cross-references and an index.
    </td>
  </tr>
</table>

## Everything in the box

<table>
  <tr>
    <td width="33%" valign="top"><h4>39 templates in 11 categories</h4>Recent documents · Pin and duplicate · Trash with restore · Building blocks</td>
    <td width="33%" valign="top"><h4>13 chart types, 12 diagram layouts</h4>Column · Line · Doughnut · Gauge · Heat map · Process · Cycle · Venn</td>
    <td width="33%" valign="top"><h4>Formats</h4>Opens: .docx, .dotx, .odt, .rtf, .html, Markdown, .doc, PDF · Saves: .docx, .odt, .rtf, .html, Markdown, EPUB, PDF · Native: <code>.ftxt</code></td>
  </tr>
</table>

**Themes:** the Form family's 26 dark and light themes for the window, then 13 more looks, among them FORM-DARK and AMOLED Black, which is true black for OLED screens; a new install starts in FORM-DARK with FormTxt's blue accent, and text on the accent turns black or white so it stays readable. Pick one in Preferences, under Interface, or turn on Match System Appearance to follow the computer's light or dark setting; Preferences, Accessibility still offers High Contrast. Dark Page on the View tab darkens the page itself. **Interface size** (Preferences, Interface, or View > Interface Size) makes the whole window larger or smaller, from 50 to 200%.

## Built for agents

The editor's commands live in one catalogue, and the window and the terminal call the same ones. The terminal dock (View > Terminal) opens shells, Claude Code tabs with FormTxt's commands attached, a Chat tab, and Codex, OpenCode, Grok Build, Cursor, Antigravity and Ollama tabs when those programs are on this computer; each program is your own install. A Providers tab shows the language model provider FormTxt's AI features use. A program that is missing gets an Install button in the dock (and View > Install Agent Program), which runs its maker's installer in a dock tab with the command shown.

```sh
./formtxt cli list                                                  # the command catalogue
./formtxt cli describe tools.stats                                  # one command and its arguments
./formtxt cli run edit.replaceAll find=draft replace=final          # run a command in the open window, as an outside agent
./formtxt run mcp                                                   # MCP server on stdio for Claude Code, Codex, OpenCode, Cursor, Antigravity and Grok Build; add --check to see that it answers
./formtxt agents install                                            # register that server (Claude Code, Codex, Cursor, Antigravity, OpenCode) and the formtxt-driving skill for this user
```

### Mail merge and list reports

- **Mail merge** fills merge fields from a CSV file, an Excel sheet, pasted rows or a **database file**: in Mailings > Mail merge, pick a SQLite file, a table and one SELECT. The file is opened read-only and the query is kept with the document, so `merge.refresh` reads it again.
- **List reports**: mark a table row to repeat (`merge.repeatRow`) and finish the merge as a list (`merge.finish mode=list`) to get one document with a row per record. Group it by a column (`groupBy=order_id`) for a page per group, and give a merge field a total (sum, count, average, minimum or maximum) from the Total menu.
- **`report run`** merges a template with a database query in the engine and writes a PDF, .docx or .ftxt, with no window open:

```sh
./formtxt report run template=<id> db=/path/orders.db sql="select * from order_items" out=/path/invoice.pdf
```

It asks the same question as the agents below, naming the exact file it would save, because it saves a file where it is told; an existing file is kept unless you add `overwrite=true`, and replacing one is asked every time.

The commands need the window open, and each one an outside agent runs asks you in the window, with every argument shown: **Allow once** runs that call; **Deny** refuses it. Outside agents reach FormTxt only with the per-run agent key the engine writes to `mcp-agent.key` in its data folder, which `./formtxt mcp`, `./formtxt cli` and `./formtxt report run` read; a browser window opened from source gets its key only with the claim code `./formtxt` prints in its address (`#claim=`). Only the FormTxt window can change **Allow outside agents** in Preferences, under Privacy, and it never skips the question for a command or a report. Agents and other programs follow it, and `./formtxt cli run` and `./formtxt report run` count as outside agents. If the saved choice is changed outside the app, FormTxt asks again (the check uses your system password store; without one it is skipped). The terminal, Claude Code, chat and cloud storage commands stay yours and are refused to agents. A script that drives FormTxt uses `./formtxt cli run`, `./formtxt report run` or the MCP server, because every other route that changes something answers only the window. Details in [`SECURITY.md`](SECURITY.md).

`.mcp.json`, `.codex/config.toml` and `.cursor/mcp.json` are already wired in this repo. See [`AGENTS.md`](AGENTS.md) and [`CLAUDE.md`](CLAUDE.md).

### AI providers

The AI features (the AI panel, rewrite, summary, translation, research, pictures) use the provider you choose in Preferences, AI or the AI settings dialog: OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama, LM Studio, or your own OpenAI-compatible address with its key and model. List models asks the provider which models it offers. Each provider keeps its own key, in your system's password store or, where there is none, in an encrypted file only you can read. AI is off until you turn it on, and nothing is sent anywhere while it is off. Settings from earlier versions move over on first start.

## Window and menus

On Linux and Windows FormTxt draws its own titlebar: the app mark, the menu bar, the title and the window buttons in one row, with resize edges on every side. On Linux, Preferences, Interface, Window has "Use the desktop's titlebar", which puts the desktop's titlebar back with FormTxt's menus in a row under it. On macOS the menus are only in the menu bar at the top of the screen.

## Android

FormTxt runs on Android 14 and newer (64-bit Arm): tablets, Samsung DeX, Chromebooks and phones. It is the same window and engine as the desktop app, run inside the app. A wide window with a mouse gets the desktop layout, tablets get touch-sized menus and buttons, and phones get one column; the full menu row shows everywhere and scrolls sideways when it is too narrow. Open or share `.ftxt`, Word, OpenDocument text, RTF, Markdown, HTML and plain text files to FormTxt; downloads and exports go through Android's save sheet. Claude Code, Codex, OpenCode and Grok Build run in [Termux](https://termux.dev) from the dock's Termux agents tab, which explains the two setup steps it needs; Ollama is reached by its address as a provider. Terminal tabs, Cursor, Antigravity and OCR of scanned PDFs stay on the desktop. The APK carries FormSlot as its own program (GPL-3.0, see [`NOTICE.md`](NOTICE.md)). Build it with `setup/build_android`; see [`android/README.md`](android/README.md).

## Under the hood

- **Frontend:** vanilla TypeScript and Vite, with ProseMirror editing and its own page layout.
- **Engine:** Python and FastAPI own the `.ftxt` model, file exchange, proofing and exports.
- **Desktop:** a Tauri 2 shell around the same UI, with the engine frozen as a sidecar.
- **Android:** a Kotlin shell (`android/`) with the engine run by Chaquopy and the window in a WebView.
- **Format:** `.ftxt` is a zip of `document.json` and `media/`; the contract is [`docs/FORMAT.md`](docs/FORMAT.md).
- **Tested:** backend tests in `backend/tests` (library, exchange, versions, format, boot) and a window test in `frontend/tests/window`.

<!-- formbench:start -->
## FormBench

<p>
  <a href="https://formai.tools/benchmarks/formtxt/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://formai.tools/benchmarks/formtxt/score-dark.svg">
      <img src="https://formai.tools/benchmarks/formtxt/score.svg" alt="FormTxt's current FormBench scores: Parity and Beyond" width="720">
    </picture>
  </a>
</p>

How FormTxt compares with what it replaces and with its open rivals, check by check: [formai.tools/benchmarks/formtxt](https://formai.tools/benchmarks/formtxt/). The picture always shows the newest scores.
<!-- formbench:end -->

## Download

| Platform | Download | Release |
|---|---|---|
| macOS | [Download FormTxt for macOS](https://formai.tools/get/formtxt/macos) | [FormTxt releases on FormCompiler](https://github.com/nodemode-dev/formcompiler/releases?q=formtxt-v&expanded=true) |
| Windows | [Download FormTxt for Windows](https://formai.tools/get/formtxt/windows) | [FormTxt releases on FormCompiler](https://github.com/nodemode-dev/formcompiler/releases?q=formtxt-v&expanded=true) |
| Linux | [Download FormTxt for Linux](https://formai.tools/get/formtxt/linux) | [FormTxt releases on FormCompiler](https://github.com/nodemode-dev/formcompiler/releases?q=formtxt-v&expanded=true) |

All FormTxt builds are compiled and released from [FormCompiler](https://github.com/nodemode-dev/formcompiler); this repo holds the source.

## Demo

[`demo/index.html`](demo/index.html) is an offline demo that opens from `file://` or any static server and runs the real FormTxt window: A report under review, an annual report with suggested edits by two people, comments, a chart and a table. The document lives in the page for that tab; what needs the engine (new documents, templates, other formats, export, proofing, versions, sharing, the assistant and the terminal) says so. See [`demo/README.md`](demo/README.md).

- [`demos/paper/index.html`](demos/paper/index.html): A paper with references, with contents, equations, figures, footnotes, citations and a bibliography. See [`demos/paper/README.md`](demos/paper/README.md).
- [`demos/newsletter/index.html`](demos/newsletter/index.html): A two-column newsletter, with Text Art, an IntelligentArt diagram, pictures and events. See [`demos/newsletter/README.md`](demos/newsletter/README.md).

The same three demos open inside the app from Home, from Help > Demos, or with the `demo.review`, `demo.paper` and `demo.newsletter` commands, each as a new document in your library.

## Run it from source

Prefer it in your browser, or want to contribute? Run the web UI straight from this repo.

**Requires:** Python 3.12 or newer and Node 20.19 or newer.

```sh
git clone git@github.com:nodemode-dev/formtxt.git
cd formtxt
./formtxt_oc_install      # backend venv and frontend packages
./formtxt                 # engine on 127.0.0.1:8210, web UI at http://localhost:5210
```

`./formtxt desktop dev` opens the desktop window instead, and `./build_app` builds the installable desktop app.

On Windows use `formtxt_oc_install.bat` then `formtxt.bat`. The engine listens on 127.0.0.1:8210 only; `FORMTXT_UI_PORT`, `FORMTXT_ENGINE_PORT` and `FORMTXT_DATA_DIR` (default `~/FormTxt`) override the ports and the library folder.

> [!IMPORTANT]
> **Status:** released. FormTxt is built and released for macOS, Windows and Linux.

**Contributing:** branch from `main`, keep changes to source here, and leave packaging and releases to FormCompiler. See [`AGENTS.md`](AGENTS.md) and [`CLAUDE.md`](CLAUDE.md).

## Repository

`frontend/` is the web UI, `backend/` the FastAPI engine and its tests, `src-tauri/` the desktop shell, `setup/` the install, boot and build scripts, and `docs/` the format contract and images. Agents: [`CLAUDE.md`](CLAUDE.md), [`AGENTS.md`](AGENTS.md).

## Maintainers

| Maintainer | Role |
|---|---|
| [@nodemode-ai](https://github.com/nodemode-ai) | Owner |
| [@gbarnai](https://github.com/gbarnai) | Co-owner |

Code owners are set in [`.github/CODEOWNERS`](.github/CODEOWNERS).

## License

FormTxt is licensed under the Apache License 2.0 ([`LICENSE`](LICENSE), SPDX `Apache-2.0`). Copyright 2026 NodeAgentc, Inc. Third-party notices: [`NOTICE.md`](NOTICE.md) (what each component is and why) and [`THIRD-PARTY-NOTICES.txt`](THIRD-PARTY-NOTICES.txt) (their full licence texts).

<sub>Screenshot content: a CC0 photo from Poly Haven and an original sample document.</sub>

<sub>Microsoft, Word and Office are trademarks of the Microsoft group of companies. Google Docs and Antigravity are trademarks of Google LLC. FormTxt is not affiliated with or endorsed by Microsoft or Google; the names describe file formats, key sets and compatibility only. Claude Code, Codex and Cursor are trademarks of Anthropic, OpenAI and Anysphere respectively, and Grok and Grok Build are trademarks of xAI; they and Antigravity are named only as MCP clients FormTxt works with.</sub>
