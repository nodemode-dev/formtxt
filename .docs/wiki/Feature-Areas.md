# Feature Areas

Most of FormTxt beyond plain editing is built as ten **feature areas**, each a self-contained module with the same four parts in the window and, where it needs one, a router and services in the engine. The areas are references, review, versions, exchange, print, proofing, AI, objects, collab and views. `frontend/src/editor/ext/index.ts` registers them in that order.

## Layout

| Path | What lives there |
|---|---|
| `frontend/src/editor/ext/<area>-spec.ts` | The area's ProseMirror nodes, marks and paragraph attributes, gathered by `frontend/src/editor/ext/specs.ts` into the schema |
| `frontend/src/editor/ext/<area>-codec.ts` | How those nodes and marks read from and write to `.ftxt`, gathered by `frontend/src/editor/ext/codecs.ts` |
| `frontend/src/editor/ext/<area>.ts` | `register(reg, editor)`: the area's commands and UI |
| `frontend/src/editor/ext/<area>/` | The area's modules (for example `frontend/src/editor/ext/review/` holds comments, compare, track changes and the panel) |
| `frontend/src/editor/ext/types.ts`, `ui.ts`, `plugins.ts`, `views.ts` | Shared types, the shared panel UI, area plugins, the views area |
| `frontend/src/styles/ext-*.css` | Each area's styles |
| `backend/app/routers/` | One router per area that needs the engine: `refs.py`, `review.py`, `versions.py`, `exchange.py`, `printing.py`, `proofing.py`, `ai.py`, `objects.py`, `collab.py` |

## The areas

| Area | Window | Engine | What it does |
|---|---|---|---|
| Refs | `frontend/src/editor/ext/refs/` | `backend/app/services/refs.py` | Tables of contents, footnotes and endnotes, citations and bibliography, captions, cross-references, bookmarks, the index |
| Review | `frontend/src/editor/ext/review/` | `backend/app/services/review.py` | Comments with replies and reactions, suggesting mode (tracked changes), compare and combine |
| Versions | `frontend/src/editor/ext/versions/` | `backend/app/services/versions.py`, `versions_docs.py`, `versions_vault.py` | Version history, named versions, activity, password protection (sealed versions), properties, mail merge, signatures |
| Exchange | `frontend/src/editor/ext/exchange/` | `backend/app/services/exchange/` | Open and download other formats · see [[File-Exchange-and-PDF]] |
| Print | `frontend/src/editor/ext/print/` | `backend/app/services/printing/` | Print preview and PDF export, opening PDFs |
| Proofing | `frontend/src/editor/ext/proofing/` | `backend/app/services/proofing/` | Spelling and grammar, AutoCorrect, thesaurus (WordNet), readability, the accessibility checker, languages |
| AI | `frontend/src/editor/ext/ai/` | `backend/app/services/ai/` | The AI panel, rewrite, summary, translation, research and pictures through the chosen provider |
| Objects | `frontend/src/editor/ext/objects/` | `backend/app/services/objects_*.py`, `stock.py` | Pictures, video and audio, embedded files, fonts, screenshots, typography, stock images |
| Collab | `frontend/src/editor/ext/collab/` | `backend/app/services/collab/` | Shared editing over a WebSocket hub, links and publishing, add-ins, macros, components, voice commands |
| Views | `frontend/src/editor/ext/views.ts` | none | View modes and window layout commands |

## How it works

At startup the schema is built with every area's spec, and `registerExtensions` calls each area's `register`, which adds its commands to the registry and mounts its panels. When a document loads or saves, `convert.ts` looks up each block, inline node and mark type in the areas' codecs, so an area owns both its editor representation and its stored form. Areas that need the engine call their router under `/api`.

## The contract

1. A new area, or new content in one, adds a spec, a codec and commands; the stored form is added to `docs/FORMAT.md`.
2. Commands only the person may run (the terminal and agent panel, cloud storage, setting or removing a document's password) are listed in both `frontend/src/automation/person-only.ts` and `backend/app/services/person_only.py`, kept the same. Macros, add-ins and outside agents cannot run them.
3. Feature names are FormTxt's own (Text Art, IntelligentArt, View Stager, Common equations); other vendors' names only describe a format or compatibility.
4. Every new dependency, font, dictionary or data file gets a row in `NOTICE.md` before it is used.

## Gotchas

- Deleting a document for good also removes its saved versions and activity log; changing a password replaces each saved version whole.
- OCR of scanned PDF pages uses onnxruntime, which has no Android build: on Android a scanned PDF keeps its pages as pictures.

## Related

[[Editor]] · [[Engine-and-Library]] · [[File-Exchange-and-PDF]]
