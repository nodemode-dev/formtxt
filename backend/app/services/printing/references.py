import re
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Flowable, Paragraph, Table

from .tagging import Elem, Tagged, artifact_begin, artifact_end

GENERATED = ("toc", "tableOfFigures", "index", "bibliography", "notes")
NOTE_GAP = 10.5
NOTE_SPACE = 1.5
NOTE_SHARE = 0.6
NOTE_CALL = "ftNote"


class Notes:
    def __init__(self, doc: dict) -> None:
        self.runs: list[dict] = []
        self.wanted: set[str] = set()
        self.has_end_block = False
        for tab in doc.get("tabs") or []:
            self._blocks(tab.get("body") or [])
        self.index = {id(r): i for i, r in enumerate(self.runs)}
        self.footnotes = [i for i, r in enumerate(self.runs) if r.get("kind") != "endnote"]
        self.endnotes = [i for i, r in enumerate(self.runs) if r.get("kind") == "endnote"]

    def _blocks(self, blocks: list) -> None:
        for b in blocks:
            if not isinstance(b, dict):
                continue
            kind = b.get("type")
            for r in b.get("content") or []:
                if not isinstance(r, dict):
                    continue
                if kind == "component":
                    self._blocks([r])
                elif r.get("type") == "noteRef":
                    self.runs.append(r)
                elif r.get("type") == "shape":
                    self._blocks(r.get("content") or [])
                elif r.get("type") == "crossRef" and r.get("what") == "page":
                    self.wanted.add(target_of(r))
            for row in b.get("rows") or [] if kind == "table" else []:
                for cell in row.get("cells") or [] if isinstance(row, dict) else []:
                    self._blocks(cell.get("body") or [])
            if kind in ("toc", "tableOfFigures"):
                self.wanted.update(str(e["target"]) for e in b.get("entries") or [] if isinstance(e, dict) and e.get("target") and e.get("page"))
            if kind == "notes" and (b.get("opts") or {}).get("kind") == "endnote":
                self.has_end_block = True

    def number(self, i: int) -> str:
        run = self.runs[i]
        group = self.endnotes if run.get("kind") == "endnote" else self.footnotes
        return str(run.get("n") or run.get("text") or group.index(i) + 1)

    def text(self, i: int) -> str:
        return str(self.runs[i].get("note") or "")

    def mark(self, run: dict) -> str:
        i = self.index.get(id(run))
        if i is None:
            return ""
        call = "" if run.get("kind") == "endnote" else f'<onDraw name="{NOTE_CALL}" label="{i}"/>'
        return f"<super>{escape(self.number(i))}</super>{call}"


def target_of(run: dict) -> str:
    target = str(run.get("target") or "")
    return {"bookmark": "bm:", "note": "note:"}.get(str(run.get("kind") or ""), "") + target


def base_size(ctx) -> float:
    return float(ctx.resolve("Normal")[0].get("size") or 11)


def base_style(ctx, scale: float = 1.0, **over) -> tuple[ParagraphStyle, object]:
    run, _ = ctx.resolve("Normal")
    fam = ctx.fam(str(run.get("font") or "Inter"))
    size = base_size(ctx) * scale
    ink = str(run.get("color") or "")
    face = fam.faces["regular"]
    values = {"fontName": face, "fontSize": size, "leading": size * 1.5, "bulletFontName": face, "bulletFontSize": size, "splitLongWords": 1,
              "textColor": HexColor(ink if re.fullmatch(r"#[0-9a-fA-F]{6}", ink) else "#000000"), **over}
    return ParagraphStyle("ref", **values), fam


class EntryLine(Flowable):
    def __init__(self, text: Paragraph, page: Paragraph) -> None:
        super().__init__()
        self.text = text
        self.page = page
        self.hAlign = "LEFT"

    def wrap(self, aw, ah):
        self.width = aw
        self.page_w = min(aw / 3, max(self.page.minWidth(), 8.0) + 1)
        _, self.height = self.text.wrap(aw - self.page_w - 12, ah)
        self.page.wrap(self.page_w, ah)
        return aw, self.height

    def split(self, aw, ah):
        return []

    def draw(self):
        c = self.canv
        self.text.drawOn(c, 0, 0)
        self.page.drawOn(c, self.width - self.page_w, 0)
        st = self.text.style
        widths = self.text.getActualLineWidths0()
        start = (widths[-1] if widths else st.leftIndent) + 4
        end = self.width - self.page.minWidth() - 4
        if end > start:
            c.saveState()
            c.setStrokeColor(HexColor("#8c8c8c"))
            c.setLineWidth(0.6)
            c.setDash([0.6, 2])
            c.line(start, st.leading * 0.3, end, st.leading * 0.3)
            c.restoreState()


