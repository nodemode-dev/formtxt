# Manual: Documents and Files

FormTxt keeps your documents in a folder on your computer (`~/FormTxt` unless you change it), as `.ftxt` files. There is no Save button to remember: every change is saved a moment after you make it, and the status bar says Saving... then Saved. Nothing leaves the computer unless you export, share or use AI.

Two windows can have the same document open. What you change in one is kept when the other saves; only when the same text changed in both does FormTxt ask which to keep, and it offers to keep yours as a new document.

## Home

Home opens at start (Preferences, General, Show Home when FormTxt starts) and from Window > Home or File > Home.

- **New document**, with More sizes for other paper sizes, Choose files to open, and Paste text to start from text.
- **Templates**: 39 templates in 11 categories, plus your own (Yours). Click one to preview it first.
- **Recent documents** (See all), with Sort; pin, duplicate or delete from a document's menu. A file FormTxt cannot read stays in the list, greyed, with the reason, and its menu downloads the file as it is.
- **Trash**: restore a document, Delete permanently, or empty it. Deleting for good also removes its versions and activity.
- **Demos**: a report under review, a paper with references, a two-column newsletter, each opened as a new document (also Help > Demos).
- **Use your agent**: Terminal, Claude Code and Chat shortcuts.

## The File menu

| Item | What it does |
|---|---|
| New document, New from template | Start a document |
| Open or import file | Open a `.ftxt`, or import `.docx`, `.dotx`, `.docm`, `.odt`, `.ott`, `.rtf`, `.html`, Markdown or `.doc` as a new document. After opening a Word file, FormTxt lists what it could not keep, such as a picture in a header or an embedded file |
| Open a PDF | Rebuild a PDF as an editable document; scanned pages are read by OCR on a computer |
| Open Recent, Open from cloud storage | Recent documents; a cloud folder or WebDAV address set in Preferences, Save |
| Recover unsaved changes | Bring back changes kept after the app closed unexpectedly |
| Home | Back to Home |
| Download As | Word Document (.docx), Word Template (.dotx), OpenDocument Text (.odt), Rich Text Format (.rtf), Plain Text (.txt), Web Page (.html), Markdown (.md), EPUB (.epub) |
| Export to PDF | A tagged, accessible PDF, with the table of contents, index, bibliography and signature lines, and footnotes at the foot of their page |
| Convert to the current format | Bring an older document up to date |
| Share | Share, Copy Link (anyone can view, comment or edit), Email a link, Send a copy, Email collaborators, Who is here, Publish to the web, Unpublish page, Save Page to a Folder, Allow Links on My Network, Stop Allowing Network Links |
| Print (Ctrl P), Print without the preview | Print with a preview, or straight away |
| Version history, Name This Version..., Activity | Past versions you can open or restore, named versions, and who changed what |
| Document properties | Title, author, subject, keywords, language |
| Password protect, Remove password | Encrypt the document with a password |
| Sign in FormPDF | Ask for a signature through FormPDF |
| Set cloud storage | Choose the cloud folder |
| Move to Trash, Close (Ctrl W) | Remove or close the document |

## Versions and recovery

FormTxt saves versions as you work (Preferences, Save, Versions and recovery sets how often). Version history shows each one with who made it (you or an agent); open one to compare or restore it. Name This Version... marks an important one.

## Sharing on your network

Share lets people on your network open the document in their browser at the same time, with each person's cursor and name (set your name in Preferences, Sharing and Collaboration). Network links are off until you choose Allow Links on My Network. Publish to the web makes a read-only page you can also save to a folder.

## The .ftxt file

A `.ftxt` is a zip of a document.json file and a media folder. Its full description is `docs/FORMAT.md`.

## Related

[[User-Manual]] · [[Manual-Layout-and-Pages]] · [[Manual-Settings]]
