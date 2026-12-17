# Commands and Automation

Every user action in FormTxt is a command: an id, a label, a group, a description, optional keys and declared params. The registry lives in the window. The window mirrors the catalogue to the engine, so `./formtxt cli`, MCP agents, macros and add-ins can list and run the same commands, and each run happens in the open window as if the person had clicked it.

## Layout

| Path | What lives there |
|---|---|
| `frontend/src/engine/registry.ts` | `CommandRegistry` and the `commands` singleton: `register` (a duplicate id throws), `has`, `get`, `run`, listeners |
| `frontend/src/editor/register.ts` and each area's `register` | Where commands are added (`add(id, label, group, description, run, params, keys)`) |
| `frontend/src/automation/catalogue.ts` | `mirrorCatalogue`: posts the catalogue to `/api/commands/catalogue` |
| `frontend/src/automation/bridge.ts` | `connectBridge`: the `/api/live` WebSocket; runs relayed commands, answers consent questions |
| `frontend/src/automation/actor.ts` | Marks edits made by an agent, so versions and activity name who made them |
| `frontend/src/automation/person-only.ts`, `backend/app/services/person_only.py` | Commands only the person may run, kept the same on both sides |
| `backend/app/routers/commands.py` | `GET /api/commands`, `GET /api/commands/{id}`, `POST /api/commands/{id}`, `POST /api/commands/batch`, the catalogue mirror |
| `backend/app/routers/live.py`, `backend/app/services/bridge.py` | The window's socket and the relay that waits for its answer |
| `backend/app/routers/mcp.py` | `/mcp`: the tools `list_commands`, `describe_command`, `run_command`, consent and `NO_ALWAYS` |
| `setup/catalogue.py` | `./formtxt cli list`, `describe`, `run`, over `/mcp` with the agent key |
| `setup/report.py`, `backend/app/routers/reports.py` | `./formtxt report run`: mail merge from SQLite in the engine, written to PDF, `.docx` or `.ftxt` |
| `frontend/src/ui/palette.ts`, `frontend/src/ui/shortcuts.ts` | Find a command (Ctrl Shift P), custom and global shortcuts |
| `frontend/src/editor/ext/collab/macros.ts`, `addins.ts`, `sandbox.ts` | Step macros and add-ins, which run registry commands in a sandbox |

## How it works

When the window connects to `/api/live` it mirrors the catalogue. A caller from outside (the CLI, an MCP client) calls `/mcp` with the agent key from `mcp-agent.key`. The engine puts the call to the person in the window, with every argument shown: **Allow once** runs it, **Deny** refuses it. Allow outside agents in Preferences, Privacy never skips that question for `run_command` or a report (`NO_ALWAYS`). Allowed calls travel over the socket; the bridge refuses any param the command does not declare, and any param marked `path: true`, then runs the command as the agent and returns the result.

`report run` merges a template with one SELECT on a SQLite file opened read-only and writes the result where it is told; an existing file is kept unless `overwrite=true`, and replacing one is asked every time.

## The contract

1. New behaviour is a registered command with clear words and declared params. A param that names a file on disk is marked `path: true`, so no agent can supply it.
2. The terminal, Claude Code, chat, cloud storage and document password commands stay person-only on both sides.
3. A script that drives FormTxt uses `./formtxt cli run`, `./formtxt report run` or MCP; every other route that changes something answers only the window.

## Gotchas

- `./formtxt cli run` needs the window open; the command runs there.
- `GET /api/commands` without the window key or agent key is refused, reads included.

## Related

[[Agents-and-MCP]] · [[Editor]] · [[Engine-and-Library]]
