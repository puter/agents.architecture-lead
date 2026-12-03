#!/usr/bin/env python3
"""
Instantiate a blueprint-shaped Markdown document in a Word template — by
reusing the template's own components, not by restyling generic Word output.

    python build_docx.py project-plan.md \
        --template templates/smartdata/Smartdata_Word_Template_v1.1.docx \
        --profile  templates/smartdata/template-profile.yaml \
        -o project-plan.docx

How it works
  1. Opens the template and *harvests prototypes* named in the profile: a
     bullet / numbered / checklist paragraph (their list numbering), the
     standard table (header row + alternating body rows), the document-control
     table. Then clears the template's instructional body, keeping page setup,
     header (logo) and footer.
  2. Rebuilds the document from Markdown by cloning those prototypes and
     filling them, and by applying the template's named styles (title block,
     headings, body, caption, quote, callouts, inline code).
  3. Fills fields: footer placeholders (e.g. "[Document Title]" from
     front matter, via the profile's `footer_placeholders`), and cover fields
     named in the profile's `cover_map` (field -> front-matter key) or given
     with --set "Field=value". A field is a [Bracketed], {{Braced}} or
     «Merge» placeholder, or a Word content control whose title/tag is the
     field name, anywhere in the kept cover, headers or footers.
  4. Checks the result: fails (exit 3) if a placeholder the profile knows
     about is still unfilled, or if the Markdown carries a "WORKED EXAMPLE"
     callout (pass --skip-example-banner only when building the plugin's
     worked examples). Other bracketed text that looks like a placeholder is
     reported as a warning.

Cover pages
  With `keep_cover: true` in the profile, everything in the template body up
  to and including the first page break is kept (and filled) instead of
  cleared; the document starts on the next page. The title block's byline,
  title and subtitle are then skipped (the cover carries them); the
  document-control table is still emitted. Smart Data's template has no
  separate cover, so its profile leaves keep_cover off.

Markdown conventions
  Front matter (YAML between leading --- lines):
    byline, title, subtitle   -> title block (Byline / Title / Subtitle / Rule)
    footer_title              -> replaces the footer placeholder
    doc_control: {Field: Value, ...}  -> document-control table under the title block
  ## / ### / ####             -> Heading 1 / 2 / 3   (# also -> Heading 1)
  paragraphs                  -> body style, with **bold**, *italic*, `code`
  - item / 1. item / - [ ] item -> template bullet / numbered (restarts per list) / checklist
  | table |                   -> template table; empty header row = key/value table
  ![caption](image.png)       -> centred picture at full text width + "Figure N. caption"
  ![](image.png)              -> picture, no caption
  > [!NOTE] Title             -> info callout (title line + following > lines as text)
  > [!WARNING] Title          -> warning callout
  > text                      -> pull-quote
  <!-- pagebreak -->          -> page break
  <!-- any other comment -->  -> skipped (disclosure markers, <!-- source: IN-007 --> tags)
  ---                         -> ignored

Requires: python-docx, pyyaml.
"""
from __future__ import annotations

import argparse
import copy
import math
import re
import sys
from pathlib import Path

