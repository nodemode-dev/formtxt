# Engine and Library

The engine is the FastAPI application in `backend/app/`, on 127.0.0.1:8210. It owns the document on disk: the library of `.ftxt` packages in a folder on the computer, the trash, templates, settings and logs. It guards every route so only the FormTxt window (and agents the person allows) can use it. The window keeps the document it is editing and saves it here.

## Layout

| Path | What lives there |
|---|---|
| `backend/app/main.py` | The app: CORS, `WindowKeyGuard`, `LocalGuard`, every router, the built window mounted when present |
| `backend/app/core/config.py` | Ports (5210, 8210), `FORMTXT_*` environment, the data folder (`FORMTXT_DATA_DIR`, else `~/FormTxt`) and its subfolders |
| `backend/app/core/local_guard.py` | Refuses requests whose Host or Origin is not this machine's, and cross-site fetches |
| `backend/app/core/window_key.py` | The per-launch window key, the claim code printed as `#claim=`, tickets for signed URLs; open paths are `/api/window/key`, `/api/health`, `/api/version` and published pages |
| `backend/app/core/agent_key.py` | The per-run agent key in `mcp-agent.key`, read by `./formtxt mcp`, `cli` and `report run` |
| `backend/app/core/seal.py`, `startup.py`, `runtime.py`, `ids.py` | The sealed outside-agents setting, one engine per data folder, runtime paths, prefixed ids |
| `backend/app/services/model.py` | The `.ftxt` model: format `ftxt` version 1, page sizes, default styles and sections |
| `backend/app/services/package.py`, `versions_vault.py` | Pack and unpack the zip (a mimetype entry holding application/x-formtxt, then document.json and a media folder); sealed packages for password-protected documents |
| `backend/app/services/store.py` | The library: `create`, `load`, `save`, `listing`, `trash`, `restore`, `purge`, `empty_trash`, `add_media`, `adopt`, `duplicate` |
| `backend/app/services/templates/` | `catalog.py` (39 templates in 11 categories), `generator.py`, `samples.py`, `user.py` (templates you save) |
| `backend/app/services/thumbs.py`, `intake.py` | First-page thumbnails for Home; Markdown and text to a document |
| `backend/app/services/secrets.py` | Keys in the system keychain, or an AES-256-GCM file in the data folder's secrets folder where there is none |
| `backend/app/routers/documents.py`, `templates.py`, `system.py` | Library routes, templates, health, version, notices, capabilities and the window key claim |
| `backend/requirements*.txt` | Base engine, macOS, desktop freeze, Android, tests |

## How it works

The window lists the library with `GET /api/documents`, opens one with `GET /api/documents/{id}`, and saves with `PUT /api/documents/{id}`; pictures go up with `POST /api/documents/{id}/media`. Deleting moves a document to the trash, from which it can be restored or purged with its versions and activity. Templates are generated into a new document by `backend/app/services/templates/generator.py`.

A save names the copy it started from (`base`, the `meta.modified` the window last saw). When the file has changed since, the engine answers 412 and writes nothing; the window reads the file, merges it with its own copy (`frontend/src/io/saver.ts`, `frontend/src/engine/merge.ts`) and saves again. Only text changed on both sides is put to the person. A save without `base` is written as it comes. No path writes a file larger than FormTxt opens, and a file that cannot be read stays in the listing with `unreadable` and `reason`.

Every request passes `LocalGuard`, then `WindowKeyGuard`. The window gets its key from the desktop or Android shell, or claims it once with the code `./formtxt` prints. Everything else under `/api`, reads included, needs that key. `/mcp`, `GET /api/commands` and `POST /api/reports/run` also accept the agent key, and each outside call is put to the person first.

## The contract

1. The `.ftxt` package and its document.json follow `docs/FORMAT.md`; readers refuse a wrong mimetype, a missing document.json, a newer `formatVersion` and media names with `..`.
2. Writes are whole files moved into place; a document is never half written.
3. No new open route. A route that changes something answers only the window or an agent the person allowed.
4. Keys and passwords never stay only in memory and never go to a plain file.

## Gotchas

- Only one engine uses a data folder at a time; a second copy is told FormTxt is already running there. The engine logs to Logs/formtxt-engine.log in the FormTxt folder.
- The desktop app keeps its engine on the same port between launches, so recovery copies kept in the window are found again.

## Related

[[Architecture]] · [[Feature-Areas]] · [[Commands-and-Automation]]