def emphasised(ctx, text: str, em: list, fam) -> str:
    for word in em:
        at = text.find(str(word)) if word else -1
        if at >= 0:
            rest = [w for w in em if w != word]
            return f"{ctx.markup(text[:at], fam)}<i>{ctx.markup(str(word), fam)}</i>{emphasised(ctx, text[at + len(str(word)):], rest, fam)}"
    return ctx.markup(text, fam)


def heading(ctx, title: str, parent: Elem, scale: float = 1.15) -> list[Flowable]:
    if not title:
        return []
    st, fam = base_style(ctx, scale, spaceBefore=15, spaceAfter=6, keepWithNext=1)
    return [Tagged(Paragraph(f"<b>{ctx.markup(title, fam)}</b>", st), Elem("P", parent), None)]


def numbered(ctx, title: str, items: list[tuple[str, str]], parent: Elem) -> list[Flowable]:
    if not items:
        return []
    st, fam = base_style(ctx, 0.9, leftIndent=22, bulletIndent=0)
    return heading(ctx, title, parent, 0.9) + [Tagged(Paragraph(ctx.markup(text, fam) or "&nbsp;", st, bulletText=n), Elem("Note", parent), None) for n, text in items]


def generated(ctx, block: dict, parent: Elem) -> list[Flowable]:
    kind = block["type"]
    opts = block.get("opts") or {}
    entries = [e for e in block.get("entries") or [] if isinstance(e, dict)]
    title = str(block.get("title") or "")
    if kind == "notes":
        if opts.get("kind") != "endnote":
            return []
        own = [(ctx.notes.number(i), ctx.notes.text(i)) for i in ctx.notes.endnotes]
        return numbered(ctx, title, own or [(str(e.get("n") or ""), str(e.get("text") or "")) for e in entries], parent)
    out = heading(ctx, title, parent)
    group = Elem("TOC", parent) if kind in ("toc", "tableOfFigures") else parent
    em = base_size(ctx)
    for e in entries:
        text = str(e.get("text") or "")
        label = str(e.get("n") or "")
        level = max(0, min(5, int(e.get("level") or 0)))
        page = str(e.get("page") or "")
        marked = e.get("em") or []
        if e.get("heading"):
            st, fam = base_style(ctx, spaceBefore=6, keepWithNext=1)
            out.append(Tagged(Paragraph(f"<b>{ctx.markup(text, fam)}</b>", st), Elem("P", parent), None))
        elif kind == "bibliography":
            st, fam = base_style(ctx, leftIndent=2 * em, firstLineIndent=0 if label else -2 * em, bulletIndent=0, spaceAfter=6)
            out.append(Tagged(Paragraph(emphasised(ctx, text, marked, fam), st, bulletText=label or None), Elem("P", parent), None))
        else:
            st, fam = base_style(ctx, leftIndent=1.5 * em * level)
            words = emphasised(ctx, f"{label} {text}" if label else text, marked, fam) or "&nbsp;"
            if kind == "index":
                out.append(Tagged(Paragraph(words + (f"&nbsp;&nbsp;{ctx.markup(page, fam)}" if page else ""), st), Elem("P", parent), None))
                continue
            flow = Paragraph(words, st)
            if page:
                right, _ = base_style(ctx, alignment=TA_RIGHT)
                flow = EntryLine(flow, Paragraph(ctx.markup(ctx.labels.get(str(e.get("target") or "")) or page, fam), right))
            out.append(Tagged(flow, Elem("TOCI", group), None))
    return out