import yaml
from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Emu

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
PLACEHOLDER = re.compile(r"\[[^\]\[]{2,40}\]|\{\{[^}]{1,40}\}\}|«[^»]{1,40}»")
INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*\s][^*]*\*|`[^`]+`)")


# ------------------------------------------------------------ xml helpers ---
def style_id(doc, name):
    if not name:
        return None
    for s in doc.styles:
        if s.name == name:
            return s.style_id
    return None


def make_run(text, bold=False, italic=False, rstyle=None):
    r = OxmlElement("w:r")
    if bold or italic or rstyle:
        rpr = OxmlElement("w:rPr")
        if rstyle:
            e = OxmlElement("w:rStyle"); e.set(qn("w:val"), rstyle); rpr.append(e)
        if bold:
            rpr.append(OxmlElement("w:b")); rpr.append(OxmlElement("w:bCs"))
        if italic:
            rpr.append(OxmlElement("w:i")); rpr.append(OxmlElement("w:iCs"))
        r.append(rpr)
    t = OxmlElement("w:t")
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    t.text = text
    r.append(t)
    return r


def fill_runs(p, text, code_style, bold=False, italic=False):
    for tok in INLINE.split(text):
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**"):
            fill_runs(p, tok[2:-2], code_style, True, italic)
        elif tok.startswith("`") and tok.endswith("`"):
            p.append(make_run(tok[1:-1], bold, italic, code_style))
        elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
            fill_runs(p, tok[1:-1], code_style, bold, True)
        else:
            p.append(make_run(tok, bold, italic))


def clear_runs(p):
    for child in list(p):
        if child.tag != W + "pPr":
            p.remove(child)


def new_para(style):
    p = OxmlElement("w:p")
    if style:
        ppr = OxmlElement("w:pPr")
        ps = OxmlElement("w:pStyle"); ps.set(qn("w:val"), style); ppr.append(ps)
        p.append(ppr)
    return p


def set_cell_width(tc, twips):
    tcpr = tc.find(W + "tcPr")
    if tcpr is None:
        tcpr = OxmlElement("w:tcPr"); tc.insert(0, tcpr)
    tcw = tcpr.find(W + "tcW")
    if tcw is None:
        tcw = OxmlElement("w:tcW"); tcpr.insert(0, tcw)
    tcw.set(qn("w:type"), "dxa"); tcw.set(qn("w:w"), str(twips))


# --------------------------------------------------------------- builder ---
class Builder:
    def __init__(self, template, profile, md_dir, sets=None):
        self.doc = Document(str(template))
        self.p = profile
        self.md_dir = md_dir
        self.sets = dict(sets or {})
        self.body = self.doc.element.body
        self.sid = {k: style_id(self.doc, v) for k, v in (profile.get("styles") or {}).items()}
        if not self.sid.get("body"):
            self.sid["body"] = style_id(self.doc, "Normal")
        # narrowest section wins, so a picture never overflows a portrait section
        self.width_emu = min(int(sc.page_width - sc.left_margin - sc.right_margin) for sc in self.doc.sections)
        self.width_tw = int(self.width_emu / 635)
        self.fig = 0
        self.fm = {}
        self._cur_num = None
        self._harvest()
        self._clear_body()

    # ---- read the template ---------------------------------------------------
    def _harvest(self):
        proto = self.p.get("prototypes") or {}
        paras = list(self.body.iter(W + "p"))
        tables = [t for t in self.body if t.tag == W + "tbl"]
        self.list_proto = {}
        for kind in ("bullet", "number", "checklist"):
            nid = str((proto.get(kind) or {}).get("num_id", ""))
            for p in paras:
                n = p.find(f"{W}pPr/{W}numPr/{W}numId")
                if n is not None and n.get(W + "val") == nid:
                    self.list_proto[kind] = copy.deepcopy(p.find(W + "pPr"))
                    break
        def tbl(key, default):
            spec = proto.get(key)
            if spec is None:
                return None
            idx = spec.get("index", default)
            return copy.deepcopy(tables[idx]) if idx < len(tables) else None
        self.table_proto = tbl("table", 0)
        self.doc_control_proto = tbl("doc_control_table", 1)
        self.sect = self.body.find(W + "sectPr")

    def _clear_body(self):
        keep = set()
        if self.p.get("keep_cover"):
            for child in list(self.body):
                keep.add(child)
                brk = any(b.get(W + "type") == "page" for b in child.iter(W + "br"))
                if brk or child.find(f"{W}pPr/{W}sectPr") is not None:
                    break
            else:
                keep = set()  # no page break: there is no separate cover to keep
        self.kept_cover = bool(keep)
        for child in list(self.body):
            if child.tag != W + "sectPr" and child not in keep:
                self.body.remove(child)

    # ---- emit ---------------------------------------------------------------
    def emit(self, el):
        if self.sect is not None:
            self.sect.addprevious(el)
        else:
            self.body.append(el)
        return el

    def para(self, text, key="body"):
        p = new_para(self.sid.get(key) or self.sid["body"])
        fill_runs(p, text, self.sid.get("code"))
        return self.emit(p)

    def list_item(self, text, kind, restart=False, level=0):
        src = self.list_proto.get(kind)
        if src is None:
            src = self.list_proto.get("bullet")
        if src is None:
            return self.para(text)
        ppr = copy.deepcopy(src)
        if kind == "number":
            if restart or not self._cur_num:
                self._restart_number(ppr)
            else:
                ppr.find(f"{W}numPr/{W}numId").set(qn("w:val"), self._cur_num)
        if level:
            ind = ppr.find(W + "ind")
            if ind is None:
                ind = OxmlElement("w:ind"); ppr.append(ind)
            ind.set(qn("w:left"), str(540 + 360 * level)); ind.set(qn("w:hanging"), "270")
        p = OxmlElement("w:p"); p.append(ppr)
        fill_runs(p, text, self.sid.get("code"))
        return self.emit(p)

    def _restart_number(self, ppr):
        numbering = self.doc.part.numbering_part.element
        old = ppr.find(f"{W}numPr/{W}numId").get(W + "val")
        src = next(n for n in numbering.findall(W + "num") if n.get(W + "numId") == old)
        abstract = src.find(W + "abstractNumId").get(W + "val")
        new_id = str(max(int(n.get(W + "numId")) for n in numbering.findall(W + "num")) + 1)
        num = OxmlElement("w:num"); num.set(qn("w:numId"), new_id)
        a = OxmlElement("w:abstractNumId"); a.set(qn("w:val"), abstract); num.append(a)
        lo = OxmlElement("w:lvlOverride"); lo.set(qn("w:ilvl"), "0")
        so = OxmlElement("w:startOverride"); so.set(qn("w:val"), "1"); lo.append(so); num.append(lo)
        numbering.append(num)
        ppr.find(f"{W}numPr/{W}numId").set(qn("w:val"), new_id)
        self._cur_num = new_id

    def page_break(self):
        p = OxmlElement("w:p"); r = OxmlElement("w:r"); b = OxmlElement("w:br")
        b.set(qn("w:type"), "page"); r.append(b); p.append(r); self.emit(p)

    def title_block(self, fm):
        if not self.kept_cover:
            for key in ("byline", "title", "subtitle"):
                if fm.get(key):
                    self.para(str(fm[key]), key)
            if self.sid.get("rule"):
                self.emit(new_para(self.sid["rule"]))
        if fm.get("doc_control") and self.doc_control_proto is not None:
            rows = [["Field", "Value"]] + [[str(k), str(v)] for k, v in fm["doc_control"].items()]
            self._table_from_proto(self.doc_control_proto, rows, header=True, widths=[0.28, 0.72])

    def image(self, alt, path):
        img = self.md_dir / path
        if not img.exists():
            return self.para(f"[missing image: {path}]")
        p = self.doc.add_paragraph()
        p.alignment = 1
        p.paragraph_format.space_after = 0
        p.add_run().add_picture(str(img), width=Emu(self.width_emu))
        self.emit(p._p)  # move into place (before sectPr)
        if alt:
            self.fig += 1
            self.para(f"Figure {self.fig}. {alt}", "caption")

    @staticmethod
    def _keep(p, next_=True, lines=True):
        ppr = p.find(W + "pPr")
        if ppr is None:
            ppr = OxmlElement("w:pPr"); p.insert(0, ppr)
        anchor = ppr.find(W + "pStyle")
        for flag, tag in ((lines, "keepLines"), (next_, "keepNext")):
            if flag and ppr.find(W + tag) is None:
                e = OxmlElement(f"w:{tag}")
                (anchor.addnext(e) if anchor is not None else ppr.insert(0, e))

    def callout(self, kind, title, lines):
        """Title + text paragraphs whose shared borders form one box; kept on one page."""
        paras = [self.para(title, f"callout_{kind}_title")]
        texts = [re.sub(r"^\s*[-*]\s+", "", l).strip() for l in lines if l.strip()]
        for tx in texts or [""]:
            paras.append(self.para(tx, f"callout_{kind}_text"))
        for i, p in enumerate(paras):
            self._keep(p, next_=i < len(paras) - 1)
        self.emit(new_para(self.sid["body"]))

    # ---- tables -------------------------------------------------------------
    def _widths(self, rows, ncols):
        plain = lambda x: re.sub(r"[*`]", "", x)
        need = []
        for ci in range(ncols):
            cells = [plain(r[ci]).strip() if ci < len(r) else "" for r in rows]
            longest = max(len(c) for c in cells)
            word = max((len(w) for c in cells for w in c.split()), default=4)
            need.append(max(math.sqrt(max(longest, 1)) * 2.6, word * 1.3 + 3, 6))
        tot = sum(need)
        return [n / tot for n in need]

    def _table_from_proto(self, proto, rows, header=True, widths=None):
        prev = self.sect.getprevious() if self.sect is not None else None
        if prev is not None and prev.tag == W + "p" and "".join(t.text or "" for t in prev.iter(W + "t")).strip():
            self._keep(prev)  # a lead-in label/sentence stays with its table
        tbl = copy.deepcopy(proto)
        trs = tbl.findall(W + "tr")
        head_tr, body_trs = trs[0], (trs[1:] or trs[:1])
        for tr in trs:
            tbl.remove(tr)
        ncols = max(len(r) for r in rows)
        fr = widths or self._widths(rows, ncols)
        tw = [int(self.width_tw * f) for f in fr]
        tw[-1] += self.width_tw - sum(tw)
        tblw = tbl.find(f"{W}tblPr/{W}tblW")
        if tblw is not None:
            tblw.set(qn("w:w"), str(self.width_tw)); tblw.set(qn("w:type"), "dxa")
        grid = tbl.find(W + "tblGrid")
        for g in list(grid):
            grid.remove(g)
        for w in tw:
            g = OxmlElement("w:gridCol"); g.set(qn("w:w"), str(w)); grid.append(g)
        code = self.sid.get("code")
        for ri, r in enumerate(rows):
            is_head = header and ri == 0
            bi = ri - (1 if header else 0)
            src = head_tr if is_head else body_trs[bi % len(body_trs)]
            tr = copy.deepcopy(src)
            tcs = tr.findall(W + "tc")
            proto_tc = tcs[0]
            for tc in tcs:
                tr.remove(tc)
            for ci in range(ncols):
                tc = copy.deepcopy(proto_tc)
                set_cell_width(tc, tw[ci])
                ps = tc.findall(W + "p")
                for extra in ps[1:]:
                    tc.remove(extra)
                p = ps[0]; clear_runs(p)
                txt = r[ci].strip() if ci < len(r) else ""
                fill_runs(p, txt, code, bold=(not header and ci == 0))
                tr.append(tc)
            trpr = tr.find(W + "trPr")
            if trpr is None:
                trpr = OxmlElement("w:trPr"); tr.insert(0, trpr)
            if trpr.find(W + "cantSplit") is None:
                trpr.insert(0, OxmlElement("w:cantSplit"))
            if is_head and trpr.find(W + "tblHeader") is None:
                trpr.append(OxmlElement("w:tblHeader"))
            tbl.append(tr)
        # tables flow across pages (rows never split; header row repeats). Only the header row is
        # kept with the first body row, and 2-3 row tables stay whole — never a stranded header.
        trs_all = tbl.findall(W + "tr")
        keep_rows = trs_all[:-1] if len(trs_all) <= 3 else (trs_all[:1] if header else [])
        for tr in keep_rows:
            for p in tr.iter(W + "p"):
                self._keep(p, next_=True, lines=False)
        self.emit(tbl)
        self.emit(new_para(self.sid["body"]))

    def table(self, rows):
        has_header = any(c.strip() for c in rows[0])
        data = rows if has_header else rows[1:]
        if self.table_proto is None:
            for r in data:
                self.para(" | ".join(c.strip() for c in r))
            return
        self._table_from_proto(self.table_proto, data, header=has_header)

    # ---- markdown -----------------------------------------------------------
    def build(self, md):
        m = re.match(r"\A---\s*\n(.*?)\n---\s*\n", md, re.S)
        if m:
            self.fm = yaml.safe_load(m.group(1)) or {}
            md = md[m.end():]
        self.title_block(self.fm)
        lines = md.splitlines()
        i, prev = 0, None
        while i < len(lines):
            ln, s = lines[i], lines[i].strip()
            if not s:
                i += 1; continue
            if re.fullmatch(r"-{3,}|\*{3,}", s):
                i += 1; prev = None; continue
            if s == "<!-- pagebreak -->":
                self.page_break(); i += 1; continue
            if s.startswith("<!--") and s.endswith("-->"):
                i += 1; continue  # markers and source tags (<!-- IN-007 -->) never print
            mh = re.match(r"(#{1,4})\s+(.*)", s)
            if mh:
                self._keep(self.para(mh.group(2), {1: "h1", 2: "h1", 3: "h2", 4: "h3"}[len(mh.group(1))]))
                i += 1; prev = None; continue
            mi = re.fullmatch(r"!\[([^\]]*)\]\(([^)]+)\)", s)
            if mi:
                self.image(mi.group(1), mi.group(2)); i += 1; prev = None; continue
            if s.startswith(">"):
                block = []
                while i < len(lines) and lines[i].strip().startswith(">"):
                    block.append(re.sub(r"^\s*>\s?", "", lines[i])); i += 1
                ma = re.match(r"\[!(NOTE|INFO|TIP|WARNING|IMPORTANT|CAUTION)\]\s*(.*)", block[0].strip())
                if ma:
                    kind = "info" if ma.group(1) in ("NOTE", "INFO", "TIP") else "warning"
                    self.callout(kind, ma.group(2) or ma.group(1), block[1:])
                else:
                    self.para(" ".join(b.strip() for b in block if b.strip()), "quote")
                prev = None; continue
            if s.startswith("|"):
                rows = []
                while i < len(lines) and lines[i].strip().startswith("|"):
                    r = lines[i].strip().strip("|").split("|")
                    if not all(re.fullmatch(r"\s*:?-{2,}:?\s*", c) for c in r):
                        rows.append(r)
                    i += 1
                self.table(rows); prev = None; continue
            mc = re.match(r"(\s*)[-*]\s+\[[ xX]\]\s+(.*)", ln)
            mb = re.match(r"(\s*)[-*]\s+(.*)", ln)
            mn = re.match(r"(\s*)\d+[.)]\s+(.*)", ln)
            if mc or mb or mn:
                kind = "checklist" if mc else ("bullet" if mb else "number")
                mm = mc or mb or mn
                self.list_item(mm.group(2), kind, restart=(kind == "number" and prev != "number"),
                               level=1 if len(mm.group(1)) >= 2 else 0)
                prev = kind; i += 1; continue
            self.para(re.sub(r"(\s{2,}|\\)$", "", s)); prev = None; i += 1

    # ---- fields ---------------------------------------------------------------
    def _parts(self):
        """Body (the kept cover lives there), then every header and footer of every section."""
        yield self.body
        seen = set()
        for sec in self.doc.sections:
            for name in ("header", "footer", "first_page_header", "first_page_footer",
                         "even_page_header", "even_page_footer"):
                try:
                    part = getattr(sec, name)
                    if part.is_linked_to_previous and name not in ("header", "footer"):
                        continue
                    el = part._element
                except Exception:
                    continue
                if id(el) not in seen:
                    seen.add(id(el)); yield el

    def field_values(self):
        vals = {}
        for field, key in (self.p.get("cover_map") or {}).items():
            v = self.fm.get(key) if key in self.fm else (self.fm.get("doc_control") or {}).get(key)
            if v not in (None, ""):
                vals[str(field)] = str(v)
        vals.update(self.sets)
        return vals

    def fill_fields(self):
        vals = self.field_values()
        literal = {ph: str(self.fm[key]) for ph, key in (self.p.get("footer_placeholders") or {}).items()
                   if self.fm.get(key)}
        for f, v in vals.items():
            for form in (f"[{f}]", f"{{{{{f}}}}}", f"«{f}»"):
                literal.setdefault(form, v)
        filled = set()
        for root in self._parts():
            # content controls named by title (alias) or tag
            for sdt in root.iter(W + "sdt"):
                pr = sdt.find(W + "sdtPr")
                if pr is None:
                    continue
                names = [e.get(W + "val") for e in (pr.find(W + "alias"), pr.find(W + "tag")) if e is not None]
                hit = next((n for n in names if n in vals), None)
                content = sdt.find(W + "sdtContent")
                if not hit or content is None:
                    continue
                ts = list(content.iter(W + "t"))
                if ts:
                    ts[0].text = vals[hit]
                    for t in ts[1:]:
                        t.text = ""
                ph = pr.find(W + "showingPlcHdr")
                if ph is not None:
                    pr.remove(ph)
                filled.add(hit)
            # placeholders, even when Word split them across runs
            for p in root.iter(W + "p"):
                ts = list(p.iter(W + "t"))
                text = "".join(t.text or "" for t in ts)
                if not any(k in text for k in literal):
                    continue
                for k, v in literal.items():
                    if k in text:
                        text = text.replace(k, v); filled.add(k)
                ts[0].text = text
                ts[0].set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
                for t in ts[1:]:
                    t.text = ""
        return filled

    def leftover(self):
        """(known, other) placeholder texts still in the document."""
        known_names = set(self.p.get("cover_fields") or []) | set((self.p.get("cover_map") or {}).keys())
        known_literals = set((self.p.get("footer_placeholders") or {}).keys())
        known, other = set(), set()
        for root in self._parts():
            for p in root.iter(W + "p"):
                text = "".join(t.text or "" for t in p.iter(W + "t"))
                for m in PLACEHOLDER.findall(text):
                    (known if (m in known_literals or m.strip("[]{}«»") in known_names) else other).add(m)
            for sdt in root.iter(W + "sdt"):
                pr = sdt.find(W + "sdtPr")
                if pr is not None and pr.find(W + "showingPlcHdr") is not None:
                    alias = pr.find(W + "alias")
                    known.add(f"content control '{alias.get(W + 'val') if alias is not None else '?'}'")
        return sorted(known), sorted(other)

    def finish(self, out):
        self.fill_fields()
        out.parent.mkdir(parents=True, exist_ok=True)
        self.doc.save(str(out))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("markdown", type=Path)
    ap.add_argument("--template", type=Path, required=True)
    ap.add_argument("--profile", type=Path, required=True)
    ap.add_argument("-o", "--out", type=Path, required=True)
    ap.add_argument("--set", action="append", default=[], metavar="FIELD=VALUE",
                    help="fill a cover field / placeholder / content control (repeatable); overrides cover_map")
    ap.add_argument("--skip-example-banner", action="store_true",
                    help="allow a 'WORKED EXAMPLE' callout (the plugin's own worked examples only)")
    args = ap.parse_args()
    profile = yaml.safe_load(args.profile.read_text()) or {}
    sets = {}
    for kv in args.set:
        if "=" not in kv:
            ap.error(f"--set expects FIELD=VALUE, got {kv!r}")
        k, v = kv.split("=", 1)
        sets[k.strip()] = v
    md = args.markdown.read_text()
    if re.search(r"^>\s*\[!(NOTE|INFO|TIP|WARNING|IMPORTANT|CAUTION)\]\s*WORKED EXAMPLE", md, re.M | re.I) \
            and not args.skip_example_banner:
        print("ERROR: the document carries a WORKED EXAMPLE banner. Remove it from a real client document, "
              "or pass --skip-example-banner when building one of the plugin's worked examples.", file=sys.stderr)
        return 3
    b = Builder(args.template, profile, args.markdown.parent, sets)
    b.build(md)
    b.finish(args.out)
    known, other = b.leftover()
    for o in other:
        print(f"warning: text that looks like a placeholder is still in the document: {o}", file=sys.stderr)
    if known:
        print("ERROR: template fields left unfilled: " + ", ".join(known) +
              ". Fill them through cover_map / front matter or --set.", file=sys.stderr)
        print(f"Wrote {args.out} (not ready to send)")
        return 3
    print(f"Wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
