# File Exchange and PDF

FormTxt's native file is `.ftxt`; everything else goes through the engine's exchange and printing services. Exchange reads and writes word-processor and web formats; `.docx` and `.odt` keep comments and tracked changes. Printing writes PDF (tagged by default, for accessibility) and reads PDFs back into editable documents, with OCR of scanned pages on the desktop.

## Layout

| Path | What lives there |
|---|---|
| `backend/app/services/exchange/__init__.py` | `FORMATS` (export), `READABLE` (import), `export()` and `read()` |
| `backend/app/services/exchange/docx_in.py`, `docx_out.py`, `docx_comments.py`, `docx_rev.py`, `omml.py` | `.docx` and `.dotx` in and out, comments, revisions (tracked changes), equations as OMML |
| `backend/app/services/exchange/odt_in.py`, `odt_out.py`, `odt_review.py` | OpenDocument text; comments and tracked changes in it, both ways |
| `backend/app/services/exchange/rtf_in.py`, `rtf_out.py`, `doc_in.py` | Rich text, and legacy `.doc` (read only) |
| `backend/app/services/exchange/html_in.py`, `html_out.py`, `md_in.py`, `md_out.py`, `txt_out.py`, `epub_out.py` | Web page, Markdown, plain text, EPUB |
| `backend/app/services/exchange/flatten.py`, `common.py`, `notes.py` | Preparing a document for a flat format, shared helpers, footnotes and endnotes |
| `backend/app/services/printing/writer.py`, `references.py`, `charts.py`, `fonts.py`, `full_fonts.py`, `tagging.py` | The PDF writer (reportlab), contents, notes and bibliographies in it, charts drawn into it, fonts, tagged PDF structure |
| `backend/app/services/printing/pdfimport.py`, `reader.py` | Reading a PDF (pdfplumber, pypdfium2) into a document; OCR with `rapidocr_onnxruntime` when it is installed |
| `backend/app/routers/exchange.py` | `GET /api/exchange/formats`, `GET` and `POST /api/documents/{id}/export?format=`, `POST /api/exchange/import` |
| `backend/app/routers/printing.py` | `GET /api/documents/{id}/export.pdf`, `POST /api/print/export.pdf`, `POST /api/print/open-pdf` |
| `frontend/src/editor/ext/exchange/`, `frontend/src/editor/ext/print/` | The window's side: Download As, Convert to the current format, print preview, PDF jobs |
| `backend/tests/test_exchange.py`, `test_f6_format.py` | Round-trip and format tests |

## Formats

| Direction | Formats |
|---|---|
| Export (`FORMATS`) | `docx`, `dotx`, `odt`, `rtf`, `txt`, `html`, `md`, `epub`, plus PDF through printing |
| Import (`READABLE`) | `.docx`, `.dotx`, `.docm`, `.odt`, `.ott`, `.rtf`, `.html`, `.htm`, `.xhtml`, `.doc`, `.dot`, `.md`, `.markdown`, `.ftxt`, plus PDF through printing |

## How it works

An export takes the document (the saved one, or the live one the window posts), drops media no run uses (`package.prune`), flattens features the target cannot hold, and calls the format's builder. An import picks the reader by extension and returns a `.ftxt` document plus its media, which the library adopts as a new document. PDF export lays out the document with reportlab, page by page, with its sections, headers, footers, charts, contents, index, bibliography, and footnotes at the foot of their page. Opening a PDF rebuilds paragraphs, runs and tables from the text layer; pages that are only pictures are read by OCR where `rapidocr_onnxruntime` is installed, and kept as pictures otherwise.

What a file cannot hold of the review is said before it is saved: `frontend/src/editor/ext/exchange/not-kept.ts` looks through the document, and Download As asks first; an agent gets the same sentences as `notKept` in the answer. In `.odt` these are tracked formatting changes (OpenDocument notes that there was one, but not what the text looked like before), tracked table rows, comments and changes inside shapes, reactions and assignees. `.rtf`, `.txt`, `.html`, `.md` and `.epub` hold no comments and no tracked changes.

## The contract

1. A format change keeps the round trip: what FormTxt writes, it reads back the same. Extend `backend/tests/test_exchange.py` only as the family test plan names.
2. Vendor names appear only to name a format ("Word document (.docx)").
3. Fonts used in PDFs and embedded in files must be licensed for it and listed in `NOTICE.md`.
4. The exported file name comes from `safe_name` of the title; never from a request path.

## Gotchas

- Android uses an older release of the PDF reading library, because the newer one needs a picture library Android does not have (v0.41.1); it reads PDFs the same way.
- OCR has no Android build; a scanned PDF opened on Android keeps its pages as pictures and says why.

## Related

[[Feature-Areas]] · [[Engine-and-Library]] · [[Manual-Documents-and-Files]]
