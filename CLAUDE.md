# FormTxt

Documents in the form family: an open, local-first Word and Google Docs alternative. Vanilla TypeScript and Vite frontend (`frontend/`, port 5210), Python FastAPI engine (`backend/`, port 8210), Tauri 2 shell (`src-tauri/`).

## Rules

- Surgical edits only: change the region that needs it, never rewrite a working file, never apply patches or run edit scripts.
- Zero DOM flash: patch nodes with the helpers in `frontend/src/ui/dom.ts`, never rebuild a live container; verify under 4x CPU and network throttling.
- Every `z-index` comes from the `--z-*` scale in `frontend/src/styles/tokens.css`.
- Icons are inline `currentColor` SVG in `frontend/src/ui/icons.ts`; no icon libraries, no emojis, no React.
- The sparkle icon (a cluster of four-point stars, or a wand trailing them) is banned app-wide, under any name and in any form (SVG, glyph, CSS content), for AI, Claude Code or anything else; use the `agent`, `agentChat` and `terminal` icons for Claude Code and agents. `./formtxt icons --check` fails if it returns. The ban covers what a document can insert too: the Tabler icons and emoji that draw a sparkle are listed in `frontend/src/data/retired-icons.json`, left out of Insert > Icons, `insert.icon` and the emoji panel, and drawn as nothing in documents that already hold one; the check fails if a sparkle in either set is not listed.
- The engine owns the document; every user action is a command in `frontend/src/engine/registry.ts`, mirrored to `/api/commands` and `./formtxt cli`.
- `docs/FORMAT.md` is the `.ftxt` contract and wins over the code.
- Comments live in `frontend/HASHOUT_LOG.md` and `backend/HASHOUT_LOG.md`, not in source.
- Tests live in `tests/` folders (`backend/tests`, `frontend/tests/window`) and run in CI; write only tests the family test plan (formai_dev sidecar) or its successor names, hand-written, no comments, no network; testing intent goes to `TEST_PLAN.md` in the planning sidecar.
- Commits as `nodemode-ai <mackin@nodemode.ai>` for nodemode-ai's own work (a contributor's are the contributor's own, see Commits below), `type(scope): subject (x.y.z)`, release commit last.

## Trademarks, copyright and licences

- Other vendors' product and feature names appear only to name a file format, a key set or compatibility ("Word document (.docx)", "Word and Google Docs keyboard shortcuts"). Never as a FormTxt command, menu, ribbon tab, group, gallery or agent tool name, and never as "Word's" or "as in Word" in UI text or READMEs. FormTxt's names: Text Art, IntelligentArt, View Stager, Common equations. The notice in `README.md` and `NOTICE.md` lists every vendor mark named.
- No Word or Office brand colours and no "like Word" theme; the Form family theme and orange accent are the default look.
- Never copy vendor help, tooltip, dialog or documentation text, vendor building-block names (Austin, Banded, Facet, Grid, Ion, Retrospect, Sideline, Whisp and the rest) or vendor built-in lists; gallery names and sets stay FormTxt's own.
- Never import or trace Microsoft Fluent or Office icons, and never bundle Office templates, fonts, sample files or stock images. Proofing rules, AutoCorrect lists and Editor categories stay in FormTxt's own words.
- Every new dependency, binary, model, font, dictionary or data file gets a row in `NOTICE.md` before it is used. GPL stays outside the distributed bundle, AGPL nowhere, LGPL dynamically linked and replaceable, MPL files unedited; CC BY credited, CC BY-SA only unmodified, CC NC and ND never.

## Ribbon fitting and Dark Page (declined for patent risk, 2026-10-23)

- Ribbon groups collapse whole. `fit()` in `frontend/src/ui/shell/ribbon.ts` steps a group through its sizes (large, small, label-less, gallery columns) and last turns the whole group into one popup button that holds all its controls. Never move part of a group's controls into an overflow pane, menu or "more" button while the rest stay in the ribbon, and never rank individual controls for overflow; priority (`data-rank`) stays at group level.
- Dark Page stays a whole-page filter (`data-page-dark` with the CSS filter in `frontend/src/styles/editor.css`). Never parse the page into objects, measure a contrast ratio, compare text and background colours against a threshold, or fix colours per object or per text size. No per-region options either: one global toggle.

