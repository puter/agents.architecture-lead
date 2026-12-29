#!/usr/bin/env python3
"""
AI usage disclosure: keep a provenance sidecar next to each client document
(<doc>.provenance.yaml), record who drafted, edited and reviewed each section,
and render the "How this document was prepared" appendix.
Schema: templates/provenance-template.yaml.

    # start (or extend) the sidecar for a document being drafted
    python disclosure.py init    outputs/plan/project-plan.md --kind project-plan

    # after YOU write or revise the document: record your draft of every changed section
    python disclosure.py stamp   outputs/plan/project-plan.md --by project-manager \
        [--input project://outputs/plan/roadmap.yaml ...] [--concepts used-concepts.yaml]

    # BEFORE you revise it, and at handover: record edits someone else made since your last stamp
    python disclosure.py observe outputs/plan/project-plan.md [--by "Jordan Ames"]

    # only when the user says so: record a review (never inferred)
    python disclosure.py review  outputs/plan/project-plan.md --by "Jordan Ames" \
        (--all | --section "2. Outcomes" ...) [--note "..."]

    # the handover checklist: which sections are unreviewed
    python disclosure.py status  outputs/plan/project-plan.md

    # record that the user sent it (warn, don't block: unreviewed sections are listed in the record)
    python disclosure.py send    outputs/plan/project-plan.md --to client

    # print the appendix, or --write it into the document (and a Preparation line into doc_control)
    python disclosure.py appendix outputs/plan/project-plan.md [--write] [--org "Your Company"]

    # every sidecar under a folder with unreviewed sections (weekly close-out safety net)
    python disclosure.py outstanding outputs/

Rules the script enforces: a review is only ever written by `review`, which a
person's words trigger; an observed edit is recorded as "edited", never as
"reviewed"; the appendix block is excluded from section tracking.

Requires: Python 3.9+, PyYAML.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
from pathlib import Path

import yaml

BEGIN, END = "<!-- disclosure:begin -->", "<!-- disclosure:end -->"
AGENT_NAMES = {
    "architecture-lead": "AI agent (architecture lead)",
    "project-manager": "AI agent (project manager)",
    "cartographer": "AI agent (diagrams)",
    "librarian": "AI agent (library)",
}
DEFAULT_MODE = {"progress-update": "document"}  # everything else: per section


class _NoAliasDumper(yaml.SafeDumper):
    def ignore_aliases(self, data):
        return True


def now_s() -> str:
    if os.environ.get("DISCLOSURE_NOW"):  # fixed clock for worked examples and tests
        return os.environ["DISCLOSURE_NOW"]
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def sidecar_path(doc: Path) -> Path:
    return doc.with_name(doc.stem + ".provenance.yaml")


def split_sections(md: str) -> list[tuple[str, str, str]]:
    """[(id, heading, text)] for the preamble and each '## ' section; the disclosure block is ignored."""
    md = re.sub(r"\A---\s*\n.*?\n---\s*\n", "", md, flags=re.S)
    md = re.sub(re.escape(BEGIN) + r".*?" + re.escape(END), "", md, flags=re.S)
    parts, head, buf = [], "(opening)", []
    for line in md.splitlines():
        m = re.match(r"^##\s+(.*)", line)
        if m:
            parts.append((head, "\n".join(buf)))
            head, buf = m.group(1).strip(), []
        else:
            buf.append(line)
    parts.append((head, "\n".join(buf)))
    out = []
    for h, t in parts:
        if h == "(opening)" and not t.strip():
            continue
        sid = re.sub(r"[^a-z0-9]+", "-", h.lower()).strip("-") or "section"
        out.append((sid, h, t))
    return out


def digest(text: str) -> str:
    norm = "\n".join(l.rstrip() for l in text.strip().splitlines())
    return hashlib.sha256(norm.encode()).hexdigest()[:12]


def load(doc: Path) -> dict:
    p = sidecar_path(doc)
    if not p.exists():
        sys.exit(f"no sidecar for {doc}: run `disclosure.py init {doc}` first")
    return yaml.safe_load(p.read_text()) or {}


def save(doc: Path, data: dict) -> None:
    sidecar_path(doc).write_text(
        "# Provenance sidecar (AI usage disclosure). Schema: templates/provenance-template.yaml.\n"
        "# Written by scripts/disclosure.py; `reviews` only when a person said so.\n"
        + yaml.dump(data, Dumper=_NoAliasDumper, sort_keys=False, allow_unicode=True, width=10_000))


def section_map(data: dict) -> dict:
    return {s["id"]: s for s in data.get("sections") or []}


def resolve_sections(data: dict, names: list[str]) -> list[str]:
    secs = data.get("sections") or []
    out = []
    for n in names:
        hit = next((s["id"] for s in secs if n in (s["id"], s["heading"]) or s["heading"].startswith(n)), None)
        if not hit:
            sys.exit(f"no section {n!r}; sections: " + "; ".join(s["heading"] for s in secs))
        out.append(hit)
    return out


# --------------------------------------------------------------- commands ---
def cmd_init(doc: Path, kind: str | None, mode: str | None) -> None:
    p = sidecar_path(doc)
    existed = p.exists()
    data = yaml.safe_load(p.read_text()) if existed else None
    data = data or {"document": doc.name, "kind": kind or "other",
                    "review_mode": mode or DEFAULT_MODE.get(kind or "", "section"),
                    "created": now_s(), "sections": [], "events": []}
    if kind:
        data["kind"] = kind
    if mode:
        data["review_mode"] = mode
    have = section_map(data)
    if doc.exists():
        for sid, head, _ in split_sections(doc.read_text()):
            if sid not in have:
                data["sections"].append({"id": sid, "heading": head})
    save(doc, data)
    print(f"{'Updated' if existed else 'Started'} {p}")


def cmd_stamp(doc: Path, by: str, inputs: list[str], concepts: Path | None, sections: list[str]) -> None:
    data = load(doc)
    have = section_map(data)
    used = yaml.safe_load(concepts.read_text()) if concepts else None
    if isinstance(used, dict):
        used = used.get("concepts") or used.get("used") or []
    changed = []
    current = split_sections(doc.read_text())
    only = set(resolve_sections(data, sections)) if sections else None
    ordered = []
    for sid, head, text in current:
        s = have.get(sid) or {"id": sid, "heading": head}
        s["heading"] = head
        h = digest(text)
        if (only is None or sid in only) and s.get("hash") != h:
            first = "drafted_by" not in s
            s["drafted_by"] = s.get("drafted_by") or by
            if not first and s.get("drafted_by") != by:
                s.setdefault("contributors", [])
                if by not in s["contributors"]:
                    s["contributors"].append(by)
            s["hash"] = h
            changed.append((sid, first))
        if only is None or sid in only:
            if inputs:
                s["inputs"] = sorted(set((s.get("inputs") or []) + inputs))
            if used:
                s["concepts"] = used
        ordered.append(s)
    gone = [s for sid, s in have.items() if sid not in {c[0] for c in current}]
    data["sections"] = ordered
    t = now_s()
    drafted = [sid for sid, first in changed if first]
    revised = [sid for sid, first in changed if not first]
    if drafted:
        data["events"].append({"at": t, "kind": "drafted", "by": by, "sections": drafted})
    if revised:
        data["events"].append({"at": t, "kind": "revised", "by": by, "sections": revised})
    if gone:
        data["events"].append({"at": t, "kind": "removed", "by": by, "sections": [s["id"] for s in gone]})
    save(doc, data)
    print(f"stamped {len(changed)} section(s) for {by}" + (f"; removed {len(gone)}" if gone else ""))


def cmd_observe(doc: Path, by: str) -> None:
    data = load(doc)
    have = section_map(data)
    edited, new = [], []
    for sid, head, text in split_sections(doc.read_text()):
        s = have.get(sid)
        if s is None:
            data["sections"].append({"id": sid, "heading": head, "drafted_by": by, "hash": digest(text)})
            new.append(sid)
        elif s.get("hash") and s["hash"] != digest(text):
            s["hash"] = digest(text)
            edited.append(sid)
    t = now_s()
    if edited:
        data["events"].append({"at": t, "kind": "edited", "by": by, "sections": edited,
                               "note": "changed since the agent's last draft; recorded as an edit, not a review"})
    if new:
        data["events"].append({"at": t, "kind": "drafted", "by": by, "sections": new,
                               "note": "section added outside the agent"})
    save(doc, data)
    print(f"observed: {len(edited)} edited, {len(new)} added outside the agent" +
          (": " + ", ".join(edited + new) if edited or new else ""))


def last_change(data: dict) -> dict:
    out = {}
    for e in data.get("events") or []:
        if e.get("kind") in ("drafted", "revised", "edited"):
            for sid in e.get("sections") or []:
                out[sid] = e["at"]
    return out


def reviews_of(data: dict) -> dict:
    """section id -> [(at, by, kind)] of reviews that cover it."""
    ids = [s["id"] for s in data.get("sections") or []]
    out = {i: [] for i in ids}
    for r in data.get("reviews") or []:
        cover = ids if r.get("sections") in (None, "all") else r.get("sections")
        for sid in cover:
            out.setdefault(sid, []).append((r["at"], r["by"], r.get("kind", "reviewed")))
    return out


def unreviewed(data: dict) -> list[str]:
    ch, rv = last_change(data), reviews_of(data)
    out = []
    for s in data.get("sections") or []:
        last = ch.get(s["id"])
        if last and not any(at >= last for at, _, _ in rv.get(s["id"], [])):
            out.append(s["id"])
    return out


def cmd_review(doc: Path, by: str, all_: bool, sections: list[str], note: str | None, kind: str) -> None:
    data = load(doc)
    if not all_ and not sections:
        sys.exit("say what was reviewed: --all or --section ...")
    if data.get("review_mode") == "document" and not all_:
        print("note: this document is reviewed as a whole; recording the sections given anyway", file=sys.stderr)
    entry = {"at": now_s(), "by": by, "kind": kind, "sections": "all" if all_ else resolve_sections(data, sections)}
    if note:
        entry["note"] = note
    data.setdefault("reviews", []).append(entry)
    save(doc, data)
    left = unreviewed(data)
    print(f"recorded {kind} by {by}; unreviewed now: {', '.join(left) or 'none'}")


def cmd_status(doc: Path) -> int:
    data = load(doc)
    left = set(unreviewed(data))
    rv = reviews_of(data)
    print(f"{doc.name} — review {'as a whole' if data.get('review_mode') == 'document' else 'per section'}")
    for s in data.get("sections") or []:
        mark = "[ ]" if s["id"] in left else "[x]"
        who = ", ".join(sorted({b for _, b, _ in rv.get(s["id"], [])})) or "—"
        print(f"  {mark} {s['heading']}  (drafted by {s.get('drafted_by', '—')}; reviewed by {who})")
    edits = [e for e in data.get("events") or [] if e.get("kind") == "edited"]
    if edits:
        print("  edits observed: " + "; ".join(f"{e['at'][:10]} {', '.join(e['sections'])}" for e in edits))
    return 1 if left else 0


def cmd_send(doc: Path, to: str) -> None:
    data = load(doc)
    left = unreviewed(data)
    e = {"at": now_s(), "kind": "sent", "to": to}
    if left:
        e["unreviewed"] = left
    data["events"].append(e)
    save(doc, data)
    if left:
        print(f"WARNING: sent with {len(left)} unreviewed section(s): {', '.join(left)} — recorded", file=sys.stderr)
    print(f"recorded send to {to}")


def appendix_text(data: dict, org: str) -> tuple[str, str]:
    rv = reviews_of(data)
    left = set(unreviewed(data))
    edits = {}
    for e in data.get("events") or []:
        if e.get("kind") == "edited":
            for sid in e.get("sections") or []:
                edits.setdefault(sid, set()).add(e.get("by", "the engagement team"))
    rows = []
    reviewers = set()
    for s in data.get("sections") or []:
        drafted = AGENT_NAMES.get(s.get("drafted_by", ""), s.get("drafted_by", "—"))
        if s.get("contributors"):
            drafted += "; with " + ", ".join(AGENT_NAMES.get(c, c) for c in s["contributors"])
        if s["id"] in edits:
            drafted += "; edited by " + ", ".join(sorted(edits[s["id"]]))
        revs = rv.get(s["id"], [])
        if s["id"] in left or not revs:
            reviewed = "Not yet reviewed"
        else:
            last = {}
            for at, by, _ in revs:
                last[by] = max(last.get(by, ""), at)
            reviewed = ", ".join(f"{by} ({at[:10]})" for by, at in sorted(last.items()))
            reviewers |= set(last)
        srcs = []
        for c in s.get("concepts") or []:
            if isinstance(c, dict):
                name = Path(str(c.get("concept", ""))).stem
                trust = c.get("trust", "unverified")
                label = "agent-maintained, not independently verified" if trust == "unverified" else trust
                fresh = f", {c['freshness']}" if c.get("freshness") else ""
                srcs.append(f"library: {name} ({label}{fresh})")
        for i in s.get("inputs") or []:
            srcs.append(re.sub(r"^project://", "", str(i)))
        rows.append([s["heading"], drafted, reviewed, "; ".join(srcs) or "—"])
    n, done = len(rows), len(rows) - len(left)
    line = (f"Drafted with AI assistance; {done} of {n} sections reviewed"
            + (f" by {', '.join(sorted(reviewers))}" if reviewers else "") + ". See \"How this document was prepared\".")
    L = [BEGIN, "", "## How this document was prepared", "",
         "> [!NOTE] Prepared with AI assistance",
         f"> {org} drafts engagement documents with an agent-assisted workflow: AI agents write the first draft "
         f"from the engagement's own records, and {org} consultants review it before it is sent. The table shows, "
         "for each section, who drafted it, who reviewed it, and what it was based on. Facts taken from the "
         "engagement library are agent-maintained and not independently verified unless marked otherwise.", "",
         "| Section | Drafted by | Reviewed by | Based on |", "|---|---|---|---|"]
    L += ["| " + " | ".join(str(c).replace("|", "/") for c in r) + " |" for r in rows]
    L += ["", END]
    return "\n".join(L) + "\n", line


def cmd_appendix(doc: Path, write: bool, org: str) -> None:
    data = load(doc)
    text, line = appendix_text(data, org)
    if not write:
        print(f"doc_control → Preparation: {line}\n")
        print(text)
        return
    md = doc.read_text()
    if BEGIN in md and END in md:
        md = re.sub(re.escape(BEGIN) + r".*?" + re.escape(END) + r"\n?", lambda _: text, md, flags=re.S)
    else:
        md = md.rstrip() + "\n\n" + text
    fm = re.match(r"\A---\s*\n(.*?)\n---\s*\n", md, re.S)
    if fm and re.search(r"^doc_control:\s*$", fm.group(1), re.M):
        body = re.sub(r"^  Preparation:.*\n?", "", fm.group(1), flags=re.M)
        body = re.sub(r"^(doc_control:\s*)$", lambda m: m.group(1) + "\n  Preparation: " + json.dumps(line, ensure_ascii=False), body, count=1, flags=re.M)
        md = md[:fm.start(1)] + body + md[fm.end(1):]
    doc.write_text(md)
    print(f"wrote the disclosure appendix into {doc}" + (" and a Preparation line into doc_control" if fm and "doc_control" in fm.group(1) else ""))


def cmd_outstanding(root: Path) -> int:
    found = 0
    for p in sorted(root.rglob("*.provenance.yaml")):
        data = yaml.safe_load(p.read_text()) or {}
        left = unreviewed(data)
        sent = [e for e in data.get("events") or [] if e.get("kind") == "sent" and e.get("unreviewed")]
        if left or sent:
            found += 1
            doc = p.with_name(data.get("document", p.name))
            print(f"- {doc}: {len(left)} unreviewed" + (f" ({', '.join(left)})" if left else "")
                  + (f"; sent unreviewed {len(sent)} time(s)" if sent else ""))
    if not found:
        print("No unreviewed client-document sections.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("init"); i.add_argument("doc", type=Path)
    i.add_argument("--kind", choices=["decision-brief", "project-plan", "progress-update", "change-request", "other"])
    i.add_argument("--review-mode", choices=["section", "document"])
    s = sub.add_parser("stamp"); s.add_argument("doc", type=Path); s.add_argument("--by", required=True)
    s.add_argument("--input", action="append", default=[]); s.add_argument("--concepts", type=Path)
    s.add_argument("--section", action="append", default=[])
    o = sub.add_parser("observe"); o.add_argument("doc", type=Path); o.add_argument("--by", default="the engagement team")
    r = sub.add_parser("review"); r.add_argument("doc", type=Path); r.add_argument("--by", required=True)
    r.add_argument("--all", action="store_true"); r.add_argument("--section", action="append", default=[])
    r.add_argument("--note"); r.add_argument("--kind", default="reviewed", choices=["reviewed"])
    st = sub.add_parser("status"); st.add_argument("doc", type=Path)
    se = sub.add_parser("send"); se.add_argument("doc", type=Path); se.add_argument("--to", default="client")
    a = sub.add_parser("appendix"); a.add_argument("doc", type=Path); a.add_argument("--write", action="store_true")
    a.add_argument("--org", default="{Company name}")
    ou = sub.add_parser("outstanding"); ou.add_argument("root", type=Path)
    x = ap.parse_args()
    if x.cmd == "init":
        cmd_init(x.doc, x.kind, x.review_mode)
    elif x.cmd == "stamp":
        cmd_stamp(x.doc, x.by, x.input, x.concepts, x.section)
    elif x.cmd == "observe":
        cmd_observe(x.doc, x.by)
    elif x.cmd == "review":
        cmd_review(x.doc, x.by, x.all, x.section, x.note, x.kind)
    elif x.cmd == "status":
        return cmd_status(x.doc)
    elif x.cmd == "send":
        cmd_send(x.doc, x.to)
    elif x.cmd == "appendix":
        cmd_appendix(x.doc, x.write, x.org)
    elif x.cmd == "outstanding":
        return cmd_outstanding(x.root)
    return 0


if __name__ == "__main__":
    sys.exit(main())
