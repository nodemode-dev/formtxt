import copy

from app.core.ids import new_id
from app.services.exchange import common

GENERATED = ("toc", "tableOfFigures", "index", "bibliography")
DROP_RUNS = ("bookmark", "indexEntry")


def _entry(e: dict, section: str) -> dict:
    label = str(e.get("n") or "")
    text = str(e.get("text") or "")
    runs = [common.text_run((label + " " if label else "") + text, {"bold": True} if e.get("heading") else None)]
    if e.get("page"):
        runs.append({"type": "tab"})
        runs.append(common.text_run(str(e["page"])))
    props = {"indentLeft": 18.0 * int(e.get("level", 0) or 0)} if e.get("level") else None
    return common.para("Normal", runs, section, props)


def _signature(b: dict, section: str) -> list[dict]:
    rule = common.para("Normal", [common.text_run("X"), {"type": "tab"}], section, {"spaceBefore": 21.0, "spaceAfter": 0.0, "tabs": [{"pos": 225.0, "align": "right", "leader": "underline"}]})
    words = [str(b.get("signer") or "Signer"), str(b.get("title") or ""), str(b.get("instructions") or "")]
    return [rule, *(common.para("Normal", [common.text_run(w)], section, {"spaceAfter": 0.0}) for w in words if w)]


def _runs(runs: list[dict], counter: dict[str, int], notes: list[dict], native: bool = False) -> list[dict]:
    out: list[dict] = []
    for r in runs:
        t = r.get("type")
        if native and t == "bookmark":
            out.append(r)
            continue
        if t in DROP_RUNS:
            continue
        if native and t == "sequence" and r.get("label"):
            out.append(r)
            continue
        if native and t == "crossRef" and r.get("kind") != "note" and r.get("target"):
            out.append(r)
            continue
        if t in ("sequence", "crossRef", "citation"):
            if r.get("text"):
                out.append(common.text_run(str(r["text"])))
            continue
        if not native and t in ("control", "mergefield"):
            out.extend(common.field_runs(r))
            continue
        if t == "linkChip":
            out.append(common.text_run(str(r.get("text") or r.get("title") or r.get("href") or ""), {"link": r.get("href"), "underline": True, "color": "#0563c1"}))
            continue
        if t == "noteRef":
            kind = "endnote" if r.get("kind") == "endnote" else "footnote"
            counter[kind] = counter.get(kind, 0) + 1
            r = dict(r)
            r["kind"] = kind
            r["n"] = counter[kind]
            r["text"] = str(counter[kind])
            notes.append(r)
            out.append(r)
            continue
        if t == "shape" and r.get("content"):
            r = dict(r)
            r["content"] = _blocks(r["content"], "", counter, notes, native)
        out.append(r)
    return out


def _reviewed(runs: list[dict], counter: dict[str, int], notes: list[dict], native: bool) -> list[dict]:
    out: list[dict] = []
    for r in runs:
        review = {k: v for k, v in (r.get("marks") or {}).items() if k in ("ins", "del", "comment")}
        for made in _runs([r], counter, notes, native):
            out.append({**made, "marks": {**review, **(made.get("marks") or {})}} if review and made is not r else made)
    return out


def _blocks(blocks: list[dict], section: str, counter: dict[str, int], notes: list[dict], native: bool = False) -> list[dict]:
    out: list[dict] = []
    for b in blocks:
        t = b.get("type")
        sec = b.get("section") or section
        if native and t == "toc":
            out.append(b)
        elif t in GENERATED:
            if b.get("title"):
                out.append(common.para("Heading2", [common.text_run(str(b["title"]))], sec))
            out.extend(_entry(e, sec) for e in b.get("entries") or [])
        elif t == "notes":
            continue
        elif t == "component":
            out.extend(_blocks(b.get("content") or [], sec, counter, notes, native))
        elif t == "signatureLine":
            out.extend(_signature(b, sec))
        elif t == "paragraph":
            b = dict(b)
            b["content"] = _reviewed(b.get("content") or [], counter, notes, native)
            out.append(b)
        elif t == "table":
            b = copy.copy(b)
            rows = []
            for row in b.get("rows") or []:
                cells = []
                for c in row if isinstance(row, list) else row.get("cells", []):
                    c = dict(c)
                    c["body"] = _blocks(c.get("body") or [], sec, counter, notes, native)
                    cells.append(c)
                rows.append(cells if isinstance(row, list) else {**row, "cells": cells})
            b["rows"] = rows
            out.append(b)
        else:
            out.append(b)
    return out


def prepare(doc: dict, native: bool = False, numbers: bool = False) -> dict:
    doc = dict(doc)
    counter: dict[str, int] = {}
    notes: list[dict] = []
    tabs = []
    write_numbers = not numbers and bool((doc.get("settings") or {}).get("headingNumbers"))
    for tab in doc.get("tabs") or []:
        tab = dict(tab)
        body = tab.get("body") or []
        tab["body"] = _blocks(common.numbered_headings(body) if write_numbers else body, "", counter, notes, native)
        tabs.append(tab)
    doc["tabs"] = tabs
    if write_numbers:
        doc["settings"] = {**doc["settings"], "headingNumbers": False}
    doc["notes"] = {
        "footnotes": {str(r.get("id") or new_id("n_")): str(r.get("note") or "") for r in notes if r["kind"] == "footnote"},
        "endnotes": {str(r.get("id") or new_id("n_")): str(r.get("note") or "") for r in notes if r["kind"] == "endnote"},
    }
    return doc