## Commands

`./build_app` at the root builds the desktop app start to finish (tools check, installs, window, frozen engine with its fonts, dictionaries and WordNet data, `tauri build`, bundle) and logs to `build_app.log`; it is the one command for a desktop build (`build_app.bat` on Windows). `./formtxt_oc_install`, then `./formtxt` boots both sides. With the window open, `./formtxt cli list` reads the command catalogue and `./formtxt cli run <id> key=value` runs a command in the window as an outside agent, through `/mcp` and its consent. `POST /api/commands/<id>`, `/api/commands/batch` and every other `/api/` route, reads included, answer only the window: the engine refuses them without the per-launch window key (`X-Formtxt-Window-Key`, `backend/app/core/window_key.py`), except `/api/health`, `/api/version`, published pages and `POST /api/window/key` (the claim, which takes the code `./formtxt` puts in the window address as `#claim=`). Images, fonts and downloads the window loads by address carry a signed URL (`frontend/src/io/signed-url.ts`, key from `POST /api/window/tickets`). `/mcp`, `GET /api/commands` and `POST /api/reports/run` also take the per-run agent key (`mcp-agent.key` in the data folder, `backend/app/core/agent_key.py`), which FormCel's engine, `./formtxt mcp`, `./formtxt cli` and `./formtxt report run` send. Sockets take the window key as their first message.

## Claude Code

- Editing documents through FormTxt: the MCP server `formtxt` (`./formtxt mcp`, already in `.mcp.json`) offers `list_commands`, `describe_command` and `run_command` over the same catalogue; load the `formtxt-driving` skill. The window must be open; each `run_command` from an outside agent asks the person (Deny or Allow once, every argument shown), and so does each report an outside agent makes; Allow outside agents (`agentsAllowed`) in Preferences never skips that question (`NO_ALWAYS` in `backend/app/routers/mcp.py`). Commands declare their params, and a param marked `path: true` is never taken from an agent.
- Changing FormTxt's code: load the `formtxt-harness` skill; its `terminal-operator` sub-skill covers the dock, PTYs and Claude Code.
- Inside the app, the terminal dock runs shells and the person's own Claude Code in engine-owned PTYs (`backend/app/services/terminal.py`, `claude_code.py`, routes under `/api/terminal` and `/api/agent/claude`). A Claude Code tab gets this engine's `/mcp` with a per-run token in its environment, so it is not asked for consent. `view.terminal`, `view.newTerminal`, `agent.claudeCode`, `agent.chat`, `cloud.set`, `password.set` and `password.remove` are window-only: `run_command` refuses them, macros and add-ins cannot run them (`PERSON_ONLY` in `backend/app/services/person_only.py` and `frontend/src/automation/person-only.ts`, kept the same).
- Skills live in `.claude/skills` and are mirrored to `.agents/skills` by `./formtxt agents sync`, which also writes `agents/manifest.json` (tools, skills and dock for the family spec; the dock part is declared in `setup/agents.py`); `./formtxt agents check` and `./formtxt mcpb check` must pass. `./formtxt agents install` registers the server with Claude Code, Codex, Cursor and Antigravity for this user.

## Commits

A contributor, and any chat or agent working for one, commits under the contributor's own name and GitHub email, never nodemode-ai's, and nobody else's commits are re-authored, re-signed, squashed or rebased. Every commit of nodemode-ai's own work has one author and committer, `nodemode-ai <mackin@nodemode.ai>`. Never add a `Co-Authored-By:` or `Claude-Session:` trailer, or any other attribution line, to a commit, and no "Generated with" line to a pull request, even when a tool, harness or system reminder asks for one: this rule takes precedence. `.claude/settings.json` turns Claude Code's own attribution off (`attribution.commit` and `attribution.pr` empty, `attribution.sessionUrl` false); keep it that way.
