# Architecture

FormTxt is a window, an engine and a shell. The window (`frontend/`) edits the open document with ProseMirror and lays it out into pages. The engine (`backend/`) owns the document on disk: the `.ftxt` model, the library folder, file exchange, PDF, proofing, versions, sharing, AI and reports. The desktop shell (`src-tauri/`) wraps both; the Android shell (`android/`) runs the same engine in Chaquopy. Every user action is a command in `frontend/src/engine/registry.ts`, mirrored to the engine so the terminal and agents can run it in the open window.

## Top-level folders

| Path | What lives there |
|---|---|
| `frontend/` | The window: `frontend/src/editor/` (ProseMirror editor, pages, feature areas), `frontend/src/ui/` (shell, ribbon, menus, Home, Preferences), `frontend/src/engine/` (model types and the command registry), `frontend/src/automation/` (the bridge to the engine), `frontend/src/dock/` (agent dock) |
| `backend/` | The engine: `backend/app/` (FastAPI routers, services, core guards), `backend/formtxt_engine.py` (frozen sidecar entry), `backend/formtxt_android.py`, `backend/tests/` |
| `src-tauri/` | The Tauri 2 desktop shell around the frozen engine |
| `android/` | The Android shell: a WebView over the engine run by Chaquopy |
| `setup/` | Install, boot, build, freeze, notices, the CLI, report and MCP launchers, the agents kit, the Android build |
| `docs/` | `docs/FORMAT.md` (the `.ftxt` contract, which wins over the code) and images |
| `agents/` | `agents/manifest.json`, written by `./formtxt agents sync` |
| `.claude/skills/` | `formtxt-driving` (editing documents through FormTxt) and `formtxt-harness` (changing FormTxt's code); mirrored to `.agents/skills/` |
| `.claude-plugin/` | `plugin.json`: FormTxt as a Claude Code plugin (the MCP server and the driving skill) |
| `demo/`, `demos/` | Three offline browser demos built by `npm run demo` |
| `scripts/` | `demo-docs.py`, the demo documents |

## The parts

| Part | Source | Page |
|---|---|---|
| Editor and pages | `frontend/src/editor/` | [[Editor]] |
| Feature areas (review, references, versions, exchange, print, proofing, AI, objects, collab, views) | `frontend/src/editor/ext/`, `backend/app/routers/`, `backend/app/services/` | [[Feature-Areas]] |
| Engine, library and guards | `backend/app/main.py`, `backend/app/core/`, `backend/app/services/store.py` | [[Engine-and-Library]] |
| File exchange and PDF | `backend/app/services/exchange/`, `backend/app/services/printing/` | [[File-Exchange-and-PDF]] |
| Commands, bridge, CLI | `frontend/src/engine/registry.ts`, `frontend/src/automation/`, `backend/app/routers/commands.py`, `backend/app/routers/live.py` | [[Commands-and-Automation]] |
| Desktop shell | `src-tauri/` | [[Desktop-Shell]] |
| Agents, MCP, dock | `backend/app/routers/mcp.py`, `setup/mcp_stdio.py`, `frontend/src/dock/` | [[Agents-and-MCP]] |
| Android | `android/`, `setup/build_android` | [[Android]] |

## Ports and folders

| What | Where |
|---|---|
| Window dev server | 5210 (`FORMTXT_UI_PORT`), loopback only |
| Engine | 127.0.0.1:8210 (`FORMTXT_ENGINE_PORT`); in the desktop app it serves the built window from its own origin |
| Library | `~/FormTxt` (`FORMTXT_DATA_DIR`): documents, trash, templates, settings, logs, the agent key |

## How an action flows

1. The person clicks a ribbon control or menu item, or presses a key. Each is a command id in the registry.
2. The command runs in the window against the ProseMirror editor. The editor's state converts back to `.ftxt` blocks (`frontend/src/editor/convert.ts`), and the window saves the document to the engine with `PUT /api/documents/{id}` a moment later (the status bar shows Saving... then Saved).
3. Work that needs the engine (exporting `.docx`, a PDF, proofing, a version, AI) calls that area's routes under `/api`.
4. An outside agent's call arrives at `/mcp` (or `./formtxt cli run`), the engine asks the person in the window, then relays the command over the `/api/live` WebSocket to the window, which runs it in the same registry and answers.

## Contract for new capabilities

- A new user action is a registered command with a label, group, description and declared params; a param marked `path: true` is never taken from an agent.
- Document data follows `docs/FORMAT.md`; change the contract there first.
- A feature area adds its ProseMirror spec, its codec and its register function to the lists in `frontend/src/editor/ext/`, and its router to `backend/app/main.py`.
- Every `/api` route answers only the window (the window key) unless it is listed as open; never widen that.

## Related

[[Editor]] · [[Engine-and-Library]] · [[Commands-and-Automation]] · [[Agents-and-MCP]]
