import copy

from docx.oxml import OxmlElement
from docx.oxml.ns import qn

W14 = "http://schemas.microsoft.com/office/word/2010/wordml"
KINDS = (("w:text", "text"), ("w:richText", "richtext"), ("w:dropDownList", "dropdown"), ("w:comboBox", "dropdown"), ("w:date", "date"))
OTHER = tuple(qn(t) for t in ("w:docPartObj", "w:docPartList", "w:citation", "w:bibliography", "w:group", "w:picture", "w:equation"))
BESIDE = {qn(t) for t in ("w:pPr", "w:proofErr", "w:bookmarkStart", "w:bookmarkEnd")}
PLAIN = {qn(t) for t in ("w:rPr", "w:t", "w:tab", "w:br", "w:cr", "w:noBreakHyphen", "w:softHyphen", "w:lastRenderedPageBreak")}
MOST_PARAGRAPHS = 5


def kind_of(pr) -> str | None:
    if pr is None:
        return None
    if pr.find("{%s}checkbox" % W14) is not None:
        return "checkbox"
    for name, kind in KINDS:
        if pr.find(qn(name)) is not None:
            return kind
    return None


def _answers(content) -> list | None:
    out = []
    for c in content:
        if c.tag == qn("w:p"):
            out.append(c)
        elif c.tag == qn("w:tc"):
            inner = [x for x in c if x.tag != qn("w:tcPr")]
            if any(x.tag != qn("w:p") for x in inner):
                return None
            out.extend(inner)
        elif c.tag not in BESIDE:
            return None
    return out


def _plain(p) -> bool:
    for c in p:
        if c.tag in BESIDE:
            continue
        if c.tag != qn("w:r") or any(x.tag not in PLAIN or (x.tag == qn("w:br") and x.get(qn("w:type")) in ("page", "column")) for x in c):
            return False
        if c.find(f"{qn('w:rPr')}/{qn('w:rPrChange')}") is not None:
            return False
    return True


def into_paragraphs(body) -> None:
    for sdt in list(body.iter(qn("w:sdt"))):
        pr, content = sdt.find(qn("w:sdtPr")), sdt.find(qn("w:sdtContent"))
        if pr is None or content is None:
            continue
        answers = _answers(content)
        if not answers or len(answers) > MOST_PARAGRAPHS or not all(_plain(p) for p in answers):
            continue
        tag = pr.find(qn("w:tag"))
        if tag is not None and (tag.get(qn("w:val")) or "").startswith("goog_rdk_"):
            continue
        named = any(pr.find(qn(t)) is not None for t in ("w:alias", "w:tag"))
        if kind_of(pr) is None and (not named or any(c.tag in OTHER or c.tag.endswith(("}repeatingSection", "}repeatingSectionItem")) for c in pr)):
            continue
        for p in answers:
            runs = p.findall(qn("w:r"))
            field, inner, own = OxmlElement("w:sdt"), OxmlElement("w:sdtContent"), copy.deepcopy(pr)
            if kind_of(own) is None:
                own.append(OxmlElement("w:richText"))
            field.append(own)
            field.append(inner)
            if runs:
                runs[0].addprevious(field)
            else:
                p.append(field)
            for r in runs:
                inner.append(r)
        sdt.remove(pr)
