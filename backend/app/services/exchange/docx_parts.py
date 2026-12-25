import datetime
import re

from lxml import etree

from app.core.ids import new_id

C = "{http://schemas.openxmlformats.org/drawingml/2006/chart}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
KINDS = {"barChart": "bar", "bar3DChart": "bar", "lineChart": "line", "line3DChart": "line", "stockChart": "line", "radarChart": "line",
         "areaChart": "area", "area3DChart": "area", "pieChart": "donut", "pie3DChart": "donut", "ofPieChart": "donut", "doughnutChart": "donut",
         "scatterChart": "line", "bubbleChart": "line"}
MAX_POINTS = 5000
MAX_SERIES = 60
SAYS = {
    "chart": ("1 chart was left out.", "{n} charts were left out."),
    "chart_drawn": ("1 chart was drawn again from its numbers, so its colours and layout can differ.", "{n} charts were drawn again from their numbers, so their colours and layout can differ."),
    "chart_picture": ("1 chart was opened as a picture.", "{n} charts were opened as pictures."),
    "object": ("1 embedded file was left out.", "{n} embedded files were left out."),
    "object_picture": ("1 embedded file was opened as its picture only.", "{n} embedded files were opened as their pictures only."),
    "smartart": ("1 SmartArt drawing was opened as its words only.", "{n} SmartArt drawings were opened as their words only."),
    "shape": ("1 drawn shape was left out.", "{n} drawn shapes were left out."),
    "picture_format": ("1 picture is in a format FormTxt cannot read, so its description stands in its place.", "{n} pictures are in a format FormTxt cannot read, so their descriptions stand in their place."),
    "picture_missing": ("1 picture is not stored in the file and was left out.", "{n} pictures are not stored in the file and were left out."),
    "picture": ("1 picture was left out.", "{n} pictures were left out."),
    "note_ref": ("1 footnote or endnote was left out.", "{n} footnotes and endnotes were left out."),
    "text_box": ("The words in the text boxes were left out.", "The words in the text boxes were left out."),
    "comments": ("The comments were left out.", "The comments were left out."),
    "hf_picture": ("A picture or drawing in a header or footer was left out.", "{n} pictures or drawings in headers and footers were left out."),
    "hf_table": ("A table in a header or footer was opened as lines of text.", "{n} tables in headers and footers were opened as lines of text."),
    "table_dir": ("1 right-to-left table was opened with its first column on the left.", "{n} right-to-left tables were opened with their first column on the left."),
    "control": ("1 content control was opened as ordinary text.", "{n} content controls were opened as ordinary text."),
    "chunk": ("1 inserted file was left out.", "{n} inserted files were left out."),
    "ruby": ("The reading above 1 word was left out.", "The readings above {n} words were left out."),
    "macros": ("The file's macros were left out.", "The file's macros were left out."),
}


def sentences(left: dict[str, int]) -> list[str]:
    return [one if left[key] == 1 else many.format(n=left[key]) for key, (one, many) in SAYS.items() if left.get(key)]


def _number(text):
    try:
        v = float(text)
    except (TypeError, ValueError):
        return None
    return None if v != v or v in (float("inf"), float("-inf")) else int(v) if v.is_integer() and abs(v) < 1e15 else v


def _points(el) -> tuple[dict[int, str], int, str]:
    cache = next((c for c in el.iter() if c.tag in (C + "strCache", C + "numCache", C + "strLit", C + "numLit", C + "lvl")), None) if el is not None else None
    if cache is None:
        return {}, 0, ""
    pts = {}
    for p in cache.iter(C + "pt"):
        v = p.find(C + "v")
        idx = int(_number(p.get("idx")) or 0)
        if v is not None and 0 <= idx < MAX_POINTS:
            pts[idx] = v.text or ""
    holder = cache.getparent() if cache.tag == C + "lvl" else cache
    count = holder.find(C + "ptCount")
    n = int(_number(count.get("val")) or 0) if count is not None else 0
    return pts, min(MAX_POINTS, max([n] + [i + 1 for i in pts])), cache.findtext(C + "formatCode") or ""


def _is_date(code: str) -> bool:
    return bool(re.search(r"[yd]", re.sub(r'"[^"]*"|\[[^\]]*\]|\\.', "", code), re.I))


def _label(text: str, code: str) -> str:
    v = _number(text)
    if v is not None and 1 <= v < 2958466 and _is_date(code):
        return (datetime.date(1899, 12, 30) + datetime.timedelta(days=int(v))).isoformat()
    return text


def _flag(el) -> bool:
    return el is not None and (el.get("val") or "1") not in ("0", "false")


def _root(blob: bytes):
    try:
        return etree.fromstring(blob, etree.XMLParser(resolve_entities=False, no_network=True))
    except etree.XMLSyntaxError:
        return None


def diagram_words(blob: bytes) -> str:
    root = _root(blob)
    if root is None:
        return ""
    lines = ("".join(t.text or "" for t in p.iter(A + "t")) for p in root.iter(A + "p"))
    return "\n".join(line for line in lines if line.strip())


def chart(blob: bytes, width: float, height: float) -> dict | None:
    root = _root(blob)
    if root is None:
        return None
    area = root.find(f".//{C}plotArea")
    plots = [p for p in (area if area is not None else []) if isinstance(p.tag, str) and p.tag[len(C):] in KINDS and p.tag.startswith(C)]
    if not plots:
        return None
    first = plots[0]
    kind = KINDS[first.tag[len(C):]]
    if kind == "bar" and (first.find(C + "barDir") is not None and first.find(C + "barDir").get("val") == "bar"):
        kind = "hbar"
    categories: list[str] = []
    series = []
    for ser in [s for p in plots for s in p.findall(C + "ser")][:MAX_SERIES]:
        cat = ser.find(C + "cat") if ser.find(C + "cat") is not None else ser.find(C + "xVal")
        val = ser.find(C + "val") if ser.find(C + "val") is not None else ser.find(C + "yVal")
        labels, n_labels, code = _points(cat)
        points, n, _ = _points(val)
        if not points:
            continue
        if n_labels > len(categories):
            categories = [_label(labels.get(i, ""), code) for i in range(n_labels)]
        names, _, _ = _points(ser.find(C + "tx"))
        name = names.get(0) or ser.findtext(f"{C}tx/{C}v") or f"Series {len(series) + 1}"
        series.append({"name": name, "values": [_number(points.get(i)) for i in range(n)]})
    if not series:
        return None
    size = max(len(categories), *(len(s["values"]) for s in series))
    categories += [str(i + 1) for i in range(len(categories), size)]
    for s in series:
        s["values"] += [None] * (size - len(s["values"]))
    block: dict = {"type": "chart", "id": new_id("c_"), "kind": kind, "width": round(width, 2), "height": round(height, 2), "data": {"categories": categories, "series": series}}
    title = root.find(f"{C}chart/{C}title")
    if title is not None:
        text = "".join(t.text or "" for t in title.iter(A + "t", C + "v")).strip()
        if text:
            block["title"] = text[:200]
    options = {}
    if root.find(f"{C}chart/{C}legend") is None:
        options["legend"] = False
    if any(_flag(f) for f in area.iter(C + "showVal")):
        options["labels"] = True
    grouping = first.find(C + "grouping")
    if grouping is not None and grouping.get("val") in ("stacked", "percentStacked"):
        options["stacked"] = True
    if options:
        block["options"] = options
    return block