def signature(ctx, block: dict, avail: float, parent: Elem) -> list[Flowable]:
    width = min(225.0, avail)
    cells = []
    for text, scale, ink in ((str(block.get("signer") or "Signer"), 0.9, None), (str(block.get("title") or ""), 0.8, "#4a4a4a"), (str(block.get("instructions") or ""), 0.75, "#6b6b6b")):
        if text:
            st, fam = base_style(ctx, scale)
            st.leading = st.fontSize * 1.38
            if ink:
                st.textColor = HexColor(ink)
            cells.append([Paragraph(ctx.markup(text, fam), st)])
    st, _ = base_style(ctx, 1.1)
    table = Table([[Paragraph("X", st)], *cells], colWidths=[width], hAlign="LEFT", splitByRow=0,
                  style=[("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 1), ("BOTTOMPADDING", (0, 0), (-1, -1), 1), ("LINEBELOW", (0, 0), (0, 0), 0.75, HexColor("#1a1a1a"))])
    tagged = Tagged(table, Elem("P", parent), None)
    tagged.space = (21, 10.5)
    return [tagged]


class Closing(Flowable):
    pass


def refs_in(flow) -> list[int]:
    if isinstance(flow, Tagged):
        return refs_in(flow.inner)
    if isinstance(flow, Table):
        return [i for row in flow._cellvalues for cell in row for f in (cell if isinstance(cell, (list, tuple)) else [cell]) if isinstance(f, Flowable) for i in refs_in(f)]
    pieces = [p for f in getattr(flow, "frags", None) or [] for p in ([part[0] for part in f[1:] if isinstance(part, tuple)] if isinstance(f, list) else [f])]
    return [int(p.cbDefn.label) for p in pieces if getattr(getattr(p, "cbDefn", None), "name", "") == NOTE_CALL]


class Footnotes:
    def __init__(self, ctx, root: Elem, all_at_end: bool) -> None:
        self.ctx = ctx
        self.root = root
        self.placed: dict[int, tuple[int, object]] = {}
        self.at_end: set[int] = set(ctx.notes.footnotes) if all_at_end else set()

    def lines(self, items: list[int], width: float) -> list[tuple[Paragraph, float]]:
        fam = self.ctx.fam("Inter")
        st = ParagraphStyle("fn", fontName=fam.faces["regular"], fontSize=9, leading=12.15, textColor=HexColor("#1a1a1a"), splitLongWords=1)
        out = []
        for i in items:
            p = Paragraph(f"<super>{escape(self.ctx.notes.number(i))}</super> {self.ctx.markup(self.ctx.notes.text(i), fam)}", st)
            out.append((p, p.wrap(width, 1e6)[1]))
        return out

    def height(self, items: list[int], width: float) -> float:
        return sum(h + NOTE_SPACE for _, h in self.lines(items, width))

    def make_room(self, doc, flowables: list) -> None:
        flow = flowables[0]
        if isinstance(flow, Closing):
            flowables[0:1] = self.closing() or [None]
            return
        waiting = [i for i in refs_in(flow) if i not in self.placed and i not in self.at_end]
        if not waiting:
            return
        frame = doc.frame
        width = frame._getAvailableWidth()
        most = (frame._y2 - frame._y1) * NOTE_SHARE
        self.at_end.update(i for i in waiting if NOTE_GAP + self.height([i], width) > most)
        space = 0 if frame._atTop else max(flow.getSpaceBefore() - frame._prevASpace, 0)
        free = frame._y - frame._y1p - space
        gap = 0 if frame.bottomPadding else NOTE_GAP
        _, height = flow.wrapOn(doc.canv, width, free)
        here = waiting
        if height > free:
            parts = flow.splitOn(doc.canv, width, free) if free > 0 else []
            here = refs_in(parts[0]) if len(parts) > 1 else []
        here = [i for i in here if i in waiting and i not in self.at_end]
        if not here:
            return
        need = gap + self.height(here, width)
        if frame._atTop and height > free - need and not (free > need and flow.splitOn(doc.canv, width, free - need)):
            self.at_end.update(here)
            return
        frame.bottomPadding += need

    def draw(self, doc) -> None:
        canv, page = doc.canv, doc.canv.getPageNumber()
        for frame in doc.pageTemplate.frames:
            items = [i for i, at in sorted(self.placed.items()) if at == (page, frame) and i not in self.at_end]
            if not items:
                continue
            left, width = frame._x1, frame._getAvailableWidth()
            lines = self.lines(items, width)
            y = frame._y1 + sum(h + NOTE_SPACE for _, h in lines)
            artifact_begin(canv)
            canv.saveState()
            canv.setStrokeColor(HexColor("#8c8c8c"))
            canv.setLineWidth(0.75)
            canv.line(left, y + 3, left + width * 0.33, y + 3)
            canv.restoreState()
            artifact_end(canv)
            for p, h in lines:
                y -= h
                Tagged(p, Elem("Note", self.root), None).drawOn(canv, left, y)
                y -= NOTE_SPACE

    def closing(self) -> list[Flowable]:
        notes = self.ctx.notes
        ends = [] if notes.has_end_block else notes.endnotes
        left = [i for i in notes.footnotes if i in self.at_end or i not in self.placed]
        return numbered(self.ctx, "Endnotes", [(notes.number(i), notes.text(i)) for i in ends], self.root) + numbered(self.ctx, "Footnotes", [(notes.number(i), notes.text(i)) for i in left], self.root)
