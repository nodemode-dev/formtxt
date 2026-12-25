import datetime
import re
from xml.sax.saxutils import escape, quoteattr

from app.core.ids import new_id
from app.services.exchange import common, docx_rev
from app.services.exchange.docx_comments import initials

OFFICE = "{urn:oasis:names:tc:opendocument:xmlns:office:1.0}"
TEXT = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"
TABLE = "{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
DC = "{http://purl.org/dc/elements/1.1/}"
LOEXT_NS = "urn:org:documentfoundation:names:experimental:office:xmlns:loext:1.0"
LOEXT = "{%s}" % LOEXT_NS
ANNOTATION, ANNOTATION_END = OFFICE + "annotation", OFFICE + "annotation-end"
CHANGE, CHANGE_START, CHANGE_END = TEXT + "change", TEXT + "change-start", TEXT + "change-end"
ANCHORS = (ANNOTATION, ANNOTATION_END, CHANGE, CHANGE_START, CHANGE_END)
PARAGRAPHS = (TEXT + "p", TEXT + "h")
FID, POINT = "formtxt-comment", "formtxt-point"
BREAKS = ("pageBreak", "columnBreak")


def read_time(value: str | None) -> int:
    m = re.match(r"\s*(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:\.\d+)?(Z|[+-]\d\d:\d\d)?\s*$", value or "")
    if not m:
        return 0
    try:
        return max(0, int(datetime.datetime.fromisoformat(m[1] + (m[2] or "").replace("Z", "+00:00")).timestamp()))
    except (ValueError, OverflowError, OSError):
        return 0


def write_time(value) -> str:
    try:
        return datetime.datetime.fromtimestamp(max(0.0, float(value or 0))).strftime("%Y-%m-%dT%H:%M:%S")
    except (TypeError, ValueError, OverflowError, OSError):
        return "1970-01-01T00:00:00"


def words(el) -> str:
    out = [el.text or ""]
    for c in el:
        if c.tag == TEXT + "tab":
            out.append("\t")
        elif c.tag == TEXT + "line-break":
            out.append("\n")
        elif c.tag == TEXT + "s":
            out.append(" " * min(int(c.get(TEXT + "c", "1")), 1000))
        elif isinstance(c.tag, str) and c.tag != ANNOTATION:
            out.append(words(c))
        out.append(c.tail or "")
    return "".join(out)


def drop(el) -> None:
    parent, before = el.getparent(), el.getprevious()
    if el.tail:
        if before is not None:
            before.tail = (before.tail or "") + el.tail
        else:
            parent.text = (parent.text or "") + el.tail
    parent.remove(el)


def without_review(root) -> None:
    for el in list(root.iter(ANNOTATION, TEXT + "tracked-changes")):
        if el.getparent() is not None:
            drop(el)


def signed(el) -> dict:
    return {"author": (el.findtext(DC + "creator") or "").strip()[:200] or "Unknown", "time": read_time(el.findtext(DC + "date"))}


