# Development Workflow

How work on FormTxt is done, checked and merged. The branch model is in `.docs/BRANCHING.md`; releases are in [[Releasing]].

## Conventions

- **Read the log first.** Rationale lives in `backend/HASHOUT_LOG.md`, `frontend/HASHOUT_LOG.md` and `android/HASHOUT_LOG.md`, not in source. Add an entry for your change.
- **No comments in code.** Comments, explanations and removed code go to the HASHOUT logs.
- **Surgical edits.** Change the region that needs it; never rewrite a working file, apply patches or run edit scripts.
- **Zero DOM flash.** Patch nodes with `frontend/src/ui/dom.ts`; never rebuild a live container. Every `z-index` from the `--z-*` scale in `frontend/src/styles/tokens.css`. Icons are inline `currentColor` SVG in `frontend/src/ui/icons.ts`; no icon libraries, no emoji, no sparkle icon.
- **Commands.** Every user action is a command in `frontend/src/engine/registry.ts`.
- **Format.** `docs/FORMAT.md` is the `.ftxt` contract and wins over the code.
- **Names.** Other vendors' names only to name a format, a key set or compatibility; FormTxt's own feature names everywhere else. No vendor colours, icons, templates, fonts or help text.
- **Licences.** Every new dependency, binary, model, font, dictionary or data file gets a row in `NOTICE.md` before it is used. GPL stays outside the distributed bundle (FormSlot in the APK is the owner's one recorded exception), AGPL nowhere.
- **Tests** live in `backend/tests` and `frontend/tests/window`; write only tests the family test plan names.
- **Versions** with dots (`v0.41.1`). **Commits** read `type(scope): subject (x.y.z)`, release commit last, no attribution trailers. nodemode-ai's own work is committed as `nodemode-ai <mackin@nodemode.ai>`; a contributor, and any chat or agent working for one, commits under the contributor's own name and GitHub email, and nobody else's commits are re-authored, re-signed, squashed or rebased.
- **Markdown:** no em dash, no emoji; times in US Eastern.

## The checks CI runs

`.github/workflows/ci.yml` runs on pushes to `main` and `compile_v*`, on every pull request, and by hand. formcompiler releases a commit only when it passed there.

| Job | What it checks |
|---|---|
| `frontend` | `npm ci`, `npm audit --audit-level=low`, `npm run typecheck`, `npm run build` |
| `backend` | `pip install -r requirements.txt`, `compileall`, `python formtxt_engine.py --selfcheck`, boots uvicorn on 8210 and probes `/api/health` |
| `test` | `pytest tests` in `backend` (with `backend/requirements-test.txt`), then `python setup/notices.py --check` |
| `window` | Builds the window and runs `pytest frontend/tests/window` with Playwright Chromium (the F7 smoke) |
| `scripts` | `bash -n` on the shell scripts, `./formtxt agents check`, `./formtxt mcpb check`, `setup/icon_rules.py`, and no em dash or emoji in tracked Markdown |

`.github/workflows/wiki.yml` publishes `.docs/wiki/` to the GitHub wiki on pushes to `main` that touch it.

## Pull requests

Only maintainers push to `main`; everyone else opens a pull request into `main`, which merges when the five checks pass and a maintainer approves it. Merge with a merge commit (`fpush`). Details in `.docs/BRANCHING.md` and `CONTRIBUTING.md`.

## Related

[[Releasing]] · [[Troubleshooting]] · [[Architecture]]
