# Editor

The editor is FormTxt's document surface: a ProseMirror view whose schema is shaped like WordprocessingML, with FormTxt's own page layout drawn around it. It turns a `.ftxt` document into a ProseMirror document and back, lays the text out into page sheets with headers, footers, columns and sections, and registers the editing commands. It lives in `frontend/src/editor/`.

## Layout

| Path | What lives there |
|---|---|
| `frontend/src/editor/editor.ts` | `DocEditor`: the view, the toolbar sync, fonts, the outline, find and replace, view modes (`print`, `draft`, `read`, `focus`), the keymap, change hooks for saving |
| `frontend/src/editor/schema.ts` | The ProseMirror schema: paragraphs with styles and direct formatting, runs and marks, tables (`prosemirror-tables`), plus the feature areas' nodes and marks from `frontend/src/editor/ext/specs.ts` |
| `frontend/src/editor/convert.ts` | `toPM` and `fromPM`: `.ftxt` blocks to ProseMirror nodes and back, with the areas' codecs |
| `frontend/src/editor/pages.ts` | `Paginator`: page sheets, spacer decorations, split tables with repeated header rows, page number formats, line numbers |
| `frontend/src/editor/sections.ts`, `ruler.ts`, `tabs.ts` | Sections and their page setups, the ruler (margins, indents, tab stops), document tabs |
| `frontend/src/editor/commands.ts`, `word-commands.ts`, `register.ts` | Editing commands and their registration in the command registry |
| `frontend/src/editor/table.ts`, `frontend/src/editor/chart/`, `diagram.ts`, `mermaid.ts`, `math.ts`, `shape.ts`, `picture.ts`, `ink.ts` | Tables, charts, IntelligentArt diagrams, Mermaid, LaTeX equations, shapes, pictures, drawing |
| `frontend/src/editor/fields.ts`, `chips.ts`, `blocks.ts`, `stylesets.ts`, `symbols.ts`, `emoji.ts`, `stock.ts` | Fields, smart chips, building blocks, style sets, symbols and emoji, stock pictures |
| `frontend/src/editor/doc-step.ts` | `DocStep`: a change of styles, sections or page settings as a step of the undo history |
| `frontend/src/editor/plugins.ts` | Input rules, unique ids, find and replace highlighting |
| `frontend/src/editor/paste-lists.ts` | Turns the lists of pasted web pages and other word processors into list paragraphs |
| `frontend/src/editor/dialogs.ts`, `icons-dialog.ts` | Paragraph settings, style editor, page setup, header and footer, word count; the icon picker |

## How it works

When a document opens, `toPM(doc, tabIndex)` builds the ProseMirror document for one document tab. Every transaction updates the view; `DocEditor` reports the change, and the app converts the body back with `fromPM` and saves it after a short delay. The `Paginator` measures the rendered blocks and inserts spacer decorations so each page uses its own section's size and margins; tables split across pages repeat their header rows. Charts and Mermaid diagrams are drawn from their stored data; Mermaid keeps the last good SVG so readers without Mermaid still show it.

The keymap follows common word-processor keys (Ctrl or Cmd with B, I, U, the heading styles on Ctrl Alt 0 to 6, lists on Ctrl Shift 7, 8 and 9, alignment on Ctrl Shift L, E, R and J, page break on Ctrl Enter). Tab moves between table cells and adds a row at the end, indents list items, or inserts a tab.

## The contract

1. Document structure follows `docs/FORMAT.md`. A new block or mark needs a spec, a codec both ways, and an entry in the contract.
2. Patch the DOM through the helpers in `frontend/src/ui/dom.ts`; never rebuild a live container (zero flash, checked under 4x CPU and network throttling).
3. Every `z-index` comes from the `--z-*` scale in `frontend/src/styles/tokens.css`.
4. Every editor action is registered as a command, so menus, the ribbon, the palette and agents reach it.
5. Ribbon groups collapse whole, and Dark Page stays a whole-page filter (both declined designs are recorded in `CLAUDE.md`).

## Gotchas

- Media kept in a document but used by no run is allowed (so Undo can bring a picture back); downloads drop it.
- Pictures, fonts and downloads that the window loads by address need a signed URL (`frontend/src/io/signed-url.ts`).
- The sparkle icon is banned in the interface and in insertable icons and emoji; `frontend/src/data/retired-icons.json` lists the ones left out, and `./formtxt icons --check` enforces it.

## Related

[[Feature-Areas]] · [[Commands-and-Automation]] · [[Architecture]]
