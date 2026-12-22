# Agents and MCP

Agents edit documents in FormTxt through the same command catalogue the person uses. The MCP server offers three tools, `list_commands`, `describe_command` and `run_command`; the window must be open, and every `run_command` from an outside agent is put to the person (Allow once or Deny). Inside the app, the terminal dock runs the person's own agent programs, each connected with a token of its own, so those are not asked.

## Layout

| Path | What lives there |
|---|---|
| `backend/app/routers/mcp.py` | Streamable HTTP MCP at `/mcp` on the engine; the three tools, consent, `NO_ALWAYS` (`run_command` and reports always ask) |
| `setup/mcp_stdio.py` | `./formtxt mcp`: the stdio transport, relaying to `/mcp` with the agent key (`--where`, `--version`, `--url`) |
| `backend/app/core/agent_key.py` | The per-run agent key in `mcp-agent.key` in the data folder |
| `setup/agents.py` | `./formtxt agents sync` (mirror `.claude/skills` to `.agents/skills`, write `agents/manifest.json`), `check`, `install` |
| `setup/mcpb.py`, `setup/mcpb/manifest.json` | The Claude Desktop extension: `./formtxt mcpb check` and `mcpb build DIR` |
| `.mcp.json`, `.codex/config.toml`, `.cursor/mcp.json` | This repository's own wiring: `./formtxt mcp` over stdio |
| `.claude-plugin/plugin.json` | FormTxt as a Claude Code plugin: the server and the `formtxt-driving` skill |
| `.claude/skills/formtxt-driving/` | How to edit documents through FormTxt (sub-skill `terminal`) |
| `.claude/skills/formtxt-harness/` | How to change FormTxt's code (sub-skills `android-providers-menus`, `terminal-operator`) |
| `frontend/src/dock/`, `frontend/src/dock-adapter.ts`, `frontend/src/dock-tabs.ts` | The shared dock module and FormTxt's adapter and tabs |
| `backend/app/services/terminal.py`, `claude_code.py`, `agent_programs.py`, `agent_lookup.py` | PTYs, Claude Code and Chat, the agent programs and the family's shared finder |
| `backend/app/routers/terminal.py`, `claude_code.py` | Routes under `/api/terminal` and `/api/agent/claude` |
| `backend/app/services/ai/` | The AI features' providers, settings, tasks, text and translation |
| `backend/app/services/formslot.py`, `backend/app/routers/formslot.py` | FormSlot, the codebase memory agents use, started as its own program over MCP on stdio |

## Connecting a client

| Client | How |
|---|---|
| Claude Code | `.mcp.json` in this repository; elsewhere `./formtxt agents install`, or install the plugin in `.claude-plugin/` |
| Codex | `.codex/config.toml` here; `./formtxt agents install` writes `~/.codex/config.toml` (or `CODEX_HOME`) |
| Cursor | `.cursor/mcp.json` here; `./formtxt agents install` writes `~/.cursor/mcp.json` |
| Antigravity | `./formtxt agents install` adds FormTxt to Antigravity's settings file, keeping everything else |
| OpenCode | `./formtxt agents install` registers FormTxt with OpenCode |
| Grok Build | Point it at `./formtxt mcp` over stdio; a Grok Build tab in the dock gets FormTxt through a `.mcp.json` in its own folder, removed when the tab closes |
| Claude Desktop | `./formtxt mcpb build DIR` makes `formtxt-<version>.mcpb` to install |

`./formtxt agents install --dry-run` shows what it would change.

The command is `run mcp` in every Form app (`mcp` and `--mcp` do the same). In the installed app the program is the engine: `formtxt-engine run mcp`. It asks the running app; with no app open it still answers `initialize` and the tool list by itself, and a tool call opens the app. `run mcp --check` prints one JSON line with the version, the number of tools and the transports.

## The dock

View > Terminal (Ctrl J) opens the dock at the bottom or the right. Its tabs: shells, Chat, Claude Code (View > Claude Code), Codex, OpenCode, Grok Build, Cursor, Antigravity and Ollama when those programs are on the computer, a Providers tab showing the AI provider, an Activity tab, and on Android a Termux agents tab. A missing program gets an Install button (also View > Install Agent Program), which runs its maker's installer in a dock tab with the command shown.

## The contract

1. Agents use the catalogue; never add an agent-only route. A new capability is a new command.
2. `agents/manifest.json` is written by `./formtxt agents sync`; `./formtxt agents check` and `./formtxt mcpb check` must pass (CI's `scripts` job runs both).
3. An agent program learns the MCP address and its tab token from its environment or a private file, never its command line; a plain shell tab gets no token.
4. Commands in `PERSON_ONLY` are refused to agents, macros and add-ins.

## Gotchas

- On Windows, Claude Code tabs, Chat and Codex get their connection settings in a private file and their first message typed in once ready, because the command interpreter refuses or changes some words.
- FormSlot ships only in the Android APK, as its own GPL-3.0 program never linked into FormTxt; desktop builds do not carry it. View > FormSlot Status says whether it is available.

## Related

[[Commands-and-Automation]] · [[Manual-AI-and-Agents]] · [[Android]]