class ReviewIn:
    def __init__(self, reader, root) -> None:
        self.r = reader
        self.regions: dict[str, dict] = {}
        self.names: dict[str, str] = {}
        self.open: list[str] = []
        self.waiting: list[str] = []
        self.quotes: dict[str, str] = {}
        self.inserted: dict[str, dict] = {}
        self.gone: dict | None = None
        self.last: dict[str, tuple] = {}
        self.carry: dict | None = None
        for region in root.iter(TEXT + "changed-region"):
            info: dict = {"ins": None, "del": None, "nodes": []}
            for el in region:
                kind = {TEXT + "insertion": "ins", TEXT + "deletion": "del"}.get(el.tag)
                change = el.find(OFFICE + "change-info") if kind else None
                if change is not None:
                    info[kind] = signed(change)
                    if kind == "del":
                        info["nodes"] = [n for n in el if n is not change]
            self.regions[region.get(TEXT + "id") or region.get("{http://www.w3.org/XML/1998/namespace}id") or ""] = info
        tracked = root.find(".//" + TEXT + "tracked-changes")
        if tracked is not None and tracked.get(TEXT + "track-changes") != "false":
            self.r.doc["settings"]["trackChanges"] = True
        self.read_comments(root)

    def read_comments(self, root) -> None:
        ends = {e.get(OFFICE + "name") for e in root.iter(ANNOTATION_END)}
        found = list(root.iter(ANNOTATION))
        by_name = {a.get(OFFICE + "name"): a for a in found if a.get(OFFICE + "name")}
        comments: dict[str, dict] = {}
        replies = []
        for a in found:
            top, seen = a, {id(a)}
            while (up := by_name.get(top.get(LOEXT + "parent-name") or "")) is not None and id(up) not in seen:
                seen.add(id(up))
                top = up
            lines = [words(p) for p in a.iter(*PARAGRAPHS)]
            while lines and not lines[-1].strip():
                lines.pop()
            note = {**signed(a), "text": "\n".join(lines)[:8000]}
            if top is not a:
                replies.append((top, note))
                continue
            fid = new_id("c_")
            name = a.get(OFFICE + "name")
            a.set(FID, fid)
            if name in ends and name:
                self.names[name] = fid
            else:
                a.set(POINT, "1")
            comments[fid] = {"id": fid, **note, "quote": "", "resolved": a.get(LOEXT + "resolved") == "true", "assignee": "", "mentions": [], "reactions": {}, "replies": []}
        for top, note in sorted(replies, key=lambda x: x[1]["time"]):
            comments[top.get(FID)]["replies"].append({"id": new_id("r_"), **note, "reactions": {}})
        if comments:
            self.r.doc["comments"] = comments

    def finish(self, blocks: list[dict]) -> None:
        if self.waiting:
            last = next((b for b in reversed(list(self.r.walk(blocks))) if b["type"] == "paragraph" and any(r.get("type") == "text" and r["text"].strip() for r in b["content"])), None)
            for fid in self.waiting if last else []:
                self.at_word(fid, last["content"], True)
        for fid, quote in self.quotes.items():
            self.r.doc["comments"][fid]["quote"] = quote.strip()[:240]

    def active(self) -> dict | None:
        return next(reversed(self.inserted.values()), None)

    def runs(self) -> list:
        review = self

        class Runs(list):
            def append(self, run: dict) -> None:
                super().append(review.stamp(run))

            def extend(self, runs) -> None:
                for run in runs:
                    self.append(run)
        return Runs()

    def stamp(self, run: dict) -> dict:
        info = self.gone or {"ins": self.active(), "del": None}
        extra: dict = {}
        for kind in ("ins", "del"):
            if info[kind]:
                extra[kind] = self.mark(kind, info[kind])
            else:
                self.last.pop(kind, None)
        if self.open:
            extra["comment"] = list(self.open)
            for fid in self.open if run.get("type") == "text" else []:
                self.quotes[fid] = self.quotes.get(fid, "") + run["text"]
        return {**run, "marks": {**(run.get("marks") or {}), **extra}} if extra else run

    def mark(self, kind: str, info: dict) -> dict:
        key = (info["author"], info["time"])
        before = self.last.get(kind)
        if before and before[0] == key:
            info["id"] = before[1]
        elif "id" not in info:
            info["id"] = new_id("r_")
        self.last[kind] = (key, info["id"])
        return {"id": info["id"], "author": info["author"], "time": info["time"]}

    @staticmethod
    def mark_new(info: dict) -> dict:
        return {"id": new_id("r_"), "author": info["author"], "time": info["time"]}

    def anchor(self, el, out: list) -> None:
        if el.tag == CHANGE_START:
            region = self.regions.get(el.get(TEXT + "change-id") or "")
            if region and region["ins"] and not region["del"]:
                self.inserted[el.get(TEXT + "change-id")] = region["ins"]
        elif el.tag == CHANGE_END:
            self.inserted.pop(el.get(TEXT + "change-id"), None)
        elif el.tag == CHANGE:
            self.deletion(el, out)
        elif el.tag == ANNOTATION_END:
            fid = self.names.get(el.get(OFFICE + "name") or "")
            if fid in self.open:
                self.open.remove(fid)
        elif el.get(FID):
            if el.get(POINT):
                self.at_word(el.get(FID), out, True)
            elif el.get(FID) not in self.open:
                self.open.append(el.get(FID))

    def inside(self, el, out: list) -> None:
        for a in list(el.iter(ANNOTATION)):
            if a.get(FID):
                self.at_word(a.get(FID), out, True)
            drop(a)

    def at_word(self, fid: str, runs: list, back: bool) -> bool:
        order = range(len(runs) - 1, -1, -1) if back else range(len(runs))
        at = next((i for i in order if runs[i].get("type") == "text" and runs[i]["text"].strip()), None)
        if at is None:
            if fid not in self.waiting:
                self.waiting.append(fid)
            return False
        run = runs[at]
        m = re.search(r"\S+(?=\s*$)" if back else r"\S+", run["text"])
        marks = run.get("marks") or {}
        pieces = [common.text_run(run["text"][:m.start()], marks), common.text_run(m.group(), {**marks, "comment": [*docx_rev.ids_of(marks.get("comment")), fid]}), common.text_run(run["text"][m.end():], marks)]
        runs[at:at + 1] = [p for p in pieces if p["text"]]
        self.quotes[fid] = m.group()
        return True

    def take(self, el) -> dict | None:
        region = self.regions.get(el.get(TEXT + "change-id") or "")
        if not region or not region["del"] or region.get("used"):
            return None
        region["used"] = True
        return region

    def deletion(self, el, out: list) -> None:
        region = self.take(el)
        if region is None:
            return
        found = self.leaves(region["nodes"])
        if len(found) == 1 and found[0]["el"].tag in PARAGRAPHS:
            p = found[0]["el"]
            was, self.gone = self.gone, region
            self.r.inline(p, self.r.style_info(p.get(TEXT + "style-name"))[2], out)
            self.gone = was
        elif found:
            bare = all(r.get("type") == "_gone" or "del" in (r.get("marks") or {}) for r in out)
            listed = next(el.iterancestors(TEXT + "list"), None) is not None
            parts = self.restored(region, found if listed else None, len(found) - 1 if bare else 0)
            list.append(out, {"type": "_gone", "by": region["del"], "bare": bare, "parts": parts})

    def leaves(self, nodes, level: int = -1, style: str | None = None, item=None) -> list[dict]:
        out = []
        for el in nodes:
            if el.tag in PARAGRAPHS or el.tag == TABLE + "table":
                out.append({"el": el, "level": level, "style": style, "item": item})
                item = None
            elif el.tag == TEXT + "list":
                name = el.get(TEXT + "style-name") or style
                for li in el:
                    if li.tag in (TEXT + "list-item", TEXT + "list-header"):
                        out.extend(self.leaves(li, level + 1, name, li))
            elif el.tag in (TEXT + "section", TEXT + "index-body", TEXT + "index-title", TEXT + "table-of-content", TEXT + "alphabetical-index"):
                out.extend(self.leaves(el, level, style, item))
        return out

    def items(self, found: list[dict], skip: int) -> list[dict]:
        out: list[dict] = []
        for i, leaf in enumerate(found):
            if leaf["el"].tag == TABLE + "table":
                out.extend(self.r.table(leaf["el"]))
                continue
            info = None
            if leaf["item"] is not None and i != skip:
                info = self.r.list_info(self.r.list_styles.get(leaf["style"] or ""), leaf["level"], leaf["item"], leaf["style"])
            out.extend(self.r.paragraph(leaf["el"], info))
        return out

    def restored(self, region: dict, items: list[dict] | None = None, skip: int = 0) -> list[dict]:
        kept = self.gone, self.carry, self.inserted
        self.gone, self.carry, self.inserted = region, None, {}
        out = self.r.blocks(region["nodes"]) if items is None else self.items(items, skip)
        self.gone, self.carry, self.inserted = kept
        out = [b for b in out if b["type"] in ("paragraph", "table")]
        for a, b in zip(out, [*out[1:], None]):
            if a["type"] == "paragraph":
                a.setdefault("props", {}).setdefault("rvJoin", self.mark_new(region["del"]))
                if b and b["type"] == "paragraph" and region["ins"]:
                    b.setdefault("props", {}).setdefault("rvSplit", self.mark_new(region["ins"]))
        return out

    def between(self, el, out: list) -> None:
        if el.tag != CHANGE:
            self.anchor(el, out)
            return
        region = self.take(el)
        if region is not None:
            out.extend(self.restored(region))

    def paragraphs(self, block: dict) -> list[dict]:
        for fid in list(self.waiting):
            if self.at_word(fid, block["content"], False):
                self.waiting.remove(fid)
        born, self.carry = self.carry, self.active()
        out = [block]
        if any(r.get("type") == "_gone" for r in block["content"]):
            runs, block["content"] = block["content"], []
            for r in runs:
                if r.get("type") == "_gone":
                    self.splice(out, r["parts"], r["by"], r["bare"])
                else:
                    out[-1]["content"].append(r)
            for b in out:
                if b["type"] == "paragraph":
                    b["content"] = common.merge_runs(b["content"])
        if born:
            next(b for b in out if b["type"] == "paragraph").setdefault("props", {}).setdefault("rvSplit", self.mark_new(born))
        return out

    def splice(self, out: list[dict], parts: list[dict], by: dict, bare: bool) -> None:
        here = out[-1]
        shape = {k: here[k] for k in ("style", "props", "list") if k in here}
        split = {k: v for k, v in (shape.get("props") or {}).items() if k == "rvSplit"}
        if split:
            shape["props"] = {k: v for k, v in shape["props"].items() if k != "rvSplit"}
        paragraph = {"type": "paragraph", "id": new_id("p_"), "section": here["section"], **shape, "content": []}
        if "list" in shape:
            paragraph["list"] = {k: v for k, v in shape["list"].items() if k != "start"}
        join = {"rvJoin": self.mark_new(by)}
        first = parts.pop(0) if parts and parts[0]["type"] == "paragraph" else None
        if first is not None:
            here["content"].extend(first["content"])
            if bare:
                for k in shape:
                    here.pop(k, None)
                here.update({k: first[k] for k in ("style", "props", "list") if k in first})
                if "list" in shape:
                    paragraph["list"] = shape["list"]
            here["props"] = {**(here.get("props") or {}), **split, **join}
        elif bare:
            out.pop()
        if parts and parts[-1]["type"] == "paragraph":
            end = parts.pop()
            if not bare:
                paragraph.update({k: v for k, v in end.items() if k in ("style", "props", "list")})
                for k in ("props", "list"):
                    if k not in end:
                        paragraph.pop(k, None)
            if paragraph.get("props"):
                paragraph["props"] = {k: v for k, v in paragraph["props"].items() if k != "rvJoin"}
            if (end.get("props") or {}).get("rvSplit"):
                paragraph["props"] = {**(paragraph.get("props") or {}), "rvSplit": end["props"]["rvSplit"]}
            paragraph["content"] = list(end["content"])
        out.extend(parts)
        out.append(paragraph)
        if bare:
            lists = [b.get("list") or {} for b in out]
            starts = [x.get("start") or 0 for x in lists]
            if starts[-1] and starts[:-1] == list(range(starts[-1] + 1, starts[-1] + len(starts))):
                for x, n in zip(lists, sorted(starts)):
                    x["start"] = n

    def rows(self, block: dict, born: dict | None) -> dict:
        for key, info in (("rvDel", (self.gone or {}).get("del")), ("rvIns", self.gone["ins"] if self.gone else born if born is self.active() else None)):
            if info:
                stamp = self.mark_new(info)
                for row in block["rows"]:
                    row[key] = dict(stamp)
        self.carry = None
        return block


