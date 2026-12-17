# Manual: AI and Agents

AI in FormTxt is off until you turn it on (Preferences, AI, Turn on AI features), and nothing is sent anywhere while it is off. When on, it uses the provider you choose. Agents (Claude Code, Codex and others) can also edit your documents, but each change they ask for is put to you first.

## Choosing a provider

Preferences, AI (or AI > AI Settings): pick OpenCode, OpenCode Go, Anthropic, OpenAI, xAI, Google, OpenRouter, Ollama, LM Studio, or Your own provider (a name, an address that speaks the OpenAI API, a key and a model). Models the provider offers lists what it has; Default effort sets how hard it thinks. Each provider keeps its own key, in the system password store or an encrypted file only you can read. Ollama and LM Studio can run on another computer: change their address. Images can use a separate address, model and key.

## The AI tab and menu

| Group | Commands |
|---|---|
| Assistant | AI Panel, Help Me Write (Ctrl Alt J), Chat About Document, Draft at Caret, First Draft |
| Rewrite | Rewrite, Shorter, Longer, Simplify, More Formal, More Casual, Match Style |
| Document | Summarize, Summary Block (Keep Updated), Edit Across, Match Format, Translate |
| AI Changes | Accept, Reject, As Suggestions (AI edits arrive as tracked suggestions) |
| Create | Generate Image, Image Options, Banner |
| Listen | Listen, Pause, Stop, Audio Overview (save the document read aloud) |
| Library | Search Library (across your documents), Thesaurus |
| Settings | AI Settings, Model and Effort, Sources |

Tools > AI holds the same commands: AI assistant panel, Help me write, Create a first draft, Summarize the document, Edit with AI across the document, Translate, Rewrite Selection..., Listen to the document, Save an audio overview, Generate an image, Search the library, AI settings.

## The terminal dock

View > Terminal (Ctrl J) opens the dock. It runs your own programs, each connected to FormTxt:

- **Terminal** tabs (View > New Terminal) with your shell.
- **Claude Code** (View > Claude Code) and **Chat with Claude**.
- **Codex**, **OpenCode**, **Grok Build**, **Cursor**, **Antigravity** and **Ollama** tabs when those programs are on this computer.
- A **Providers** tab showing the AI provider FormTxt uses, and an **Activity** tab.

A program that is not installed gets an Install button, also in View > Install Agent Program; it runs the maker's installer in a dock tab with the command shown. View > FormSlot Status says whether FormSlot, the codebase memory agents use, is available.

## Outside agents

Agents outside the app connect through `./formtxt mcp`; `./formtxt agents install` sets this up for Claude Code, Codex, Cursor, Antigravity and OpenCode. The FormTxt window must be open. Each command an outside agent runs is shown to you in the window with every value: **Allow once** runs it, **Deny** refuses it. In Preferences, Privacy, **Allow outside agents** lets agents in at all, and **Block all agents** shuts them out; neither skips the question for a command or a report. The terminal, Claude Code, chat, cloud storage and password commands always stay yours.

## Related

[[User-Manual]] · [[Manual-Settings]] · [[Agents-and-MCP]] (for developers)
