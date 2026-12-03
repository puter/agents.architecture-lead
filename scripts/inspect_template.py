#!/usr/bin/env python3
"""
Read a Word template and report how to instantiate a document in it.

    python inspect_template.py templates/smartdata/smartdata-template.docx \
        --report templates/smartdata/template-report.md \
        --profile templates/smartdata/template-profile.yaml

Report covers: page size / margins / usable text width; theme colours and
fonts; every paragraph, character and table style the template defines (with
font, size, colour for the ones that matter); the styles actually used in the
template body, in order, with sample text; the cover page (content before the
first page break) and its fill-in fields — [Bracketed], {{Braced}}, «Merge»
placeholders and Word content controls; header and footer text.

The draft profile is written in the schema build_docx.py reads: `styles`
(byline, title, subtitle, rule, h1-h3, body, caption, quote, callouts),
`prototypes` (the list paragraphs to clone, found by their numbering num_id
and classified bullet / number / checklist from the numbering definitions;
the tables to clone, by index), `footer_placeholders` (placeholders found in
headers and footers), `keep_cover`, `cover_fields` and a `cover_map` to
complete, plus `text_width_in` and the accent colour. Review and correct it
by hand — it is a starting guess, not a verdict.

Requires: python-docx, pyyaml.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
PLACEHOLDER = re.compile(r"\[[^\]]{2,40}\]|\{\{[^}]{1,40}\}\}|«[^»]{1,40}»")


def emu_in(v) -> float:
    return round(int(v) / 914400, 2) if v is not None else 0.0


def theme(doc):
    out = {"colors": {}, "fonts": {}}
    try:
        blob = doc.part.part_related_by(
            "http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme").blob.decode("utf8", "ignore")
        for name in ("dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3", "accent4",
                     "accent5", "accent6", "hlink"):
            m = re.search(rf"<a:{name}>.*?(?:srgbClr val|lastClr)=\"([0-9A-Fa-f]{{6}})\"", blob, re.S)
            if m:
                out["colors"][name] = "#" + m.group(1).upper()
        for kind in ("majorFont", "minorFont"):
            m = re.search(rf"<a:{kind}>\s*<a:latin typeface=\"([^\"]*)\"", blob)
            if m:
                out["fonts"][kind] = m.group(1)
    except Exception:
        pass
    return out


def style_desc(s) -> str:
    bits = []
    try:
        f = s.font
        if f.name: bits.append(f.name)
        if f.size: bits.append(f"{f.size.pt:g}pt")
        if f.bold: bits.append("bold")
        if f.italic: bits.append("italic")
        if f.color is not None and f.color.rgb is not None: bits.append(f"#{f.color.rgb}")
        elif f.color is not None and f.color.theme_color is not None: bits.append(f"theme:{f.color.theme_color}")
    except Exception:
        pass
    base = getattr(s, "base_style", None)
    if base is not None:
        bits.append(f"based on {base.name}")
    return ", ".join(bits)


def body_blocks(doc):
    """(kind, style, text, is_page_break) in body order."""
    for el in doc.element.body.iterchildren():
        tag = el.tag.replace(W, "")
        if tag == "p":
            ps = el.find(f"{W}pPr/{W}pStyle")
            style = ps.get(f"{W}val") if ps is not None else "Normal"
            text = "".join(t.text or "" for t in el.iter(f"{W}t"))
            brk = 'w:type="page"' in el.xml or f"{W}sectPr" in [c.tag for c in el.iter()]
            yield "p", style, text, brk
        elif tag == "tbl":
            ts = el.find(f"{W}tblPr/{W}tblStyle")
            text = " | ".join("".join(t.text or "" for t in tc.iter(f"{W}t"))
                              for tc in el.iter(f"{W}tc"))[:120]
            yield "table", ts.get(f"{W}val") if ts is not None else "(none)", text, False
        elif tag == "sdt":
            text = "".join(t.text or "" for t in el.iter(f"{W}t"))
            yield "content-control", "", text, 'w:type="page"' in el.xml


def content_controls(root):
    out = []
    for sdt in root.iter(f"{W}sdt"):
        pr = sdt.find(f"{W}sdtPr")
        if pr is None:
            continue
        alias = pr.find(f"{W}alias"); tag = pr.find(f"{W}tag")
        text = "".join(t.text or "" for t in sdt.iter(f"{W}t"))
        out.append({
            "alias": alias.get(f"{W}val") if alias is not None else None,
            "tag": tag.get(f"{W}val") if tag is not None else None,
            "current_text": text[:80],
            "is_placeholder": pr.find(f"{W}showingPlcHdr") is not None,
        })
    return out


def style_id_to_name(doc):
    return {s.style_id: s.name for s in doc.styles}


def list_prototypes(doc) -> dict:
    """Classify the first paragraph of each list numbering used in the body as bullet / number / checklist."""
    out = {}
    try:
        numbering = doc.part.numbering_part.element
    except Exception:
        return out
    abstract_of = {n.get(W + "numId"): n.find(W + "abstractNumId").get(W + "val")
                   for n in numbering.findall(W + "num") if n.find(W + "abstractNumId") is not None}
    lvl0 = {}
    for a in numbering.findall(W + "abstractNum"):
        lv = a.find(W + "lvl")
        if lv is None:
            continue
        fmt = lv.find(W + "numFmt"); txt = lv.find(W + "lvlText")
        lvl0[a.get(W + "abstractNumId")] = (fmt.get(W + "val") if fmt is not None else "",
                                           txt.get(W + "val") if txt is not None else "")
    for p in doc.element.body.iter(W + "p"):
        n = p.find(f"{W}pPr/{W}numPr/{W}numId")
        if n is None:
            continue
        nid = n.get(W + "val")
        fmt, txt = lvl0.get(abstract_of.get(nid), ("", ""))
        kind = ("checklist" if fmt == "bullet" and any(c in txt for c in "☐☑□❑") else
                "bullet" if fmt == "bullet" else "number" if fmt in ("decimal", "lowerLetter", "upperLetter",
                                                                      "lowerRoman", "upperRoman") else None)
        if kind and kind not in out:
            sample = "".join(t.text or "" for t in p.iter(W + "t"))[:50]
            out[kind] = {"num_id": int(nid), "sample": sample}
    return out


def table_prototypes(doc) -> dict:
    tables = [t for t in doc.element.body if t.tag == W + "tbl"]
    out = {}
    for i, t in enumerate(tables):
        rows = t.findall(W + "tr")
        ncols = max((len(r.findall(W + "tc")) for r in rows), default=0)
        if "table" not in out and ncols >= 3:
            out["table"] = {"index": i}
        elif "doc_control_table" not in out and ncols == 2:
            out["doc_control_table"] = {"index": i}
    if "table" not in out and tables:
        out["table"] = {"index": 0}
    return out


def guess_profile(doc, used_names: list[str], tables_used: list[str], cover_fields, accent,
                  hf_placeholders=None, text_width=None):
    names = {s.name for s in doc.styles}

    def first(*cands):
        for c in cands:
            if c and c in names:
                return c
        return None

    pstyles = [s.name for s in doc.styles if s.type == WD_STYLE_TYPE.PARAGRAPH]
    custom = [n for n in used_names if n not in ("Normal",)]
    tstyles = [s.name for s in doc.styles if s.type == WD_STYLE_TYPE.TABLE]
    tstyle = next((t for t in tables_used if t and t != "(none)"), None) or \
        next((t for t in tstyles if t not in ("Normal Table", "Table Normal", "Table Grid")), None) or \
        ("Table Grid" if "Table Grid" in tstyles else None)
    like = lambda *words: next((n for n in pstyles if all(w in n.lower() for w in words)), None)
    protos = {**list_prototypes(doc), **table_prototypes(doc)}
    footer = {}
    for ph in sorted(set(hf_placeholders or [])):
        footer[ph] = "footer_title" if "title" in ph.lower() else None
    return {
        "template_note": "Draft generated by inspect_template.py — review every line against the report and the rendered pages.",
        "text_width_in": text_width,
        "styles": {
            "byline": first("Byline", like("byline")),
            "title": first("Title", *[n for n in custom if "title" in n.lower()]),
            "subtitle": first("Subtitle", *[n for n in custom if "subtitle" in n.lower()]),
            "rule": first("Rule", like("rule")),
            "h1": first("Heading 1"),
            "h2": first("Heading 2"),
            "h3": first("Heading 3"),
            "body": first("Body Text", "Normal"),
            "caption": first("Caption"),
            "quote": first("Quote", "Intense Quote"),
            "callout_info_title": like("callout", "info", "title") or like("note", "title"),
            "callout_info_text": like("callout", "info", "text") or like("note", "text"),
            "callout_warning_title": like("callout", "warn", "title") or like("important", "title"),
            "callout_warning_text": like("callout", "warn", "text") or like("important", "text"),
            "code": None,
        },
        "prototypes": {k: {kk: vv for kk, vv in v.items()} for k, v in protos.items()},
        "footer_placeholders": footer,
        "keep_cover": bool(cover_fields),
        "cover_fields": cover_fields,
        "cover_map": {f: None for f in cover_fields},   # field -> front-matter key, e.g. "Client Name": client
        "table_style_seen": tstyle,
        "accent": accent,
        "available_paragraph_styles": pstyles,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("template", type=Path)
    ap.add_argument("--report", type=Path)
    ap.add_argument("--profile", type=Path)
    args = ap.parse_args()

    doc = Document(str(args.template))
    id2name = style_id_to_name(doc)
    sec = doc.sections[0]
    th = theme(doc)

    blocks = list(body_blocks(doc))
    cover, rest, in_cover = [], [], True
    for b in blocks:
        (cover if in_cover else rest).append(b)
        if b[3]:
            in_cover = False
    if in_cover:  # no page break found: no distinct cover
        cover, rest = [], blocks

    cover_text = " ".join(b[2] for b in cover)
    ph = sorted(set(PLACEHOLDER.findall(cover_text)))
    ccs = content_controls(doc.element.body)
    cover_fields = [p.strip("[]{}«»") for p in ph] + [c["alias"] or c["tag"] for c in ccs if (c["alias"] or c["tag"])]

    used = []
    for kind, style, _, _ in blocks:
        n = id2name.get(style, style)
        if kind == "p" and n not in used:
            used.append(n)
    tables_used = [id2name.get(b[1], b[1]) for b in blocks if b[0] == "table"]

    L = [f"# Template report — `{args.template.name}`", ""]
    L += ["## Page", "",
          f"- Size: {emu_in(sec.page_width)} × {emu_in(sec.page_height)} in; orientation {'landscape' if sec.page_width > sec.page_height else 'portrait'}",
          f"- Margins (L/R/T/B): {emu_in(sec.left_margin)} / {emu_in(sec.right_margin)} / {emu_in(sec.top_margin)} / {emu_in(sec.bottom_margin)} in",
          f"- **Usable text width: {emu_in(sec.page_width - sec.left_margin - sec.right_margin)} in** — pass to `render_roadmap.py --width`",
          f"- Sections: {len(doc.sections)}; different first page header: {sec.different_first_page_header_footer}", ""]
    L += ["## Theme", ""] + [f"- {k}: `{v}`" for k, v in th["colors"].items()] + \
         [f"- {k}: {v}" for k, v in th["fonts"].items()] + [""]

    L += ["## Cover page", ""]
    if cover:
        L += ["Content before the first page break:", ""] + \
             [f"- `{id2name.get(s, s) or kind}` — {t[:90]!r}" for kind, s, t, _ in cover if t.strip() or kind != "p"]
        L += ["", f"Placeholders found: {', '.join(ph) or 'none'}"]
    else:
        L += ["No page break in the body — no distinct cover page detected."]
    if ccs:
        L += ["", "Content controls:", ""] + \
             [f"- alias `{c['alias']}` / tag `{c['tag']}` — current: {c['current_text']!r}{' (placeholder)' if c['is_placeholder'] else ''}" for c in ccs]
    L += [""]

    L += ["## Headers and footers", ""]
    for name in ("header", "footer", "first_page_header", "first_page_footer"):
        try:
            part = getattr(sec, name)
            if part.is_linked_to_previous and name.startswith("first"):
                continue
            txt = " / ".join(p.text for p in part.paragraphs if p.text.strip())
            imgs = len(part._element.findall(".//" + "{http://schemas.openxmlformats.org/drawingml/2006/main}blip"))
            L.append(f"- {name}: {txt!r}{f' + {imgs} image(s)' if imgs else ''}")
        except Exception:
            pass
    L += [""]

    by_name = {s.name: s for s in doc.styles}
    L += ["## Styles used in the template body (in order)", ""] + \
         [f"- **{n}** — {style_desc(by_name[n]) if n in by_name else ''}" for n in used] + [""]
    L += ["## Body sample (after cover)", ""] + \
         [f"- `{kind}` `{id2name.get(s, s)}` — {t[:80]!r}" for kind, s, t, _ in rest[:60] if t.strip() or kind != "p"] + [""]

    key = ["Title", "Subtitle", "Heading 1", "Heading 2", "Heading 3", "Normal", "Body Text",
           "List Bullet", "List Bullet 2", "List Number", "List Paragraph", "Caption", "Quote", "Intense Quote"]
    have = {s.name: s for s in doc.styles}
    L += ["## Key paragraph styles", ""] + [f"- {k}: {style_desc(have[k]) if k in have else '— not defined'}" for k in key] + [""]
    L += ["## Custom paragraph / character styles", ""] + \
         [f"- {s.name} ({'char' if s.type == WD_STYLE_TYPE.CHARACTER else 'para'}) — {style_desc(s)}"
          for s in doc.styles if s.type in (WD_STYLE_TYPE.PARAGRAPH, WD_STYLE_TYPE.CHARACTER)
          and not s.builtin] + [""]
    L += ["## Table styles", ""] + [f"- {s.name}{' (used in template)' if s.name in tables_used else ''}"
                                   for s in doc.styles if s.type == WD_STYLE_TYPE.TABLE] + [""]

    report = "\n".join(L)
    if args.report:
        args.report.write_text(report)
        print(f"Wrote {args.report}")
    else:
        print(report)

    if args.profile:
        import yaml
        hf = []
        for sc in doc.sections:
            for name in ("header", "footer", "first_page_header", "first_page_footer"):
                try:
                    hf += PLACEHOLDER.findall(" ".join(p.text for p in getattr(sc, name).paragraphs))
                except Exception:
                    pass
        prof = guess_profile(doc, used, tables_used, cover_fields, th["colors"].get("accent1"), hf,
                             emu_in(sec.page_width - sec.left_margin - sec.right_margin))
        args.profile.write_text(yaml.safe_dump(prof, sort_keys=False, allow_unicode=True))
        print(f"Wrote {args.profile}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