def told(value) -> dict | None:
    return value if isinstance(value, dict) else None


def stamp_of(value) -> tuple | None:
    return (str(value.get("author") or "Unknown"), write_time(value.get("time"))) if told(value) else None


class ReviewOut:
    def __init__(self, odt, doc: dict, text_xml) -> None:
        self.odt = odt
        self.text_xml = text_xml
        self.comments = {k: v for k, v in (doc.get("comments") or {}).items() if isinstance(v, dict)}
        self.tracking = bool((doc.get("settings") or {}).get("trackChanges"))
        self.regions: list[str] = []
        self.started: dict[str, list[str]] = {}
        self.open: set[str] = set()
        self.ends: dict[int, list[str]] = {}
        for tab in common.doc_tabs(doc):
            self.scan(tab.get("body") or [])

    def ids(self, run: dict) -> list[str]:
        return [i for i in docx_rev.ids_of((run.get("marks") or {}).get("comment")) if i in self.comments]

    def scan(self, blocks: list[dict]) -> None:
        runs: list[dict] = []

        def close() -> None:
            for run, after in zip(runs, [*runs[1:], {}]):
                gone = [i for i in self.ids(run) if i not in self.ids(after)]
                if gone:
                    self.ends[id(run)] = gone
            runs.clear()
        for b in blocks:
            if b.get("type") == "paragraph":
                runs.extend(r for r in b.get("content") or [] if r.get("type") == "text" or self.ids(r))
            elif b.get("type") == "table":
                close()
                for row in b.get("rows") or []:
                    for cell in row.get("cells") or []:
                        self.scan(cell.get("body") or [])
        close()

    def annotation(self, fid: str) -> str:
        c = self.comments[fid]
        names = [f"formtxt{len(self.started)}-{i}" for i in range(1 + len(c.get("replies") or []))]
        self.started[fid] = names
        self.open.add(fid)
        out = []
        for name, item in zip(names, [c, *(c.get("replies") or [])]):
            author = str(item.get("author") or "Unknown")
            parent = f' loext:parent-name="{names[0]}"' if name != names[0] else ""
            lines = "".join(f"<text:p>{self.text_xml(line)}</text:p>" for line in str(item.get("text") or "").split("\n"))
            out.append(f'<office:annotation office:name="{name}"{parent} loext:resolved="{"true" if c.get("resolved") else "false"}"><dc:creator>{escape(author)}</dc:creator>'
                       f'<dc:date>{write_time(item.get("time"))}</dc:date><meta:creator-initials>{escape(initials(author))}</meta:creator-initials>{lines}</office:annotation>')
        return "".join(out)

    def region(self, body: str) -> str:
        cid = f"ct{len(self.regions) + 1}"
        self.regions.append(f'<text:changed-region xml:id="{cid}" text:id="{cid}">{body}</text:changed-region>')
        return cid

    @staticmethod
    def change(kind: str, stamp: tuple, content: str = "") -> str:
        return f"<text:{kind}><office:change-info><dc:creator>{escape(stamp[0])}</dc:creator><dc:date>{stamp[1]}</dc:date></office:change-info>{content}</text:{kind}>"

    def xml(self) -> str:
        if not self.regions and not self.tracking:
            return ""
        return f'<text:tracked-changes text:track-changes="{"true" if self.tracking else "false"}">{"".join(self.regions)}</text:tracked-changes>'

    def joined(self, blocks: list[dict]) -> list[dict]:
        out: list[dict] = []
        i = 0
        while i < len(blocks):
            b = blocks[i]
            i += 1
            if b.get("type") == "paragraph":
                group = [b]
                while told((group[-1].get("props") or {}).get("rvJoin")) and i < len(blocks) and blocks[i].get("type") == "paragraph":
                    group.append(blocks[i])
                    i += 1
                born = told((b.get("props") or {}).get("rvSplit"))
                b = self.merged(group) if len(group) > 1 else b
                at = next((k for k in range(len(out) - 1, -1, -1) if out[k].get("type") not in BREAKS), -1)
                if born and at >= 0 and out[at].get("type") == "paragraph":
                    cid = self.region(self.change("insertion", stamp_of(born)))
                    out[at] = {**out[at], "content": [*(out[at].get("content") or []), {"type": "_raw", "xml": f'<text:change-start text:change-id="{cid}"/>'}]}
                    b = {**b, "content": [{"type": "_raw", "xml": f'<text:change-end text:change-id="{cid}"/>'}, *(b.get("content") or [])]}
            out.append(b)
        return out

    @staticmethod
    def merged(group: list[dict]) -> dict:
        def live(p: dict) -> bool:
            return any(not told((r.get("marks") or {}).get("del")) for r in p.get("content") or [])
        lead = next((k for k, p in enumerate(group) if live(p)), len(group) - 1)
        content: list[dict] = []
        for k, p in enumerate(group):
            if k:
                join = {"del": group[k - 1]["props"]["rvJoin"], "ins": (p.get("props") or {}).get("rvSplit")}
                content.append({"type": "_join", "marks": join, "before": group[k - 1], "after": p, "dead": k < lead, "sign": k > lead})
            if k == lead and check_sign(p):
                content.append({"type": "_raw", "xml": check_sign(p)})
            content.extend(p.get("content") or [])
        return {**group[lead], "content": content, "_signed": True}

    def key(self, run: dict) -> tuple:
        marks = run.get("marks") or {}
        return stamp_of(marks.get("del")), stamp_of(marks.get("ins"))

    def inline(self, runs: list[dict], para: dict) -> str:
        out: list[str] = []
        group: list[dict] = []
        key: tuple = (None, None)

        def flush() -> None:
            nonlocal para
            if group:
                out.append(self.written(key, group, para))
                para = next((r["after"] for r in reversed(group) if r.get("type") == "_join"), para)
                group.clear()
        for r in runs:
            fresh = [i for i in self.ids(r) if i not in self.started]
            if self.key(r) != key or fresh:
                flush()
            key = self.key(r)
            out.extend(self.annotation(i) for i in fresh)
            group.append(r)
            over = [i for i in self.ends.get(id(r), []) if i in self.open]
            if over:
                flush()
                out.extend(f'<office:annotation-end office:name="{name}"/>' for i in over for name in self.started[i])
                self.open.difference_update(over)
        flush()
        return "".join(out)

    def written(self, key: tuple, group: list[dict], para: dict) -> str:
        gone, born = key
        joins = [r for r in group if r.get("type") == "_join"]
        parts = [""]
        for r in group:
            if r.get("type") == "_join":
                parts.append("")
            else:
                parts[-1] += r["xml"] if r.get("type") == "_raw" else self.odt.run(r)
        if gone:
            if joins:
                shells = [self.shell(joins[0]["before"], parts[0], not joins[0]["sign"])]
                shells += [self.shell(j["after"], x, j["sign"] or (j["dead"] and j is not joins[-1])) for j, x in zip(joins, parts[1:])]
            else:
                shells = [self.shell({"type": "paragraph", "style": para.get("style")}, parts[0], False)]
            cid = self.region(self.change("deletion", gone, "".join(shells)) + (self.change("insertion", born) if born else ""))
            return f'<text:change text:change-id="{cid}"/>'
        if born:
            cid = self.region(self.change("insertion", born))
            return f'<text:change-start text:change-id="{cid}"/>{parts[0]}<text:change-end text:change-id="{cid}"/>'
        return parts[0]

    def shell(self, para: dict, xml: str, sign: bool) -> str:
        p = {**para, "content": [{"type": "_raw", "xml": xml}], "_signed": not sign}
        lst = p.get("list") or {}
        if lst.get("kind") in ("bullet", "number"):
            return self.odt.list_xml([p])
        return self.odt.paragraph(p, lst if lst.get("kind") == "check" else None)


def check_sign(para: dict) -> str:
    lst = para.get("list") or {}
    return (chr(0x2611) if lst.get("checked") else chr(0x2610)) + "<text:tab/>" if lst.get("kind") == "check" else ""
