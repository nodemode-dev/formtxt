# FormTxt Wiki

FormTxt is the word processor of the Form family: real pages or pageless, a full ribbon with menus, `.docx` and `.odt` round trips, review with comments and tracked changes, references, charts, diagrams and equations, all local-first with no account. A vanilla TypeScript and Vite window edits the document with ProseMirror and its own page layout. A Python and FastAPI engine on 127.0.0.1:8210 keeps the library of `.ftxt` files in a folder on the computer and owns file exchange, PDF, proofing, versions, sharing and the AI features. Every editor action is a command in one registry that the window, the terminal (`./formtxt cli`) and MCP agents share.

**Current version:** v0.42.0 · **Stack:** TypeScript and Vite with ProseMirror, Python 3.12 and FastAPI (reportlab, python-docx, pypdf), Tauri 2 · **Platforms:** macOS, Windows, Linux, Android (experimental), web (from source)

## Status at a glance

| Area | State |
|---|---|
| Editing, pages, styles, tables, lists | Stable, released for macOS, Windows and Linux |
| `.docx`, `.odt`, `.rtf`, `.html`, Markdown, EPUB, PDF exchange | Stable · see [[File-Exchange-and-PDF]] |
| Review, references, versions, mail merge | Stable · see [[Feature-Areas]] |
| Agents over MCP and the terminal dock | Working · see [[Agents-and-MCP]] |
| AI features (providers you choose) | Working, off until turned on |
| Android APK (Android 14 or later, arm64) | **In testing**: an experimental formcompiler extra; the APK is not run in this repository · see [[Android]] |
| Desktop builds on Windows and macOS | Built by formcompiler; several recent releases note that nothing was run on Windows or macOS here |
| Tests | Backend tests in `backend/tests` and a window smoke test in `frontend/tests/window`, run in CI |

## Where to go

- Using FormTxt: the [[User-Manual]] · [[Manual-Documents-and-Files]] · [[Manual-Writing-and-Formatting]] · [[Manual-Insert-and-Objects]] · [[Manual-Layout-and-Pages]] · [[Manual-Review-and-References]] · [[Manual-Mailings-and-Reports]] · [[Manual-AI-and-Agents]] · [[Manual-Settings]] · [[Manual-Shortcuts]] · [[Manual-Android]]
- New machine or new contributor: [[Getting-Started]]
- How the whole system fits together: [[Architecture]]
- Subsystems: [[Editor]] · [[Feature-Areas]] · [[Engine-and-Library]] · [[File-Exchange-and-PDF]] · [[Commands-and-Automation]] · [[Desktop-Shell]]
- Agents, MCP and the dock: [[Agents-and-MCP]]
- The Android app: [[Android]]
- Conventions, CI and branches: [[Development-Workflow]]
- Building a release: [[Releasing]]
- Something broke: [[Troubleshooting]]

## Editing this wiki

The source of truth is the `.docs/wiki/` folder in this repository. Edit the pages there on a `docs/*` branch and merge them through a pull request. The `wiki` workflow (`.github/workflows/wiki.yml`) publishes `.docs/wiki/` to the GitHub wiki on every push to `main` that touches it, so direct edits in the GitHub wiki UI are overwritten at the next publish. The GitHub wiki must have one page created by hand once before the first publish.

Changing a subsystem's contract means updating its page in the same pull request.

Formatting rule for every page: no emoji, no em dash (use the interpunct `·`, a comma, a colon or parentheses), versions written with dots as `v1.2.3`, times in US Eastern. CI's `scripts` job checks every tracked Markdown file for em dashes and emoji.
